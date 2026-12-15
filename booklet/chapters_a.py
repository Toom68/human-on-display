"""Chapters 0–6 of the HUMAN ON DISPLAY LEGO-Style Assembly Booklet."""

from typing import Callable

from booklet_data import load_gear_stats, load_print_stats


def step_card(
    num: str,
    title: str,
    parts: str,
    body_html: str,
    untested: bool = True,
    tools: str = "",
) -> str:
    warn_html = '<span class="untested-tag">⚠ UNTESTED ON HARDWARE</span>' if untested else '<span class="pill pill-ok">✓ DIGITALLY VERIFIED</span>'
    tools_part = f' &nbsp;|&nbsp; <span class="parts-label">Tools:</span> {tools}' if tools else ""
    return f"""
<div class="step-card">
  <div class="step-top">
    <div class="step-title-wrap">
      <span class="step-badge">STEP {num}</span>
      <span class="step-title">{title}</span>
    </div>
    <div class="step-right">
      {warn_html}
      <span class="check-box" title="Check off when complete"></span>
    </div>
  </div>
  <div class="parts-strip">
    <span class="parts-label">Parts:</span> {parts}{tools_part}
  </div>
  <div class="step-body">
    {body_html}
  </div>
</div>
"""


TIER_LABELS = [
    ("KEEP_FULL_STRENGTH", "Strong-structural (never lighten)", "Bearing carriers, motor brackets, drive gears, ribcage, pressurised hydraulics, bellows, eye mechanics. Print exactly as profiled — usually PETG 4+ walls, 25%+ infill."),
    ("SHELL_MOULD_LIGHTNING", "Shell moulds (organ blocks/lids + flesh press moulds)", "Hollow casting tools: 2–3 walls over 10% Lightning. The cavity skin is solid; the bulk is air. Back them up during pours (see Ch 5)."),
    ("THIN_SHELL_TILE", "Thin-shell layer-plate tiles", "Visible Plate 1/2 tiles kept after the W29 cut: 2 walls / 10% Gyroid."),
    ("PASSIVE_GEAR_LIGHT", "Passive edge idlers", "Lightly loaded fill gears at the board edges: 3 walls / 20% Gyroid. Drive trains stay full strength."),
    ("W29_MECHANISM", "W29 mechanisms", "Flywheel, needle valve, tumbling counter: print with the per-part profile in the inventory."),
    ("STATIC_FOSSIL", "Static fossil gears", "Broken, flesh-jammed gears that never turn: light 2-wall shells."),
]


def _infill_rows(ps: dict) -> str:
    out = []
    known = {t for t, _, _ in TIER_LABELS}
    for tier, label, note in TIER_LABELS:
        t = ps["by_tier"].get(tier)
        if not t:
            continue
        profs = ", ".join(pr for pr, _ in t["profiles"].most_common(3))
        out.append(f'<tr><td><strong>{label}</strong><br/><code>{tier}</code></td><td class="num">{t["parts"]}</td><td class="num">{t["mass"]:.1f} g</td><td>{profs}</td><td>{note}</td></tr>')
    rest = [(k, v) for k, v in ps["by_tier"].items() if k not in known]
    if rest:
        names = ", ".join(f"<code>{k}</code>" for k, _ in rest)
        out.append(f'<tr><td><strong>Light trays, skirts, coupons, templates</strong><br/>{names}</td><td class="num">{sum(v["parts"] for _, v in rest)}</td><td class="num">{sum(v["mass"] for _, v in rest):.1f} g</td><td>per-part (see inventory)</td><td>Non-structural covers, catchments and jigs.</td></tr>')
    return "\n      ".join(out)


def build_chapters_0_to_6(img: Callable[[str], str], svg: Callable[[str], str]) -> str:
    ps, gs = load_print_stats(), load_gear_stats()
    n_plates, n_parts, mass_g = ps["total_plates"], ps["total_parts"], ps["total_mass_g"]
    mat = ps["by_material"]
    tr = gs["trains"]
    n_gears, n_static = gs["total_gears"], tr.get("STATIC", 0)
    n_active = tr["M1"] + tr["M2"] + tr["M3"] + tr["M4"]
    fit_g = ps["by_subsystem"].get("fit_test_kit", 0.0)
    tiles_kept = ps["tiles_kept"]["plate1"] + ps["tiles_kept"]["plate2"]
    infill_rows = _infill_rows(ps)
    return f"""
<!-- ==================== CHAPTER 0: WELCOME ==================== -->
<section class="chapter first-chapter">
  <div class="cover-band">
    <div class="cover-kicker">HUMAN ON DISPLAY · INTERACTIVE BIOMECHANICAL ARTWORK</div>
    <h1 class="cover-title">Beginner Assembly Booklet</h1>
    <div class="cover-subtitle">LEGO-Simple Step-by-Step Build Manual · A4 Printable Edition</div>
    <div class="meta-pills">
      <span class="pill">914 × 610 × ~90 mm Landscape</span>
      <span class="pill">Bambu Lab A1 Mini (180³ mm)</span>
      <span class="pill">Metric · AUD · Brisbane AU</span>
      <span class="pill pill-ok">Phase 0 &amp; Phase 1 Stand Alone</span>
      <span class="pill pill-warn">⚠ Physical Steps Clearly Marked</span>
    </div>
  </div>

  <div class="fig">
    <img src="{img('renders/diagrams/09_annotated_composition_diagram.png')}" alt="Annotated composition diagram"/>
    <div class="fig-cap"><strong>Master Composition Map (914 × 610 mm Landscape):</strong> Canonical origin <code>(0,0)</code> is top-left, <code>+X</code> right, <code>+Y</code> down (floor-ward), <code>+Z</code> forward from the Main Board front face.</div>
  </div>

  <div class="two-col">
    <div>
      <h2>The Story in 5 Lines</h2>
      <ol>
        <li>You are building a wall-mounted machine organism that imitates human life without understanding it.</li>
        <li>Its makers iteratively "corrected" it until it could no longer speak — leaving a silent, plated-shut throat, a torn trachea, a closed artery valve, and a small tarnished tag: <em>STOP TALKING</em>.</li>
        <li>It is afraid of people: when someone walks up, it startle-freezes, then tenses — heart racing, ribcage tightening, lungs gasping, eyes locking on.</li>
        <li>When alone, it recovers unevenly and idles with eyes wandering independently while a hidden eye peeks out from darkness.</li>
        <li>Rarely, it suffers a "takeover attempt": a clamp squeezes the heart to a dead-even metronome before the heart fights back to irregular.</li>
      </ol>
    </div>
    <div>
      <h2>How to Use This Booklet</h2>
      <ul>
        <li><strong>Build in Phases:</strong> Start with <strong>Phase 0</strong> (Ch 1, ~A$50 A4 study piece) to prove every technique before printing all {n_plates} plates. <strong>Phase 1</strong> (Structure + Gears + Eyes + Firmware) already hangs and watches people on your wall without organs or liquid.</li>
        <li><strong>Check-off boxes (<code>☐</code>):</strong> Tick every step card in pencil as you finish it.</li>
        <li><strong>Honesty badges (<code>⚠ UNTESTED ON HARDWARE</code>):</strong> Every CAD file is digitally watertight and firmware compiles cleanly, <em>but physical assembly has not been built yet</em>. Never skip a blue <strong>TEST FIRST GATE</strong>.</li>
        <li><strong>Zero Woodwork:</strong> Bunnings cuts both 6 mm MDF boards to exact size on their panel saw.</li>
      </ul>
    </div>
  </div>

  <div class="box box-danger">
    <div class="box-title">SAFETY SUMMARY — READ BEFORE PLUGGING ANYTHING IN</div>
    <ul>
      <li><strong>Certified Power Only (Australia):</strong> Use an external low-voltage 12 V 5 A brick (Mean Well <code>GST60A12-P1M</code>) — <strong>verify the Australian RCM mark</strong> on the physical label before buying. One wall plug, one 5 A blade fuse, one physical 16 A rocker OFF switch. Never touch 240 V mains wiring.</li>
      <li><strong>Wall Mounting (10–14 kg Kinetic Load):</strong> <strong>NEVER hang the full piece on 3D-printed PLA/PETG French cleats</strong> (plastic creeps in Brisbane 35 °C summers). Use the Bunnings <strong>Hangman 45 kg Aluminium Cleat</strong> + mandatory <strong>1.5 mm stainless steel safety tethers</strong> bolted to the Fixed Upper Cleat Rail.</li>
      <li><strong>Liquids &amp; Electronics Separation:</strong> Keep the pump and drip tray strictly in the <strong>lower-left wet bay</strong>, &gt;400 mm away from the upper-right dry electronics trays. Pass the <strong>24-hour dyed water bench test</strong> before ever pouring red coolant.</li>
      <li><strong>Chemicals &amp; Workshop:</strong> Wear nitrile gloves (never latex near platinum silicone) and eye protection when spraying, rusting staples (vinegar + 3% H₂O₂ — never hydrochloric acid), or thinning acetoxy silicone with turpentine outdoors.</li>
    </ul>
  </div>

  <div class="box box-warn">
    <div class="box-title">HONEST BUDGET &amp; PHASE ROADMAP (AUD · See Appendix for Full BOM)</div>
    <p style="margin-bottom:1mm;">Your original target was A$200–350, but verified Australian retail reality for the <em>full</em> vision is <strong>~A$970–1,095</strong>. Build in standalone phases so you can stop, enjoy, or expand at any milestone:</p>
    <table class="compact-table" style="margin:1mm 0 0 0;">
      <tr><th>Phase</th><th>Chapters</th><th>What You Have Running</th><th class="num">Est. AUD</th></tr>
      <tr><td><strong>Phase 0</strong></td><td>Ch 1</td><td>Complete A4 wall-hanging study piece (gears, eye, mini lung, blood, rust)</td><td class="num">~A$50–108</td></tr>
      <tr><td><strong>Phase 1</strong></td><td>Ch 2–4, 7–9, 11</td><td>Full 914×610 mm frame, {n_gears}-gear field, 4 watching eyes, radar, firmware</td><td class="num">~A$350–420</td></tr>
      <tr><td><strong>Phase 2</strong></td><td>Ch 5</td><td>Cast platinum-silicone Heart, Lungs, Flesh patches, Eyelid skins</td><td class="num">+~A$200</td></tr>
      <tr><td><strong>Phase 3</strong></td><td>Ch 6</td><td>Closed-loop Pipe Highway, peristaltic pump, aneurysm pulse chambers</td><td class="num">+~A$160–250</td></tr>
      <tr><td><strong>Phase 4</strong></td><td>Ch 10, 12</td><td>Restrained focal blood, chemical rust, clinical marks, tuning &amp; service</td><td class="num">+~A$80</td></tr>
    </table>
  </div>
</section>

<!-- ==================== CHAPTER 1: PHASE 0 STUDY PIECE ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 1 · Standalone Starter Project (~A$50 Core)</div>
    <h1>Phase 0: A4 Study Piece</h1>
    <p class="ch-lead">Build this weekend-sized A4 miniature (297 × 210 × 65 mm) FIRST. It validates every risky skill — herringbone gears, quiet servos, platinum silicone casting, chemical rust, and blood finishes — and 100% of its electronics and consumables carry into the big piece.</p>
  </div>

  <div class="fig">
    <img src="{svg('phase0_study_layout.svg')}" alt="Phase 0 A4 study piece layout"/>
    <div class="fig-cap"><strong>A4 Study Piece Architecture:</strong> 6 active herringbone gears + 1 static jammed gear off one 28BYJ-48 stepper, 1 pan/tilt eye, 1 cast silicone mini lung + flesh patch, powered from a 5 V ≥1 A USB charger.</div>
  </div>

  <h2>1.1 Phase 0 Shopping List (Verified AU Pricing)</h2>
  <table class="compact-table">
    <tr><th>Tier</th><th>Exact Part Name (BOM)</th><th>Qty</th><th>Supplier (Brisbane / AU)</th><th class="num">AUD</th></tr>
    <tr><td>Core</td><td>IKEA FISKBO Frame 21×30 cm (Black foil-MDF)</td><td class="num">1</td><td>IKEA AU (Logan/North Lakes)</td><td class="num">$3.50</td></tr>
    <tr><td>Core</td><td>Raspberry Pi Pico 2 WH (with headers) <em>(or ESP32-S3)</em></td><td class="num">1</td><td>Core Electronics</td><td class="num">$14.30</td></tr>
    <tr><td>Core</td><td>Feetech FS90MG 2.2 kg Micro Servo (metal gear)</td><td class="num">1–2</td><td>Core Electronics</td><td class="num">$7.40</td></tr>
    <tr><td>Core</td><td>28BYJ-48 5 V Geared Stepper + ULN2003 Driver</td><td class="num">1</td><td>Little Bird Electronics</td><td class="num">$6.34</td></tr>
    <tr><td>Core</td><td>Polytek PlatSil Gel-00 200 g (platinum silicone trial)</td><td class="num">1</td><td>Barnes (Biggera Waters QLD)</td><td class="num">$22.00</td></tr>
    <tr><td>Finish*</td><td>Selleys Clear Glass Silicone ($18.40), Oil &amp; Acrylic sets ($16), Tamiya X-27 ($3.99), 25 mm Cabochons ($3.16), Paslode Staples ($6.10), Vinegar ($1.80), 3% H₂O₂ ($5.49)</td><td class="num">1 set</td><td>Bunnings, Kmart, Officeworks, Chemist Warehouse</td><td class="num">$54.94</td></tr>
  </table>
  <p class="small"><strong>Core Subtotal: A$53.54</strong> (ex-shipping). *All Finish items carry straight into the big build — the only Phase-0-only spend is the A$3.50 A4 frame.</p>

  <h2>1.2 Step-by-Step Phase 0 Build</h2>

  {step_card(
    "1.1", "Print the 45-Minute Gear Test Coupon First",
    "<code>study-piece/cad/stl/gear_test_coupon.stl</code>, <code>gear_G1_driver_16T.stl</code>, <code>gear_G4_idler_20T.stl</code> (PLA+ Black)",
    '''<ol>
      <li>Slice in Bambu Studio on A1 Mini: <strong>0.16 mm layers, 4 walls, 35% gyroid, Scarf Joint seams, 0.15 mm elephant-foot comp, 0 supports</strong>.</li>
      <li>Drop G1 and G4 onto the coupon posts together (herringbone teeth interlock sideways). Flick one with your finger.</li>
      <li><strong>PASS:</strong> Spins ≥1 full turn smoothly with a soft purr. If tight, set <code>XY Contour Comp = -0.04 mm</code> before printing Plate 1.</li>
    </ol>''',
    tools="Bambu Lab A1 Mini, deburring tool"
  )}

  {step_card(
    "1.2", "Print the 3 Study Piece Plates",
    "<code>plate_1_gears_and_eye.stl</code> (PLA+ 0.16 mm, ~4 h) · <code>plate_2_carrier_and_mould.stl</code> (PLA+ 0.12 mm adaptive, ~5 h) · <code>plate_3_box_pair_and_clamps.stl</code> ×2 (PLA+/PETG 0.20 mm, ~3 h each) · Optional: <code>mini_tpu_bellows.stl</code> (TPU 95A, 20 mm/s)",
    '''<ol>
      <li>Wash the Textured PEI plate with warm dish soap first so small gears stay stuck.</li>
      <li>Print <code>plate_3</code> twice so you get all 4 interlocking rear box corners (<code>2× quad_A + 2× quad_B</code>).</li>
      <li>No TPU spool yet? Skip <code>mini_tpu_bellows.stl</code> and connect <code>mini_lung_crank_link.stl</code> directly to a soft foam puck behind the silicone lung dome, or use a 20 mL pharmacy syringe.</li>
    </ol>''',
    tools="Bambu Lab A1 Mini, dish soap"
  )}

  {step_card(
    "1.3", "Rust 10–15 Galvanised Staples (Do Early — Takes 24 h)",
    "Paslode 12×2.0 mm galvanised staples ×15, White Vinegar 100 mL, 3% H₂O₂ 80 mL, table salt 1 tsp, Rust-Oleum Ultra Matt Clear",
    '''<ol>
      <li>Wash staples in dish soap. Submerge in <strong>100 mL white vinegar</strong> in an <strong>open</strong> glass jar for 12–24 h until fizzing stops (strips zinc). Rinse &amp; dry.</li>
      <li>Mix <strong>80 mL 3% H₂O₂ + 20 mL vinegar + 1 tsp salt</strong> in a shallow dish. Dip staples 30–60 min until bright orange rust blooms.</li>
      <li>Air-dry, blast 5 min with a hairdryer to halt rust, then seal with 2 light mists of Ultra Matt Clear (24 h dry).</li>
    </ol>''',
    tools="Glass jar, shallow dish, safety glasses, hairdryer"
  )}

  {step_card(
    "1.4", "Run the Mandatory 10 g Cure-Inhibition Test → Cast Mini Lung &amp; Flesh",
    "<code>membrane_master_mould.stl</code>, Polytek PlatSil Gel-00 (200 g), Vaseline + turpentine (1:3), nitrile gloves",
    '''<ol>
      <li>Wet-sand the mould cavity 400→600 grit, wash, dry, and wipe on a whisper-thin 1:3 Vaseline/turpentine release coat.</li>
      <li><strong>TEST FIRST:</strong> Mix <strong>10 g</strong> PlatSil Gel-00 (5 g A + 5 g B — <strong>fast 6-minute pot life!</strong>) and pour into the Ø14 mm corner test well. Wait 45 min. Peel: must be 100% dry &amp; tack-free.</li>
      <li>Once passed, pour ~85 g into the lung dome (swirl 2.5–3.5 mm hollow coat + fill the 9 mm flange) and flesh patch tray. Cure 2 h+, demould, and <strong>scrub off release with turps or 99% IPA</strong>.</li>
    </ol>''',
    tools="0.1 g kitchen scale, nitrile gloves (NO latex!), disposable cups"
  )}

  {step_card(
    "1.5", "Assemble Frame Box, Carrier Plate, Eye, and Wire USB 5 V Control",
    "IKEA FISKBO frame, 4× box quadrants, M3×10/12 screws, 28BYJ-48 + ULN2003, FS90MG servo, Pico 2 WH, 5 V ≥1 A USB charger",
    '''<ol>
      <li>Slide the 4 rear box quadrants together via their dovetails and bolt M3 corners; glue/screw behind the A4 frame (discard perspex).</li>
      <li>Mount 28BYJ-48 behind <code>gear_carrier_plate</code>, press G1 onto the shaft, drop G2–G6 onto their posts, and bolt G7 (jammed gear) to the board.</li>
      <li>Clamp the cured silicone lung dome between <code>membrane_backplate</code> and <code>membrane_clamp_ring</code> (6× M3 bolts) and connect the crank link to G3.</li>
      <li>Wire Pico 2 WH per diagram above: ULN2003 <code>IN1–IN4 → GP2–GP5</code>, FS90MG <code>PWM → GP14</code>, common 5 V VBUS &amp; GND. Upload <code>study-piece/firmware/study_piece_pico.py</code> (Thonny MicroPython) or <code>study_piece_esp32_nano.ino</code>.</li>
    </ol>''',
    tools="M3 hex key, jumper wires, USB cable, PC"
  )}

  <div class="box box-gate">
    <div class="box-title">PHASE 0 GREENLIGHT CHECKLIST — PASS ALL 5 BEFORE PRINTING FULL PIECE</div>
    <ul class="checklist">
      <li>☐ <strong>Quiet Gears:</strong> 6-gear branched train runs smoothly off 28BYJ-48 without clicking or stalling.</li>
      <li>☐ <strong>Quiet Eye:</strong> FS90MG moves smoothly and goes dead silent (0 buzz) when PWM turns off at rest.</li>
      <li>☐ <strong>Silicone &amp; Paint:</strong> PlatSil cured tack-free on your PLA; acetoxy + oil paint stretches without flaking.</li>
      <li>☐ <strong>Breathing Heave:</strong> Mini lung dome inflates/heaves ~10–12 mm visibly per crank stroke.</li>
      <li>☐ <strong>Rust &amp; Blood:</strong> Sealed rusted staples shed zero orange dust; dried matte + Tamiya X-27 wet blood looks convincing.</li>
    </ul>
  </div>
</section>

<!-- ==================== CHAPTER 2: PRINTING BIBLE & FIT-TEST KIT ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 2 · Bambu Lab A1 Mini Setup &amp; Calibration</div>
    <h1>Printing Bible &amp; Fit-Test Kit</h1>
    <p class="ch-lead">Before committing <strong>{mass_g:,.1f} g</strong> of filament across <strong>{n_plates} build plates</strong> ({n_parts} printed part rows — the W29 lightweighted package: PLA+ {mat["PLA+"]["mass"]:,.1f} g · PETG {mat["PETG"]["mass"]:,.1f} g · TPU {mat["TPU 95A"]["mass"]:,.1f} g), print the Fit-Test Kit ({fit_g:.1f} g) to lock in your exact A1 Mini tolerances.</p>
  </div>

  <h2>2.1 Filament &amp; Bambu Studio Slicer Bible (0.4 mm Nozzle, No AMS)</h2>
  <p>Print everything in <strong>solid matte black</strong> (and matte white/ivory for secondary eyeballs). No AMS is required — all metallic, rust, and blood finishes are applied by hand.</p>

  <table class="compact-table">
    <tr><th>Part Group</th><th>Filament</th><th>Layer</th><th>Walls</th><th>Infill</th><th>Outer Speed</th><th>Supports &amp; Critical Tweaks</th></tr>
    <tr><td><strong>Active Herringbone Gears</strong></td><td>PLA+</td><td>0.16 mm</td><td>4</td><td>35% Gyroid</td><td>60–80 mm/s</td><td><strong>None.</strong> Scarf Joint seam; Elephant-foot comp = <strong>0.15 mm</strong>; Y-accel ≤ 5,000 mm/s²; max 6 gears/plate.</td></tr>
    <tr><td><strong>Worm Screw</strong></td><td>PLA+</td><td>0.12 mm</td><td>4</td><td>35% Gyroid</td><td>50 mm/s</td><td><strong>None.</strong> Print upright (Z-axis).</td></tr>
    <tr><td><strong>Structural Plates, Brackets, Clamps</strong></td><td>PETG</td><td>0.20 mm</td><td>4</td><td>25% Gyroid</td><td>80 mm/s</td><td><strong>None</strong> (Tree on tees/valve only). Never Grid infill; bed 70 °C; <strong>cool &lt;30 °C</strong> before removing from PEI!</td></tr>
    <tr><td><strong>Watertight Fluid Parts (Ch 6)</strong></td><td>PETG</td><td>0.16 mm</td><td><strong>5</strong></td><td><strong>100% Rect.</strong></td><td>60 mm/s</td><td>Flow ratio <strong>1.02</strong>; nozzle 245–255 °C; fan ≤30%; <strong>Random seams</strong>.</td></tr>
    <tr><td><strong>Eye Balls &amp; Eyelids</strong></td><td>PLA+</td><td>0.12 mm</td><td>3</td><td>15% Gyroid</td><td>60 mm/s</td><td>Tree (build plate only) on lids/gimbal; orient visible dome UP.</td></tr>
    <tr><td><strong>TPU Lung &amp; Voice Bellows</strong></td><td>TPU 95A</td><td>0.16 mm</td><td>2–3</td><td>0% / 100%</td><td>15–25 mm/s</td><td><strong>None.</strong> Dry spool 65 °C 4–6 h first! Max flow <strong>3.6 mm³/s</strong>; fan 20–30%; NO vase mode.</td></tr>
  </table>

  <h2>2.2 W29 Infill Classes — Shell Moulds vs Strong-Structural</h2>
  <p>W29 cut the package by giving every part an infill class (<code>lightweight_tier</code> in <code>print/inventory.csv</code>). The slicer profile per part is in the inventory columns <code>walls</code> / <code>infill_pct</code> / <code>infill_pattern</code>. <strong>Never apply a light profile to a strong-structural part.</strong></p>
  <table class="tbl">
    <thead><tr><th>Class</th><th class="num">Parts</th><th class="num">Mass</th><th>Typical profile</th><th>Why</th></tr></thead>
    <tbody>
      {infill_rows}
    </tbody>
  </table>
  <div class="box box-warn">
    <div class="box-title">HONEST STATUS — LIGHTWEIGHT PROFILES UNTESTED</div>
    <p style="margin-bottom:0;">The masses are slicer-model estimates, not weighed prints. No shell mould or thin tile has been printed and loaded on hardware yet. Weigh your first plate of each class and compare.</p>
  </div>

  <div class="box box-warn">
    <div class="box-title">BRISBANE HUMIDITY &amp; A1 MINI SAFETY RULES</div>
    <ul>
      <li><strong>Dry PETG &amp; TPU 95A:</strong> Brisbane humidity causes wet TPU to pop and leave pinhole leaks in bellows. Dry TPU at 65–70 °C for 4–6 h (or on the A1 Mini heated bed under a vented cardboard box) and store in a sealed tub with silica gel.</li>
      <li><strong>Do NOT print <code>french_cleat_*.stl</code></strong> for hanging the full piece (excluded from plates), <strong>do NOT print <code>ASM_*.stl</code></strong> reference assemblies, and <strong>do NOT print <code>B05</code> rigid belt or <code>01_clamp_thumbscrew_m3</code></strong> (replaced by real rubber/metal).</li>
      <li><strong>Tight-fit 174 mm Bellows Frame (<code>A02</code>/<code>A03</code>):</strong> Disable skirt/brim (or brim ≤ 2 mm) so the front purge line doesn't overlap.</li>
    </ul>
  </div>

  <h2>2.3 Mandatory Fit-Test Calibration Kit (<code>plate_01</code> &amp; <code>plate_02</code>)</h2>

  {step_card(
    "2.1", "Print Fit-Test Plates Using Production Slicer Settings",
    "<code>print/plates/plate_01.3mf</code> (PLA+ gears, carrier, servo pockets) + <code>print/plates/plate_02.3mf</code> (PETG pipe clamps, heat-set insert block)",
    '''<ol>
      <li>Open <code>plate_01.3mf</code> (PLA+) and <code>plate_02.3mf</code> (PETG) in Bambu Studio with the exact settings from Table 2.1 above.</li>
      <li>Wash the Textured PEI plate with warm water + dish soap before printing (IPA smears finger oils on bedslingers).</li>
    </ol>''',
    tools="Bambu Lab A1 Mini, PLA+ Black, PETG Black"
  )}

  {step_card(
    "2.2", "Verify All 4 Fit-Test Blocks &amp; Record Your Offsets",
    "1× 608ZZ bearing, 1× MR105ZZ bearing, 1× FS90MG 9g servo, offcuts of 6 mm silicone &amp; 12 mm acrylic pipe, M3/M4/M5 brass heat-set inserts",
    '''<ol>
      <li><strong>Gear Mesh &amp; Bearings:</strong> Slide each herringbone pair (<code>m1.50</code>, <code>m1.75</code>, <code>m2.00</code>) onto the carrier posts together. Must flick-spin ≥1 full turn silently. Press 608ZZ into <code>22.05 / 22.15 / 22.25</code> (target: firm thumb press, inner race spins freely). If tight, set <code>XY Contour Comp = -0.03 to -0.05 mm</code> or <code>XY Hole Comp = +0.05 mm</code>.</li>
      <li><strong>Servo Pockets:</strong> Drop your FS90MG into <code>22.8 / 23.1 / 23.4 mm</code> slots with wire routed through the side relief. Ears must sit flush.</li>
      <li><strong>Pipe Clamps (PETG):</strong> Snap 6 mm silicone tube into <code>5.8/6.0/6.2</code> and 12 mm rigid acrylic into <code>12.0/12.2/12.4</code>. Must grip firmly without cracking acrylic.</li>
      <li><strong>Heat-Set Inserts:</strong> Set soldering iron to <strong>205 °C (PLA+)</strong> or <strong>240 °C (PETG)</strong>. Press M3/M4/M5 brass inserts straight down until flush; cool 30 s; thread bolt &amp; tug.</li>
    </ol>''',
    tools="Soldering iron, calipers, M3/M4/M5 bolts"
  )}

  <div class="box box-gate">
    <div class="box-title">PRINTABLE CALIBRATION SIGN-OFF (FILL IN BEFORE BATCH PRINTING!)</div>
    <ul class="checklist">
      <li>☐ Gear mesh passes free-spin test &nbsp;|&nbsp; Winning XY Contour Comp: <code>_______ mm</code></li>
      <li>☐ Winning 608ZZ bore: <code>22.____ mm</code> &nbsp;|&nbsp; MR105ZZ bore: <code>10.____ mm</code> &nbsp;|&nbsp; XY Hole Comp: <code>_______ mm</code></li>
      <li>☐ Winning 9g servo pocket: <code>______ mm</code> &nbsp;|&nbsp; Winning 12 mm acrylic pipe clamp: <code>12.____ mm</code></li>
      <li>☐ Winning heat-set insert bores: M3 → <code>____</code> &nbsp;|&nbsp; M4 → <code>____</code> &nbsp;|&nbsp; M5 → <code>____</code></li>
    </ul>
  </div>
</section>

<!-- ==================== CHAPTER 3: STRUCTURE ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 3 · Phase 1 Build · Zero Builder Woodwork</div>
    <h1>Structure: Frame, Boards &amp; Layer Plates</h1>
    <p class="ch-lead">Assemble the rigid 914 × 610 × 90 mm double-open stepped frame extension, store-cut 6 mm MDF boards, rear bearing carriers, and {tiles_kept} kept thin-shell layer-plate tiles (W29 dropped {ps["tiles_eliminated"]} hidden tiles).</p>
  </div>

  <div class="fig-grid">
    <div class="fig">
      <img src="{img('cad/structure/06_drawings/exploded_assembly.png')}" alt="Exploded structure assembly"/>
      <div class="fig-cap"><strong>Exploded Assembly (W24):</strong> Front Kmart frame → Layer Plates 2 &amp; 1 → Main Board → 30 mm Rear Cavity → Split Backing Board → Hangman 45 kg Cleat.</div>
    </div>
    <div class="fig">
      <img src="{img('cad/structure/06_drawings/cross_section_z_stack.png')}" alt="Compressed Z-depth stack"/>
      <div class="fig-cap"><strong>Compressed Z-Stack:</strong> Wall <code>Z=0</code> → 8 mm Cleat Recess → 6 mm Backing → 30 mm Cavity → 6 mm Main Board (<code>Z_wall=51.0 mm</code>) → 90.0 mm Frame Face.</div>
    </div>
  </div>

  {step_card(
    "3.1", "Get Two 6 mm MDF Boards Store-Cut at Bunnings (Zero Woodwork)",
    "2× 6 mm MDF or structural ply sheets cut to <strong>890 × 586 × 6 mm</strong> (1 board left whole = Main Board; 2nd board ripped horizontally into <strong>890 × 110 mm</strong> Fixed Upper Cleat Rail + <strong>890 × 474 mm</strong> Removable Lower Service Hatch)",
    '''<ol>
      <li>Take these exact metric cut dimensions to the Bunnings Panel Saw counter. The frame pocket is <code>898 × 594 mm</code>, giving 4 mm clearance per side to absorb ±2 mm store saw tolerance.</li>
      <li>Label the front face of the Main Board <code>TOP-LEFT (0,0)</code> in pencil so you never flip Y-up vs Y-down.</li>
    </ol>''',
    tools="Pencil, tape measure"
  )}

  {step_card(
    "3.2", "Assemble the Perimeter Frame Extension First (Fixes R1-B1)",
    "<code>plate_03</code>–<code>plate_04</code> multi-copies: 4× <code>frame_corner.stl</code>, <code>frame_horiz*.stl</code> (incl. cable &amp; vent segments), <code>frame_vert.stl</code>, M3×5 brass heat-set inserts, M3×16 mm bolts",
    '''<ol>
      <li>Dry-fit one corner + one straight dovetail joint first. Press M3 heat-set inserts into all perimeter joint bosses and board-ledge bosses.</li>
      <li>Assemble the full <code>914 × 610 × 75 mm</code> perimeter shell flat on the floor. Place the cable-entry segment at the <strong>bottom-right</strong> and vent segments along top/bottom.</li>
      <li>Lock all dovetails with M3×16 mm bolts (plus thick CA glue or epoxy if desired).</li>
      <li><strong>Art-Direction Upgrade (W26):</strong> Wrap the outside 75 mm perimeter in continuous matte-black aluminium angle/flat bar (<code>RM-7</code>) or matte-black bookcloth/vinyl to hide all 20 printed segment seams.</li>
    </ol>''',
    tools="Soldering iron, M3 hex key, flat floor space"
  )}

  {step_card(
    "3.3", "Drill Main Board Using 1:1 Template &amp; Mount Rear Bearing Carriers",
    "Main Board (<code>890 × 586 × 6 mm</code>), printed 1:1 <code>cad/structure/templates/main_board_gear_drill_template.pdf</code>, <code>bearing_carrier_*.stl</code> (PETG), rear motor brackets, <code>electronics_tray_logic.stl</code>, <code>electronics_tray_power.stl</code>",
    '''<ol>
      <li>Print <code>main_board_gear_drill_template.pdf</code> at <strong>100% scale (No Scaling)</strong>, verify the 100 mm scale bar with a ruler, and tape it squarely onto the Main Board front face.</li>
      <li>Centre-punch and drill motor shaft pass-throughs, eye cutouts, bulkhead holes (lower-left wet bay <code>150, 460</code>), and organ pass-throughs.</li>
      <li><strong>Critical Trick:</strong> Mount printed <code>bearing_carrier_*</code> blocks on the <strong>REAR face</strong> of the Main Board (inside the 30 mm cavity) with gear shafts poking forward through oversized clearance holes — this gives A1 Mini ±0.05 mm gear-mesh accuracy with zero precision hand-drilling!</li>
      <li>Mount the two drip-shielded electronics trays in the <strong>upper-right dry bay</strong> (<code>760, 195</code> &amp; <code>585, 195</code>) and 3× <code>cable_raceway_140mm.stl</code> along <code>Y = 550 mm</code>.</li>
    </ol>''',
    tools="Cordless drill, 3–14 mm bits, tape, M3/M4 bolts"
  )}

  {step_card(
    "3.4", "Drop Main Board In From FRONT &amp; Bolt Layer Plates 1 &amp; 2",
    "Main Board, " + f"{ps['tiles_kept']['plate1']}× <code>plate1_r*_c*.stl</code> + <code>11.5 mm</code> standoffs, {ps['tiles_kept']['plate2']}× <code>plate2_r*_c*.stl</code>" + " + <code>8.0 mm</code> spacers, <code>plate_splice_key.stl</code>, M3×12 mm bolts",
    '''<ol>
      <li>Lower the drilled Main Board straight into the <strong>front pocket</strong> of the perimeter frame until it seats on the <code>Z = 44.5 mm</code> ledge. Bolt from the front with M3×12 mm screws.</li>
      <li><strong>W29 tile cut:</strong> Print only tiles marked <code>THIN_SHELL_TILE</code> in <code>print/inventory.csv</code>. Positions hidden under machinery, organs and <code>CP-1..3</code> stay open board (<code>ELIMINATED_HIDDEN_TILE</code>) — do not print them.</li>
      <li>Install Plate 1 tiles (<code>Z_board = 11.5–13.5 mm</code>) using <code>11.5 mm</code> standoffs and splice keys. Leave Plate 2 tiles (<code>Z_board = 21.5–23.5 mm</code>) loose until Plane 0 &amp; Plane 1 gears (Ch 4) are test-spun!</li>
    </ol>''',
    tools="M3 hex key"
  )}

  {step_card(
    "3.5", "Attach Kmart Frame Externally &amp; Slip On Service Feet",
    "Kmart 61×91.5 cm Poster Frame (matte-black recommended; discard perspex), 4× <code>frame_adapter_clip_corner.stl</code>, 8× <code>frame_adapter_clip_straight.stl</code>, 4× <code>frame_service_foot.stl</code>, blackened M3×12 mm countersunk bolts",
    '''<ol>
      <li>On the bench, screw the 4 corner + 8 straight adapter clips into the rear MDF lip of the Kmart frame.</li>
      <li>Lower the Kmart frame onto the <code>Z = 75 mm</code> extension rim and lock from the <strong>outside</strong> with flush blackened M3×12 mm bolts at <code>Z = 67 mm</code>.</li>
      <li><strong>Before ever flipping the artwork face-down:</strong> slip all 4× <code>frame_service_foot.stl</code> (32 mm tall bumpers) onto the frame corners so proud organs/ribs never touch the workbench!</li>
    </ol>''',
    tools="Screwdriver, M3 hex key"
  )}

  <div class="box box-warn">
    <div class="box-title">HONEST Z-DEPTH CHECK (90 mm TARGET vs PROUD ORGANS)</div>
    <p style="margin-bottom:0;">All machinery, gears, bellows, eyes, voice machine, and Plate-1 pipes sit strictly <strong>≤ 84.5 mm</strong> off the wall. Only the sculpted front organs protrude slightly past the glassless 90 mm frame face: Throat <strong>93 mm (+3 mm)</strong>, inflated Lungs <strong>90–96 mm (+6 mm)</strong>, Heart <strong>95.5 mm (+5.5 mm)</strong>, and Ribcage crown <strong>102 mm (+12 mm)</strong>. <strong>Recommended Option A:</strong> accept this intentional bas-relief protrusion (zero CAD rework; protected by <code>frame_service_foot</code> during servicing). Alternative Option B: recess organ backplates 6 mm into Main Board cutouts.</p>
  </div>
</section>

<!-- ==================== CHAPTER 4: MACHINERY ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 4 · Phase 1 Build · {n_gears} Gears, Bellows &amp; Steel Ribcage</div>
    <h1>Machinery: Gear Field, Mechanisms &amp; Motors</h1>
    <p class="ch-lead">Build the 3-plane {n_gears}-gear W29 field ({n_active} active across trains M1–M4, 1 heart escape wheel, {n_static} static incl. 3 flesh-jammed fossil gears + the disengaged voice pulley), the 3 new W29 mechanisms (flywheel, tumbling counter, needle valve), pinch-safety slip clutches, lung bellows crank, disengaged voice machine, and bent mild-steel ribcage.</p>
  </div>

  <div class="fig">
    <img src="{img('cad/gears/layout/gear_layout_topview.png')}" alt="Top view gear layout"/>
    <div class="fig-cap"><strong>Canonical {n_gears}-Gear Field (W5 + W23 + W29 compression, Y-down):</strong> {gs["total_meshes"]} verified involute meshes + {gs["total_coaxials"]} coaxial transfers across Plane 0 (Z=1.5–8.5), Plane 1 (Z=14.5–21.5), and Plane 2 (Z=26.5–31.5). Zero collisions with Plate 1/2, Ribcage, Bellows, or Pipe Highway.</div>
  </div>

  <h2>4.1 Reconciled Motor &amp; Train Map (Fits 30 mm Rear Cavity)</h2>
  <table class="compact-table">
    <tr><th>Motor ID</th><th>Motor Type &amp; Depth</th><th>Canonical Shaft (X, Y)</th><th>Pinion STL</th><th>Role</th></tr>
    <tr><td><strong>M1</strong></td><td>28BYJ-48 5 V stepper (19 mm)</td><td><code>(289.1, 143.2)</code></td><td><code>pinion_28BYJ_m2.5_z12_n_t7</code></td><td>Heart, Big Drive <code>(308,195)</code>, left + bottom-left roots ({tr["M1"]} gears)</td></tr>
    <tr><td><strong>M2</strong></td><td>28BYJ-48 5 V stepper (19 mm)</td><td><code>(469.6, 220.3)</code></td><td><code>pinion_28BYJ_m2.0_z14_n_t7</code></td><td>Trapped eye, upper-centre band <code>Y=55..220</code> + Ø76 flywheel ({tr["M2"]} gears)</td></tr>
    <tr><td><strong>M3</strong></td><td>28BYJ-48 5 V stepper (19 mm)</td><td><code>(717.6, 189.6)</code></td><td><code>pinion_28BYJ_m2.0_z12_n_t7</code></td><td>REV4 occluder, upper-right, lower-centre/right, cam tapper + tumbling counter ({tr["M3"]} gears)</td></tr>
    <tr><td><strong>M4</strong></td><td>28BYJ-48 5 V stepper (19 mm)</td><td><code>(47.9, 110.0)</code></td><td><code>mech_worm_screw_m2.stl</code></td><td>Upper-left 20:1 worm cluster ({tr["M4"]} gears)</td></tr>
    <tr><td><strong>LUNGS</strong></td><td>12 V JGY-370 right-angle (≤27 mm)</td><td><code>(384.85, 280.0)</code></td><td><code>A05_motor_pinion_m2_15t_petg</code></td><td>Dedicated W9 Bellows Crank <code>(430,280)</code></td></tr>
  </table>

  {step_card(
    "4.1", "Mount the 4× 28BYJ-48 Steppers &amp; Assemble One Sub-Train at a Time",
    "4× 28BYJ-48 steppers, <code>motor_bracket_28byj48.stl</code> + 2 mm TPU isolation washers, 608ZZ / 624ZZ bearings, M4/M5 shafts, <code>spacer_p0/p1/p2_*.stl</code>, <code>plate_14</code>–<code>plate_22</code> gears",
    '''<ol>
      <li>Mount each 28BYJ-48 in the rear cavity on <code>motor_bracket_28byj48.stl</code> with thin TPU/rubber washers so motor hum never resonates through the 6 mm MDF board.</li>
      <li>Build <strong>one sub-train at a time</strong> (M1, then M2, M3, M4). Match alternating herringbone helix hands (<code>_p</code> meshes ONLY with <code>_n</code>!).</li>
      <li>Flick each sub-train by hand before moving to the next plane: it must coast smoothly with zero tight spots. <strong>Paint gears FIRST (Ch 10), lubricate teeth with Super Lube PTFE grease LAST!</strong></li>
    </ol>''',
    tools="M3/M4 hex keys, 608ZZ bearings"
  )}

  {step_card(
    "4.2", "Install the 3 Pinch-Safety Friction Slip Clutches (R3-B9)",
    "<code>slip_clutch_flange_m4.stl</code> ×2, <code>slip_clutch_flange_6mmD.stl</code> ×1, <code>slip_clutch_tpu_pad_24mm.stl</code> ×6, <code>slip_clutch_spring_cap_m4.stl</code> ×3, 7 mm OD M4 compression springs ×3, M4 nyloc nuts",
    '''<ol>
      <li>Install a slip clutch on the 3 highest-torque/exposed hubs: <strong><code>M1_01_big_drive</code></strong>, <strong><code>M3_01_rev4_occluder</code></strong>, and <strong><code>W9_A04_crank_gear</code></strong>.</li>
      <li>Sandwich each gear web between two 2 mm TPU pads (or craft felt), seat the compression spring inside the spring cap, and tighten the M4 nyloc nut until the gear drives normally (~0.15–0.35 N·m) yet <strong>slips safely when stopped by a bare finger</strong>.</li>
    </ol>''',
    tools="7 mm spanner, M4 hex key"
  )}

  <div class="fig-grid">
    <div class="fig">
      <img src="{img('cad/pneumatics/renders/ASM_lung_drive_views.png')}" alt="Lung drive bellows assembly"/>
      <div class="fig-cap"><strong>Lung Bellows Drive (W9):</strong> 12 V motor → <code>A05</code> 15T → <code>A04</code> 30T crank → walking beam <code>A06</code> → 7-pleat TPU bellows <code>A01</code> (122 mL stroke) → <code>A08</code> Y-manifold.</div>
    </div>
    <div class="fig">
      <img src="{img('cad/ribcage/renders/pose_01_rest_front34.png')}" alt="Heart ribcage assembly"/>
      <div class="fig-cap"><strong>Heart Ribcage (W15 + RM-1):</strong> Keep W15 pivot, 2-stage cam &amp; TPU shoe CAD; replace plastic rib arms with cold-bent 6.3 mm mild steel rod (<code>RM-1</code>).</div>
    </div>
  </div>

  {step_card(
    "4.3", "Assemble Lung Bellows Drive (A01–A10) &amp; Disconnected Voice Machine",
    "<code>plate_26</code>–<code>plate_29</code> (<code>A01</code> TPU bellows, <code>A02–A10</code> PETG, <code>B02–B04</code>, <code>B06–B07</code>), 2× M4×140 mm smooth stainless guide rods, 6 mm &amp; 10 mm silicone tubing, real black rubber O-ring (<code>RM-2</code>, Ø55×3 mm), 1× FS90MG throat servo",
    '''<ol>
      <li><strong>Leak-test <code>A01</code> TPU bellows first:</strong> cover the cuff with your palm and gently blow into the barb — check pleats with soapy water for pinholes. Seal any tiny pore with a smear of Sil-Poxy or flexible acrylic.</li>
      <li>Mount <code>A02</code> bellows frame directly on the Main Board at <code>(554, 280)</code> (NOT on Plate 1, to stay ≤79 mm deep!). Grease M4 guide rods with PTFE grease. Clamp <code>A01</code> cuffs with 16× M3×12 mm bolts.</li>
      <li>Plumb <code>A08</code> Y-manifold: full-bore 6 mm tube to Big Lung <code>(710, 440)</code>, phase-lagged branch (M5 thumbscrew) to Small Lung <code>(400, 470)</code>, and the routed torn 10 mm trachea onto the solid-plugged 3rd barb (route it in Step 4.8). Stuff a 5 mm pinch of aquarium sponge into the Ø4 mm bleed vent to silence air hiss.</li>
      <li><strong>Throat Voice Machine <code>(872, 260)</code> (W26 Art Direction):</strong> Omit the rounded <code>B01</code> tray — bolt <code>B02</code>, <code>B03</code>, and <code>B04</code> pulleys directly to weathered sheet-metal plate <code>CP-3</code> or the board. Drape a <strong>real black rubber O-ring (<code>RM-2</code>)</strong> loosely off the driven pulley (never print <code>B05</code>!). Mount <code>B06</code> throat collar + rear <code>B07</code> servo cam at <code>(855, 140)</code>.</li>
    </ol>''',
    tools="M3/M4/M5 hex keys, PTFE grease, mini hose clamps"
  )}

  {step_card(
    "4.4", "Assemble Auxiliary Mechanisms &amp; Bent-Steel Heart Ribcage",
    "Escapement (<code>280,310</code>), Cam-Tapper (<code>663,489</code>), 20:1 Worm (<code>75,110</code>), Real Steel Jack Chain (<code>RM-3</code>) or printed chain, W15 Ribcage hub/cam/shoe parts + 6.3 mm mild steel rod (<code>RM-1</code>) + 2× ballpoint-pen springs + 1× FS90MG",
    '''<ol>
      <li>Install the Heart Escapement at <code>(280, 310)</code>, Cam-Tapper at <code>(663.2, 488.6)</code> (positioned to tap Flesh P-b), 20:1 Worm Drive at <code>(75, 110)</code>, and Chain Run at <code>X=665..801, Y=542..552</code> (if using real Bunnings 2 mm jack chain <code>RM-3</code>, run it over smooth grooved idler pulleys, not 8 mm toothed sprockets).</li>
      <li><strong>Ribcage (W15 + Real Steel <code>RM-1</code>):</strong> Print <code>test_coupon_tolerances.stl</code> first. Heat-set M3 inserts into <code>spine_plate</code>, <code>rocker_B</code>, <code>comb_R5_R7</code>, and <code>sternum_rail</code>. Cold-bend 4× curved ribs (R4–R7) from <strong>6.3 mm mild steel round bar</strong> around a Ø80–100 mm pipe in a vice (peen lightly with a hammer for forged texture) and clamp into the W15 pivot stubs. Mount the printed PETG saddle + <code>clamp_shoe_TPU</code> onto steel Rib R4.</li>
      <li><strong>Spring-closes, cam-releases safety:</strong> Install 2× soft ballpoint-pen springs (<code>k ≈ 0.15 N/mm</code> — never stiff springs!) under the rocker levers. Zero the FS90MG at 1500 µs, fit the 2-stage <code>cam_stack</code>, and adjust follower M3 screws so ribs sit 5.5–7 mm clear at 0° (Rest), tighten at 90° (Tense), and gently touch the heart with ≤0.24 N spring force at 180° (Takeover).</li>
    </ol>''',
    tools="Bench vice, Ø80–100 mm pipe, hacksaw, ball-peen hammer, M3 hex key"
  )}
  {step_card(
    "4.5", "W29 Ø76 mm Spoked Flywheel (Upper-Centre, Train M2)",
    "<code>mech_flywheel_spoked_d76.stl</code> (plate <code>plate_w29_mech</code>), hub gear <code>M2_23_p1_fly_hub</code>, its shaft + 2× shaft collars",
    '''<ol>
      <li>Build Train M2 first and spin it by hand with the flywheel <strong>off</strong>.</li>
      <li>Push the flywheel onto the <code>M2_23_p1_fly_hub</code> shaft on <strong>Plane 2</strong> at <code>(544.9, 77.0)</code> (coaxial transfer). Lock it with a shaft collar.</li>
      <li>Check the Ø76 mm rim clears the top frame margin and its neighbours: rotate one full turn by hand. It must not rub.</li>
      <li>Power M2 at low speed. If the stepper skips, the flywheel inertia is too high — run M2 slower or ramp up gently in firmware.</li>
    </ol>''',
    tools="Hex keys, feeler card"
  )}

  {step_card(
    "4.6", "W29 3-Drum Tumbling Cycle Counter (Bottom-Centre, Train M3)",
    "<code>mech_tumbling_counter_frame.stl</code> + 3× <code>mech_tumbling_counter_drum.stl</code> (plate <code>plate_w29_mech</code>), drive gear <code>M3_33_bc_s2</code>, a drum axle",
    '''<ol>
      <li>Thread the 3 drums onto the axle inside the frame. Each drum must spin freely by itself; sand the bores if they bind.</li>
      <li>Mount the frame on <strong>Plane 2</strong> at <code>(556, 534)</code>, between Lung Small and Lung Big. Keep the 4 mm capillary <code>CAP-4</code> path clear under it.</li>
      <li>Engage the first drum with <code>M3_33_bc_s2</code>. Turn the M3 train by hand: the right drum must step and carry to the next drum.</li>
      <li>The carry action is untested. If the drums stall, run the counter as a single slowly turning drum.</li>
    </ol>''',
    tools="Fine sandpaper, hex keys"
  )}

  {step_card(
    "4.7", "W29 Inline Needle Valve — Bench Assembly",
    "<code>mech_needle_valve_body.stl</code> + <code>mech_needle_valve_knob.stl</code> (plate <code>plate_w29_mech</code>), PTFE tape",
    '''<ol>
      <li>Screw the knurled T-knob into the valve body by hand. It should turn smoothly from open to closed.</li>
      <li>Bench-test it with water and a syringe on two short 4 mm silicone stubs: open = flows, closed = stops, no seep at the knob.</li>
      <li>Set it aside. It is spliced into capillary <code>CAP-4</code> at <code>(312, 512)</code> in Step 6.6. <strong>It is a visual bleed valve only — it never goes in the live pump loop.</strong></li>
    </ol>''',
    tools="50 mL syringe, PTFE tape"
  )}

  <div class="box box-warn">
    <div class="box-title">FOSSIL GEARS — STATIC, FLESH-JAMMED, NEVER DRIVEN</div>
    <p style="margin-bottom:0;">Glue these in place broken and still: <code>STATIC_01_jammed_flesh</code> <code>(255, 395)</code> (Z=26), <code>STATIC_02_jammed_right</code> <code>(664, 234)</code> (Z=22), <code>STATIC_03_deep_ll</code> <code>(163, 537)</code> (Z=28, <code>gear_jammed_broken_m2.0_z28.stl</code>, crushed inside Flesh P-c). The 4th static part is the disengaged throat voice pulley. Fossil gears must not touch any moving gear: check with a feeler card before the flesh goes on.</p>
  </div>

  {step_card(
    "4.8", "Route the Torn Trachea — Low Run, Dive Behind CP-3, 2 Board Clips",
    "10 mm ID torn trachea hose from the <code>A08</code> plugged barb, 2× board clips (10 mm nylon P-clip + M3 screw), torn-end prop",
    '''<ol>
      <li>Start at the bellows <code>(570, 370)</code>. Run the hose <strong>low</strong> (Z ≈ 22–26 mm) and bend it gently to the right. No kinks: keep bends wider than a Ø60 mm can.</li>
      <li>Fit <strong>board clip 1</strong> about 30% along the visible run and <strong>board clip 2</strong> about 62% along it. Screw them to the board, not to gears or tiles. The hose must not touch any moving gear.</li>
      <li>Dive the hose <strong>behind the CP-3 plate</strong> at its left edge (<code>x = 745, y ≈ 320</code>). The hidden part runs behind the plate.</li>
      <li>Let the torn end re-emerge at <code>(755, 368)</code> with the tear at <code>(760, 380)</code>, pointing toward the throat stub <code>(826, 424)</code> and throat <code>(855, 470)</code>. It is a dead, torn prop: it carries no air.</li>
    </ol>''',
    tools="Heat gun (low) for gentle bends, M3 screwdriver"
  )}
</section>

<!-- ==================== CHAPTER 5: ORGANS ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 5 · Phase 2 Build · Platinum Silicone Casting</div>
    <h1>Organs: Moulds, Silicone Casting &amp; Flesh</h1>
    <p class="ch-lead">Cast the half-relief Heart, two breathing Lungs, adipose flesh patches, and Dominant eyelid skin in Shore 00-30 platinum silicone (Ecoflex 00-30) with zero vacuum chamber required.</p>
  </div>

  <div class="fig">
    <img src="{svg('organ_casting_steps.svg')}" alt="Silicone casting workflow"/>
    <div class="fig-cap"><strong>4-Stage Casting Pipeline:</strong> Mandatory mould smoothing + Gate G1 cure test → 1A:1B box-pour &amp; thin-stream pour → Demould &amp; degrease → Acetoxy/oil paint + anti-dust matte powdering.</div>
  </div>

  <div class="box box-danger">
    <div class="box-title">THREE NON-NEGOTIABLE SILICONE RULES</div>
    <ol>
      <li><strong>NO LATEX GLOVES &amp; NO SULFUR CLAY:</strong> Sulfur permanently poisons platinum silicone (stays gooey forever). Wear <strong>nitrile gloves</strong> only.</li>
      <li><strong>HERO MOULDS MUST BE SMOOTH:</strong> Ecoflex 00-30 copies 0.08 mm 3D-printer layer lines microscopically. Never cast the Heart or Lungs in raw un-sanded FDM moulds.</li>
      <li><strong>TIGHT SILICONE BUDGET:</strong> One 0.91 kg Ecoflex 00-30 kit (<code>MAT-A1</code>, A$65.78) is ~870 g consumed (~40 g margin). Use acetoxy caulk (<code>MAT-A3</code>) for flesh webs and blood — not Ecoflex.</li>
    </ol>
  </div>

  <div class="box box-warn">
    <div class="box-title">HONEST STATUS — W29 SHELL-PRINTED MOULDS, UNTESTED</div>
    <p style="margin-bottom:0;">Full-size Heart &amp; Lung mould blocks/lids and the flesh press moulds are in the package (<code>plate_71</code>–<code>plate_86</code>, class <code>SHELL_MOULD_LIGHTNING</code>). They are <strong>shell-printed</strong> (2–3 walls over 10% Lightning infill), so they are light but can flex. Clamp them gently between flat boards, bed them in a tub of sand or rice during the pour, and seal the inside with primer before release agent. No full-size pour has been tested yet. <strong>Path B</strong> (hand-sculpted Monster Clay) is still a fallback.</p>
  </div>

  {step_card(
    "5.1", "Prepare Hero Moulds (Path A Printed W8 or Path B Clay) &amp; Pass Gate G1",
    "Full-size Heart &amp; Lung moulds (<strong>Path A:</strong> shell-printed moulds <code>plate_71</code>–<code>plate_86</code>; <strong>Path B available now:</strong> sulfur-free Monster Clay sculpted over foam/PLA core), Timbermate filler (<code>MAT-A13</code>), Polycraft Primer Filler (<code>MAT-A11</code>), 400/600 wet &amp; dry (<code>MAT-A12</code>), Rust-Oleum Ultra Matt Clear (<code>MAT-A10</code>), release (Ease Release 200 OR 1:3 Vaseline/turps)",
    '''<ol>
      <li><strong>Path A (Printed Moulds):</strong> Wet-sand cavities 400→600 grit, fill seams with Timbermate, apply 2–3 coats of Primer Filler (cure 24 h), and wet-sand until zero layer lines show under raking light. <strong>Path B (Available Now):</strong> Sculpt half-relief Heart &amp; Lungs in sulfur-free Monster Clay (and make a scrap test pad of the exact same clay) — do <strong>not</strong> brush Ecoflex onto the full form until Gate G1 passes below!</li>
      <li>Mist 2–3 thin coats of Ultra Matt Clear sealer (cure 24 h), then apply whisper-thin release (15 min flash).</li>
      <li><strong>GATE G1 (MANDATORY):</strong> Mix <strong>10 g Ecoflex 00-30</strong> (5 g A + 5 g B) and smear onto a scrap of the exact primed/sealed/released mould. Wait <strong>4 h</strong>. Peel: must be 100% dry and non-sticky. If tacky, re-seal with clear acrylic, dry 24 h, and re-test.</li>
    </ol>''',
    tools="Nitrile gloves, 0.1 g scale, wet-sanding sponge"
  )}

  {step_card(
    "5.2", "Cast Hollow Lungs (2.0 mm Wall) &amp; Heart (4–5 mm Shell)",
    "Ecoflex 00-30 (<code>MAT-A1</code>), Barnes silicone pigments (<code>MAT-A2</code>, &lt;2% wt — or cast untinted &amp; paint externally)",
    '''<ol>
      <li><strong>Tint Part B only</strong> (per 100 g): <em>Lungs/Adipose</em> = 1 toothpick-tip yellow + 1 tip flesh/white + ½ tip red-brown; <em>Heart</em> = 2 tips red + 1 tip umber + ¼ tip blue; <em>Throat (Ischaemic)</em> = 1 tip flesh + ½ tip blue + ½ tip yellow.</li>
      <li>Weigh 1A:1B, stir slowly 3 min (no whipping), <strong>box-pour</strong> into a clean second cup, stir 1 min, rest 2 min &amp; tap cup 20× to raise bubbles.</li>
      <li><strong>Hollow shells (slush/brush):</strong> Brush 3–4 coats of 20–30 g each, 20–30 min apart. Target <strong>2.0 mm front wall</strong> on Lungs (with 5–6 mm clamping flange) and <strong>4–5 mm shell</strong> on Heart (brush 3–4 thin strips of yellow Adipose-B fat into the wet heart print coat along coronary grooves). Cure overnight (12–16 h).</li>
      <li><strong>Demould &amp; Strip Release:</strong> Peel slowly with soapy water, trim flash with curved nail scissors, and <strong>scrub every cast with turpentine or 99% IPA</strong> (dry 1 h) — skipping this makes paint peel!</li>
      <li><strong>GATE G2 (Lung Inflation):</strong> Clamp each lung into its backplate and pump with a 50 mL syringe or bellows. <strong>PASS:</strong> ~15 mm forward rise, no thin-spot ballooning, returns flat in &lt;1 s.</li>
    </ol>''',
    tools="0.1 g scale, chip brushes, curved nail scissors, 50 mL syringe"
  )}

  {step_card(
    "5.3", "Cast Flesh Sheets (Sponge-Stipple + Fascia) &amp; Eyelid Skins",
    "Ecoflex 00-30, Selleys Clear Glass Silicone (<code>MAT-A3</code>), Diggers Turpentine (<code>MAT-A4</code>), Winsor &amp; Newton Winton Oil <code>PV19</code> + <code>PBr7</code> + <code>MAT-A5</code>, matte powder/cornflour",
    '''<ol>
      <li><strong>Flesh Sheets (NO foil creases!):</strong> Pour 3–6 mm Adipose-A/B onto flat baking paper/tile, cure overnight, and <strong>tear</strong> (never cut) margins. Stipple 1:1 thinned acetoxy caulk over the surface with a torn sea sponge for fatty lobules; while tacky (5–15 min), pull fine fascia strands off the torn edges with a soapy toothpick.</li>
      <li><strong>Dominant Eyelid Skins:</strong> Pour 15 g translucent MEMBRANE silicone into a 1.0 mm shim frame on glass; cure overnight; bond over the printed Dominant lid shells with acetoxy caulk pushed through the anchor holes (0.8–1.0 mm gap to eyeball; run <strong>Gate G3</strong> 50-blink test).</li>
      <li><strong>Silicone Paint &amp; Anti-Dust (Gate G4):</strong> Mix 10 mL Selleys Clear Glass Silicone + 10–15 mL turpentine + pea-size oil paint (<code>PV19</code> Permanent Alizarin Crimson + <code>PBr7</code> Burnt Umber — never acrylics on silicone!). Stipple 3–6 translucent layers, cure 24 h, stretch-test offcut 50% ×20.</li>
      <li><strong>Brisbane Anti-Dust Rule:</strong> Dust ALL broad cured silicone faces with matte powder or cornflour using a soft dry brush so they never turn into fuzzy lint magnets. Apply clear 1:1 acetoxy wet glaze <strong>strictly inside deep crevices and grooves</strong>.</li>
    </ol>''',
    tools="Torn sea sponge, baking paper, makeup brush, outdoor ventilation"
  )}
</section>

<!-- ==================== CHAPTER 6: PLUMBING ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 6 · Phase 3 Build · Closed-Loop Circulation</div>
    <h1>Plumbing: Pipe Highway, Pump &amp; Leak Test</h1>
    <p class="ch-lead">Plumb the pure-series blood loop: paired 12 mm rigid acrylic mains that dive behind 4 cover points, a sealed 4 mm silicone capillary web with an inline needle valve, two R2 compliant aneurysm pulse chambers, 42 mL rear header reservoir, drip gutter, and mandatory 24-hour leak test.</p>
  </div>

  <div class="fig">
    <img src="{svg('plumbing_series_loop.svg')}" alt="Series plumbing loop schematic"/>
    <div class="fig-cap"><strong>Pure-Series Hydraulic Loop (W11 + W23):</strong> Never branch parallel 4 mm tubes off a 10 mm ID main (they starve). Header reservoir sits on the <strong>return side</strong> upstream of the pump so arterial pulsing stays sharp.</div>
  </div>

  <div class="fig-grid">
    <div class="fig">
      <img src="{img('cad/hydraulics/renders/sheet_1_clamps_junctions.png')}" alt="Pipe clamps and junctions"/>
      <div class="fig-cap"><strong>Pipe Highway Clamps &amp; Detour Tees:</strong> <code>02_junction_tee_detour</code> has an internal septum forcing 100% series flow through organs.</div>
    </div>
    <div class="fig">
      <img src="{img('cad/hydraulics/renders/sheet_4_pulse_chambers_and_guide.png')}" alt="Pulse chambers and return guide"/>
      <div class="fig-cap"><strong>R2 Aneurysm Pulse Chambers &amp; Anti-Kink Guide:</strong> Inline at Heart Splice <code>(215,342)</code> &amp; Lung Splice <code>(585,480)</code>; cast Ecoflex 00-30 dome swells 3–5× more than TPU.</div>
    </div>
  </div>

  {step_card(
    "6.1", "Print Watertight PETG Fluid Parts &amp; Cut Acrylic Mains Safely",
    "<code>plate_98</code>–<code>plate_104</code> (PETG watertight settings: 0.16 mm, 5 walls, 100% infill, flow 1.02, random seams + TPU 95A gaskets), 12 mm OD × 10 mm ID clear acrylic tube, 4×6 mm clear silicone tube, 12×2 mm silicone O-rings, stainless mini jubilee clips (<code>RM-4</code>), blackened M3/M4 socket bolts (<code>RM-5</code>)",
    '''<ol>
      <li><strong>Dry-fit threads first:</strong> Cycle every printed thread (<code>03_valve</code>, <code>04_bulkhead</code>, <code>05_fill_bleed</code>, <code>05_drain</code>) 3–4 times with a tiny smear of silicone grease.</li>
      <li><strong>Cut 12 mm acrylic pipe cleanly:</strong> Tape the cut line, saw gently in a mitre jig with a 32 TPI hacksaw, sand ends flat (240→400 grit), chamfer OD lightly, and flush swarf with <strong>plain water ONLY</strong> (<strong>NEVER use IPA or acetone on acrylic — it crazes and cracks!</strong>).</li>
      <li>Warm 4 mm silicone tube tips in 60 °C tap water for 10 s, push over all 3 barb tiers, and tighten stainless mini jubilee clips to <strong>hose-indent + ¼ turn max</strong> (over-torquing cracks PETG barbs!).</li>
      <li><em>Zero-Printed-Wetted-Parts Fallback:</em> If any printed junction weeps during Step 6.3, swap in off-the-shelf Pope 10 mm vinyl sleeves + brass 10→4 mm barbed reducers hidden inside the printed clamps.</li>
    </ol>''',
    tools="32 TPI hacksaw, mitre jig, silicone grease, 7 mm nut driver"
  )}

  {step_card(
    "6.2", "Assemble Throat Valve (Prop Only), Header Reservoir &amp; Pulse Chambers",
    "<code>03_valve_*</code> (at <code>715,290</code>), <code>05_reservoir_*</code> (42 mL), <code>07_pulse_*</code> ×2 (at <code>215,342</code> &amp; <code>585,480</code>), <code>07_return_bend_guide_petg</code> (<code>875,378</code>)",
    '''<ol>
      <li><strong>Throat Valve Safety Rule:</strong> A peristaltic pump is positive-displacement — <strong>NEVER close a valve in series on the live loop!</strong> Mount <code>03_valve</code> ONLY on the dead-end decorative throat branch (or pre-filled sealed dark stub) turned CLOSED.</li>
      <li>Assemble the 42 mL <code>05_reservoir_body</code> with its TPU gasket and 6× M3×12 mm lid bolts (cross-pattern).</li>
      <li>Assemble both R2 Pulse Chambers: cast the compliant dome in leftover Ecoflex 00-30 using <code>07_pulse_mold_outer/core</code> (recommended — 3–5× bigger visible pulse) OR drop in printed <code>07_pulse_bulb_tpu</code>, and bolt down <code>07_pulse_clamp_ring_petg</code> (4× M3).</li>
    </ol>''',
    tools="M3 hex key, silicone grease"
  )}

  {step_card(
    "6.3", "MANDATORY 24-Hour Dyed Water + 0.3 Bar Bench Pressure Test",
    "Assembled loop on workbench, white paper towels, 300 mL water + 5 drops blue/green food dye, 50 mL syringe, 12 V power supply",
    '''<ol>
      <li><strong>NEVER fill an untested loop with red coolant inside the frame!</strong> Lay the entire loop flat on dry white paper towels on your bench.</li>
      <li>Fill with 300 mL blue/green dyed water via <code>05_fill_bleed_body</code>. Cap tightly and leave <strong>24 hours</strong>. Inspect every towel under bright light for ANY coloured spot.</li>
      <li><strong>0.3 bar Syringe Proof Test:</strong> Attach a 50 mL syringe to the fill port, compress air ~20–25% (~0.3 bar max — never exceed 0.5 bar!), and hold 15 min. Zero drips allowed.</li>
      <li><strong>4-Hour Dynamic Pump Run:</strong> Run the Kamoer pump at max fear-state speed for 4 hours on the bench. Verify zero weeping, zero tube walk-off, and quiet operation. Drain, flush with distilled water, and drain completely.</li>
    </ol>''',
    tools="White paper towels, 50 mL syringe, catch cup"
  )}

  {step_card(
    "6.4", "Mount Wet Bay, Pipe Highway, Drip Gutter &amp; Final Fill / Bleed",
    "Tested loop, 2× <code>04_bulkhead_*</code>, <code>04_pump_cradle</code> + 4× TPU grommets, <code>06_pump_drip_tray</code> (27 mm), <code>01_clamp_*</code>, 4× <code>06_drip_gutter_segment</code>, <code>06_drip_sump_window</code> + dry white cellulose sponge, Thermaltake T1000 Red coolant",
    '''<ol>
      <li><strong>Rear Wet Bay (Lower-Left <code>150, 460</code>):</strong> Install bulkheads with TPU gaskets on both faces of MDF. Mount <code>04_pump_cradle</code> on 4× TPU grommets (snug only — don't crush!) over the MDF recess slot, with <code>06_pump_drip_tray</code> underneath (27 mm splash shield facing electronics).</li>
      <li><strong>Front Highway &amp; Drip Gutter:</strong> Bolt <code>01_clamp_dual_base</code> dead-level every 100–150 mm along <code>Y=365 / 391</code> (use blackened M3 socket bolts <code>RM-5</code>, not printed thumbscrews). Snap the right-end U-loop into <code>07_return_bend_guide_petg</code>. Mount the 4× sloped drip gutter segments (<code>X=160..760</code>) draining into <code>06_drip_sump_window</code> at <code>(185, 480)</code> loaded with a <strong>bone-dry white sponge</strong>.</li>
      <li><strong>Final Fill &amp; Bleed (Electronics OFF &amp; Covered):</strong> Syringe Thermaltake T1000 Red into the rear header reservoir while jogging the pump at 30–40% PWM in 5 s bursts (never run pump dry &gt;10 s). Close front bleed cap when solid red appears; tilt ±15° and tap acrylic gently to burp bubbles. Leave reservoir <strong>75% full (~10 mL air cushion)</strong> for Brisbane thermal expansion!</li>
    </ol>''',
    tools="Spirit level, 50 mL syringe, paper towels, M3/M4 hex keys"
  )}

  {step_card(
    "6.5", "Dive the Pipe Highway Behind 4 Cover Points",
    "Front mains from Step 6.4, 4× gentle 90° bends per dive, P-clips, blackened M3 bolts",
    '''<p>W29 makes the 12 mm mains disappear four times so they look swallowed by the body. At each point both mains drop behind the cover and come back out on the far side:</p>
    <ol>
      <li><strong>Dive 1 — behind CP-1</strong>, <code>x ≈ 75–148</code>.</li>
      <li><strong>Dive 2 — under Flesh P-d</strong>, <code>x ≈ 225–288</code>.</li>
      <li><strong>Dive 3 — behind CP-2</strong>, <code>x ≈ 548–628</code>.</li>
      <li><strong>Dive 4 — behind CP-3</strong>, <code>x ≈ 780–842</code>.</li>
      <li>Fit the covers only after the 24 h leak test. Leave a finger-gap so you can feel every hidden joint for drips.</li>
      <li>Don't put a clamp, tee or barb in a hidden section unless you can reach it with the cover off.</li>
    </ol>''',
    tools="Heat gun (low), Ø60 mm bending former, M3 hex key"
  )}

  {step_card(
    "6.6", "Clip the 4 mm Capillary Web (CAP-1..4) &amp; Splice the Needle Valve",
    "4 mm ID × 6 mm OD silicone tube, 4 mm barbs + tees, black nylon P-clips / stainless mini jubilee clips, needle valve from Step 4.7, dark-red static fill",
    '''<ol>
      <li>The capillaries are <strong>sealed, static-filled visual vessels</strong>. They are not part of the live pump loop, so they can't starve the series flow.</li>
      <li>Fill each run on the bench with dark-red fluid, plug both ends and leave it on paper towels for 24 h. Any wet spot = redo the joint.</li>
      <li>Lay <code>CAP-1</code>..<code>CAP-3</code> along the paths in <code>docs/LAYOUT.md</code>. Lay <code>CAP-4</code> along the bottom edge: <code>P-c</code> → needle valve <code>(312, 512)</code> → under Lung Small → past the tumbling counter <code>(556, 534)</code> (keep clear of the radar at <code>(457, 580)</code>) → Lung Big.</li>
      <li>Clip every 80–120 mm with a P-clip screwed to the board or a standoff. Never clip to a gear, tile edge or moving part. Cinch every 4 mm barb with a mini jubilee clip.</li>
      <li>Splice the needle valve into <code>CAP-4</code> on 4 mm barbs. <strong>Never put it in the 12 mm live loop — closing it there would dead-head the pump.</strong></li>
    </ol>''',
    tools="Side cutters, mini screwdriver, syringe, paper towels"
  )}
</section>
"""
