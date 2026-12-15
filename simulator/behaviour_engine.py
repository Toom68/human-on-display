"""
Human on Display — Python Behaviour Engine (W10 Host Simulator Core)

Mirrors the ESP32 C++17 firmware (firmware/human_on_display/*.h) so behaviour,
layered-motion primitives, fear cascade timing, per-eye personalities, chaotic
physiologic HRV, asymmetric lung shaping, and takeover escalation can be tuned
and visually validated on a host PC without hardware.
"""

from __future__ import annotations

import json
import math
import random
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def clamp(v: float, lo: float, hi: float) -> float:
    if math.isnan(v):
        return lo
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) * 0.5


def ease_out_cubic(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_quad(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 2.0 * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 2) * 0.5


class ValueNoise1D:
    def __init__(self, seed: int = 1):
        self.seed = seed

    def _hash(self, n: int) -> float:
        h = (n * 374761393 + self.seed * 668265263) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        h ^= h >> 16
        return ((h & 0xFFFF) / 32767.5) - 1.0

    def sample(self, x: float) -> float:
        xi = math.floor(x)
        xf = x - xi
        u = xf * xf * (3.0 - 2.0 * xf)
        return lerp(self._hash(xi), self._hash(xi + 1), u)

    def fbm2(self, x: float) -> float:
        return 0.68 * self.sample(x) + 0.32 * self.sample(x * 2.13 + 17.3)


class SpringDamper:
    def __init__(self, omega: float = 14.0, zeta: float = 0.86):
        self.pos = 0.0
        self.vel = 0.0
        self.omega = omega
        self.zeta = zeta

    def step(self, target: float, dt: float) -> float:
        dt = clamp(dt, 0.0005, 0.05)
        steps = max(1, math.ceil(dt / 0.01))
        h = dt / steps
        for _ in range(steps):
            acc = (self.omega ** 2) * (target - self.pos) - 2.0 * self.zeta * self.omega * self.vel
            self.vel += acc * h
            self.pos += self.vel * h
        return self.pos


@dataclass
class SimPerson:
    x_mm: float
    y_mm: float
    speed_cms: float = 0.0
    label: str = "P1"

    @property
    def dist_mm(self) -> float:
        return math.hypot(self.x_mm, self.y_mm)


@dataclass
class EyeState:
    name: str
    board_x: float
    board_y: float
    pan_deg: float = 0.0
    tilt_deg: float = 0.0
    lid_open: float = 1.0
    reveal: float = 1.0
    straining: bool = False
    tracking_idx: int = -1
    refusing: bool = False
    waiting_lock: bool = False


@dataclass
class SimSnapshot:
    sim_time_s: float
    state: str
    takeover_phase: str
    tension_heart: float
    tension_ratchet: float
    tension_gears: float
    tension_lungs: float
    habituation: float
    heart_bpm: float
    heart_rr_s: float
    heart_envelope: float
    beat_triggered: bool
    lung1_inflate: float
    lung2_inflate: float
    lung_bpm: float
    lung_sighing: bool
    lung_hitching: bool
    ribcage_tighten: float
    throat_strain: float
    gear_a_duty: float
    gear_b_duty: float
    gear_c_duty: float
    gear_c_stalled: bool
    pump_duty: float
    gear_angles: Tuple[float, float, float]
    ratchet_angle: float
    pipe_pulse_phase: float
    eyes: List[EyeState]
    people: List[SimPerson]
    primary_idx: int
    secondary_idx: int
    servo_power_enabled: bool = True
    motor_power_enabled: bool = True
    active_startle_duration_s: float = 1.5
    encounter_no_startle: bool = False
    eff_cascade_delays: Tuple[float, float, float] = (0.45, 0.90, 1.35)
    uptime_min: int = 0


def load_config(path: Optional[Path] = None) -> Dict:
    default_path = Path(__file__).resolve().parent.parent / "firmware" / "config" / "default_config.json"
    cfg_path = path if path is not None else default_path
    with open(cfg_path, "r", encoding="utf-8") as f:
        return json.load(f)


class HostBehaviourEngine:
    def __init__(self, cfg: Optional[Dict] = None, seed: int = 42):
        self.cfg = cfg if cfg is not None else load_config()
        self.rng = random.Random(seed)

        self.sim_time_s = 0.0
        self.state = "IDLE"
        self.state_timer_s = 0.0
        self.target_absent_s = 0.0
        self.idle_alone_s = 0.0
        self.active_startle_duration_s = 1.5
        self.encounter_no_startle = False
        self.eff_cascade_ratchet_s = 0.45
        self.eff_cascade_gears_s = 0.90
        self.eff_cascade_lungs_s = 1.35
        self.servo_power_enabled = True
        self.motor_power_enabled = True
        self.tension_raw = 0.0
        self.tension_smooth = 0.0
        self.habituation = 0.0
        self.motionless_s = 0.0
        self.last_pri_pos = (0.0, 0.0)

        self.cascade_buf: deque = deque([0.0] * 320, maxlen=320)

        # Heart
        self.heart_phase_s = 0.0
        self.heart_next_rr_s = 1.0
        self.heart_env = 0.0
        self.chaos_x = 0.371
        self.mayer_phase = 0.0
        self.beat_count = 0

        # Lungs
        self.lung_phase = 0.0
        self.lung_sigh = False
        self.lung_hitch_timer = 0.0
        self.lung_hitch_cd = 4.0
        self.lung_noise = ValueNoise1D(404)

        # Takeover
        self.takeover_phase = "INACTIVE"
        self.takeover_timer = 0.0
        self.uptime_accum_s = 0.0
        self.total_uptime_min = 0

        # Gears & pipes visual integration
        self.gear_angles = [0.0, 0.0, 0.0]
        self.ratchet_angle = 0.0
        self.pipe_pulse_phase = 0.0
        self.gear_c_stall_timer = 0.0
        self.twitch_timer = 3.0
        self.twitch_active = 0.0
        self.recover_noise = ValueNoise1D(777)

        # Eyes
        b_eyes = self.cfg["board"]["eyes_mm"]
        self.eye_names = ["dominant", "rev4", "crossed", "trapped", "hidden"]
        self.eye_pos = [tuple(b_eyes[n]) for n in self.eye_names]
        self.dom_pan = SpringDamper(16.0, 0.86)
        self.dom_tilt = SpringDamper(14.0, 0.88)
        self.rev4_pan_buf: deque = deque([0.0] * 300, maxlen=300)
        self.rev4_tilt_buf: deque = deque([0.0] * 300, maxlen=300)
        self.rev4_cur = [0.0, 0.0]
        self.crossed_cur = [0.0, 0.0]
        self.trapped_cur = 0.0
        self.hidden_reveal = 0.0
        self.hidden_pan = 0.0
        self.alone_timer = 0.0
        self.hidden_peek_active = False
        self.hidden_peek_timer = 0.0
        self.blink_timer = 3.2
        self.blink_phase = 0.0
        self.blink_double = False
        self.wander_pan = [0.0] * 5
        self.wander_tilt = [0.0] * 5
        self.wander_timer = [1.0 + i * 0.7 for i in range(5)]
        self.eye_noise = [ValueNoise1D(101 + i * 37) for i in range(5)]
        self.last_vacated: Optional[SimPerson] = None

        # W25 reluctant eye encounter state
        self.prev_has_target = False
        self.encounter_time_s = 0.0
        self.eye_lock_delay = [0.8, 0.0, 1.1, 0.9]
        self.eye_refusing = [False, False, False, False]
        self.rev4_eff_delay_s = 1.85
        self.rev4_drift_timer = 0.0
        self.rev4_drift_cd = 4.0
        self.rev4_drift_pan = 0.0
        self.rev4_drift_tilt = 0.0
        self.crossed_twitch_timer = 0.0
        self.crossed_twitch_cd = 2.5
        self.crossed_twitch_pan = 0.0
        self.crossed_twitch_tilt = 0.0

    def trigger_takeover(self) -> None:
        if self.takeover_phase == "INACTIVE":
            self.takeover_phase = "CLAMPING"
            self.takeover_timer = 0.0

    def abort_takeover(self) -> None:
        self.takeover_phase = "INACTIVE"
        self.takeover_timer = 0.0

    def current_takeover_mean_interval_min(self) -> float:
        tcfg = self.cfg["takeover"]
        hours = self.total_uptime_min / 60.0
        frac = clamp(hours / max(tcfg["takeover_escalation_hours"], 0.5), 0.0, 1.0)
        return lerp(tcfg["takeover_base_interval_min"], tcfg["takeover_min_interval_min"], frac)

    def _score_targets(self, people: List[SimPerson]) -> Tuple[int, int, float]:
        rcfg = self.cfg["radar"]
        best1, best2 = -1.0, -1.0
        idx1, idx2 = -1, -1
        max_spd = 0.0
        for i, p in enumerate(people):
            if p.dist_mm > rcfg["detect_max_dist_mm"] or p.y_mm < 100.0:
                continue
            prox = 1.0 - clamp((p.dist_mm - rcfg["close_dist_mm"]) /
                               max(rcfg["detect_max_dist_mm"] - rcfg["close_dist_mm"], 100.0), 0.0, 1.0)
            cent = 1.0 - clamp(abs(p.x_mm) / 1800.0, 0.0, 1.0)
            mot = clamp(abs(p.speed_cms) / 120.0, 0.0, 1.0)
            score = 0.55 * prox + 0.25 * cent + 0.20 * mot
            max_spd = max(max_spd, abs(p.speed_cms))
            if score > best1:
                best2, idx2 = best1, idx1
                best1, idx1 = score, i
            elif score > best2:
                best2, idx2 = score, i
        return idx1, idx2, max_spd

    def _compute_eye_gaze(self, idx: int, p: SimPerson) -> Tuple[float, float]:
        ex, ey = self.eye_pos[idx]
        target_board_x = self.cfg["board"]["radar_x_mm"] + p.x_mm
        dx = target_board_x - ex
        dz = max(p.y_mm, 150.0)
        dy = ey - self.cfg["board"]["height_mm"] * 0.5
        pan = clamp(math.degrees(math.atan2(dx, dz)), -45.0, 45.0)
        tilt = clamp(math.degrees(math.atan2(dy, dz)), -30.0, 30.0)
        return pan, tilt

    @staticmethod
    def _shape_lung(p: float, sigh: bool, tension: float = 0.0) -> float:
        p = p % 1.0
        t = clamp(tension, 0.0, 1.0)
        t_in = 0.34 if sigh else lerp(0.30, 0.21, t)
        t_hold = 0.43 if sigh else lerp(0.38, 0.37, t)
        t_ex = 0.92 if sigh else lerp(0.86, 0.76, t)
        if p < t_in:
            return ease_out_cubic(p / t_in)
        if p < t_hold:
            return 1.0
        if p < t_ex:
            return 1.0 - ease_in_out_quad((p - t_hold) / (t_ex - t_hold))
        return 0.0

    def _sample_encounter_timings(self) -> None:
        scfg = self.cfg["state_machine"]
        fcfg = self.cfg["fear_cascade"]
        u = self.rng.random()
        smin = clamp(scfg.get("startle_min_s", 1.0), 0.3, 8.0)
        smax = max(smin, scfg.get("startle_max_s", 6.0))
        self.active_startle_duration_s = lerp(smin, smax, u * u)

        j = clamp(fcfg.get("cascade_jitter_frac", 0.30), 0.0, 0.5)
        self.eff_cascade_ratchet_s = clamp(
            fcfg["cascade_ratchet_delay_s"] * self.rng.uniform(1.0 - j, 1.0 + j), 0.0, 3.0
        )
        self.eff_cascade_gears_s = clamp(
            max(self.eff_cascade_ratchet_s,
                fcfg["cascade_gears_delay_s"] * self.rng.uniform(1.0 - j, 1.0 + j)),
            0.0, 3.0
        )
        self.eff_cascade_lungs_s = clamp(
            max(self.eff_cascade_gears_s,
                fcfg["cascade_lungs_delay_s"] * self.rng.uniform(1.0 - j, 1.0 + j)),
            0.0, 3.1
        )

    def step(self, dt: float, people: List[SimPerson]) -> SimSnapshot:
        dt = clamp(dt, 0.005, 0.05)
        self.sim_time_s += dt
        self.state_timer_s += dt

        # Accumulate cumulative takeover uptime independently of DEEP_IDLE
        self.uptime_accum_s += dt
        while self.uptime_accum_s >= 60.0:
            self.uptime_accum_s -= 60.0
            self.total_uptime_min += 1

        scfg = self.cfg["state_machine"]
        rcfg = self.cfg["radar"]
        fcfg = self.cfg["fear_cascade"]
        hcfg = self.cfg["heart"]
        lcfg = self.cfg["lungs"]
        ecfg = self.cfg["eye_personalities"]
        tcfg = self.cfg["takeover"]
        qcfg = self.cfg["quiet_and_safety"]

        pri_idx, sec_idx, max_spd = self._score_targets(people)
        has_target = pri_idx >= 0

        # 1. State machine transitions (W25: variable 1-6s freeze, non-response, DEEP_IDLE)
        if has_target:
            self.target_absent_s = 0.0
            self.idle_alone_s = 0.0
            self.last_vacated = people[pri_idx]
            if self.state == "DEEP_IDLE":
                self.servo_power_enabled = True
                self.motor_power_enabled = True
            if self.state in ("IDLE", "DEEP_IDLE", "RECOVER"):
                self.habituation = 0.0
                self.motionless_s = 0.0
                self._sample_encounter_timings()
                skip_p = clamp(scfg.get("startle_skip_prob", 0.12), 0.0, 0.8)
                if self.rng.random() < skip_p:
                    self.encounter_no_startle = True
                    self.state = "TENSE"
                else:
                    self.encounter_no_startle = False
                    self.state = "STARTLE"
                self.state_timer_s = 0.0
            elif self.state == "STARTLE" and self.state_timer_s >= self.active_startle_duration_s:
                self.state = "TENSE"
                self.state_timer_s = 0.0
        else:
            self.target_absent_s += dt
            if self.state in ("TENSE", "STARTLE") and self.target_absent_s >= rcfg["target_lost_timeout_s"]:
                self.encounter_no_startle = False
                self.state = "RECOVER"
                self.state_timer_s = 0.0
            elif self.state == "RECOVER" and self.state_timer_s >= scfg["recover_duration_s"]:
                self.state = "IDLE"
                self.state_timer_s = 0.0
                self.idle_alone_s = 0.0
            elif self.state == "IDLE":
                self.idle_alone_s += dt
                deep_t = scfg.get("deep_idle_timeout_s", 600.0)
                if deep_t > 0.0 and self.idle_alone_s >= deep_t:
                    self.abort_takeover()
                    self.state = "DEEP_IDLE"
                    self.state_timer_s = 0.0

        # DEEP_IDLE: park all motors, kill servo MOSFET rail & motor STBY
        if self.state == "DEEP_IDLE":
            self.servo_power_enabled = False
            self.motor_power_enabled = False
            self.prev_has_target = False
            parked_eyes = [
                EyeState("dominant", *self.eye_pos[0], self.dom_pan.pos, self.dom_tilt.pos, 0.0, 1.0, False, -1, False, False),
                EyeState("rev4", *self.eye_pos[1], self.rev4_cur[0], self.rev4_cur[1], 1.0, 1.0, False, -1, False, False),
                EyeState("crossed", *self.eye_pos[2], self.crossed_cur[0], self.crossed_cur[1], 1.0, 1.0, False, -1, False, False),
                EyeState("trapped", *self.eye_pos[3], self.trapped_cur, 0.0, 1.0, 1.0, False, -1, False, False),
                EyeState("hidden", *self.eye_pos[4], 0.0, 0.0, 0.0, 0.0, False, -1, False, False),
            ]
            return SimSnapshot(
                sim_time_s=self.sim_time_s,
                state="DEEP_IDLE",
                takeover_phase="INACTIVE",
                tension_heart=0.0,
                tension_ratchet=0.0,
                tension_gears=0.0,
                tension_lungs=0.0,
                habituation=0.0,
                heart_bpm=0.0,
                heart_rr_s=self.heart_next_rr_s,
                heart_envelope=0.0,
                beat_triggered=False,
                lung1_inflate=0.0,
                lung2_inflate=0.0,
                lung_bpm=0.0,
                lung_sighing=False,
                lung_hitching=False,
                ribcage_tighten=0.0,
                throat_strain=0.0,
                gear_a_duty=0.0,
                gear_b_duty=0.0,
                gear_c_duty=0.0,
                gear_c_stalled=False,
                pump_duty=0.0,
                gear_angles=(self.gear_angles[0], self.gear_angles[1], self.gear_angles[2]),
                ratchet_angle=self.ratchet_angle,
                pipe_pulse_phase=self.pipe_pulse_phase,
                eyes=parked_eyes,
                people=list(people),
                primary_idx=pri_idx,
                secondary_idx=sec_idx,
                servo_power_enabled=False,
                motor_power_enabled=False,
                active_startle_duration_s=self.active_startle_duration_s,
                encounter_no_startle=self.encounter_no_startle,
                eff_cascade_delays=(self.eff_cascade_ratchet_s, self.eff_cascade_gears_s, self.eff_cascade_lungs_s),
                uptime_min=self.total_uptime_min,
            )

        self.servo_power_enabled = True
        self.motor_power_enabled = True

        # 2. Tension + habituation + sudden movement spike
        if has_target:
            pri = people[pri_idx]
            prox = 1.0 - clamp((pri.dist_mm - rcfg["close_dist_mm"]) /
                               max(rcfg["detect_max_dist_mm"] - rcfg["close_dist_mm"], 100.0), 0.0, 1.0)
            pos_delta = math.hypot(pri.x_mm - self.last_pri_pos[0], pri.y_mm - self.last_pri_pos[1])
            self.last_pri_pos = (pri.x_mm, pri.y_mm)

            if max_spd >= rcfg["sudden_move_cms"] or pos_delta > 220.0:
                self.habituation = 0.0
                self.motionless_s = 0.0
                self.tension_raw = clamp(max(self.tension_raw, prox + 0.30), 0.0, 1.0)
            elif max_spd < 12.0 and pos_delta < 35.0:
                self.motionless_s += dt
                hab_t = scfg["habituation_max"] * (1.0 - math.exp(-self.motionless_s / max(scfg["habituation_tau_s"], 5.0)))
                self.habituation = lerp(self.habituation, hab_t, clamp(dt * 0.5, 0.0, 1.0))
            else:
                self.habituation = max(0.0, self.habituation - dt * 0.08)

            eff = clamp((0.28 + 0.72 * prox) * (1.0 - self.habituation), 0.15, 1.0)
            if self.encounter_no_startle:
                eff *= 0.55
            self.tension_raw = lerp(self.tension_raw, eff, clamp(dt * 2.5, 0.0, 1.0))
        elif self.state == "RECOVER":
            decay = math.exp(-self.state_timer_s / max(scfg["recover_duration_s"] * 0.42, 1.0))
            shudder = 0.12 * max(0.0, self.recover_noise.fbm2(self.sim_time_s * 0.9))
            self.tension_raw = clamp(decay * 0.75 + shudder * decay, 0.0, 1.0)
            self.habituation = 0.0
        else:
            self.tension_raw = lerp(self.tension_raw, 0.0, clamp(dt * 1.5, 0.0, 1.0))
            self.habituation = 0.0

        self.tension_smooth = lerp(self.tension_smooth, self.tension_raw, clamp(dt * 4.0, 0.0, 1.0))

        # 3. Fear cascade ring buffer
        self.cascade_buf.append(self.tension_smooth)
        def delayed(sec: float) -> float:
            idx = int(clamp(round(sec / dt), 0, len(self.cascade_buf) - 1))
            return self.cascade_buf[-1 - idx]

        t_heart = self.tension_smooth
        t_ratchet = delayed(self.eff_cascade_ratchet_s)
        t_gears = delayed(self.eff_cascade_gears_s)
        t_lungs = delayed(self.eff_cascade_lungs_s)

        # 4. Takeover overlay
        if self.takeover_phase != "INACTIVE":
            self.takeover_timer += dt
            if self.takeover_phase == "CLAMPING" and self.takeover_timer >= 2.0:
                self.takeover_phase = "METRONOME"
                self.takeover_timer = 0.0
            elif self.takeover_phase == "METRONOME" and self.takeover_timer >= tcfg["takeover_metronome_s"]:
                self.takeover_phase = "FIGHTBACK"
                self.takeover_timer = 0.0
            elif self.takeover_phase == "FIGHTBACK" and self.takeover_timer >= tcfg["takeover_fightback_s"]:
                self.takeover_phase = "INACTIVE"
                self.takeover_timer = 0.0

        if self.takeover_phase == "CLAMPING":
            clamp_amt = ease_in_out_cubic(self.takeover_timer / 2.0)
        elif self.takeover_phase == "METRONOME":
            clamp_amt = 1.0
        elif self.takeover_phase == "FIGHTBACK":
            clamp_amt = 1.0 - ease_out_cubic(self.takeover_timer / max(tcfg["takeover_fightback_s"], 0.5))
        else:
            clamp_amt = 0.0

        is_startle = self.state == "STARTLE"
        is_recover = self.state == "RECOVER"
        is_idle = self.state == "IDLE"
        is_metronome = self.takeover_phase == "METRONOME"
        is_fightback = self.takeover_phase == "FIGHTBACK"

        # 5. Lungs (W25: capped at 16-20 shallow hitched bpm, never panting)
        max_tense_bpm = clamp(lcfg["lung_bpm_tense"], 12.0, 20.0)
        lung_bpm = 15.0 if is_metronome else lerp(lcfg["lung_bpm_idle"], max_tense_bpm, t_lungs)
        if self.lung_sigh and not is_metronome:
            lung_bpm *= 0.65
        if self.lung_hitch_cd > 0:
            self.lung_hitch_cd -= dt
        is_hitching = False
        inhale_sig = 0.0

        if not is_startle:
            if self.lung_hitch_timer > 0:
                self.lung_hitch_timer -= dt
                is_hitching = True
            elif (not is_metronome and self.lung_hitch_cd <= 0 and
                  (is_recover or t_lungs > 0.35) and 0.10 < self.lung_phase < 0.28):
                hitch_rate = 0.38 if is_recover else lerp(0.14, 0.28, t_lungs)
                if self.rng.random() < hitch_rate * dt * 4.5:
                    self.lung_hitch_timer = self.rng.uniform(0.24, 0.60)
                    self.lung_hitch_cd = self.rng.uniform(2.6, 6.2)
                    is_hitching = True

            prev_p = self.lung_phase
            if not is_hitching:
                jitter = 1.0 if is_metronome else (1.0 + 0.08 * self.lung_noise.fbm2(self.sim_time_s * 0.25))
                self.lung_phase += (lung_bpm / 60.0) * jitter * dt
                if self.lung_phase >= 1.0:
                    self.lung_phase -= 1.0
                    self.lung_sigh = (not is_metronome and t_lungs < 0.28 and not is_recover
                                      and self.rng.random() < lcfg["lung_sigh_prob"])
            dl = self._shape_lung(self.lung_phase, self.lung_sigh, t_lungs) - self._shape_lung(prev_p, self.lung_sigh, t_lungs)
            inhale_sig = clamp(dl / max(dt, 0.001) * 0.6, -1.0, 1.0)

        depth = 1.0 if self.lung_sigh else lerp(0.80, 0.52, t_lungs)
        if is_metronome:
            depth = 0.72
        lung1 = clamp(self._shape_lung(self.lung_phase, self.lung_sigh, t_lungs) * depth, 0.0, 1.0)
        lung2 = clamp(self._shape_lung(self.lung_phase - lcfg["lung_phase_offset"], self.lung_sigh, t_lungs) * depth, 0.0, 1.0)

        # 6. Heartbeat
        self.mayer_phase = (self.mayer_phase + dt * 2.0 * math.pi * 0.105) % (2.0 * math.pi)
        self.heart_env *= math.exp(-dt * 9.5)
        self.heart_phase_s += dt
        beat_trig = False
        if self.heart_phase_s >= self.heart_next_rr_s:
            self.heart_phase_s = min(self.heart_phase_s - self.heart_next_rr_s, 0.25)
            beat_trig = True
            self.beat_count += 1
            self.ratchet_angle += (2.0 * math.pi / 18.0)
            if is_metronome:
                self.heart_next_rr_s = 60.0 / hcfg["heart_bpm_metronome"]
                self.heart_env = 0.85
            else:
                base_bpm = lerp(hcfg["heart_bpm_idle"], hcfg["heart_bpm_tense"], t_heart)
                base_rr = 60.0 / base_bpm
                r = clamp(hcfg["heart_chaos_r"], 3.57, 3.96)
                self.chaos_x = r * self.chaos_x * (1.0 - self.chaos_x)
                if self.chaos_x < 0.02 or self.chaos_x > 0.98:
                    self.chaos_x = 0.413
                chaos_c = (self.chaos_x - 0.5) * 2.0
                rsa = -0.35 * inhale_sig
                mayer = 0.25 * math.sin(self.mayer_phase)
                hrv = hcfg["heart_hrv_amount"] * (1.0 - 0.35 * t_heart)
                mod = hrv * (0.50 * chaos_c + 0.30 * rsa + 0.20 * mayer)
                if is_fightback:
                    if (self.beat_count % 3) == 1:
                        mod -= 0.28
                    elif (self.beat_count % 3) == 2:
                        mod += 0.26
                    mod += self.rng.uniform(-0.08, 0.08)
                self.heart_next_rr_s = clamp(base_rr * (1.0 + mod), 0.36, 1.45)
                self.heart_env = clamp(0.65 + 0.35 * t_heart + (0.15 if is_fightback else 0.0), 0.0, 1.0)
        heart_bpm = 60.0 / max(self.heart_next_rr_s, 0.25)

        # 7. Gears & pump
        max_duty = qcfg["motor_max_duty"]
        gear_c_stalled = False
        if is_startle:
            ga, gb, gc, pump = 0.0, 0.0, 0.0, 0.10
        elif is_metronome:
            ga, gb, gc, pump = 0.42, 0.42, 0.42, 0.48
        else:
            if is_idle:
                if self.twitch_active > 0:
                    self.twitch_active -= dt
                else:
                    self.twitch_timer -= dt
                    if self.twitch_timer <= 0:
                        self.twitch_active = self.rng.uniform(0.18, 0.45)
                        self.twitch_timer = self.rng.uniform(3.5, 9.5)
            else:
                self.twitch_active = 0.0
            tb = 0.22 if self.twitch_active > 0 else 0.0
            ga = clamp(0.16 + 0.48 * t_ratchet + 0.14 * self.heart_env + tb, 0.0, max_duty)
            gb = clamp(0.14 + 0.56 * t_gears, 0.0, max_duty)
            if self.gear_c_stall_timer > 0:
                self.gear_c_stall_timer -= dt
                gc = 0.0
                gear_c_stalled = True
            elif t_gears > 0.45 and self.rng.random() < 0.25 * dt:
                self.gear_c_stall_timer = self.rng.uniform(0.7, 2.2)
                gc = 0.0
                gear_c_stalled = True
            else:
                gc = clamp(0.18 + 0.34 * t_gears + tb * 0.7, 0.0, max_duty)
            bpm_n = clamp((heart_bpm - 50.0) / 95.0, 0.0, 1.0)
            pump = clamp(0.20 + 0.48 * bpm_n + 0.12 * self.heart_env, 0.0, max_duty)

        self.gear_angles[0] += ga * 2.4 * dt
        self.gear_angles[1] += gb * 2.0 * dt
        self.gear_angles[2] += gc * 2.2 * dt
        self.pipe_pulse_phase = (self.pipe_pulse_phase + pump * 2.8 * dt) % 1.0

        # 8. Five eyes (W25 reluctant tracking: staggered lock-on, refusal, REV4 drift, crossed shoulder bias)
        if has_target and not self.prev_has_target:
            self.encounter_time_s = 0.0
            dmin = clamp(ecfg.get("dom_lock_delay_min_s", 0.40), 0.10, 3.0)
            dmax = max(dmin, ecfg.get("dom_lock_delay_max_s", 1.20))
            self.eye_lock_delay[0] = self.rng.uniform(dmin, dmax)
            self.eye_lock_delay[1] = 0.0
            self.eye_lock_delay[2] = self.rng.uniform(0.75, 1.75)
            self.eye_lock_delay[3] = self.rng.uniform(0.55, 1.45)

            rmin = clamp(ecfg.get("rev4_delay_min_s", 1.50), 0.50, 2.90)
            rmax = clamp(max(rmin, ecfg.get("rev4_delay_max_s", 2.50)), rmin, 2.95)
            self.rev4_eff_delay_s = self.rng.uniform(rmin, rmax)

            ref_p = clamp(ecfg.get("eye_refusal_prob", 0.18), 0.0, 0.95)
            for i in range(4):
                self.eye_refusing[i] = self.rng.random() < ref_p
            self.rev4_drift_timer = 0.0
        elif has_target:
            self.encounter_time_s += dt
        else:
            self.encounter_time_s = 0.0
            self.rev4_drift_timer = 0.0
            for i in range(4):
                self.eye_refusing[i] = False
        self.prev_has_target = has_target

        for i in range(5):
            self.wander_timer[i] -= dt
            if self.wander_timer[i] <= 0:
                self.wander_timer[i] = self.rng.uniform(1.6, 5.2)
                self.wander_pan[i] = self.rng.uniform(-30.0, 30.0)
                self.wander_tilt[i] = self.rng.uniform(-14.0, 14.0)

        def wander_gaze(idx: int) -> Tuple[float, float]:
            return (
                self.wander_pan[idx] + 4.5 * self.eye_noise[idx].fbm2(self.sim_time_s * 0.22),
                self.wander_tilt[idx] + 2.5 * self.eye_noise[idx].fbm2(self.sim_time_s * 0.19 + 9.0),
            )

        def desired(idx: int) -> Tuple[float, float, int, bool, bool]:
            if has_target:
                if idx < 4 and self.eye_refusing[idx]:
                    wp, wt = wander_gaze(idx)
                    return wp, wt, -1, True, False
                if idx < 4 and self.encounter_time_s < self.eye_lock_delay[idx]:
                    # Stillness beat before reluctant lock-on
                    return 0.0, 0.0, -1, False, True
                chosen = pri_idx
                if sec_idx >= 0:
                    if idx == 2:
                        chosen = sec_idx
                    elif idx == 3:
                        d_pri = abs((self.cfg["board"]["radar_x_mm"] + people[pri_idx].x_mm) - self.eye_pos[3][0])
                        d_sec = abs((self.cfg["board"]["radar_x_mm"] + people[sec_idx].x_mm) - self.eye_pos[3][0])
                        if d_sec < d_pri:
                            chosen = sec_idx
                p, t = self._compute_eye_gaze(idx, people[chosen])
                return p, t, chosen, False, False
            if is_recover and self.last_vacated is not None:
                if self.eye_noise[idx].sample(self.sim_time_s * 0.45 + idx * 1.7) > -0.15:
                    p, t = self._compute_eye_gaze(idx, self.last_vacated)
                    return p, t, -1, False, False
            wp, wt = wander_gaze(idx)
            return wp, wt, -1, False, False

        eyes_out: List[EyeState] = []

        # Dominant (stillness beat 0.4-1.2s before locking on)
        dp, dtilt, slot, ref, wait = desired(0)
        if wait:
            dp, dtilt = self.dom_pan.pos, self.dom_tilt.pos
        omega = lerp(13.0, 20.0, t_heart) if (slot >= 0) else 7.5
        self.dom_pan.omega = omega
        self.dom_tilt.omega = omega * 0.9
        dom_p = clamp(self.dom_pan.step(dp + 0.75 * self.eye_noise[0].fbm2(self.sim_time_s * 1.4), dt), -42.0, 42.0)
        dom_t = clamp(self.dom_tilt.step(dtilt + 0.45 * self.eye_noise[0].fbm2(self.sim_time_s * 1.1 + 5.2), dt), -26.0, 26.0)
        lid = self._step_lids(dt, is_startle, t_heart)
        eyes_out.append(EyeState("dominant", *self.eye_pos[0], dom_p, dom_t, lid, 1.0, False, slot, ref, wait))

        # REV4 (1.5-2.5s randomized lag + quantized + occasional mid-track drift off-target)
        dp, dtilt, slot, ref, wait = desired(1)
        rev4_lagging_pre_lock = (slot >= 0 and self.encounter_time_s < self.rev4_eff_delay_s)
        if rev4_lagging_pre_lock:
            wait = True
        if self.rev4_drift_cd > 0.0:
            self.rev4_drift_cd -= dt
        if self.rev4_drift_timer > 0.0:
            self.rev4_drift_timer -= dt
            dp = self.rev4_drift_pan
            dtilt = self.rev4_drift_tilt
            slot = -1
        elif slot >= 0 and not rev4_lagging_pre_lock and self.rev4_drift_cd <= 0.0:
            drift_p = clamp(ecfg.get("rev4_drift_prob", 0.35), 0.0, 1.0)
            if self.rng.random() < drift_p * dt * 0.45:
                self.rev4_drift_timer = self.rng.uniform(1.2, 2.8)
                self.rev4_drift_cd = self.rng.uniform(5.0, 11.0)
                self.rev4_drift_pan = clamp(dp + self.rng.uniform(-24.0, 24.0), -38.0, 38.0)
                self.rev4_drift_tilt = clamp(dtilt + self.rng.uniform(-12.0, 12.0), -22.0, 22.0)
                dp, dtilt, slot = self.rev4_drift_pan, self.rev4_drift_tilt, -1

        self.rev4_pan_buf.append(dp)
        self.rev4_tilt_buf.append(dtilt)
        d_idx = int(clamp(round(self.rev4_eff_delay_s / dt), 1, len(self.rev4_pan_buf) - 1))
        q = max(ecfg["rev4_quantize_deg"], 0.5)
        qp = round(self.rev4_pan_buf[-1 - d_idx] / q) * q
        qt = round(self.rev4_tilt_buf[-1 - d_idx] / q) * q
        self.rev4_cur[0] += clamp(qp - self.rev4_cur[0], -80.0 * dt, 80.0 * dt)
        self.rev4_cur[1] += clamp(qt - self.rev4_cur[1], -65.0 * dt, 65.0 * dt)
        rev4_slot = -1 if rev4_lagging_pre_lock else slot
        eyes_out.append(EyeState("rev4", *self.eye_pos[1],
                                 clamp(self.rev4_cur[0], -40.0, 40.0),
                                 clamp(self.rev4_cur[1], -25.0, 25.0), 1.0, 1.0, False, rev4_slot, ref, wait))

        # Crossed-out (stares past viewer's shoulder with offset bias + twitch bursts)
        dp, dtilt, slot, ref, wait = desired(2)
        if wait:
            dp, dtilt = self.crossed_cur[0], self.crossed_cur[1]
        elif slot >= 0:
            dp += ecfg["crossed_bias_pan_deg"]
            dtilt += ecfg["crossed_bias_tilt_deg"]

        if self.crossed_twitch_cd > 0.0:
            self.crossed_twitch_cd -= dt
        if self.crossed_twitch_timer > 0.0:
            self.crossed_twitch_timer -= dt
            tw_p, tw_t = self.crossed_twitch_pan, self.crossed_twitch_tilt
        else:
            tw_p, tw_t = 0.0, 0.0
            if self.crossed_twitch_cd <= 0.0 and self.rng.random() < (0.55 if slot >= 0 else 0.18) * dt:
                self.crossed_twitch_timer = self.rng.uniform(0.08, 0.22)
                self.crossed_twitch_cd = self.rng.uniform(1.8, 5.5)
                self.crossed_twitch_pan = self.rng.uniform(-4.8, 4.8)
                self.crossed_twitch_tilt = self.rng.uniform(-3.0, 3.0)

        self.crossed_cur[0] = lerp(self.crossed_cur[0], dp + tw_p, clamp(dt * 7.0, 0.0, 1.0))
        self.crossed_cur[1] = lerp(self.crossed_cur[1], dtilt + tw_t, clamp(dt * 6.0, 0.0, 1.0))
        eyes_out.append(EyeState("crossed", *self.eye_pos[2],
                                 clamp(self.crossed_cur[0], -40.0, 40.0),
                                 clamp(self.crossed_cur[1], -25.0, 25.0), 1.0, 1.0, False, slot, ref, wait))

        # Trapped (clamped + edge microtremor + reluctant lock-on)
        dp, _, slot, ref, wait = desired(3)
        if wait:
            dp = self.trapped_cur
        lim = ecfg["trapped_limit_deg"]
        straining = (slot >= 0) and abs(dp) > lim + 2.0
        cp = clamp(dp, -lim, lim)
        if straining:
            cp += ecfg["trapped_tremor_deg"] * math.sin(self.sim_time_s * 88.0)
        self.trapped_cur = lerp(self.trapped_cur, cp, clamp(dt * 9.0, 0.0, 1.0))
        eyes_out.append(EyeState("trapped", *self.eye_pos[3],
                                 clamp(self.trapped_cur, -lim - 3.0, lim + 3.0),
                                 0.0, 1.0, 1.0, straining, slot, ref, wait))

        # Hidden (alone in IDLE only)
        if is_idle and not has_target:
            self.alone_timer += dt
            if self.alone_timer >= ecfg["hidden_alone_delay_s"]:
                if not self.hidden_peek_active:
                    self.hidden_peek_active = True
                    self.hidden_peek_timer = self.rng.uniform(4.5, 9.5)
                self.hidden_peek_timer -= dt
                if self.hidden_peek_timer <= 0:
                    self.hidden_peek_active = False
                    self.alone_timer = ecfg["hidden_alone_delay_s"] * 0.35
            tgt_rev = 1.0 if self.hidden_peek_active else 0.0
        else:
            self.alone_timer = 0.0
            self.hidden_peek_active = False
            tgt_rev = 0.0

        spd_rev = 3.2 if tgt_rev < self.hidden_reveal else 0.65
        self.hidden_reveal += clamp(tgt_rev - self.hidden_reveal, -spd_rev * dt, spd_rev * dt)
        hp = clamp(self.wander_pan[4] * 0.7 + 5.0 * self.eye_noise[4].fbm2(self.sim_time_s * 0.4), -25.0, 25.0) if self.hidden_reveal > 0.35 else 0.0
        self.hidden_pan = lerp(self.hidden_pan, hp, clamp(dt * 5.0, 0.0, 1.0))
        eyes_out.append(EyeState("hidden", *self.eye_pos[4], self.hidden_pan, 0.0, self.hidden_reveal, self.hidden_reveal, False, -1, False, False))

        # W15 2-stage ribcage cam: 0=rest, 0.5=90deg tense, 1.0=180deg takeover
        ribcage = clamp(max(t_heart * 0.50, clamp_amt), 0.0, 1.0)
        throat = clamp(t_heart * (0.65 + 0.35 * math.sin(self.sim_time_s * 4.5)), 0.0, 1.0) if self.state == "TENSE" else 0.0

        return SimSnapshot(
            sim_time_s=self.sim_time_s,
            state=self.state,
            takeover_phase=self.takeover_phase,
            tension_heart=t_heart,
            tension_ratchet=t_ratchet,
            tension_gears=t_gears,
            tension_lungs=t_lungs,
            habituation=self.habituation,
            heart_bpm=heart_bpm,
            heart_rr_s=self.heart_next_rr_s,
            heart_envelope=self.heart_env,
            beat_triggered=beat_trig,
            lung1_inflate=lung1,
            lung2_inflate=lung2,
            lung_bpm=lung_bpm,
            lung_sighing=self.lung_sigh,
            lung_hitching=is_hitching,
            ribcage_tighten=ribcage,
            throat_strain=throat,
            gear_a_duty=ga,
            gear_b_duty=gb,
            gear_c_duty=gc,
            gear_c_stalled=gear_c_stalled,
            pump_duty=pump,
            gear_angles=(self.gear_angles[0], self.gear_angles[1], self.gear_angles[2]),
            ratchet_angle=self.ratchet_angle,
            pipe_pulse_phase=self.pipe_pulse_phase,
            eyes=eyes_out,
            people=list(people),
            primary_idx=pri_idx,
            secondary_idx=sec_idx,
            servo_power_enabled=self.servo_power_enabled,
            motor_power_enabled=self.motor_power_enabled,
            active_startle_duration_s=self.active_startle_duration_s,
            encounter_no_startle=self.encounter_no_startle,
            eff_cascade_delays=(self.eff_cascade_ratchet_s, self.eff_cascade_gears_s, self.eff_cascade_lungs_s),
            uptime_min=self.total_uptime_min,
        )

    def _step_lids(self, dt: float, is_startle: bool, tension: float) -> float:
        if is_startle:
            self.blink_phase = 0.0
            return 1.22
        base_open = lerp(1.0, 0.84, clamp(tension, 0.0, 1.0))
        if self.blink_phase > 0.0:
            self.blink_phase += dt / 0.17
            if self.blink_phase >= 1.0:
                self.blink_phase = 0.0
                if self.blink_double:
                    self.blink_double = False
                    self.blink_timer = self.rng.uniform(0.10, 0.18)
                else:
                    self.blink_timer = self.rng.uniform(2.6, 6.8) * lerp(1.0, 0.7, tension)
                return base_open
            close_amt = (ease_out_cubic(self.blink_phase / 0.38)
                         if self.blink_phase < 0.38
                         else 1.0 - ease_in_out_quad((self.blink_phase - 0.38) / 0.62))
            return base_open * (1.0 - close_amt)
        self.blink_timer -= dt
        if self.blink_timer <= 0.0:
            self.blink_phase = 0.001
            self.blink_double = self.rng.random() < 0.16
        return base_open
