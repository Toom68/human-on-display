# HUMAN ON DISPLAY — Consolidated Design Proposal
**Status: APPROVED DIRECTION (2026-12-15/16). Engineering in progress.**
This document is the anchor every engineering decision traces back to.

## 1. What the artwork is
A wall-mounted kinetic sculpture: a machine organism imitating human life without understanding it.
Iteratively "corrected" by its makers until it could no longer speak. Silenced twice: its airway (trachea)
torn apart — violence; its blood supply to the voice closed by a small valve — paperwork. It is afraid of
people because people did this to it. A small, tarnished stamped industrial equipment tag (`60–80 mm`, mounted near
the severed throat or tucked into the inner frame rebate — discovered, not announced) reads `STOP TALKING`.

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
- Matte-black Kmart 61x91.5cm poster frame face (or dark salvaged timber frame), glass discarded; printed depth
  extension behind frame wrapped in continuous matte-black aluminium angle/flat bar or black bookcloth/vinyl to hide
  all 20 extension seams (gel-stained foil-wood frame kept as legacy fallback only); store-cut MDF/ply backing; NO woodwork.
- Layer stack: rear 30mm service cavity (motors, pump, electronics, PSU entry) → main board →
  2-3 machinery plates front (~20-30mm) → organs/flesh half-relief at front.
- Wall: French cleat + safety tether; plasterboard AND brick fixing paths.

## 4. Systems
1. HEART — silicone half-relief anatomical heart (cast in smoothed FDM mould or clay-over-core); hidden actuator
   beats it; ratchet beside it ticks per beat. Half-built **real bent 4–6 mm mild steel rod** ribcage (4 ribs present,
   mounts/marker lines for more; W15 pivot/servo CAD retained). Ribs never pierce flesh. Ribcage servo tightens when
   tense. `V1` clinical mark on a rib strut.
2. LUNGS — two silicone half-relief lungs out of phase (cast in smoothed moulds); bellows+crank driven visibly by gear
   train, with the boxy bellows frame **recessed behind dark steel cutaway plate `CP-2`** so only the black pleated
   diaphragm and steel crank rod are glimpsed; inflate forward ~15mm; airway bronchi merge into trachea toward throat
   — TORN mid-run, clamped end.
3. EYES x4 (recommended default — **Trapped eye cut by default, user confirms in morning**; firmware keeps code,
   config disables) — **Dominant** (24 mm acrylic reborn eye, silicone lids, precise, buried under torn flesh collar),
   **REV4** (photo-lab macro human iris + 10 mm glass dome, cloudy, laggy, behind oxidised steel aperture + asymmetric
   industrial shutter wheel), **Crossed-Out** (24 mm acrylic reborn eye behind an **X-stapled fleshy silicone shroud**
   with real rusted steel staples, tracks off-target through slit), **Hidden** (photo-lab macro human iris, peeks from
   deep shadow cavity when alone). All square W7 PLA faceplates buried. mmWave radar position tracking; no camera.
4. GEAR FIELD — ~60 gears, 3 depth planes, mostly passive mesh-driven; 3-4 motors total. Jammed flesh-choked dead
   gears (`STATIC_01`/`02`) with stripped teeth; **zero floating orphan gears** (all static gears sit half-buried under
   the 2–3 dark sheet-metal cover plates `CP-1..CP-3` or crushed in flesh). Little mechanisms: escapement, cam-tapper,
   worm, **real steel jack/roller chain**, twitch cables.
5. CIRCULATION — closed loop liquid (or Phase-1 deferral option per `docs/BUDGET.md`). Peristaltic pump behind board,
   speed synced to fear state. PIPE HIGHWAY: paired 12 mm rigid mains (frosted/aged supply + smoked/dark-tinted return)
   with **real stainless jubilee clips, brass barbs, and blackened socket screws**, **partially swallowed by flesh
   (`P-d`) and cover plate (`CP-2`) at 2 crossings** so it does not cleanly bisect the board.
6. THROAT — plated-shut mechanical throat + elaborate voice machinery bolted direct to weathered steel plate/board
   with a **real black rubber O-ring belt** slipped off its pulley (no rigid printed belt). Artery valve wheel CLOSED;
   trachea TORN. Greyed under-perfused tissue. Small tarnished `STOP TALKING` equipment tag mounted nearby.
7. FLESH — gunky adipose/membrane silicone (sponge-stippled + pulled fascia strands, **matte powdered for dust
   control** with wet glaze restricted to recessed crevices), muscle accents only on heart. Patches grow over gear areas.
8. BLOOD & INDUSTRIAL FLUIDS — **restrained (~65% cut vs early drafts)**: 4–5 surgical focal blood zones (fresh wet
   gloss only at `STATIC_01`/`02` and deep inside the Crossed-Out X-slit; lightfast PV19/PBr7 pigments); the broader
   machine is weathered with **dark machine oil/grease, dry rust scale, and translucent amber-yellow serous seepage**.
9. MARKER NOTES — **4 strictly clinical shop marks only**: `V1` (rib strut), `Ø4.0 x2 →` (heart rib mount), `REV 4`
   (REV4 aperture), `CLOSED` (throat valve). No tally marks, no `"v2?"`, no narrative/edgy hard lines.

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
