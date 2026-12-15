#pragma once
#include <math.h>
#include <stdint.h>

namespace hod {

// ============================================================================
// Animatronic Layered-Motion Primitives
// Film/creature movement craft: nothing moves linearly. Combine smooth
// second-order spring-dampers, cubic/expo easing, deterministic 1D value noise
// (2-3 octaves), ballistic saccades, and fixed-size delay ring buffers.
// Zero dynamic heap allocation.
// ============================================================================

inline float clampf(float v, float lo, float hi) {
    if (isnan(v)) return lo;
    return v < lo ? lo : (v > hi ? hi : v);
}

inline float lerpf(float a, float b, float t) {
    return a + (b - a) * t;
}

inline float easeInOutCubic(float t) {
    t = clampf(t, 0.0f, 1.0f);
    return t < 0.5f ? 4.0f * t * t * t
                    : 1.0f - powf(-2.0f * t + 2.0f, 3.0f) * 0.5f;
}

inline float easeOutCubic(float t) {
    t = clampf(t, 0.0f, 1.0f);
    float u = 1.0f - t;
    return 1.0f - u * u * u;
}

inline float easeInOutQuad(float t) {
    t = clampf(t, 0.0f, 1.0f);
    return t < 0.5f ? 2.0f * t * t : 1.0f - powf(-2.0f * t + 2.0f, 2.0f) * 0.5f;
}

inline float easeOutExpo(float t) {
    t = clampf(t, 0.0f, 1.0f);
    return t >= 1.0f ? 1.0f : 1.0f - powf(2.0f, -10.0f * t);
}

// Fast deterministic PRNG (xorshift32) for organic jitter & scheduling
class Rng {
public:
    explicit Rng(uint32_t seed = 0x13579BDFu) : state_(seed ? seed : 0x13579BDFu) {}

    uint32_t nextU32() {
        uint32_t x = state_;
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        state_ = x;
        return x;
    }

    // Uniform [0, 1)
    float nextFloat() {
        return (nextU32() & 0x00FFFFFFu) / 16777216.0f;
    }

    // Uniform [lo, hi]
    float range(float lo, float hi) {
        return lo + (hi - lo) * nextFloat();
    }

private:
    uint32_t state_;
};

// Smooth 1D value noise (Perlin-style cubic Hermite interpolation)
class ValueNoise1D {
public:
    explicit ValueNoise1D(uint32_t seed = 1) : seed_(seed) {}

    // Returns smooth noise in [-1, 1]
    float sample(float x) const {
        int32_t xi = static_cast<int32_t>(floorf(x));
        float xf = x - static_cast<float>(xi);
        float u = xf * xf * (3.0f - 2.0f * xf);
        return lerpf(hash(xi), hash(xi + 1), u);
    }

    // 2-octave fractal noise in roughly [-1, 1]
    float fbm2(float x) const {
        return 0.68f * sample(x) + 0.32f * sample(x * 2.13f + 17.3f);
    }

    // 3-octave fractal noise
    float fbm3(float x) const {
        return 0.57f * sample(x) + 0.29f * sample(x * 2.07f + 11.7f)
             + 0.14f * sample(x * 4.31f + 37.1f);
    }

private:
    float hash(int32_t n) const {
        uint32_t h = static_cast<uint32_t>(n) * 374761393u + seed_ * 668265263u;
        h = (h ^ (h >> 13)) * 1274126177u;
        h ^= (h >> 16);
        return (static_cast<float>(h & 0xFFFFu) / 32767.5f) - 1.0f;
    }

    uint32_t seed_;
};

// Second-order spring-damper for lifelike acceleration, deceleration & subtle overshoot
class SpringDamper {
public:
    SpringDamper(float omega = 14.0f, float zeta = 0.88f)
        : pos_(0.0f), vel_(0.0f), omega_(omega), zeta_(zeta) {}

    void reset(float p = 0.0f) {
        pos_ = p;
        vel_ = 0.0f;
    }

    void setParams(float omega, float zeta) {
        omega_ = omega;
        zeta_  = zeta;
    }

    float step(float target, float dt) {
        dt = clampf(dt, 0.0005f, 0.05f);
        // Semi-implicit Euler with sub-stepping (<= 0.01s) so high omega stays stable
        const int steps = (dt > 0.01f) ? static_cast<int>(ceilf(dt / 0.01f)) : 1;
        const float h = dt / static_cast<float>(steps);
        for (int i = 0; i < steps; ++i) {
            const float acc = omega_ * omega_ * (target - pos_) - 2.0f * zeta_ * omega_ * vel_;
            vel_ += acc * h;
            pos_ += vel_ * h;
        }
        return pos_;
    }

    float position() const { return pos_; }
    float velocity() const { return vel_; }

private:
    float pos_;
    float vel_;
    float omega_;
    float zeta_;
};

// Fixed-capacity ring buffer for staged delays (fear cascade, REV4 eye lag)
template <typename T, size_t N>
class DelayRingBuffer {
public:
    DelayRingBuffer() : head_(0), count_(0) {}

    void clear(const T& fill_val) {
        for (size_t i = 0; i < N; ++i) buf_[i] = fill_val;
        head_  = 0;
        count_ = N;
    }

    void push(const T& val) {
        buf_[head_] = val;
        head_ = (head_ + 1) % N;
        if (count_ < N) ++count_;
    }

    // Retrieve sample `delay_samples` ago (0 = most recent)
    T getDelayed(size_t delay_samples, const T& fallback) const {
        if (count_ == 0) return fallback;
        if (delay_samples >= count_) delay_samples = count_ - 1;
        size_t idx = (head_ + N - 1 - delay_samples) % N;
        return buf_[idx];
    }

private:
    T      buf_[N]{};
    size_t head_;
    size_t count_;
};

} // namespace hod
