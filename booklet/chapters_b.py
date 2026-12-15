"""Chapters 7–12 and Appendix (Consolidated Phased BOM + Live Plate Index)."""

from pathlib import Path
from typing import Callable

from booklet_data import load_print_stats

from chapters_a import step_card


def _build_plate_index_rows(repo_root: Path) -> tuple[str, str, int]:
    ps = load_print_stats(repo_root)
    rows = []
    for pid, p in ps["plates"]:
        rows.append(
            f"<tr>"
            f"<td><code>{pid}</code></td>"
            f"<td>{p['phase']}</td>"
            f"<td><strong>{' + '.join(sorted(p['materials']))}</strong></td>"
            f"<td class='num'>{p['parts']}</td>"
            f"<td class='num'>{' · '.join(sorted(p['profiles']))}</td>"
            f"<td class='num'>{p['mass']:.1f} g</td>"
            f"<td style='text-align:center;'>☐</td>"
            f"</tr>"
        )
    m = ps["by_material"]
    totals = (
        f"<strong>Totals (W29 lightweighted, <code>print/inventory.csv</code>):</strong> "
        f"{ps['total_plates']} plates · {ps['total_parts']} printed part rows · {ps['total_mass_g']:,.1f} g — "
        + " · ".join(f"{k}: {v['mass']:,.1f} g ({v['plates']} plates)" for k, v in m.items())
        + ". Masses are W29 slicer-model estimates; print times are not yet re-estimated for the lightweight profiles."
    )
    return "\n".join(rows), totals, ps["total_plates"]


def build_chapters_7_to_appendix(
    img: Callable[[str], str],
    svg: Callable[[str], str],
    repo_root: Path,
) -> str:
    plate_rows, plate_totals, n_plates = _build_plate_index_rows(repo_root)
    print_mass_g = load_print_stats(repo_root)["total_mass_g"]
    return f"""
<!-- ==================== CHAPTER 7: EYES ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 7 · Phase 1 Build · 4-Eye Recommended Composition</div>
    <h1>Eyes: Mechanics, Real Doll Eyes &amp; Sockets</h1>
    <p class="ch-lead">Assemble the 4 recommended eyes — Dominant (24 mm reborn doll eye + silicone lids), REV4 (cloudy + occluding gear), Crossed-Out (24 mm doll eye + rusted staples), and Hidden (peeks only when alone). Trapped Eye is disabled by default per Art Direction W26.</p>
  </div>

  <div class="fig-grid">
    <div class="fig">
      <img src="{img('cad/eyes/renders/dominant_neutral.png')}" alt="Dominant eye neutral"/>
      <div class="fig-cap"><strong>Dominant Eye <code>(600, 180)</code>:</strong> 3× FS90MG servos (pan, tilt, scissor-gear blink). Uses real 24 mm acrylic reborn doll eye (<code>RM-8</code>).</div>
    </div>
    <div class="fig">
      <img src="{img('cad/eyes/renders/rev4_occluding_open.png')}" alt="REV4 occluding eye"/>
      <div class="fig-cap"><strong>REV4 Older Eye <code>(795, 330)</code>:</strong> 1× FS90MG pan-only behind 5-tooth Ø72 mm occluding gear on offset hub (<code>ΔX = +26 mm</code>) driven passively by Train M3.</div>
    </div>
    <div class="fig">
      <img src="{img('cad/eyes/renders/hidden_peeking.png')}" alt="Hidden eye peeking"/>
      <div class="fig-cap"><strong>Hidden Eye <code>(105, 535)</code>:</strong> 1× FS90MG pivoting <code>hidden_swing_arm</code> reveal (<code>plate_68</code>); hides in dark hood when approached.</div>
    </div>
  </div>

  <h2>7.1 Eye Roster &amp; Servo Assignments (4-Eye Default, Matches <code>hal.h</code>)</h2>
  <table class="compact-table">
    <tr><th>Eye</th><th>Board (X, Y)</th><th>Eyeball Optic (W26 Art Direction)</th><th>Servos</th><th>PCA9685 Ch (<code>hal.h</code>)</th><th>Personality</th></tr>
    <tr><td><strong>Dominant</strong></td><td><code>(600, 180)</code></td><td><strong>24 mm acrylic reborn doll eye</strong> (<code>RM-8</code>)</td><td>3× FS90MG</td><td><code>0</code> pan, <code>1</code> tilt, <code>2</code> lids</td><td>Silky-smooth tracking + natural blink</td></tr>
    <tr><td><strong>REV4</strong></td><td><code>(795, 330)</code></td><td>10 mm glass cabochon + macro iris print</td><td>1× FS90MG</td><td><code>3</code> pan (<code>4</code> tilt unused)</td><td>Laggy/jerky; Train M3 occluder sweeps across</td></tr>
    <tr><td><strong>Crossed-Out</strong></td><td><code>(200, 185)</code></td><td><strong>24 mm acrylic reborn doll eye</strong> + rusted staples</td><td>2× FS90MG</td><td><code>5</code> pan, <code>6</code> tilt</td><td>Tracks <strong>+9° off-target</strong> (never quite meets your gaze)</td></tr>
    <tr><td><strong>Hidden</strong></td><td><code>(105, 535)</code></td><td>10 mm glass cabochon + macro iris print</td><td>1× FS90MG</td><td><code>8</code> reveal (<code>9</code> pan opt.)</td><td>Peeks out ONLY in deep idle when alone</td></tr>
    <tr><td><em>Trapped (opt.)</em></td><td><em>(470, 500)</em></td><td><em>Disabled by default (W26) — set <code>ENABLE_EYE_TRAPPED=0</code></em></td><td><em>0 (opt. 1)</em></td><td><em><code>7</code> pan (spare)</em></td><td><em>Half-buried in gears if enabled</em></td></tr>
  </table>

  {step_card(
    "7.1", "Center Every FS90MG Servo at 1500 µs BEFORE Attaching Any Horn!",
    "7× Feetech FS90MG servos, PCA9685 or servo tester, small Phillips screwdriver",
    '''<ol>
      <li><strong>Never force a servo horn by hand!</strong> Power each FS90MG at 5 V and command <code>1500 µs</code> (90° neutral) using the firmware test mode or a $5 servo tester.</li>
      <li>Label each servo cable with masking tape matching <code>hal.h</code> (<code>CH0 DOM-PAN</code>, <code>CH1 DOM-TILT</code>, <code>CH2 DOM-LIDS</code>, <code>CH3 REV4-PAN</code>, <code>CH5 XEYE-PAN</code>, <code>CH6 XEYE-TILT</code>, <code>CH8 HID-REVEAL</code>) before bolting it into its mount.</li>
    </ol>''',
    tools="Phillips #0 screwdriver, masking tape, fine pen"
  )}

  {step_card(
    "7.2", "Fit Real 24 mm Doll Eyes (Dominant &amp; Crossed-Out) &amp; 10 mm Cabochons (REV4 &amp; Hidden)",
    "2× 24 mm acrylic half-round reborn doll eyes (<code>RM-8</code>, dark brown/hazel), 2× 10 mm clear glass cabochons + commercial macro iris prints (<code>assets/iris/</code>), UV resin or clear acrylic medium, <code>plate_68</code>–<code>plate_70</code> eye parts",
    '''<ol>
      <li><strong>Dominant &amp; Crossed-Out:</strong> Seat each 24 mm acrylic reborn doll eye flush into its printed eyeball adapter cup with a drop of clear silicone or 2-part epoxy.</li>
      <li><strong>Crossed-Out Trauma Dressing:</strong> Score an X across the silicone socket membrane (keep clear of the moving eyeball gap!), push <strong>pre-rusted &amp; clear-sealed</strong> Paslode staples (Step 1.3) cleanly through the silicone edges into the socket flange, and add dark dried blood strictly at staple puncture holes.</li>
      <li><strong>REV4 &amp; Hidden:</strong> Print <code>assets/iris/</code> at 1200 DPI on glossy photo paper, glue behind 10 mm glass cabochons with clear acrylic medium (zero bubbles). For REV4, lightly scuff the glass edge with 1200-grit sandpaper for a milky cataract cloud.</li>
    </ol>''',
    tools="Epoxy/silicone, 1200-grit paper, needle-nose pliers"
  )}

  {step_card(
    "7.3", "Assemble Eye Gimbals, Eyelids, Occluder Gear &amp; Dress Sockets",
    "Eye gimbals &amp; rear mounts (<code>plate_68</code>–<code>plate_70</code>), M2/M3 bolts, 1.0 mm paperclip/music wire pushrods, cast Dominant eyelid skins (Step 5.3)",
    '''<ol>
      <li><strong>Dominant Eye:</strong> Mount rear yaw/pitch servo yoke behind the Main Board at <code>(600, 180)</code>. Link upper &amp; lower eyelids via the scissor gear so CH2 opens/closes smoothly with <strong>0.8–1.0 mm clearance</strong> to the eyeball.</li>
      <li><strong>REV4 Eye:</strong> Bolt rear mount at <code>(795, 330)</code>. Mount <code>rev4_occluding_gear</code> on its <strong>offset hub (<code>ΔX = +26 mm</code>)</strong> via <code>rev4_gear_mount</code> on the right-hand M3 holes of <code>simple_housing</code> so open tooth gaps — never the central hub — sweep across the iris with ≥3 mm front clearance.</li>
      <li><strong>Hidden Eye:</strong> Assemble the pivoting <code>hidden_swing_arm.stl</code> (<code>plate_68</code>) at <code>(105, 535)</code> inside its matte-black shadow hood and link to <code>CH8</code> (<code>SERVO_HIDDEN_REVEAL</code>). Check smooth 86° swing-out and clean retraction into the shroud by hand before attaching servo horn (stock <code>eye_hidden.scad</code> has no built-in endstop; leave <code>reveal_endstop_enabled = false</code> unless you add an optional microswitch on <code>GPIO 7</code>).</li>
      <li><strong>Socket Dressing (No Naked Plastic!):</strong> Wrap every eye cutout rim with torn adipose silicone membrane so eyeballs sit inside wet recessed sockets rather than exposed 3D-printed circles.</li>
    </ol>''',
    tools="M2/M3 hex keys, side cutters, silicone adhesive"
  )}
</section>

<!-- ==================== CHAPTER 8: WIRING ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 8 · Phase 1 Build · Reconciled ESP32-S3 Architecture</div>
    <h1>Wiring: Power, Radar, Servos &amp; Motors</h1>
    <p class="ch-lead">Wire the single 12 V 5 A RCM-marked power supply, 5 A fuse, physical OFF switch, three XL4015 buck converters, ESP32-S3, HLK-LD2450 mmWave radar, PCA9685 servo driver, and motor drivers inside the upper-right dry bay.</p>
  </div>

  <div class="fig fig-tall">
    <img src="{svg('wiring_master.svg')}" alt="Master wiring schematic"/>
    <div class="fig-cap"><strong>Master Reconciled Wiring Diagram (<code>docs/WIRING.md</code> + <code>firmware/human_on_display/hal_esp32.h</code>):</strong> One 12 V 5 A supply feeds a 5 A fuse + 16 A rocker OFF switch, then splits to 12 V motors and three XL4015 bucks (5.50 V Eyes, 6.00 V Utility Servos, 5.10 V Logic/Radar) with a single Wago Star Ground bus.</div>
  </div>

  <div class="box box-danger">
    <div class="box-title">THREE CRITICAL WIRING WARNINGS — DO NOT SKIP!</div>
    <ol>
      <li><strong>DO NOT MIX PIN TABLES:</strong> <code>docs/FIRMWARE.md</code> has an older classic-ESP32 fallback using GPIO 21/22/25/26/27. <strong>IGNORE IT!</strong> Always wire to the reconciled <strong>ESP32-S3 table below</strong> (matches <code>docs/WIRING.md</code> and <code>firmware/human_on_display/hal_esp32.h</code> — avoids strapping pins 0/3/45/46, USB 19/20, and flash 26–37!).</li>
      <li><strong>PCA9685 LOGIC VCC = 3.3 V ONLY:</strong> Power PCA9685 <code>VCC</code> strictly from the ESP32-S3 <code>3V3</code> pin — NEVER 5 V (5 V I²C back-feeds and damages ESP32-S3 GPIO 8/9!).</li>
      <li><strong>PRE-SET ALL 3 XL4015 BUCKS WITH A MULTIMETER BEFORE CONNECTING ANY BOARD:</strong> Buck A = <strong>5.50 V</strong> (Eye Servos), Buck B = <strong>6.00 V</strong> (Ribcage/Throat Servos), Buck C = <strong>5.10 V</strong> (ESP32-S3 via 1N5819 diode + Radar).</li>
    </ol>
  </div>

  <h2>8.1 Authoritative ESP32-S3 Pinout Table (<code>firmware/human_on_display/hal_esp32.h</code>)</h2>
  <table class="compact-table">
    <tr><th>ESP32-S3 Pin</th><th>Connected To</th><th>Function / Protection</th></tr>
    <tr><td><code>GPIO 8 / 9</code></td><td>PCA9685 <code>SDA / SCL</code> (<code>0x40</code>)</td><td>400 kHz I²C bus (+ optional MCP23017 <code>0x20</code> for 28BYJ-48 steppers)</td></tr>
    <tr><td><code>GPIO 21 / 47</code></td><td>PCA9685 <code>OE</code> / Servo P-MOSFET</td><td><code>OE</code> active-LOW (10 kΩ pull-up); <code>GPIO 47</code> HIGH = servo rails ON</td></tr>
    <tr><td><code>GPIO 17 / 18</code></td><td>HLK-LD2450 <code>RX / TX</code> (cross!)</td><td>UART2 256000 baud; <strong>ESP TX (17) → Radar RX; ESP RX (18) → Radar TX</strong></td></tr>
    <tr><td><code>GPIO 10–14</code></td><td>Motor <code>PWM[0..4]</code> (20 kHz)</td><td>5 ultrasonic PWM channels → TB6612FNG (Lungs, Pump, Gear Trains)</td></tr>
    <tr><td><code>GPIO 38–42</code></td><td>Motor <code>DIR[0..4]</code></td><td>Unidirectional <code>AIN1</code> (<code>AIN2</code> tied to GND); shared <code>STBY = GPIO 15</code> (10 kΩ pull-down)</td></tr>
    <tr><td><code>GPIO 16 / 7</code></td><td>Heart Pulse / Reveal Endstop</td><td><code>GPIO 16</code> heartbeat escapement tick; <code>GPIO 7</code> Hidden-Eye microswitch (<code>INPUT_PULLUP</code>)</td></tr>
    <tr><td><code>GPIO 4, 5, 6</code></td><td>ADC1 Safety Monitors</td><td><code>4</code> = 12 V divider (47k/10k), <code>5</code> = 6 V divider (10k/10k), <code>6</code> = drip-tray leak strip (100k pull-up)</td></tr>
    <tr><td><code>GPIO 2 / 1</code></td><td>Test Button / Status LED</td><td><code>GPIO 2</code> active-LOW bench test button; <code>GPIO 1</code> → 330 Ω status LED</td></tr>
  </table>
  <p class="small"><strong>Important Firmware Note (DC vs Stepper Gear Drives):</strong> The supplied <code>Esp32Hal</code> (<code>hal_esp32.h</code>) drives <strong>Option A (DC gearmotors on 3× TB6612FNG via PWM GPIO 10–14 / DIR GPIO 38–42)</strong> out of the box. If you build <strong>Option B</strong> (4× 28BYJ-48 steppers via ULN2003 + I²C MCP23017 <code>0x20</code>), you must first add an MCP23017 stepper driver to <code>hal_esp32.h</code> — otherwise <code>test gears</code> will leave the steppers idle (see <code>docs/WIRING.md §4</code>).</p>

  {step_card(
    "8.1", "Pre-Set All 3 XL4015 Bucks &amp; Keep Bank A / Bank B V+ Isolated!",
    "Mean Well GST60A12-P1M 12 V 5 A PSU (verify RCM mark!), DC barrel jack, 5 A inline blade fuse, 16 A panel rocker OFF switch, 3× XL4015 buck converters, 2× 2200 µF ≥10 V caps + 470 µF 16 V cap, 1N5819 diode, 18 AWG red/black wire, Wago 221-415 lever nuts",
    '''<ol>
      <li>Wire <code>12 V+ → 5 A Fuse → 16 A Rocker Switch → 12 V+ Wago Bus</code>, and <code>12 V GND → Star Ground Wago Bus</code>.</li>
      <li>Connect all three XL4015 buck inputs to the 12 V buses and flip the rocker switch ON.</li>
      <li>Probe each buck output with a digital multimeter and adjust its brass screw: <strong>Buck A = 5.50 V</strong> (Eye Servos Ch 0–8), <strong>Buck B = 6.00 V</strong> (Utility Servos Ch 9–12), <strong>Buck C = 5.10 V</strong> (ESP32-S3 + Radar). Label all three, then flip rocker OFF.</li>
      <li><strong>NEVER TIE BUCK A (5.50 V) AND BUCK B (6.00 V) TOGETHER ON PCA9685 V+!</strong> A stock PCA9685 has ONE shared V+ trace. Wire <strong>Buck A (after its <code>GPIO 47</code> P-MOSFET kill switch) → PCA9685 V+</strong> (powers Ch 0–8), and route Ch 9–12 servo <strong>red wires to Buck B's <code>GPIO 47</code> P-MOSFET-switched Wago bus</strong> (keeping yellow Signal + brown GND on PCA9685) — or cut the PCA9685 V+ trace between Ch 8 and Ch 9 — so both banks stay isolated AND shut down cleanly in <code>DEEP_IDLE</code>.</li>
      <li>Fit <strong>2200 µF ≥10 V capacitors</strong> on Buck A &amp; Buck B outputs and <strong>470 µF 16 V</strong> on the 12 V motor VM rail (watch polarity: white stripe = GND!) to eliminate servo brownouts.</li>
    </ol>''',
    tools="Digital multimeter, small flat screwdriver, wire strippers"
  )}

  {step_card(
    "8.2", "Mount Electronics in Upper-Right Dry Bay &amp; Wire Signal Buses",
    "ESP32-S3-DevKitC-1, PCA9685, TB6612FNG / ULN2003 + MCP23017, Hi-Link HLK-LD2450 24 GHz radar + 4-pin 1.25 mm JST cable, 22 AWG hookup wire, 3× <code>cable_raceway_140mm</code>",
    '''<ol>
      <li>Screw ESP32-S3, PCA9685, and motor drivers into the upper-right <code>electronics_tray_logic</code> &amp; <code>electronics_tray_power</code> trays (&gt;400 mm away from lower-left wet bay).</li>
      <li>Wire PCA9685 <code>VCC</code> to ESP32-S3 <code>3V3</code> (NEVER 5 V!), I²C (<code>GPIO 8/9</code>), motor PWM/DIR/STBY pins per Table 8.1, and <strong>verify every board shares the Star Ground Wago bus</strong>.</li>
      <li><strong>Mount HLK-LD2450 Radar at <code>(457, 580)</code>:</strong> Seat behind the 6 mm MDF bottom-centre window facing forward (foil-shield rear of module only). Keep a <strong>Ø70 mm circle</strong> in front of <code>(457, 580)</code> 100% free of metal, graphite paint, silicone, blood, and markers!</li>
      <li>Route all servo/motor cables cleanly through <code>cable_raceway_140mm</code> along <code>Y = 550 mm</code>; leave zero loose loops near moving gears or wet bay.</li>
    </ol>''',
    tools="Wire strippers, M2.5/M3 hex keys, zip ties"
  )}
</section>

<!-- ==================== CHAPTER 9: FIRMWARE ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 9 · Phase 1 Build · Zero-Crash State Machine</div>
    <h1>Firmware: Flash, Configure &amp; Test Modes</h1>
    <p class="ch-lead">Upload the compiled C++ firmware onto your ESP32-S3, verify the mmWave radar sees you walk past, and test every subsystem one by one before enabling full autonomous behaviour.</p>
  </div>

  <div class="box box-gate">
    <div class="box-title">SOFTWARE VALIDATION STATUS</div>
    <p style="margin-bottom:0;">✓ <strong>Digitally Verified (<code>firmware/COMPILE.md</code>):</strong> Host C++17 unit tests pass <strong>7/7 suites</strong> and <code>firmware/human_on_display/human_on_display.ino</code> compiles cleanly for <code>esp32:esp32:esp32s3</code> with zero warnings (30% Flash, 8% RAM). <strong>⚠ Untested on Hardware:</strong> First live boot with physical servos, motors, and HLK-LD2450 radar.</p>
  </div>

  {step_card(
    "9.1", "Install Arduino IDE 2.x (or <code>arduino-cli</code>) &amp; Flash ESP32-S3",
    "ESP32-S3-DevKitC-1, data-capable USB-C cable, PC with Arduino IDE 2.x (see <code>firmware/COMPILE.md</code>)",
    '''<ol>
      <li><strong>UNPLUG the 12 V wall brick first</strong> (or turn the rocker switch OFF) so motors cannot spin while flashing.</li>
      <li>In Arduino IDE 2.x: install <strong>esp32 by Espressif Systems v4.0.0</strong> (Boards Manager) and <strong>Adafruit PWM Servo Driver Library v3.0.3</strong> + BusIO (Library Manager).</li>
      <li>Open <code>firmware/human_on_display/human_on_display.ino</code> (keep all <code>.h</code> files in the same folder). Select Board: <strong>ESP32S3 Dev Module</strong>, plug USB-C into the board's <strong>UART</strong> port, and click <strong>Upload</strong> (or CLI: <code>arduino-cli compile --fqbn esp32:esp32:esp32s3 firmware/human_on_display &amp;&amp; arduino-cli upload -p /dev/ttyUSB0 --fqbn esp32:esp32:esp32s3 firmware/human_on_display</code>).</li>
      <li><em>Optional host unit test check:</em> <code>g++ -std=c++17 -Wall -Wextra -Werror -I firmware/human_on_display -I firmware/tests firmware/tests/test_firmware.cpp -o /tmp/test_fw &amp;&amp; /tmp/test_fw</code> (expect <strong>7/7 suites PASS</strong>).</li>
      <li>Open Serial Monitor at <strong>115200 baud</strong>. You should see the startup banner and <code>state=IDLE</code>.</li>
    </ol>''',
    untested=False,
    tools="PC/Mac/Linux, USB-C data cable, Arduino IDE 2.x"
  )}

  {step_card(
    "9.2", "Check <code>config.h</code> Flags &amp; Run Interactive Test Modes",
    "Serial Monitor (115200 baud), <code>firmware/human_on_display/config.h</code>",
    '''<ol>
      <li>Confirm Trapped Eye is disabled in <code>firmware/human_on_display/config.h</code> (4-eye default) and motor/pump options match your current build phase.</li>
      <li>Turn the 12 V rocker switch ON with one hand ready on the switch. Type <code>help</code> in the Serial Monitor and run each isolated test in order:
        <ul>
          <li><code>test eyes</code> — sweeps each eye smoothly through pan/tilt/blink; verify zero binding!</li>
          <li><code>test ribcage</code> — cycles 0° Rest → 90° Tense → 180° Takeover; verify ribs never pinch heart!</li>
          <li><code>test lungs</code> — pulses lung bellows; verify smooth ~15 mm rise.</li>
          <li><code>test gears</code> — runs each gear sub-train; listen for clicks or stalled slip clutches.</li>
          <li><code>test pump</code> — (Phase 3 only, after 24 h leak test!) primes pump at 35% PWM.</li>
          <li><code>test radar</code> — walk from 3 m to 0.5 m in front of <code>(457, 580)</code>; watch live <code>(X, Y, dist)</code> coordinates print.</li>
        </ul>
      </li>
      <li><strong>Test Simulated vs Real Faults:</strong> Type <code>state tense</code> (eyes lock on, lungs quicken, ribcage tightens), <code>state takeover</code> (metronomic 1.0 Hz beat → fights back), and <code>state deep_idle</code> (alone &gt;15 min: Hidden Eye peeks out).</li>
    </ol>''',
    tools="Serial Monitor, hand on 16 A OFF switch"
  )}
</section>

<!-- ==================== CHAPTER 10: BLOOD, RUST & AGING ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 10 · Phase 4 Finishing · Art Direction W26 Restraint Rules</div>
    <h1>Blood, Rust, Aging &amp; Clinical Marks</h1>
    <p class="ch-lead">Transform 3D-printed matte-black parts into quiet, uncanny museum-grade dread. Subtraction beats maximalism: keep 70% of the piece dry, dark, and oil-stained so the 4–5 surgical blood focal zones hit hard.</p>
  </div>

  <div class="fig">
    <img src="{svg('focal_blood_and_marks_map.svg')}" alt="Focal blood zones and clinical marks map"/>
    <div class="fig-cap"><strong>Art Direction W26 Restraint Map:</strong> Blood strictly in 5 focal zones; exactly 4 clinical paint-marker notes; real tarnished brass <code>STOP TALKING</code> tag; Ø70 mm Radar Keep-Out at <code>(457, 580)</code> completely bare!</div>
  </div>

  <div class="box box-warn">
    <div class="box-title">FIVE HARD ART-DIRECTION RESTRAINT RULES (NEVER VIOLATE)</div>
    <ol>
      <li><strong>Paint FIRST, Grease LAST:</strong> Never let oil, acrylic, or blood touch meshing gear teeth, bearing bores, servo horns, or M4 guide rods. Apply PTFE grease ONLY after all paint is 100% dry.</li>
      <li><strong>No "Halloween Splatter":</strong> Restrict blood strictly to the 5 surgical focal zones on the map above. Everywhere else uses dark machine oil, warm iron rust, and faint amber serous seepage.</li>
      <li><strong>No Fake Painted Metal Where Real Metal Belongs:</strong> Anchor printed gears beside real steel ribs (<code>RM-1</code>), real stainless jubilee clips (<code>RM-4</code>), blackened socket bolts (<code>RM-5</code>), and tarnished brass tag (<code>RM-6</code>).</li>
      <li><strong>Exactly 4 Clinical Marks:</strong> Only <code>V1</code>, <code>Ø4.0 x2 →</code>, <code>REV 4</code>, and <code>CLOSED</code> (white industrial paint marker, lightly knocked back with a dry rag). Never add horror slogans or tallies.</li>
      <li><strong>Keep Radar Window Bare:</strong> Zero metallic paint, graphite, silicone, or blood inside the Ø70 mm circle around <code>(457, 580)</code>!</li>
    </ol>
  </div>

  {step_card(
    "10.1", "Age the Frame &amp; Metallic Dry-Brush the Printed Gear Field",
    "Kmart frame (black version OR oak-look + Feast Watson gel stain — test hidden corner first!), matte black primer, graphite powder or dry-brushed gunmetal acrylic, Burnt Umber + Black oil wash, Rust-Oleum Ultra Matt Clear",
    '''<ol>
      <li><strong>Frame:</strong> If using the black Kmart frame, scuff edges gently with 600-grit paper and rub a whisper of Burnt Umber oil into inner corners. If darkening the wood-look foil MDF, test gel stain on the back first (regular wood stain will NOT soak into foil!).</li>
      <li><strong>Printed Gears &amp; Plates:</strong> Dry-brush outer gear rims lightly with dark gunmetal/graphite (keep teeth valleys dark black). Dab warm Burnt Sienna + Burnt Umber rust washes into recessed plate corners and bolt heads.</li>
      <li>Seal painted plastic &amp; metal parts with 2 mist coats of <strong>Ultra Matt Clear</strong> so plastic shine disappears completely.</li>
    </ol>''',
    tools="Stiff stencil brush, soft rags, 600-grit paper"
  )}

  {step_card(
    "10.2", "Apply Permanent Focal Blood (5 Zones Only) &amp; Mount Equipment Tag",
    "Tamiya X-27 Clear Red + X-19 Smoke (10:1–10:3) for wet/recent blood, Selleys Clear Glass Silicone + <code>PV19</code>/<code>PBr7</code> oil paint for thick clotted blood, white Posca/industrial paint marker, tarnished brass/aluminium <code>STOP TALKING</code> tag (42×14 mm, <code>RM-6</code>)",
    '''<ol>
      <li><strong>Zone 1 (Crossed-Out Eye):</strong> Dark matte-brown clotted blood at the rusted staple puncture holes only, plus 1–2 tiny gravity tear runs down the lower socket.</li>
      <li><strong>Zone 2 (Heart-to-Ribcage &amp; Valve):</strong> Subtle dark venous pooling in the lower ribcage cradle and seam under the CLOSED throat valve.</li>
      <li><strong>Zone 3 (Flesh-Jammed Gears):</strong> Press torn silicone flesh directly into the 3 flesh-jammed fossil gears (<code>STATIC_01..03</code>, Ch 4); glaze strictly inside the jammed crevices with Tamiya X-27 + X-19 so only the "freshly chewed" jam glistens wet.</li>
      <li><strong>Zone 4 (Torn Trachea) &amp; Zone 5 (Centrifugal Arc):</strong> Dark red-brown rim around the torn trachea end, and a subtle fine arc of droplets flung tangentially off ONE active gear near a flesh seam (using a flicked stiff brush on a test card first!).</li>
      <li><strong>4 Clinical Marks &amp; Plaque:</strong> Practice on scrap metal first, then write the 4 marks cleanly in steady clinical block lettering (see map above). Rivet/screw the small tarnished <code>STOP TALKING</code> tag at the bottom-right frame lip <code>(840, 560)</code>.</li>
    </ol>''',
    tools="Fine detail brushes, toothpicks, scrap test card, M2 screws"
  )}
</section>

<!-- ==================== CHAPTER 11: WALL HANGING & FIRST POWER-ON ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 11 · Exhibition-Grade Mounting &amp; Commissioning</div>
    <h1>Wall Hanging, First Power-On &amp; Tuning</h1>
    <p class="ch-lead">Hang the 10–14 kg kinetic artwork safely on real wall studs using the Hangman 45 kg Aluminium Cleat + dual stainless safety tethers, then run your structured first power-on and room tuning.</p>
  </div>

  <div class="fig">
    <img src="{svg('wall_mount_tether.svg')}" alt="Wall mount and safety tether diagram"/>
    <div class="fig-cap"><strong>Zero-Plastic-Creep Wall Mount (W24):</strong> 305 mm Hangman 45 kg aluminium French cleat (<code>p0390342</code>) anchored into ≥1 wall stud + Ramset hollow-wall anchors; two 1.5 mm stainless steel safety tethers bolt directly to the Fixed Upper Cleat Rail.</div>
  </div>

  {step_card(
    "11.1", "Mount the Hangman 45 kg Cleat &amp; Dual Stainless Safety Tethers",
    "Hangman 45 kg 305 mm Aluminium French Cleat (Bunnings <code>p0390342</code>, or optional 457 mm 18&quot; track), 10G×50 mm stud screws + Ramset Zinc Hollow Wall Anchors (<code>p1160857</code>), 2× <code>1.5 mm</code> 316 stainless steel wire rope tethers + thimbles/ferrules + eye-bolts + rated M4 quick-links, <code>cad/structure/templates/wall_drilling_template.svg</code>",
    '''<ol>
      <li>Bolt the artwork-side aluminium cleat rail to the <strong>Fixed Upper Cleat Rail</strong> (<code>890 × 110 mm</code> top strip of Backing Board) using 6× M5×25 mm bolts + penny washers through into the frame extension. Install two M5 eye-bolts beside it (<code>X=160</code> &amp; <code>X=754, Y=70</code>) for the safety tethers.</li>
      <li>Locate a timber wall stud (Australian 450 mm centres) using a stud finder. Print <code>wall_drilling_template.svg</code> at <strong>100% scale</strong> (verify the 100 mm scale bar), level it on the wall, and align the 305 mm cleat over <strong>at least one timber stud</strong> (or use the wider 457 mm 18&quot; track to span two 450 mm studs).</li>
      <li>Drive <code>10G×50 mm</code> screws into the timber stud(s) and install <strong>Ramset Zinc Hollow Wall Anchors (<code>p1160857</code>)</strong> in the remaining plasterboard holes (or M6 Ramset masonry anchors into brick/concrete — <strong>NEVER use plain plastic plugs!</strong>).</li>
      <li><strong>Two-Person Lift:</strong> Clip both stainless safety tethers to the wall anchor points first, then lower the artwork straight down until the aluminium cleat seats fully. Check that the cable exits cleanly out the bottom-right notch.</li>
    </ol>''',
    tools="Stud finder, spirit level, cordless drill, helper (2-person lift!)"
  )}

  {step_card(
    "11.2", "Structured First Power-On &amp; Room Acoustic / Radar Tuning",
    "Mounted artwork, 12 V 5 A RCM power brick, smartphone decibel meter app (free), laptop for USB serial tuning",
    '''<ol>
      <li><strong>Dry Visual Check:</strong> Confirm lower-left drip sump sponge is bone dry, all gears clear the Kmart frame lip, and the 16 A rocker switch is OFF.</li>
      <li>Plug in the single 12 V wall brick and flip the 16 A rocker switch ON. Wait 3 s for boot.</li>
      <li><strong>Walk-Up Test:</strong> Stand 2.5 m away, wait for <code>IDLE</code> (eyes wandering independently), then walk slowly to 0.7 m. Confirm: (a) brief <strong>startle-freeze</strong>, (b) eyes lock onto your horizontal position (Crossed-Out ~9° off), (c) lungs heave faster, (d) ribcage tightens smoothly.</li>
      <li><strong>Acoustic Check (Hard Requirement):</strong> Stand 1.5 m away in a quiet room. Target ≤ 35 dBA soft mechanical purr. If a servo buzzes at rest, verify firmware detaches PWM after settling; if a motor hums, loosen its bracket ¼ turn so TPU washers isolate vibration.</li>
      <li><strong>Room Habituation &amp; Sleep Tuning:</strong> Adjust <code>RADAR_MAX_RANGE_MM</code> (e.g. 2200 mm for a bedroom so walking past the doorway doesn't trigger it) and <code>NIGHT_SLEEP_QUIET</code> in <code>firmware/include/config.h</code> if hanging in a sleeping room.</li>
    </ol>''',
    tools="Smartphone dB app, laptop (optional)"
  )}
</section>

<!-- ==================== CHAPTER 12: MAINTENANCE, TROUBLESHOOTING & SAFETY ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Chapter 12 · Living With the Piece</div>
    <h1>Maintenance, Troubleshooting &amp; Safety</h1>
    <p class="ch-lead">How to service the rear cavity without touching the wall cleat, distinguish deliberate artistic malfunction from real hardware faults, and keep the closed liquid loop healthy for years.</p>
  </div>

  <h2>12.1 Routine Maintenance Schedule</h2>
  <table class="compact-table">
    <tr><th>Interval</th><th>Task</th><th>How To Do It</th></tr>
    <tr><td><strong>Monthly</strong></td><td>Inspect drip sump sponge</td><td>Look into <code>06_drip_sump_window</code> at <code>(185, 480)</code>. Must be bone-dry white. Any pink tint → switch OFF immediately and inspect clamps!</td></tr>
    <tr><td><strong>Every 3–6 mo</strong></td><td>Check header reservoir level</td><td>Slip 4× <code>frame_service_foot</code> onto corners, lay face-down, unscrew <strong>Lower Service Hatch</strong> (<code>890×474 mm</code> — wall cleat stays untouched!). Top up distilled water if level drops &gt;15%.</td></tr>
    <tr><td><strong>Every 6–12 mo</strong></td><td>Dust silicone &amp; re-grease gears</td><td>Dust broad silicone organs with a soft dry makeup brush + tiny pinch of cornflour. Dab fresh Super Lube PTFE grease on worm screw &amp; M4 bellows guide rods.</td></tr>
    <tr><td><strong>Every 12 mo</strong></td><td>Inspect Kamoer peristaltic tube</td><td>Check the silicone squeeze tube inside the Kamoer pump head for flattening/cracks; swap spare 10 cm PharMed/silicone tube before it splits.</td></tr>
  </table>

  <h2>12.2 Troubleshooting: Real Fault vs Artistic Simulated Malfunction</h2>
  <table class="compact-table">
    <tr><th>Symptom</th><th>Artistic (Intentional!) or Real Fault?</th><th>Action</th></tr>
    <tr><td>Crossed-Out eye aims ~9° off your face</td><td><strong>INTENTIONAL</strong> (rejected revision)</td><td>Leave as designed!</td></tr>
    <tr><td>REV4 eye moves jerky/laggy; gear covers it</td><td><strong>INTENTIONAL</strong> (older revision)</td><td>Leave as designed!</td></tr>
    <tr><td>Throat belt slipped off; valve CLOSED</td><td><strong>INTENTIONAL</strong> ("STOP TALKING" story)</td><td>Never re-tension belt or open live valve!</td></tr>
    <tr><td>Heart beats metronome-regular for 8 s</td><td><strong>INTENTIONAL</strong> (rare <code>TAKEOVER</code> state)</td><td>Wait 10 s — heart will fight back to irregular.</td></tr>
    <tr><td>Hidden eye never appears while you watch</td><td><strong>INTENTIONAL</strong> (only peeks in <code>DEEP_IDLE</code>)</td><td>Leave room &gt;15 min or run <code>state deep_idle</code>.</td></tr>
    <tr><td><strong>ESP32 reboots when eyes move together</strong></td><td><strong>REAL FAULT</strong> (5 V brownout)</td><td>Verify Buck #2 = 5.00 V, 1000 µF cap fitted on PCA9685 V+, and Buck #1/#2 are separate.</td></tr>
    <tr><td><strong>Loud servo buzz when stationary</strong></td><td><strong>REAL FAULT</strong> (mechanical bind)</td><td>Power OFF! Check lid/gimbal clearance; re-zero horn at 1500 µs; check firmware PWM detach.</td></tr>
    <tr><td><strong>Radar triggers with empty room / never sees you</strong></td><td><strong>REAL FAULT</strong> (interference or swapped UART)</td><td>Check Ø70 mm keep-out at <code>(457,580)</code> is metal-free; verify TX↔RX cross on GPIO 17/18.</td></tr>
    <tr><td><strong>Pink tint on drip sump sponge</strong></td><td><strong>REAL FAULT</strong> (hydraulic weep)</td><td>Switch OFF immediately! Lay on service feet, tighten jubilee clip ¼ turn or replace O-ring.</td></tr>
    <tr><td><strong>Gear clicks or stops while motor turns</strong></td><td><strong>REAL FAULT</strong> (mesh bind or loose slip clutch)</td><td>Check for stray paint/glue on teeth; tighten M4 nyloc on slip clutch ⅛ turn.</td></tr>
  </table>

  <div class="box box-danger">
    <div class="box-title">EMERGENCY &amp; UNATTENDED OPERATION SAFETY RULES</div>
    <ul>
      <li><strong>Single Kill Switch:</strong> Flip the 16 A panel rocker switch OFF (or unplug the single 12 V wall brick) to cut 100% of power immediately.</li>
      <li><strong>Unattended Running:</strong> Unplug when leaving home for multi-day trips, especially after first installing Phase 3 liquid plumbing until 30 days of dry-sponge operation are logged.</li>
      <li><strong>Pinch Safety:</strong> Keep fingers away from active gears; verify all 3 slip clutches slip easily under finger pressure whenever re-assembling the gear field.</li>
    </ul>
  </div>
</section>

<!-- ==================== APPENDIX: CONSOLIDATED BOM & PLATE INDEX ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Appendix A · Consolidated Phased BOM (AUD · Brisbane / AU Suppliers)</div>
    <h1>Master Bill of Materials</h1>
    <p class="ch-lead">Every part and tool referenced in this booklet, tagged by Phase (<code>P0</code>–<code>P4</code>). Prices are verified AUD retail from <code>docs/BUDGET.md</code> and <code>docs/REAL_MATERIALS.md</code>; anything not yet live-checked is explicitly marked <code>UNVERIFIED</code>.</p>
  </div>

  <table class="compact-table">
    <tr><th>Phase</th><th>Exact BOM Part Name</th><th>Qty</th><th>Supplier (AU)</th><th class="num">Est. AUD</th><th>Status</th></tr>
    <tr><td><code>P0</code></td><td>IKEA FISKBO Frame 21×30 cm Black</td><td class="num">1</td><td>IKEA AU</td><td class="num">$3.50</td><td>Verified</td></tr>
    <tr><td><code>P0</code></td><td>Raspberry Pi Pico 2 WH (Phase 0)</td><td class="num">1</td><td>Core Electronics</td><td class="num">$14.30</td><td>Verified</td></tr>
    <tr><td><code>P0</code></td><td>Polytek PlatSil Gel-00 200 g trial kit</td><td class="num">1</td><td>Barnes (QLD)</td><td class="num">$22.00</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>Kmart Large Poster Frame 61×91.5 cm (Black or Wood-look)</td><td class="num">1</td><td>Kmart AU</td><td class="num">$20.00</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>6 mm MDF sheets cut to 890×586 mm (×2; 2nd ripped 110+474)</td><td class="num">2</td><td>Bunnings (Panel Saw)</td><td class="num">$24.00</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>Hangman 45 kg Aluminium French Cleat + stud screws</td><td class="num">1</td><td>Bunnings</td><td class="num">$24.90</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>1.5 mm 316 Stainless Wire Rope + thimbles/ferrules/eye-bolts</td><td class="num">1 set</td><td>Bunnings</td><td class="num">$18.00</td><td>Est.</td></tr>
    <tr><td><code>P1</code></td><td>Filament: PLA+ Black (2× 1 kg), PETG Black (2× 1 kg), TPU 95A (1× 1 kg) — W29 package prints {print_mass_g:,.1f} g</td><td class="num">5 kg</td><td>Siddament / 3DFillies AU</td><td class="num">$159.00</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>ESP32-S3 DevKitC-1 (or WROOM-1)</td><td class="num">1</td><td>Core Electronics</td><td class="num">$19.50</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>Hi-Link HLK-LD2450 24 GHz mmWave Radar + 1.25 mm JST cable</td><td class="num">1</td><td>AliExpress / Core AU</td><td class="num">$14.00</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>PCA9685 16-Ch 12-bit I²C PWM Servo Driver</td><td class="num">1</td><td>Core Electronics</td><td class="num">$12.00</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>Mean Well GST60A12-P1M 12 V 5 A PSU (<strong>VERIFY RCM MARK</strong>)</td><td class="num">1</td><td>Altronics / Element14 AU</td><td class="num">$49.00</td><td>Verify RCM</td></tr>
    <tr><td><code>P1</code></td><td>XL4015 5 A Buck Converters (×3) + 5 A Fuse + 16 A Rocker + Wagos + 2200 µF Caps</td><td class="num">1 set</td><td>Jaycar / Altronics</td><td class="num">$36.00</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>Feetech FS90MG 9g Metal-Gear Micro Servos (7 eyes + 1 rib + 1 throat)</td><td class="num">9</td><td>Core Electronics</td><td class="num">$66.60</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>28BYJ-48 5 V Steppers + ULN2003 (×4) + 3× TB6612FNG (Option A)</td><td class="num">1 set</td><td>Little Bird / Core</td><td class="num">$48.00</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>12 V JGY-370 Right-Angle Worm Motor (≤27 mm depth, Lung Bellows)</td><td class="num">1</td><td>AliExpress / eBay AU</td><td class="num">$22.00</td><td>UNVERIFIED</td></tr>
    <tr><td><code>P1</code></td><td>608ZZ / 624ZZ / MR105ZZ bearings + M2/M3/M4/M5 blackened bolts + inserts + Super Lube PTFE</td><td class="num">1 kit</td><td>Bunnings / Amazon AU</td><td class="num">$55.00</td><td>Verified</td></tr>
    <tr><td><code>P1</code></td><td>Real Metal &amp; Rubber Anchor Kit: 6.3 mm mild steel rod (<code>RM-1</code>), Ø55×3 mm O-ring (<code>RM-2</code>), 2 mm steel jack chain (<code>RM-3</code>), 24 mm acrylic reborn doll eyes ×2 (<code>RM-8</code>), 10 mm glass cabochons</td><td class="num">1 set</td><td>Bunnings / Amazon AU / AliExpress</td><td class="num">$48.00</td><td>Verified</td></tr>
    <tr><td><code>P2</code></td><td>Smooth-On Ecoflex 00-30 Trial Kit (0.91 kg, <code>MAT-A1</code>) + Barnes Silicone Pigments (<code>MAT-A2</code>)</td><td class="num">1 kit</td><td>Barnes (Biggera Waters QLD)</td><td class="num">$105.00</td><td>Verified</td></tr>
    <tr><td><code>P2</code></td><td>Mould Prep: Timbermate, Polycraft Primer Filler, 400/600 Wet&amp;Dry, Ultra Matt Clear, Ease Release 200 (or Vaseline/turps)</td><td class="num">1 set</td><td>Bunnings / Supercheap</td><td class="num">$65.00</td><td>Verified</td></tr>
    <tr><td><code>P2</code></td><td>Selleys Clear Glass Silicone (<code>MAT-A3</code>), Diggers Turpentine (<code>MAT-A4</code>), W&amp;N Oil Paint (<code>PV19</code>, <code>PBr7</code>)</td><td class="num">1 set</td><td>Bunnings / Eckersley's</td><td class="num">$52.00</td><td>Verified</td></tr>
    <tr><td><code>P3</code></td><td>Kamoer KFS / KLP 12 V Peristaltic Pump (quiet, ≤27 mm or recessed)</td><td class="num">1</td><td>AliExpress / eBay AU</td><td class="num">$45.00</td><td>UNVERIFIED</td></tr>
    <tr><td><code>P3</code></td><td>12 mm OD × 10 mm ID Clear Acrylic Tube (2 m) + 4×6 mm Silicone Tube (3 m) + 12×2 mm O-rings + Stainless Mini Jubilee Clips (<code>RM-4</code>)</td><td class="num">1 set</td><td>Bunnings / Acrylics Online / eBay AU</td><td class="num">$58.00</td><td>Verified</td></tr>
    <tr><td><code>P3</code></td><td>Thermaltake T1000 Pure Clear/Red PC Coolant (1 L, biocide-treated)</td><td class="num">1 L</td><td>PCCaseGear / Scorptec AU</td><td class="num">$35.00</td><td>Verified</td></tr>
    <tr><td><code>P4</code></td><td>Paslode 12×2 mm Galvanised Staples, White Vinegar, 3% H₂O₂, Tamiya X-27 + X-19, White Paint Marker, Brass <code>STOP TALKING</code> tag (<code>RM-6</code>)</td><td class="num">1 set</td><td>Bunnings / Hobbyrama / Chemist Warehouse</td><td class="num">$48.00</td><td>Verified</td></tr>
  </table>
  <p class="small"><strong>Note on Total Cost:</strong> Full vision sums to ~A$970–1,095 including shipping &amp; consumables (see <code>docs/BUDGET.md</code> for live URLs and lean-trim options). Building Phase 0 first costs ~A$54 core; Phase 1 standalone costs ~A$350–420.</p>
</section>

<!-- ==================== APPENDIX B: PLATE PRINT INDEX ==================== -->
<section class="chapter">
  <div class="ch-header">
    <div class="ch-num">Appendix B · Bambu Lab A1 Mini (180 × 180 × 180 mm)</div>
    <h1>Master {n_plates}-Plate Print Index</h1>
    <p class="ch-lead">Generated directly from <code>print/inventory.csv</code> (per-part W29 infill class + mass). <strong>Honest status:</strong> the <code>.3mf</code> files in <code>print/plates/</code> are still the pre-W29 pack — re-slice each plate with the per-part profile shown here. Tick each plate off in pencil as it comes off your Textured PEI bed. Print <code>plate_01</code> &amp; <code>plate_02</code> FIRST!</p>
  </div>

  <p class="small">{plate_totals}</p>

  <table class="compact-table">
    <tr>
      <th>Plate</th>
      <th>Build Phase</th>
      <th>Material</th>
      <th class="num">Parts</th>
      <th class="num">Profile(s)</th>
      <th class="num">Est. Mass</th>
      <th style="text-align:center;">Done</th>
    </tr>
    {plate_rows}
  </table>

  <div class="box box-gate">
    <div class="box-title">EXCLUDED FILES — DO NOT PRINT THESE</div>
    <p style="margin-bottom:0;"><code>french_cleat_*.stl</code> (replaced by Hangman 45 kg Aluminium Cleat), <code>ASM_*.stl</code> (reference-only full assemblies), <code>B05</code> rigid throat belt (replaced by real Ø55×3 mm rubber O-ring), and <code>01_clamp_thumbscrew_m3</code> (replaced by blackened M3 socket bolts). Note: perimeter frame segments (<code>plate_03</code>–<code>plate_04</code>) and layer-plate tile copies require printing multiple copies per <code>print/PLATES.md</code>.</p>
  </div>
</section>
"""
