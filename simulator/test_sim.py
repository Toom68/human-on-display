#!/usr/bin/env python3
"""Automated verification tests for the Python 2D host behaviour engine."""

from behaviour_engine import HostBehaviourEngine, SimPerson, load_config


def test_full_behaviour_cycle():
    cfg = load_config()
    eng = HostBehaviourEngine(cfg, seed=7)

    # 1. IDLE alone -> hidden eye peeks after hidden_alone_delay_s (12s)
    snap = None
    for _ in range(320):  # 16s @ 20Hz
        snap = eng.step(0.05, [])
    assert snap.state == "IDLE"
    assert snap.eyes[4].reveal > 0.4, f"Expected hidden eye peek, got {snap.eyes[4].reveal}"

    # 2. Person arrives -> STARTLE freeze + hidden eye snap-retracts
    p1 = SimPerson(500.0, 950.0, 25.0, "P1")
    for _ in range(12):  # 0.6s
        snap = eng.step(0.05, [p1])
    assert snap.state == "STARTLE"
    assert snap.gear_a_duty == 0.0 and snap.gear_b_duty == 0.0
    assert snap.eyes[4].reveal < 0.05

    # 3. After startle -> TENSE + fear cascade (heart > lungs initially)
    for _ in range(24):  # +1.2s
        snap = eng.step(0.05, [p1])
    assert snap.state == "TENSE"
    assert snap.tension_heart >= snap.tension_lungs

    # 4. Second person -> Multi-person split attention
    p2 = SimPerson(-800.0, 1650.0, 10.0, "P2")
    for _ in range(30):
        snap = eng.step(0.05, [p1, p2])
    assert snap.primary_idx == 0 and snap.secondary_idx == 1
    assert snap.eyes[0].tracking_idx == 0
    assert snap.eyes[2].tracking_idx == 1

    # 5. Takeover -> CLAMPING -> METRONOME (exact 84.0 bpm)
    eng.trigger_takeover()
    for _ in range(60):  # 3.0s
        snap = eng.step(0.05, [p1, p2])
    assert snap.takeover_phase == "METRONOME"
    assert abs(snap.heart_bpm - cfg["heart"]["heart_bpm_metronome"]) < 0.01

    # 6. Both leave -> RECOVER -> IDLE
    eng.abort_takeover()
    for _ in range(60):  # 3.0s (> target_lost_timeout_s)
        snap = eng.step(0.05, [])
    assert snap.state == "RECOVER"
    for _ in range(200):  # 10.0s (> recover_duration_s)
        snap = eng.step(0.05, [])
    assert snap.state == "IDLE"
    print("ALL PYTHON SIMULATOR BEHAVIOUR TESTS PASSED.")


if __name__ == "__main__":
    test_full_behaviour_cycle()
