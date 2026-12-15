# HUMAN ON DISPLAY — Consolidated Design Proposal
**Status: APPROVED DIRECTION (2026-12-15/16). Engineering in progress.**
This document is the anchor every engineering decision traces back to.

## 1. What the artwork is
A wall-mounted kinetic sculpture: a machine organism imitating human life without understanding it.
Iteratively "corrected" by its makers until it could no longer speak. Silenced twice: its airway (trachea)
torn apart — violence; its blood supply to the voice closed by a small valve — paperwork. It is afraid of
people because people did this to it. The engraved plaque reads STOP TALKING.

The viewer is not an audience; the viewer is the species that silenced it.

## 2. What it physically does
Behaviour loop (central state machine):
- IDLE (alone): subtle continuous motion. Eyes wander independently, desynchronised. Hidden eye may peek out.
  Slow uneven heartbeat ticks the ratchet; gears twitch per beat; lungs breathe slowly, out of phase.
  Bellows sigh faintly audible in a quiet room.
- STARTLE (person arrives): everything freezes 1-2s — breath held, gears stop dead.
- TENSE: heart races → ratchet/gear ticking speeds up → lungs breathe faster (visible causal cascade, delays
  ~0.5s per stage). Some gears stall, others race. Ribcage tightens a few mm around the heart. All eyes lock
  onto the person, tracking them laterally as they walk past. Eyes unanimous ONLY when tracking.
  Tension scales with proximity (mmWave distance), spikes on sudden movement.
  Throat strains silently. Rarely: takeover attempt — clamp tightens, heartbeat goes metronome-regular,
  everything turns mechanically even, then the heart "fights back" to irregular.
- RECOVER (person leaves): uneven settling — catches, shudders, overshoots. Eyes keep checking the vacated
  spot before resuming independent wander.
- Habituation: very slowly settles to familiar motionless persons; re-tenses on new/sudden movement.
Simulated malfunctions are choreographed; real faults must be distinguishable (diagnostic modes).

## 3. Physical format
- 914 x 610 mm landscape face, ~90 mm total depth off wall, est. 8-12 kg.
- Kmart 61x91.5cm poster frame face (gel-stained darker over foil wrap), glass discarded.
- Printed matte-black depth extension behind frame; store-cut MDF/ply backing; NO woodwork.
- Layer stack: rear 30mm service cavity (motors, pump, electronics, PSU entry) → main board →
  2-3 machinery plates front (~20-30mm) → organs/flesh half-relief at front.
- Wall: French cleat + safety tether; plasterboard AND brick fixing paths.

## 4. Systems
1. HEART — silicone half-relief anatomical heart; hidden actuator beats it; ratchet beside it ticks per beat.
   Half-built steel ribcage (4 ribs present, mounts/marker lines for more; one bent). Ribs never pierce flesh.
   Ribcage servo tightens when tense. "V1" marker on a rib strut.
2. LUNGS — two silicone half-relief lungs out of phase; bellows+crank driven visibly by gear train; inflate
   forward ~15mm; airway bronchi merge into trachea toward throat — TORN mid-run, clamped end.
3. EYES x5 — dominant (lids, precise), REV4 (cloudy, laggy, occluding wide-tooth gear in front), crossed-out
   (X-cut rusted staples, tracks off-target), trapped (limited range in gear cluster), hidden (peeks when alone).
   mmWave radar position tracking; no camera; local processing only.
4. GEAR FIELD — ~60 gears, 3 depth planes, mostly passive mesh-driven; 3-4 motors total. Jammed flesh-choked
   dead gears with stripped teeth. Little mechanisms: escapement, cam-tapper, worm, chain, twitch cables.
5. CIRCULATION — closed loop liquid. Peristaltic pump (naturally pulsatile) behind board, speed synced to
   fear state. PIPE HIGHWAY: paired thick clear rigid mains (bright supply/dark return) in flange clamps,
   straight+level, the only straight lines on the board. Organic thin vessels splice via barb+jubilee transitions.
   Biocide-treated non-staining red fluid; small volume; leak/bubble strategy; liquid never near electronics.
6. THROAT — plated-shut mechanical throat + elaborate voice machinery with belt slipped off pulley.
   Artery valve wheel CLOSED; trachea TORN. Greyed under-perfused tissue.
7. FLESH — gunky adipose/membrane silicone (wet glisten), muscle only on heart. Patches grow over gear areas.
8. BLOOD — physically-plausible everywhere: gravity runs, seam pooling, centrifugal spatter arcs, aged
   black-brown with rare fresher red. Moving contact surfaces clean.
9. MARKER NOTES — revision/installation handwriting on metal (V1, REV4, drill notes, tallies). Wording TBD.

## 5. Electronics (target architecture — W1 research validating)
MCU (ESP32-class) + PCA9685 servo rails; ~10-14 9g servos (eyes/lids/ribcage/takeover clamp/hidden-eye reveal);
3-4 DC gear motors w/ drivers; peristaltic pump; mmWave radar (UART); certified external 12V/5V PSU w/ RCM;
physical kill switch; rear-cavity thermal venting.

## 6. Software
State machine (calm/startle/tense/recover/idle/takeover), radar fusion, eye tracking w/ per-eye personalities
(lag, jitter, off-target bias), fear cascade timing, takeover scheduler (frequency grows with uptime),
subsystem test modes, serial diagnostics, config without reflash.

## 7. Construction phases (budget-envelope A$200-350 total)
- PHASE 0 (~A$50): A4 study frame — techniques: silicone flesh, blood, paint, one moving eye, small gear train.
  Proves finishing pipeline before committing.
- PHASE 1: structure (frame extension, backing, layer plates, mounting).
- PHASE 2: mechanical field (gears, drives, bellows, little mechanisms) — dry-running skeleton.
- PHASE 3: organs (moulds, casting, finishing, blood) — parallel with 2.
- PHASE 4: circulation plumbing + fill.
- PHASE 5: electronics + firmware + sensing.
- PHASE 6: integration, behaviour tuning, aging pass, documentation.

## 8. Preliminary budget (estimates pre-research; W1-W4 validating now)
Frame $20 | board $15-25 | filament 2-3kg $60-90 | silicone+fx $60-90 | radar $20-40 | MCU+drivers $25-40 |
servos x12 $30-50 | motors x4 $20-40 | pump $15-30 | pipe/tube/fittings $25-40 | PSU $20-30 |
hardware/fasteners $25-40 | paint/blood $20-30 → TOTAL roughly $320-495 — PRESSURE ON ENVELOPE.
Mitigations: salvage motors, fewer moving eyes initially, tin-cure silicone or latex, sales/coupons,
phase spending. Honest note: A$350 may not cover the full vision; phases let cost spread.

## 9. Unresolved engineering challenges (ranked)
1. Silicone organ realism on FDM-mould budget (mitigate: Phase-0 study piece).
2. Quiet gear train at density (herringbone, grease, backlash tuning — needs print tests).
3. Eye mechanism smoothness in 40mm depth (adapt proven open designs).
4. mmWave tracking quality through wood/plastic at 0.5-3m (module selection critical — W1).
5. Fluid loop bubbles/algae/leaks long-term (W2 design + maintenance plan).
6. Bellows fatigue life in TPU (W4 evidence; piston fallback).
7. Rear-cavity heat with continuous duty (venting chimney, low-power drivers).
8. Weight vs plasterboard (cleat + anchors + tether).
9. Ribcage tightening without binding (spring compliance in linkage).

## 10. Honesty register
Everything in this project is labelled: CONCEPT / PRELIMINARY / DIGITALLY VALIDATED / NEEDS PRINT TEST /
NEEDS PHYSICAL TEST. Nothing here has been physically tested yet. CAD is being designed against known
manufacturing constraints but first articles must be test-printed before committing filament to full plates.
