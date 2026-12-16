# =============================================================================
# HUMAN ON DISPLAY — Phase-0 A4 Study Piece Starter Firmware (MicroPython)
# Target: Raspberry Pi Pico 2 WH (RP2350) — USB 5V Powered
# Drives:
#   - 1x (or 2x) Feetech FS90MG / SG90 Micro Servo on GP15 (Pan) and GP14 (Tilt)
#   - 1x 28BYJ-48 5V Geared Stepper via ULN2003 on GP2, GP3, GP4, GP5
# Features:
#   - S-curve eased eye motion + PWM-off quiet holding (kills servo buzz!)
#   - Automatic ULN2003 coil de-energise (0,0,0,0) during pauses (cool & silent)
#   - Calm -> Startle-Freeze -> Tense -> Uneven Recovery demo loop
#   - Study Edition (W30): no radar - the eye SWEEPS / SEARCHES on scripted
#     patterns (raster search, saccade darts, right-edge press tremor)
# =============================================================================

import math
import random
import time
from machine import Pin, PWM

# --- Pin Assignments ---
STEP_PINS = [Pin(2, Pin.OUT), Pin(3, Pin.OUT), Pin(4, Pin.OUT), Pin(5, Pin.OUT)]
SERVO_PAN_PIN = 15
SERVO_TILT_PIN = 14  # Optional 2nd servo for simultaneous 2-axis pan/tilt

# --- 28BYJ-48 Half-Step Sequence (4096 half-steps per output shaft rev) ---
HALF_STEP_SEQ = (
    (1, 0, 0, 0),
    (1, 1, 0, 0),
    (0, 1, 0, 0),
    (0, 1, 1, 0),
    (0, 0, 1, 0),
    (0, 0, 1, 1),
    (0, 0, 0, 1),
    (1, 0, 0, 1),
)
step_idx = 0


def stepper_release():
    """De-energise all 4 coils so motor stays <30 C and 100% silent when paused."""
    for p in STEP_PINS:
        p.value(0)


def stepper_step(direction=1):
    global step_idx
    step_idx = (step_idx + direction) % 8
    pattern = HALF_STEP_SEQ[step_idx]
    for p, val in zip(STEP_PINS, pattern):
        p.value(val)


def stepper_run_rpm(rpm, duration_s, direction=1):
    """Run 28BYJ-48 at target RPM (recommended 4-10 RPM for quietness)."""
    if rpm <= 0:
        stepper_release()
        time.sleep(duration_s)
        return
    steps_per_sec = (rpm / 60.0) * 4096.0
    delay_us = max(1000, int(1_000_000 / steps_per_sec))
    t_end = time.ticks_add(time.ticks_ms(), int(duration_s * 1000))
    while time.ticks_diff(t_end, time.ticks_ms()) > 0:
        stepper_step(direction)
        time.sleep_us(delay_us)


class QuietServo:
    """Micro servo with S-curve easing and PWM-off quiet holding."""

    def __init__(self, pin_num, min_us=600, max_us=2400):
        self.pwm = PWM(Pin(pin_num))
        self.pwm.freq(50)
        self.min_us = min_us
        self.max_us = max_us
        self.angle = 90.0

    def _write_angle(self, deg):
        deg = max(35.0, min(145.0, deg))  # Mechanical end-stop safety margin
        us = self.min_us + (deg / 180.0) * (self.max_us - self.min_us)
        duty_u16 = int((us / 20000.0) * 65535)
        self.pwm.duty_u16(duty_u16)
        self.angle = deg

    def release(self):
        """Cut PWM pulses so unloaded eyeball holds via friction with ZERO buzz."""
        self.pwm.duty_u16(0)

    def ease_to(self, target_deg, duration_ms=600, release_after=True):
        start = self.angle
        steps = max(10, int(duration_ms / 20))
        for i in range(1, steps + 1):
            t = i / steps
            # Cosine S-curve easing (eliminates hard starts/stops & gear whine)
            s = 0.5 - 0.5 * math.cos(math.pi * t)
            self._write_angle(start + (target_deg - start) * s)
            time.sleep_ms(20)
        if release_after:
            time.sleep_ms(60)
            self.release()


def _rand(lo, hi):
    return lo + (hi - lo) * (random.getrandbits(10) / 1023.0)


def eye_raster_search(pan, tilt, rows=(80, 100, 90)):
    """Slow searchlight sweep: pan across the room once per tilt row (no radar in the study edition)."""
    for i, row in enumerate(rows):
        tilt.ease_to(row, 500, release_after=False)
        for target in ((60, 120) if i % 2 == 0 else (120, 60)):
            pan.ease_to(target, 1600, release_after=False)
            time.sleep_ms(250)
    pan.release()
    tilt.release()


def eye_saccade_darts(pan, tilt, n=6):
    """Fast darting glances with frozen holds - reads as something looking for a way out."""
    for _ in range(n):
        pan.ease_to(_rand(55, 125), int(_rand(120, 220)))
        tilt.ease_to(_rand(75, 105), int(_rand(120, 220)))
        time.sleep_ms(int(_rand(300, 1400)))


def eye_edge_press(pan, n=10):
    """Eye shoved against the right frame edge: hard right stare with a tremor."""
    pan.ease_to(140, 500, release_after=False)
    for _ in range(n):
        pan.ease_to(140 - _rand(0, 4), 60, release_after=False)
    pan.release()
    time.sleep(1.2)


def run_demo():
    pan = QuietServo(SERVO_PAN_PIN)
    tilt = QuietServo(SERVO_TILT_PIN)

    # Centre eye on boot, then silence PWM
    pan.ease_to(90, 400, release_after=True)
    tilt.ease_to(90, 400, release_after=True)
    stepper_release()
    print("HUMAN ON DISPLAY — Phase-0 Study Piece Ready (USB 5V)")

    while True:
        # 1. CALM IDLE: slow wandering eye + gentle 5 RPM gear train
        print("[STATE] CALM IDLE (5 RPM)")
        pan.ease_to(65, 900)
        stepper_run_rpm(5.0, 3.0)
        pan.ease_to(115, 1100)
        stepper_run_rpm(5.0, 3.0)

        # 1b. SEARCH (Study Edition): sweep, dart, then press against the frame edge
        print("[STATE] SEARCH (scripted - no radar in the study edition)")
        eye_raster_search(pan, tilt)
        stepper_run_rpm(5.0, 2.0)
        eye_saccade_darts(pan, tilt)
        eye_edge_press(pan)

        # 2. STARTLE FREEZE: instant zero-coast stop + eye snaps to centre
        print("[STATE] STARTLE FREEZE (coils OFF, servo PWM OFF)")
        stepper_release()
        pan.ease_to(90, 220, release_after=True)
        time.sleep(2.5)

        # 3. TENSE: faster 10 RPM breathing/gears + tight eye micro-tracking
        print("[STATE] TENSE (10 RPM)")
        for target in (82, 98, 86, 94):
            pan.ease_to(target, 280, release_after=True)
            stepper_run_rpm(10.0, 1.2)

        # 4. UNEVEN RECOVERY: brief stall/hitch then slow down
        print("[STATE] UNEVEN RECOVERY")
        stepper_release()
        time.sleep(0.8)
        stepper_run_rpm(6.0, 2.0)
        stepper_release()
        time.sleep(1.5)


if __name__ == "__main__":
    try:
        run_demo()
    except KeyboardInterrupt:
        stepper_release()
        print("Stopped safely (coils de-energised).")
