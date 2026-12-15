#pragma once
#include <stdint.h>
#include <stddef.h>
#include <math.h>
#include "config.h"
#include "motion.h"

namespace hod {

// ============================================================================
// Hi-Link HLK-LD2450 Multi-Target mmWave Radar Driver + Target Acquisition
//
// Published HLK-LD2450 binary frame (30 bytes, 256000 baud 8N1):
//   [0..3]   Header: 0xAA 0xFF 0x03 0x00
//   [4..11]  Target 1 (8 bytes: x, y, speed, dist_res — little-endian uint16)
//   [12..19] Target 2 (8 bytes)
//   [20..27] Target 3 (8 bytes)
//   [28..29] Tail:   0x55 0xCC
//
// Sign-magnitude encoding on x, y, speed:
//   MSB (0x8000) == 1 -> positive: +(raw & 0x7FFF)
//   MSB (0x8000) == 0 -> negative: -(raw & 0x7FFF)
//   All 8 bytes == 0x00 -> slot empty (no target)
// ============================================================================

constexpr uint8_t MAX_RADAR_TARGETS = 3;

struct RadarTarget {
    bool  valid;
    float x_mm;       // lateral offset from radar center (+right, -left)
    float y_mm;       // forward distance from board (>0)
    float speed_cms;  // radial velocity (cm/s)
    float dist_mm;    // Euclidean distance from radar
    float score;      // acquisition priority score
};

struct RadarFrame {
    RadarTarget targets[MAX_RADAR_TARGETS];
    uint8_t     count;
    int8_t      primary_idx;    // -1 if none
    int8_t      secondary_idx;  // -1 if < 2 targets
    float       max_speed_cms;
    uint32_t    timestamp_ms;
};

class Ld2450Parser {
public:
    static constexpr size_t FRAME_LEN = 30;

    Ld2450Parser() : pos_(0), frames_ok_(0), frames_bad_(0) {}

    // Feed one UART byte; returns true when a complete valid 30-byte frame is parsed
    bool feedByte(uint8_t b, RadarTarget out_targets[MAX_RADAR_TARGETS], uint8_t& out_count) {
        // Sync on 4-byte header: AA FF 03 00
        if (pos_ == 0) {
            if (b == 0xAA) buf_[pos_++] = b;
            return false;
        }
        if (pos_ == 1) {
            if (b == 0xFF) buf_[pos_++] = b;
            else pos_ = (b == 0xAA) ? 1 : 0;
            return false;
        }
        if (pos_ == 2) {
            if (b == 0x03) buf_[pos_++] = b;
            else pos_ = (b == 0xAA) ? 1 : 0;
            return false;
        }
        if (pos_ == 3) {
            if (b == 0x00) buf_[pos_++] = b;
            else pos_ = (b == 0xAA) ? 1 : 0;
            return false;
        }

        buf_[pos_++] = b;
        if (pos_ < FRAME_LEN) return false;

        pos_ = 0;
        if (buf_[28] != 0x55 || buf_[29] != 0xCC) {
            ++frames_bad_;
            return false;
        }

        out_count = 0;
        for (uint8_t i = 0; i < MAX_RADAR_TARGETS; ++i) {
            const uint8_t* p = &buf_[4 + i * 8];
            bool all_zero = true;
            for (int k = 0; k < 8; ++k) {
                if (p[k] != 0) { all_zero = false; break; }
            }
            if (all_zero) {
                out_targets[i] = {};
                continue;
            }
            uint16_t raw_x   = static_cast<uint16_t>(p[0] | (p[1] << 8));
            uint16_t raw_y   = static_cast<uint16_t>(p[2] | (p[3] << 8));
            uint16_t raw_spd = static_cast<uint16_t>(p[4] | (p[5] << 8));

            float x_mm = decodeSignMag(raw_x);
            float y_mm = decodeSignMag(raw_y);
            float spd  = decodeSignMag(raw_spd);

            if (y_mm <= 50.0f) {
                out_targets[i] = {};
                continue;
            }
            out_targets[i].valid     = true;
            out_targets[i].x_mm      = x_mm;
            out_targets[i].y_mm      = y_mm;
            out_targets[i].speed_cms = spd;
            out_targets[i].dist_mm   = sqrtf(x_mm * x_mm + y_mm * y_mm);
            out_targets[i].score     = 0.0f;
            ++out_count;
        }

        ++frames_ok_;
        return true;
    }

    static float decodeSignMag(uint16_t raw) {
        int32_t mag = static_cast<int32_t>(raw & 0x7FFFu);
        return (raw & 0x8000u) ? static_cast<float>(mag) : static_cast<float>(-mag);
    }

    uint32_t framesOk()  const { return frames_ok_; }
    uint32_t framesBad() const { return frames_bad_; }

private:
    uint8_t  buf_[FRAME_LEN]{};
    size_t   pos_;
    uint32_t frames_ok_;
    uint32_t frames_bad_;
};

// Target Acquisition & Scoring
// Picks Primary person by weighted proximity + centrality + motion.
// Picks Secondary person (if present) for multi-person split-attention across eyes.
class RadarTracker {
public:
    static constexpr uint32_t DEFAULT_TIMEOUT_MS = 3000;

    RadarTracker() : last_rx_ms_(0), sim_override_(false), sim_count_(0) {
        clearFrame(0);
    }

    void updateFromHal(IHal& hal, const Config& cfg, uint32_t now_ms,
                       uint32_t timeout_ms = DEFAULT_TIMEOUT_MS) {
        if (sim_override_) {
            evaluateTargets(sim_targets_, cfg, now_ms);
            last_rx_ms_ = now_ms;
            return;
        }

        RadarTarget parsed[MAX_RADAR_TARGETS]{};
        uint8_t count = 0;
        bool got_frame = false;
        while (hal.radarAvailable() > 0) {
            int c = hal.radarRead();
            if (c < 0) break;
            if (parser_.feedByte(static_cast<uint8_t>(c), parsed, count)) {
                got_frame = true;
            }
        }
        if (got_frame) {
            last_rx_ms_ = now_ms;
            evaluateTargets(parsed, cfg, now_ms);
        } else if (isTimedOut(now_ms, timeout_ms) &&
                   (frame_.count > 0 || frame_.primary_idx >= 0 || frame_.secondary_idx >= 0)) {
            // Bounded hold expired without fresh UART frames: age out stale target
            // so BehaviourEngine runs its normal target-lost -> RECOVER -> IDLE path.
            clearFrame(now_ms);
        }
    }

    // Virtual radar injection (for serial bench testing & unit tests)
    void setSimulatedTargets(const RadarTarget targets[MAX_RADAR_TARGETS], uint8_t count) {
        sim_override_ = true;
        sim_count_ = count;
        for (uint8_t i = 0; i < MAX_RADAR_TARGETS; ++i) {
            sim_targets_[i] = (i < count) ? targets[i] : RadarTarget{};
            if (sim_targets_[i].valid) {
                sim_targets_[i].dist_mm = sqrtf(
                    sim_targets_[i].x_mm * sim_targets_[i].x_mm +
                    sim_targets_[i].y_mm * sim_targets_[i].y_mm);
            }
        }
    }

    void clearSimulatedTargets() {
        sim_override_ = false;
        sim_count_ = 0;
        clearFrame(last_rx_ms_);
    }

    bool isTimedOut(uint32_t now_ms, uint32_t timeout_ms = DEFAULT_TIMEOUT_MS) const {
        if (sim_override_) return false;
        return (now_ms - last_rx_ms_) > timeout_ms;
    }

    const RadarFrame& frame() const { return frame_; }
    uint32_t framesOk()  const { return parser_.framesOk(); }
    uint32_t framesBad() const { return parser_.framesBad(); }

    // Compute physical parallax pan/tilt angles (degrees) from a specific eye's
    // position on the 914x610mm board to a radar target (x_mm, y_mm).
    static void computeEyeGazeDeg(const Config& cfg, uint8_t eye_idx,
                                  const RadarTarget& t,
                                  float& out_pan_deg, float& out_tilt_deg) {
        const EyeBoardPos& ep = cfg.eye_pos[eye_idx];
        // Target X in board-frame relative to eye
        float target_board_x = cfg.radar_x_mm + t.x_mm;
        float dx = target_board_x - ep.x_mm;
        float dz = fmaxf(t.y_mm, 150.0f); // forward distance from wall

        // Vertical parallax: viewer's eye height relative to this eye's Y on board
        float viewer_board_y = cfg.board_height_mm * 0.5f - cfg.viewer_eye_height_offset_mm;
        float dy = ep.y_mm - viewer_board_y; // positive -> viewer is above eye -> tilt up

        constexpr float RAD2DEG = 57.2957795f;
        out_pan_deg  = clampf(atan2f(dx, dz) * RAD2DEG, -45.0f, 45.0f);
        out_tilt_deg = clampf(atan2f(dy, dz) * RAD2DEG, -30.0f, 30.0f);
    }

private:
    void clearFrame(uint32_t now_ms) {
        frame_ = {};
        frame_.primary_idx   = -1;
        frame_.secondary_idx = -1;
        frame_.timestamp_ms  = now_ms;
    }

    void evaluateTargets(const RadarTarget raw[MAX_RADAR_TARGETS],
                         const Config& cfg, uint32_t now_ms) {
        clearFrame(now_ms);

        float best1 = -1.0f, best2 = -1.0f;
        for (uint8_t i = 0; i < MAX_RADAR_TARGETS; ++i) {
            RadarTarget t = raw[i];
            if (!t.valid || t.dist_mm > cfg.detect_max_dist_mm || t.y_mm < 100.0f) {
                continue;
            }
            // Weighted priority score:
            //   55% proximity (closer = higher threat)
            //   25% centrality (directly in front of piece)
            //   20% radial speed (moving person draws attention)
            float prox = 1.0f - clampf((t.dist_mm - cfg.close_dist_mm) /
                                       fmaxf(cfg.detect_max_dist_mm - cfg.close_dist_mm, 100.0f),
                                       0.0f, 1.0f);
            float cent = 1.0f - clampf(fabsf(t.x_mm) / 1800.0f, 0.0f, 1.0f);
            float mot  = clampf(fabsf(t.speed_cms) / 120.0f, 0.0f, 1.0f);
            t.score = 0.55f * prox + 0.25f * cent + 0.20f * mot;

            frame_.targets[i] = t;
            ++frame_.count;
            if (fabsf(t.speed_cms) > frame_.max_speed_cms) {
                frame_.max_speed_cms = fabsf(t.speed_cms);
            }

            if (t.score > best1) {
                best2 = best1;
                frame_.secondary_idx = frame_.primary_idx;
                best1 = t.score;
                frame_.primary_idx = static_cast<int8_t>(i);
            } else if (t.score > best2) {
                best2 = t.score;
                frame_.secondary_idx = static_cast<int8_t>(i);
            }
        }
    }

    Ld2450Parser parser_;
    RadarFrame   frame_;
    uint32_t     last_rx_ms_;
    bool         sim_override_;
    uint8_t      sim_count_;
    RadarTarget  sim_targets_[MAX_RADAR_TARGETS]{};
};

} // namespace hod
