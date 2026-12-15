#!/usr/bin/env python3
"""Automated verification tests for the Python 2D host behaviour engine (W25 parity)."""

import copy
from behaviour_engine import HostBehaviourEngine, SimPerson, load_config


def test_full_behaviour_cycle():
    cfg = copy.deepcopy(load_config())
    cfg["state_machine"]["startle_skip_prob"] = 0.0
    cfg["eye_personalities"]["eye_refusal_prob"] = 0.0
    eng = HostBehaviourEngine(cfg, seed=7)

    # 1. IDLE alone -> hidden eye peeks after hidden_alone_delay_s (12s)
    snap = None
    for _ in range(320):  # 16s @ 20Hz
        snap = eng.step(0.05, [])
    assert snap.state == "IDLE"
    assert snap.eyes[4].reveal > 0.4, f"Expected hidden eye peek, got {snap.eyes[4].reveal}"

    # 2. Person arrives -> STARTLE freeze + dominant stillness beat (not snapping!)
    p1 = SimPerson(500.0, 950.0, 25.0, "P1")
    for _ in range(5):  # 0.25s (< 0.4s min dominant stillness beat)
        snap = eng.step(0.05, [p1])
    assert snap.state == "STARTLE"
    assert snap.gear_a_duty == 0.0 and snap.gear_b_duty == 0.0
    assert snap.eyes[0].waiting_lock and snap.eyes[0].tracking_idx == -1
    assert snap.eyes[1].waiting_lock and snap.eyes[1].tracking_idx == -1
    assert 1.0 <= snap.active_startle_duration_s <= 6.0

    # Wait past hidden eye snap retract & verify fear cascade during rise (heart > lungs)
    for _ in range(10):  # +0.5s
        snap = eng.step(0.05, [p1])
    assert snap.eyes[4].reveal < 0.05
    assert snap.tension_heart > snap.tension_lungs

    # 3. After randomized startle -> TENSE + breathing cap <= 20 bpm
    steps_needed = int((snap.active_startle_duration_s + 0.5) / 0.05)
    for _ in range(steps_needed):
        snap = eng.step(0.05, [p1])
    assert snap.state == "TENSE"
    assert snap.lung_bpm <= 20.01, f"Breathing cap exceeded: {snap.lung_bpm}"

    # 4. Second person -> Multi-person split attention (after lock delays)
    p2 = SimPerson(-800.0, 1650.0, 10.0, "P2")
    for _ in range(40):
        snap = eng.step(0.05, [p1, p2])
    assert snap.primary_idx == 0 and snap.secondary_idx == 1
    assert snap.eyes[0].tracking_idx == 0
    assert snap.eyes[2].tracking_idx == 1

    # 5. Takeover -> CLAMPING -> METRONOME (exact 84.0 bpm, ribcage 180 deg == 1.0)
    eng.trigger_takeover()
    for _ in range(60):  # 3.0s
        snap = eng.step(0.05, [p1, p2])
    assert snap.takeover_phase == "METRONOME"
    assert abs(snap.heart_bpm - cfg["heart"]["heart_bpm_metronome"]) < 0.01
    assert snap.ribcage_tighten > 0.98

    # 6. Both leave -> RECOVER -> IDLE
    eng.abort_takeover()
    for _ in range(60):  # 3.0s (> target_lost_timeout_s)
        snap = eng.step(0.05, [])
    assert snap.state == "RECOVER"
    for _ in range(200):  # 10.0s (> recover_duration_s)
        snap = eng.step(0.05, [])
    assert snap.state == "IDLE"


def test_w25_reluctance_freeze_and_deep_idle():
    cfg = copy.deepcopy(load_config())
    cfg["state_machine"]["startle_skip_prob"] = 0.25
    cfg["state_machine"]["recover_duration_s"] = 1.0
    cfg["state_machine"]["deep_idle_timeout_s"] = 5.0
    cfg["radar"]["target_lost_timeout_s"] = 0.2
    cfg["eye_personalities"]["eye_refusal_prob"] = 0.35

    eng = HostBehaviourEngine(cfg, seed=101)
    p1 = SimPerson(400.0, 850.0, 20.0, "P1")

    skips = 0
    refusals = 0
    startle_durs = []
    casc_lungs = []
    for _ in range(30):
        snap = eng.step(0.05, [p1])
        if snap.encounter_no_startle:
            assert snap.state == "TENSE"
            skips += 1
        else:
            assert snap.state == "STARTLE"
            startle_durs.append(snap.active_startle_duration_s)
        casc_lungs.append(snap.eff_cascade_delays[2])
        for _ in range(45):  # 2.25s into encounter
            snap = eng.step(0.05, [p1])
        for e in snap.eyes[:4]:
            if e.refusing:
                assert e.tracking_idx == -1
                refusals += 1
        for _ in range(35):  # leave -> IDLE
            snap = eng.step(0.05, [])
        assert snap.state == "IDLE"

    assert skips >= 2, f"Expected exhausted non-response skips, got {skips}"
    assert refusals >= 5, f"Expected per-eye refusals, got {refusals}"
    assert (max(startle_durs) - min(startle_durs)) > 1.2
    assert (sum(startle_durs) / len(startle_durs)) < 3.6
    assert (max(casc_lungs) - min(casc_lungs)) > 0.25

    # DEEP_IDLE after 5s alone in IDLE -> power rails off
    for _ in range(120):  # 6.0s
        snap = eng.step(0.05, [])
    assert snap.state == "DEEP_IDLE"
    assert not snap.servo_power_enabled and not snap.motor_power_enabled
    assert snap.gear_a_duty == 0.0 and snap.pump_duty == 0.0

    # Radar event wakes from DEEP_IDLE immediately
    snap = eng.step(0.05, [p1])
    assert snap.state != "DEEP_IDLE"
    assert snap.servo_power_enabled and snap.motor_power_enabled


def test_w28_takeover_uptime_during_deep_idle():
    cfg = copy.deepcopy(load_config())
    cfg["state_machine"]["deep_idle_timeout_s"] = 2.0
    eng = HostBehaviourEngine(cfg, seed=28)

    # Enter DEEP_IDLE
    snap = None
    for _ in range(60):  # 3.0s
        snap = eng.step(0.05, [])
    assert snap.state == "DEEP_IDLE"
    i0 = eng.current_takeover_mean_interval_min()

    # Stay in DEEP_IDLE for 125s -> uptime accumulates and escalates takeover interval
    for _ in range(2500):  # 125.0s
        snap = eng.step(0.05, [])
    assert snap.state == "DEEP_IDLE"
    assert snap.uptime_min >= 2
    assert eng.current_takeover_mean_interval_min() < i0


if __name__ == "__main__":
    test_full_behaviour_cycle()
    test_w25_reluctance_freeze_and_deep_idle()
    test_w28_takeover_uptime_during_deep_idle()
    print("ALL PYTHON SIMULATOR BEHAVIOUR TESTS PASSED.")
