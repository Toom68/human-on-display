#!/usr/bin/env python3
"""Generate print-friendly, ink-efficient vector SVG diagrams for the
HUMAN ON DISPLAY LEGO-style Assembly Booklet.

All diagrams use light backgrounds, crisp dark linework, metric units,
and canonical Y-down coordinates (origin top-left of 914 x 610 mm board).
"""

from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "diagrams"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def write_svg(filename: str, content: str) -> None:
    path = OUT_DIR / filename
    path.write_text(content.strip() + "\n", encoding="utf-8")
    print(f"Wrote {path.relative_to(OUT_DIR.parent)}")


def make_phase0_study_layout() -> None:
    svg = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 440" width="820" height="440" font-family="DejaVu Sans, Arial, sans-serif">
  <rect width="820" height="440" fill="#ffffff"/>
  <text x="20" y="28" font-size="15" font-weight="bold" fill="#1a1d21">PHASE 0 — A4 STUDY PIECE LAYOUT (297 × 210 mm Landscape, ~65 mm total depth)</text>

  <!-- Outer A4 Frame -->
  <rect x="24" y="46" width="520" height="368" rx="6" fill="#f8fafc" stroke="#1e293b" stroke-width="5"/>
  <rect x="38" y="60" width="492" height="340" rx="2" fill="#ffffff" stroke="#64748b" stroke-width="1.5" stroke-dasharray="6,3"/>
  <text x="284" y="56" font-size="10" text-anchor="middle" fill="#334155" font-weight="bold">IKEA FISKBO A4 Frame (297 × 210 mm) + 38 mm Printed Rear Box (4 Dovetailed Quadrants)</text>

  <!-- Gear Carrier Plate -->
  <rect x="56" y="88" width="290" height="195" rx="6" fill="#f1f5f9" stroke="#334155" stroke-width="2"/>
  <text x="66" y="106" font-size="11" font-weight="bold" fill="#1e293b">GEAR CARRIER PLATE (139.9 × 83.4 mm)</text>

  <!-- G7 Static Jammed -->
  <circle cx="102" cy="146" r="24" fill="#fef2f2" stroke="#991b1b" stroke-width="2" stroke-dasharray="4,2"/>
  <text x="102" y="143" font-size="10" font-weight="bold" text-anchor="middle" fill="#991b1b">G7 20T</text>
  <text x="102" y="155" font-size="8" text-anchor="middle" fill="#991b1b">Jammed + Flesh</text>

  <!-- G1 Driver (28BYJ-48) -->
  <circle cx="160" cy="200" r="22" fill="#e0f2fe" stroke="#0369a1" stroke-width="2.5"/>
  <text x="160" y="197" font-size="10" font-weight="bold" text-anchor="middle" fill="#0369a1">G1 16T</text>
  <text x="160" y="209" font-size="8" text-anchor="middle" fill="#0369a1">28BYJ-48</text>

  <!-- Upper branch G2 -> G3 -->
  <circle cx="222" cy="156" r="27" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>
  <text x="222" y="159" font-size="10" font-weight="bold" text-anchor="middle" fill="#1e293b">G2 24T</text>

  <circle cx="294" cy="156" r="32" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>
  <text x="294" y="153" font-size="10" font-weight="bold" text-anchor="middle" fill="#1e293b">G3 28T</text>
  <text x="294" y="165" font-size="8" text-anchor="middle" fill="#475569">+ Crank Pin</text>

  <!-- Lower branch G4 -> G5 -> G6 -->
  <circle cx="216" cy="236" r="24" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>
  <text x="216" y="239" font-size="10" font-weight="bold" text-anchor="middle" fill="#1e293b">G4 20T</text>

  <circle cx="272" cy="236" r="21" fill="#fffbeb" stroke="#b45309" stroke-width="2" stroke-dasharray="3,2"/>
  <text x="272" y="233" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#b45309">G5 18T*</text>
  <text x="272" y="245" font-size="7.5" text-anchor="middle" fill="#b45309">2 clipped teeth</text>

  <circle cx="322" cy="248" r="22" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>
  <text x="322" y="251" font-size="10" font-weight="bold" text-anchor="middle" fill="#1e293b">G6 22T</text>

  <!-- Pan/Tilt Eye Module -->
  <rect x="378" y="88" width="132" height="128" rx="6" fill="#f8fafc" stroke="#1e293b" stroke-width="2"/>
  <circle cx="444" cy="146" r="34" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>
  <circle cx="444" cy="146" r="16" fill="#cbd5e1" stroke="#334155" stroke-width="1.5"/>
  <circle cx="444" cy="146" r="7" fill="#0f172a"/>
  <text x="444" y="103" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#1e293b">PAN / TILT EYE</text>
  <text x="444" y="196" font-size="8.5" text-anchor="middle" fill="#475569">25 mm Cabochon / Reborn</text>
  <text x="444" y="208" font-size="8.5" text-anchor="middle" fill="#475569">+ Rusted Staples + FS90MG</text>

  <!-- Mini Lung + Bellows -->
  <rect x="378" y="232" width="132" height="148" rx="6" fill="#fef2f2" stroke="#991b1b" stroke-width="2"/>
  <ellipse cx="444" cy="296" rx="44" ry="36" fill="#ffffff" stroke="#991b1b" stroke-width="2"/>
  <text x="444" y="250" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#991b1b">MINI LUNG (Ø52 mm)</text>
  <text x="444" y="294" font-size="9" font-weight="bold" text-anchor="middle" fill="#7f1d1d">PlatSil Gel-00</text>
  <text x="444" y="307" font-size="8.5" text-anchor="middle" fill="#7f1d1d">6-bolt Clamp Ring</text>
  <text x="444" y="352" font-size="8.5" text-anchor="middle" fill="#475569">TPU Bellows OR</text>
  <text x="444" y="365" font-size="8.5" text-anchor="middle" fill="#475569">Foam-Puck Crank Link</text>

  <!-- Crank Link Arrow G3 -> Mini Lung -->
  <path d="M 326 168 L 360 168 L 360 288 L 394 288" fill="none" stroke="#0369a1" stroke-width="2.5" stroke-dasharray="5,3"/>
  <polygon points="396,288 388,283 388,293" fill="#0369a1"/>
  <text x="355" y="226" font-size="8.5" fill="#0369a1" font-weight="bold" transform="rotate(-90 355 226)">Crank Link (20 mm stroke)</text>

  <!-- Adipose Flesh Patch & Blood Callout -->
  <path d="M 60 315 Q 115 292 175 316 Q 230 335 288 318 Q 315 360 265 382 Q 160 392 68 378 Z" fill="#fffbeb" stroke="#b45309" stroke-width="1.8" stroke-dasharray="5,3"/>
  <text x="180" y="344" font-size="10" font-weight="bold" text-anchor="middle" fill="#92400e">Adipose Silicone Flesh Patch (46 × 46 mm)</text>
  <text x="180" y="358" font-size="8.5" text-anchor="middle" fill="#92400e">Test G1 Cure Well + Acetoxy Oil Paint + Gravity Blood Runs</text>
  <text x="180" y="372" font-size="8.5" text-anchor="middle" fill="#475569">Marker Note Test: "STUDY V0"</text>

  <!-- Rear Cavity Electronics Box (Right Callout Panel) -->
  <rect x="564" y="46" width="236" height="368" rx="6" fill="#f8fafc" stroke="#334155" stroke-width="2"/>
  <text x="682" y="68" font-size="12" font-weight="bold" text-anchor="middle" fill="#1e293b">REAR 38 mm BOX WIRING</text>
  <text x="682" y="83" font-size="9.5" text-anchor="middle" fill="#475569">USB 5 V (≥1 A Phone Charger)</text>

  <rect x="584" y="100" width="196" height="58" rx="4" fill="#ffffff" stroke="#0369a1" stroke-width="2"/>
  <text x="682" y="119" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#0369a1">Raspberry Pi Pico 2 WH</text>
  <text x="682" y="134" font-size="8.5" text-anchor="middle" fill="#334155">(or ESP32 / Arduino Nano)</text>
  <text x="682" y="147" font-size="8.5" text-anchor="middle" fill="#475569">VBUS (5 V) + GND common bus</text>

  <rect x="584" y="182" width="196" height="62" rx="4" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>
  <text x="682" y="201" font-size="10" font-weight="bold" text-anchor="middle" fill="#1e293b">ULN2003 Stepper Driver</text>
  <text x="682" y="216" font-size="8.5" text-anchor="middle" fill="#334155">IN1–IN4 ← GP2, GP3, GP4, GP5</text>
  <text x="682" y="231" font-size="8.5" text-anchor="middle" fill="#475569">Drives 28BYJ-48 5 V (G1 16T)</text>

  <rect x="584" y="268" width="196" height="60" rx="4" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>
  <text x="682" y="287" font-size="10" font-weight="bold" text-anchor="middle" fill="#1e293b">Feetech FS90MG Micro Servo</text>
  <text x="682" y="302" font-size="8.5" text-anchor="middle" fill="#334155">PWM ← GP14 (Pan) / GP15 (Tilt)</text>
  <text x="682" y="317" font-size="8.5" text-anchor="middle" fill="#475569">PWM-off quiet hold between moves</text>

  <rect x="584" y="346" width="196" height="54" rx="4" fill="#fffbeb" stroke="#b45309" stroke-width="1.5"/>
  <text x="682" y="364" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#92400e">Peak Load: ~300–500 mA</text>
  <text x="682" y="378" font-size="8.5" text-anchor="middle" fill="#92400e">Use 5 V ≥1 A wall charger.</text>
  <text x="682" y="391" font-size="8.5" text-anchor="middle" fill="#92400e">Add 470 µF cap if MCU resets.</text>

  <!-- Connector arrows -->
  <line x1="682" y1="158" x2="682" y2="182" stroke="#334155" stroke-width="2"/>
  <line x1="682" y1="244" x2="682" y2="268" stroke="#334155" stroke-width="2"/>
</svg>
"""
    write_svg("phase0_study_layout.svg", svg)


def make_wiring_master() -> None:
    svg = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 540" width="840" height="540" font-family="DejaVu Sans, Arial, sans-serif">
  <rect width="840" height="540" fill="#ffffff"/>
  <text x="18" y="24" font-size="14" font-weight="bold" fill="#1a1d21">MASTER ELECTRICAL &amp; POWER ARCHITECTURE (ESP32-S3-DevKitC-1 · Reconciled W20/W23/W25)</text>

  <!-- Row 1: Mains & Safety Entry -->
  <rect x="18" y="38" width="175" height="56" rx="5" fill="#fef2f2" stroke="#991b1b" stroke-width="2"/>
  <text x="105" y="56" font-size="10" font-weight="bold" text-anchor="middle" fill="#991b1b">AU Wall GPO (230–240 V AC)</text>
  <text x="105" y="70" font-size="8.5" text-anchor="middle" fill="#7f1d1d">Mean Well GST60A12-P1M</text>
  <text x="105" y="83" font-size="8.5" text-anchor="middle" fill="#7f1d1d">12 V 5 A (60 W) · Verify RCM</text>

  <line x1="193" y1="66" x2="225" y2="66" stroke="#991b1b" stroke-width="2.5"/>
  <polygon points="227,66 219,61 219,71" fill="#991b1b"/>

  <rect x="228" y="38" width="286" height="56" rx="5" fill="#fffbeb" stroke="#b45309" stroke-width="2"/>
  <text x="371" y="55" font-size="10" font-weight="bold" text-anchor="middle" fill="#92400e">Frame Entry (Bottom-Right Side Wall)</text>
  <text x="371" y="70" font-size="9" text-anchor="middle" fill="#78350f">[DC Jack] → [5 A Blade Fuse] → [16 A Rocker Switch]</text>
  <text x="371" y="84" font-size="8.5" text-anchor="middle" fill="#92400e">ONE PHYSICAL OFF SWITCH · 18 AWG Red/Black</text>

  <line x1="514" y1="66" x2="548" y2="66" stroke="#1e293b" stroke-width="2.5"/>
  <polygon points="550,66 542,61 542,71" fill="#1e293b"/>

  <rect x="552" y="38" width="270" height="56" rx="5" fill="#f1f5f9" stroke="#1e293b" stroke-width="2"/>
  <text x="687" y="57" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#1e293b">WAGO 221-415 STAR BUS</text>
  <text x="687" y="72" font-size="9" text-anchor="middle" fill="#334155">12 V+ Bus &amp; Common GND Star Point</text>
  <text x="687" y="85" font-size="8" text-anchor="middle" fill="#475569">All grounds meet here · zero ground loops</text>

  <!-- Row 2: Three XL4015 Buck Converters + 12V Direct -->
  <line x1="687" y1="94" x2="687" y2="112" stroke="#1e293b" stroke-width="2"/>
  <line x1="110" y1="112" x2="735" y2="112" stroke="#1e293b" stroke-width="2"/>
  <line x1="110" y1="112" x2="110" y2="128" stroke="#1e293b" stroke-width="2"/>
  <line x1="315" y1="112" x2="315" y2="128" stroke="#1e293b" stroke-width="2"/>
  <line x1="520" y1="112" x2="520" y2="128" stroke="#1e293b" stroke-width="2"/>
  <line x1="735" y1="112" x2="735" y2="128" stroke="#1e293b" stroke-width="2"/>

  <!-- Buck A -->
  <rect x="18" y="128" width="184" height="72" rx="5" fill="#f8fafc" stroke="#0369a1" stroke-width="2"/>
  <text x="110" y="145" font-size="10" font-weight="bold" text-anchor="middle" fill="#0369a1">BUCK A: XL4015 → 5.50 V</text>
  <text x="110" y="160" font-size="8.5" text-anchor="middle" fill="#334155">Eye Servos Bank A (Ch 0–8)</text>
  <text x="110" y="174" font-size="8.5" text-anchor="middle" fill="#334155">via P-MOSFET (GPIO 47)</text>
  <text x="110" y="188" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#0369a1">+ 2200 µF ≥10 V Cap</text>

  <!-- Buck B -->
  <rect x="223" y="128" width="184" height="72" rx="5" fill="#f8fafc" stroke="#0369a1" stroke-width="2"/>
  <text x="315" y="145" font-size="10" font-weight="bold" text-anchor="middle" fill="#0369a1">BUCK B: XL4015 → 6.00 V</text>
  <text x="315" y="160" font-size="8.5" text-anchor="middle" fill="#334155">Utility Servos Bank B (Ch 9–12)</text>
  <text x="315" y="174" font-size="8.5" text-anchor="middle" fill="#334155">via P-MOSFET (GPIO 47)</text>
  <text x="315" y="188" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#0369a1">+ 2200 µF ≥10 V Cap</text>

  <!-- Buck C -->
  <rect x="428" y="128" width="184" height="72" rx="5" fill="#f0fdf4" stroke="#15803d" stroke-width="2"/>
  <text x="520" y="145" font-size="10" font-weight="bold" text-anchor="middle" fill="#15803d">BUCK C: XL4015 → 5.10 V</text>
  <text x="520" y="160" font-size="8.5" text-anchor="middle" fill="#166534">ESP32-S3 5V (via 1N5819 diode)</text>
  <text x="520" y="174" font-size="8.5" text-anchor="middle" fill="#166534">+ HLK-LD2450 Radar (5 V)</text>
  <text x="520" y="188" font-size="8.5" text-anchor="middle" fill="#166534">+ 4× 28BYJ-48 Steppers (Opt B)</text>

  <!-- Direct 12V Motors -->
  <rect x="633" y="128" width="189" height="72" rx="5" fill="#fef2f2" stroke="#991b1b" stroke-width="2"/>
  <text x="727" y="145" font-size="10" font-weight="bold" text-anchor="middle" fill="#991b1b">DIRECT 12 V (VM Rail)</text>
  <text x="727" y="160" font-size="8.5" text-anchor="middle" fill="#7f1d1d">TB6612FNG Motor Drivers</text>
  <text x="727" y="174" font-size="8.5" text-anchor="middle" fill="#7f1d1d">Lung Crank + Kamoer Pump</text>
  <text x="727" y="188" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#991b1b">+ 470 µF Cap at VM</text>

  <!-- Row 3: PCA9685 + ESP32-S3 + Drivers -->
  <!-- PCA9685 -->
  <rect x="18" y="232" width="389" height="126" rx="6" fill="#ffffff" stroke="#1e293b" stroke-width="2"/>
  <text x="212" y="251" font-size="11" font-weight="bold" text-anchor="middle" fill="#1e293b">PCA9685 16-Ch Servo Driver (I2C 0x40, 50 Hz)</text>
  <text x="212" y="267" font-size="7.6" text-anchor="middle" fill="#991b1b" font-weight="bold">CRITICAL: Logic VCC ← ESP32 3V3 ONLY (NEVER 5 V!) · OE ← GPIO 21</text>
  <rect x="30" y="278" width="176" height="68" rx="4" fill="#f8fafc" stroke="#0369a1" stroke-width="1.2"/>
  <text x="118" y="294" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#0369a1">Bank A (5.5 V) — Eyes</text>
  <text x="38" y="309" font-size="8.2" fill="#334155">Ch 0–2: Dominant Pan/Tilt/Lids</text>
  <text x="38" y="321" font-size="8.2" fill="#334155">Ch 3–6: REV4 + Crossed Pan/Tilt</text>
  <text x="38" y="333" font-size="8.2" fill="#334155">Ch 7: Trapped* · Ch 8: Hidden</text>

  <rect x="218" y="278" width="177" height="68" rx="4" fill="#f8fafc" stroke="#0369a1" stroke-width="1.2"/>
  <text x="306" y="294" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#0369a1">Bank B (6.0 V) — Utility</text>
  <text x="226" y="309" font-size="8.2" fill="#334155">Ch 10: Ribcage + Takeover Cam</text>
  <text x="226" y="321" font-size="8.2" fill="#334155">Ch 11: Throat Strain Cam (B07)</text>
  <text x="226" y="333" font-size="8.2" fill="#334155">Ch 9, 12–15: Spare / Future</text>

  <!-- Arrows from Buck A (to PCA9685 V+ Bank A) and Buck B (DIRECT to Bank B servo red wires, isolated!) -->
  <line x1="110" y1="200" x2="110" y2="232" stroke="#0369a1" stroke-width="2"/>
  <line x1="315" y1="200" x2="315" y2="278" stroke="#b45309" stroke-width="2" stroke-dasharray="4,2"/>
  <text x="315" y="218" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#92400e">Switched Wago V+ (GPIO 47 · isolated from Bank A)</text>

  <!-- ESP32-S3-DevKitC-1 -->
  <rect x="434" y="232" width="388" height="160" rx="6" fill="#f0fdf4" stroke="#15803d" stroke-width="2.5"/>
  <text x="628" y="252" font-size="11.5" font-weight="bold" text-anchor="middle" fill="#14532d">ESP32-S3-DevKitC-1 (Primary MCU · 3.3 V Logic)</text>
  <text x="446" y="272" font-size="8.8" fill="#1e293b">• I2C (400 kHz): SDA = GPIO 8, SCL = GPIO 9 → PCA9685 (+ opt. MCP23017 0x20)</text>
  <text x="446" y="288" font-size="8.8" fill="#1e293b">• Radar UART2 (256000 8N1): TX = GPIO 17 → LD2450 RX | RX = GPIO 18 ← TX</text>
  <text x="446" y="304" font-size="8.8" fill="#1e293b">• Motors (20 kHz LEDC): PWM = GPIO 10–14 | DIR = GPIO 38–42 | STBY = GPIO 15</text>
  <text x="446" y="320" font-size="8.8" fill="#1e293b">• Servo Safety: OE = GPIO 21 (10 kΩ pull-up) | P-MOSFET Kill = GPIO 47</text>
  <text x="446" y="336" font-size="8.8" fill="#1e293b">• ADC Monitors: GPIO 4 (12 V div) | GPIO 5 (6 V div) | GPIO 6 (Drip-Tray Leak)</text>
  <text x="446" y="352" font-size="8.8" fill="#1e293b">• Discrete I/O: GPIO 7 (Reveal Endstop) | GPIO 16 (Heart Pulse) | GPIO 2 (Test Btn)</text>
  <text x="446" y="370" font-size="8.2" font-weight="bold" fill="#991b1b">Avoid GPIO 0, 3, 19–20 (USB), 26–37 (Flash/PSRAM), 43–46, 48!</text>

  <!-- I2C bus line -->
  <line x1="407" y1="295" x2="434" y2="295" stroke="#15803d" stroke-width="2.5"/>
  <!-- Buck C to ESP32 -->
  <line x1="520" y1="200" x2="520" y2="232" stroke="#15803d" stroke-width="2"/>

  <!-- Row 4: Sensors & Motors -->
  <rect x="18" y="382" width="188" height="136" rx="5" fill="#f8fafc" stroke="#334155" stroke-width="1.8"/>
  <text x="112" y="400" font-size="10" font-weight="bold" text-anchor="middle" fill="#1e293b">HLK-LD2450 mmWave</text>
  <text x="112" y="415" font-size="8.5" text-anchor="middle" fill="#334155">Mounted Rear (457, 580)</text>
  <text x="112" y="430" font-size="8.5" text-anchor="middle" fill="#334155">5 V from Buck C · 3.3 V UART</text>
  <text x="112" y="445" font-size="8.5" text-anchor="middle" fill="#334155">Foil-shield rear of module</text>
  <text x="112" y="462" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#991b1b">Ø70 mm Front Keep-Out:</text>
  <text x="112" y="476" font-size="8.2" text-anchor="middle" fill="#991b1b">NO metal, graphite, blood,</text>
  <text x="112" y="489" font-size="8.2" text-anchor="middle" fill="#991b1b">or silicone in front!</text>

  <rect x="220" y="382" width="187" height="136" rx="5" fill="#fffbeb" stroke="#b45309" stroke-width="1.8"/>
  <text x="313" y="400" font-size="10" font-weight="bold" text-anchor="middle" fill="#92400e">WET / DRY SEPARATION</text>
  <text x="313" y="418" font-size="8.5" text-anchor="middle" fill="#78350f">UPPER-RIGHT (Dry Bay):</text>
  <text x="313" y="431" font-size="8.2" text-anchor="middle" fill="#334155">Logic Tray (760, 195)</text>
  <text x="313" y="444" font-size="8.2" text-anchor="middle" fill="#334155">Power Tray (585, 195)</text>
  <text x="313" y="464" font-size="8.5" text-anchor="middle" fill="#991b1b" font-weight="bold">LOWER-LEFT (Wet Bay):</text>
  <text x="313" y="477" font-size="8.2" text-anchor="middle" fill="#334155">Kamoer Pump (150, 460)</text>
  <text x="313" y="490" font-size="8.2" text-anchor="middle" fill="#334155">+ 27 mm Drip Tray + Leak Sensor</text>
  <text x="313" y="505" font-size="8" text-anchor="middle" fill="#475569">&gt;400 mm physical separation!</text>

  <rect x="434" y="410" width="388" height="108" rx="5" fill="#ffffff" stroke="#991b1b" stroke-width="1.8"/>
  <text x="628" y="428" font-size="10" font-weight="bold" text-anchor="middle" fill="#991b1b">MOTOR DRIVERS (Reconciled W23 Architecture)</text>
  <text x="446" y="446" font-size="8.5" fill="#1e293b">• TB6612 #1 Ch A → 12 V Lung Crank Gearmotor (384.85, 280.0)</text>
  <text x="446" y="461" font-size="8.5" fill="#1e293b">• TB6612 #1 Ch B → 12 V Kamoer Peristaltic Pump (150.0, 460.0)</text>
  <text x="446" y="476" font-size="8.5" fill="#1e293b">• 4× 28BYJ-48 5 V Steppers (M1–M4 Gears) → 4× ULN2003 via MCP23017 (0x20)</text>
  <text x="446" y="492" font-size="8.2" fill="#475569">  (Alt Option A: 3× TB6612FNG for 5 DC motors + 1 spare · Shared STBY = GPIO 15 + 10 kΩ pull-down)</text>
  <text x="446" y="508" font-size="8.2" font-weight="bold" fill="#0369a1">Total Managed Peak Power: 36.1 W (40% headroom under 60 W PSU)</text>

  <line x1="628" y1="392" x2="628" y2="410" stroke="#991b1b" stroke-width="2"/>
</svg>
"""
    write_svg("wiring_master.svg", svg)


def make_plumbing_series_loop() -> None:
    svg = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 460" width="840" height="460" font-family="DejaVu Sans, Arial, sans-serif">
  <rect width="840" height="460" fill="#ffffff"/>
  <text x="18" y="24" font-size="14" font-weight="bold" fill="#1a1d21">CLOSED-LOOP SERIES PLUMBING SCHEMATIC (12 mm Acrylic Mains + 4 mm Silicone Vessels)</text>

  <!-- FRONT ZONE -->
  <rect x="18" y="38" width="804" height="252" rx="6" fill="#f8fafc" stroke="#334155" stroke-width="1.8"/>
  <text x="30" y="56" font-size="10.5" font-weight="bold" fill="#1e293b">FRONT FACE (Pipe Highway at Y=365 Supply / Y=391 Return · Pure Series Flow)</text>

  <!-- Fill/Bleed High Point -->
  <rect x="120" y="68" width="142" height="32" rx="4" fill="#fffbeb" stroke="#b45309" stroke-width="1.5"/>
  <text x="191" y="82" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#92400e">05_fill_bleed_body</text>
  <text x="191" y="94" font-size="7.8" text-anchor="middle" fill="#92400e">High Point (190, 145)</text>

  <!-- Heart & Pulse Bulb #1 -->
  <ellipse cx="191" cy="134" rx="44" ry="20" fill="#fef2f2" stroke="#991b1b" stroke-width="2"/>
  <text x="191" y="138" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#991b1b">HEART (190,240)</text>
  <line x1="191" y1="100" x2="191" y2="114" stroke="#dc2626" stroke-width="2.5"/>

  <rect x="256" y="120" width="128" height="30" rx="12" fill="#fee2e2" stroke="#dc2626" stroke-width="2"/>
  <text x="320" y="134" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#991b1b">Pulse Chamber #1</text>
  <text x="320" y="145" font-size="7.5" text-anchor="middle" fill="#991b1b">(215, 342) · 00-30 Dome</text>
  <line x1="235" y1="134" x2="256" y2="134" stroke="#dc2626" stroke-width="2.5"/>
  <line x1="320" y1="150" x2="320" y2="174" stroke="#dc2626" stroke-width="2.5"/>

  <!-- Throat Valve (DEAD-END PROP!) -->
  <rect x="612" y="68" width="196" height="62" rx="4" fill="#fffbeb" stroke="#b45309" stroke-width="1.8" stroke-dasharray="4,2"/>
  <text x="710" y="84" font-size="9" font-weight="bold" text-anchor="middle" fill="#92400e">THROAT VALVE (715, 290)</text>
  <text x="710" y="97" font-size="8.2" text-anchor="middle" fill="#78350f">03_valve (TPU Diaphragm) — CLOSED</text>
  <text x="710" y="110" font-size="8" font-weight="bold" text-anchor="middle" fill="#991b1b">DEAD-END DECORATIVE STUB ONLY!</text>
  <text x="710" y="122" font-size="7.8" text-anchor="middle" fill="#78350f">Never block live pump series path.</text>
  <line x1="650" y1="130" x2="650" y2="174" stroke="#991b1b" stroke-width="2" stroke-dasharray="3,2"/>

  <!-- SUPPLY MAIN (Bright Red) -->
  <line x1="80" y1="176" x2="736" y2="176" stroke="#dc2626" stroke-width="7" stroke-linecap="round"/>
  <text x="415" y="168" font-size="9" font-weight="bold" text-anchor="middle" fill="#dc2626">SUPPLY MAIN — 12 mm OD Clear Acrylic (Y = 365) — Bright Red T1000 →</text>

  <!-- Detour 1: Lung Small -->
  <rect x="330" y="166" width="54" height="20" rx="3" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>
  <text x="357" y="179" font-size="7.5" font-weight="bold" text-anchor="middle">Detour 1</text>
  <path d="M 346 186 L 346 218 L 368 218 L 368 186" fill="none" stroke="#dc2626" stroke-width="2.5"/>
  <rect x="310" y="216" width="96" height="26" rx="4" fill="#fef2f2" stroke="#991b1b" stroke-width="1.5"/>
  <text x="358" y="232" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#991b1b">Lung Small (400,470)</text>

  <!-- Detour 2: Pulse #2 + Lung Big -->
  <rect x="502" y="166" width="54" height="20" rx="3" fill="#ffffff" stroke="#1e293b" stroke-width="1.5"/>
  <text x="529" y="179" font-size="7.5" font-weight="bold" text-anchor="middle">Detour 2</text>
  <path d="M 518 186 L 518 218 L 540 218 L 540 186" fill="none" stroke="#dc2626" stroke-width="2.5"/>
  <rect x="462" y="216" width="136" height="26" rx="4" fill="#fee2e2" stroke="#991b1b" stroke-width="1.5"/>
  <text x="530" y="232" font-size="7.4" font-weight="bold" text-anchor="middle" fill="#991b1b">Pulse #2 (585,480) → Lung Big</text>

  <!-- Right-end Anti-Kink Return Guide -->
  <path d="M 736 176 C 782 176, 782 204, 736 204" fill="none" stroke="#7f1d1d" stroke-width="5"/>
  <rect x="748" y="152" width="68" height="72" rx="4" fill="#ffffff" stroke="#334155" stroke-width="1.2" stroke-dasharray="3,2"/>
  <text x="782" y="182" font-size="7.8" font-weight="bold" text-anchor="middle" fill="#1e293b">Anti-Kink</text>
  <text x="782" y="194" font-size="7.5" text-anchor="middle" fill="#475569">R = 24 mm</text>
  <text x="782" y="206" font-size="7.5" text-anchor="middle" fill="#475569">(875, 378)</text>

  <!-- RETURN MAIN (Darker Red) -->
  <line x1="80" y1="204" x2="736" y2="204" stroke="#7f1d1d" stroke-width="7" stroke-linecap="round"/>
  <text x="200" y="220" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#7f1d1d">← RETURN MAIN (Y = 391) — Darker Tinted</text>

  <!-- Drip Gutter + Tell-Tale Sump -->
  <line x1="210" y1="264" x2="680" y2="256" stroke="#475569" stroke-width="4"/>
  <text x="460" y="274" font-size="8.5" text-anchor="middle" fill="#334155">4× 06_drip_gutter_segment (X=160..760, sloped 1.8° left → clears Crossed-Out Eye)</text>
  <rect x="95" y="250" width="118" height="32" rx="4" fill="#ffffff" stroke="#0369a1" stroke-width="1.8"/>
  <text x="154" y="264" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#0369a1">06_drip_sump_window</text>
  <text x="154" y="276" font-size="7.5" text-anchor="middle" fill="#334155">(185, 480) WHITE SPONGE</text>

  <!-- Bulkhead pass-throughs -->
  <line x1="80" y1="204" x2="80" y2="338" stroke="#7f1d1d" stroke-width="3"/>
  <line x1="108" y1="176" x2="108" y2="338" stroke="#dc2626" stroke-width="3"/>
  <rect x="52" y="294" width="84" height="22" rx="3" fill="#e2e8f0" stroke="#334155" stroke-width="1.5"/>
  <text x="94" y="308" font-size="8" font-weight="bold" text-anchor="middle" fill="#1e293b">2× Bulkheads</text>

  <!-- W29 DIVE-BEHIND POINTS -->
  <rect x="92" y="168" width="59" height="44" fill="#64748b" fill-opacity="0.35" stroke="#334155" stroke-width="1" stroke-dasharray="3,2"/>
  <circle cx="121" cy="193" r="6" fill="#334155"/><text x="121" y="196" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#ffffff">D1</text>
  <rect x="213" y="168" width="51" height="44" fill="#64748b" fill-opacity="0.35" stroke="#334155" stroke-width="1" stroke-dasharray="3,2"/>
  <circle cx="238" cy="193" r="6" fill="#334155"/><text x="238" y="196" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#ffffff">D2</text>
  <rect x="473" y="168" width="64" height="44" fill="#64748b" fill-opacity="0.35" stroke="#334155" stroke-width="1" stroke-dasharray="3,2"/>
  <circle cx="505" cy="193" r="6" fill="#334155"/><text x="505" y="196" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#ffffff">D3</text>
  <rect x="660" y="168" width="50" height="44" fill="#64748b" fill-opacity="0.35" stroke="#334155" stroke-width="1" stroke-dasharray="3,2"/>
  <circle cx="685" cy="193" r="6" fill="#334155"/><text x="685" y="196" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#ffffff">D4</text>
  <text x="420" y="287" font-size="8" font-weight="bold" text-anchor="middle" fill="#334155">Grey bands D1–D4 = both mains dive BEHIND CP-1 · Flesh P-d · CP-2 · CP-3 (W29) — joints stay reachable</text>
  <!-- W29 CAPILLARY WEB -->
  <rect x="396" y="60" width="208" height="62" rx="4" fill="#fff1f2" stroke="#9f1239" stroke-width="1.4"/>
  <text x="500" y="75" font-size="8.6" font-weight="bold" text-anchor="middle" fill="#9f1239">4 mm CAPILLARY WEB CAP-1..4 (W29)</text>
  <path d="M 404 88 C 440 80, 470 98, 500 88 S 560 80, 596 90" fill="none" stroke="#be123c" stroke-width="1.6" stroke-dasharray="5,2"/>
  <rect x="440" y="84" width="6" height="8" fill="#111827"/><rect x="520" y="83" width="6" height="8" fill="#111827"/>
  <polygon points="476,84 486,92 476,100" fill="#f59e0b" stroke="#92400e"/>
  <text x="500" y="106" font-size="7.4" text-anchor="middle" fill="#881337">SEALED static fill · P-clips every 80–120 mm</text>
  <text x="500" y="117" font-size="7.4" font-weight="bold" text-anchor="middle" fill="#92400e">▶ needle valve on CAP-4 only</text>

  <!-- REAR WET BAY -->
  <rect x="18" y="324" width="804" height="122" rx="6" fill="#fef2f2" stroke="#991b1b" stroke-width="1.8"/>
  <text x="30" y="342" font-size="10.5" font-weight="bold" fill="#991b1b">REAR SERVICE CAVITY — LOWER-LEFT WET BAY (150, 460) · Strictly Below Dry Electronics!</text>

  <rect x="54" y="356" width="176" height="58" rx="5" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>
  <text x="142" y="374" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#1e293b">05_reservoir_body (42 mL)</text>
  <text x="142" y="388" font-size="8.2" text-anchor="middle" fill="#334155">Header / Bubble Trap (Return Side)</text>
  <text x="142" y="402" font-size="8" text-anchor="middle" fill="#0369a1">Fill 75% (~10 mL air cushion)</text>

  <line x1="230" y1="385" x2="262" y2="385" stroke="#7f1d1d" stroke-width="2.5"/>
  <polygon points="264,385 256,380 256,390" fill="#7f1d1d"/>

  <rect x="266" y="356" width="142" height="58" rx="5" fill="#ffffff" stroke="#1e293b" stroke-width="1.8"/>
  <text x="337" y="374" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#1e293b">05_drain_body</text>
  <text x="337" y="388" font-size="8.2" text-anchor="middle" fill="#334155">Low-Point Drain Tee</text>
  <text x="337" y="402" font-size="8" text-anchor="middle" fill="#475569">Tethered Cap + Barb</text>

  <line x1="408" y1="385" x2="440" y2="385" stroke="#7f1d1d" stroke-width="2.5"/>
  <polygon points="442,385 434,380 434,390" fill="#7f1d1d"/>

  <rect x="444" y="356" width="210" height="58" rx="5" fill="#ffffff" stroke="#991b1b" stroke-width="2"/>
  <text x="549" y="374" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#991b1b">Kamoer KPHM100 12 V Pump</text>
  <text x="549" y="388" font-size="8.2" text-anchor="middle" fill="#334155">04_pump_cradle on 4× TPU Grommets</text>
  <text x="549" y="402" font-size="8" text-anchor="middle" fill="#7f1d1d">06_pump_drip_tray (27 mm) + Leak Strip</text>

  <rect x="670" y="356" width="138" height="58" rx="5" fill="#fffbeb" stroke="#b45309" stroke-width="1.5"/>
  <text x="739" y="373" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#92400e">MANDATORY GATE</text>
  <text x="739" y="387" font-size="8" text-anchor="middle" fill="#78350f">24 h Dyed Water Test</text>
  <text x="739" y="399" font-size="8" text-anchor="middle" fill="#78350f">+ 0.3 bar Syringe Test</text>
  <text x="739" y="411" font-size="8" text-anchor="middle" fill="#78350f">BEFORE T1000 Red!</text>

  <!-- Return line from pump back to Supply Bulkhead -->
  <path d="M 549 414 L 549 434 L 108 434 L 108 338" fill="none" stroke="#dc2626" stroke-width="2.5"/>
  <text x="330" y="430" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#dc2626">← Pump Outlet → Supply Bulkhead (Pulsatile Flow)</text>
</svg>
"""
    write_svg("plumbing_series_loop.svg", svg)


def make_organ_casting_steps() -> None:
    svg = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 240" width="840" height="240" font-family="DejaVu Sans, Arial, sans-serif">
  <rect width="840" height="240" fill="#ffffff"/>
  <text x="16" y="22" font-size="13.5" font-weight="bold" fill="#1a1d21">SILICONE ORGAN CASTING WORKFLOW (Ecoflex 00-30 · Degassing-Free Beginner Method)</text>

  <!-- Step 1 -->
  <rect x="16" y="36" width="194" height="190" rx="6" fill="#f8fafc" stroke="#334155" stroke-width="1.8"/>
  <rect x="16" y="36" width="194" height="26" rx="6" fill="#1e293b"/>
  <text x="113" y="53" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#ffffff">1. SMOOTH + GATE G1</text>
  <rect x="44" y="76" width="138" height="44" rx="4" fill="#ffffff" stroke="#64748b" stroke-width="1.5"/>
  <path d="M 54 108 Q 113 80 172 108" fill="#e2e8f0" stroke="#334155" stroke-width="1.8"/>
  <circle cx="164" cy="90" r="8" fill="#fef3c7" stroke="#b45309" stroke-width="1.5"/>
  <text x="113" y="138" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#1e293b">Hero Moulds MUST Be Smooth!</text>
  <text x="26" y="154" font-size="8.2" fill="#334155">• Primer-filler + wet-sand 400→600</text>
  <text x="26" y="168" font-size="8.2" fill="#334155">• Seal 2–3× Ultra Matt Clear (24 h)</text>
  <text x="26" y="182" font-size="8.2" fill="#334155">• Release: 1:3 Vaseline/turps thin</text>
  <text x="26" y="198" font-size="8.2" font-weight="bold" fill="#991b1b">• G1: 10 g scrap test (4 h tack-free)</text>
  <text x="26" y="214" font-size="8.0" fill="#991b1b">  NO latex gloves! Nitrile ONLY.</text>

  <!-- Arrow 1->2 -->
  <polygon points="222,130 212,123 212,137" fill="#334155"/>

  <!-- Step 2 -->
  <rect x="226" y="36" width="194" height="190" rx="6" fill="#f8fafc" stroke="#334155" stroke-width="1.8"/>
  <rect x="226" y="36" width="194" height="26" rx="6" fill="#0369a1"/>
  <text x="323" y="53" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#ffffff">2. MIX &amp; THIN-STREAM</text>
  <!-- Two cups pouring -->
  <polygon points="256,82 288,82 282,116 262,116" fill="#ffffff" stroke="#0369a1" stroke-width="1.5"/>
  <text x="272" y="103" font-size="9" font-weight="bold" text-anchor="middle" fill="#0369a1">1A</text>
  <polygon points="300,82 332,82 326,116 306,116" fill="#fef2f2" stroke="#991b1b" stroke-width="1.5"/>
  <text x="316" y="103" font-size="9" font-weight="bold" text-anchor="middle" fill="#991b1b">1B+Pig</text>
  <line x1="340" y1="98" x2="362" y2="98" stroke="#334155" stroke-width="1.5"/>
  <path d="M 374 78 L 374 114" stroke="#dc2626" stroke-width="2" stroke-dasharray="2,1"/>
  <text x="386" y="99" font-size="7.5" fill="#475569">25 cm</text>
  <text x="323" y="138" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#1e293b">1A : 1B · Pot Life 45 min</text>
  <text x="236" y="154" font-size="8.2" fill="#334155">• Tint Part B (&lt;2% silicone pigment)</text>
  <text x="236" y="168" font-size="8.2" fill="#334155">• Stir 3 min → Box-pour → Stir 1 min</text>
  <text x="236" y="182" font-size="8.2" fill="#334155">• Brush 0.5 mm print coat (10 min)</text>
  <text x="236" y="198" font-size="8.2" fill="#334155">• Thin-stream pour from 20–30 cm</text>
  <text x="236" y="214" font-size="8.0" fill="#475569">• Hollow lungs: 2.0 mm (3–4 coats)</text>

  <!-- Arrow 2->3 -->
  <polygon points="432,130 422,123 422,137" fill="#334155"/>

  <!-- Step 3 -->
  <rect x="436" y="36" width="194" height="190" rx="6" fill="#f8fafc" stroke="#334155" stroke-width="1.8"/>
  <rect x="436" y="36" width="194" height="26" rx="6" fill="#b45309"/>
  <text x="533" y="53" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#ffffff">3. DEMOULD &amp; DEGREASE</text>
  <ellipse cx="533" cy="98" rx="46" ry="20" fill="#fee2e2" stroke="#991b1b" stroke-width="1.8"/>
  <text x="533" y="102" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#991b1b">Lung / Heart Shell</text>
  <text x="533" y="138" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#1e293b">Cure 4 h Min (Overnight Best)</text>
  <text x="446" y="154" font-size="8.2" fill="#334155">• Peel slowly at low angle (soapy H₂O)</text>
  <text x="446" y="168" font-size="8.2" fill="#334155">• Trim flash with curved nail scissors</text>
  <text x="446" y="182" font-size="8.2" font-weight="bold" fill="#991b1b">• NON-NEGOTIABLE: Scrub release</text>
  <text x="446" y="196" font-size="8.2" font-weight="bold" fill="#991b1b">  off with turps or 99% IPA! Dry 1 h.</text>
  <text x="446" y="214" font-size="8.0" fill="#0369a1">• G2: Syringe test = 15 mm rise</text>

  <!-- Arrow 3->4 -->
  <polygon points="642,130 632,123 632,137" fill="#334155"/>

  <!-- Step 4 -->
  <rect x="646" y="36" width="178" height="190" rx="6" fill="#f8fafc" stroke="#334155" stroke-width="1.8"/>
  <rect x="646" y="36" width="178" height="26" rx="6" fill="#991b1b"/>
  <text x="735" y="53" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#ffffff">4. PAINT &amp; ANTI-DUST</text>
  <rect x="676" y="76" width="118" height="44" rx="4" fill="#fffbeb" stroke="#b45309" stroke-width="1.5"/>
  <text x="735" y="94" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#92400e">Acetoxy + Turps 1:1</text>
  <text x="735" y="109" font-size="8" text-anchor="middle" fill="#78350f">+ PV19 / PBr7 Oil Paint</text>
  <text x="735" y="138" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#1e293b">Stop Brisbane Lint Pickup!</text>
  <text x="656" y="154" font-size="8.2" fill="#334155">• Stipple 3–6 thin layers (24 h)</text>
  <text x="656" y="168" font-size="8.2" fill="#334155">• G4: Stretch test 50% ×20</text>
  <text x="656" y="182" font-size="8.2" font-weight="bold" fill="#1e293b">• Matte-powder ALL broad faces</text>
  <text x="656" y="196" font-size="8.2" fill="#334155">  (matting powder or cornflour)</text>
  <text x="656" y="214" font-size="8.0" fill="#991b1b">• Wet gloss ONLY in crevices!</text>
</svg>
"""
    write_svg("organ_casting_steps.svg", svg)


def make_focal_blood_and_marks_map() -> None:
    # Board 914 x 610 scaled 0.72 -> 658 x 439 inside 840 x 490 canvas
    sx, sy = 0.68, 0.68
    ox, oy = 24, 46
    def bx(x: float) -> float: return ox + x * sx
    def by(y: float) -> float: return oy + y * sy

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 480" width="840" height="480" font-family="DejaVu Sans, Arial, sans-serif">
  <rect width="840" height="480" fill="#ffffff"/>
  <text x="20" y="24" font-size="13.5" font-weight="bold" fill="#1a1d21">W26 / R2 RESTRAINT MAP — 5 FOCAL BLOOD ZONES, 4 CLINICAL MARKS &amp; RADAR KEEP-OUT</text>
  <text x="20" y="39" font-size="9.2" fill="#475569">Board 914 × 610 mm (Y-down, floor-ward = ↓). Blood cut ~65%: use B4 Machine Oil, Rust &amp; Amber Serous Seepage everywhere else!</text>

  <!-- Main Board -->
  <rect x="{ox}" y="{oy}" width="{914*sx:.1f}" height="{610*sy:.1f}" fill="#f8fafc" stroke="#1e293b" stroke-width="3"/>

  <!-- Pipe Highway reference -->
  <line x1="{bx(70):.1f}" y1="{by(365):.1f}" x2="{bx(865):.1f}" y2="{by(365):.1f}" stroke="#cbd5e1" stroke-width="4"/>
  <line x1="{bx(70):.1f}" y1="{by(391):.1f}" x2="{bx(865):.1f}" y2="{by(391):.1f}" stroke="#cbd5e1" stroke-width="4"/>
  <text x="{bx(460):.1f}" y="{by(382):.1f}" font-size="8" text-anchor="middle" fill="#64748b">PIPE HIGHWAY (NO PAINT / NO SOLVENT ON ACRYLIC!)</text>

  <!-- Zero-blood Eyes -->
  <circle cx="{bx(370):.1f}" cy="{by(140):.1f}" r="18" fill="#ffffff" stroke="#0369a1" stroke-width="2"/>
  <text x="{bx(370):.1f}" y="{by(143):.1f}" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#0369a1">DOM EYE</text>
  <text x="{bx(370):.1f}" y="{by(168):.1f}" font-size="7" text-anchor="middle" fill="#0369a1">ZERO BLOOD</text>

  <circle cx="{bx(440):.1f}" cy="{by(330):.1f}" r="15" fill="#e2e8f0" stroke="#334155" stroke-width="1.5"/>
  <text x="{bx(440):.1f}" y="{by(333):.1f}" font-size="7" font-weight="bold" text-anchor="middle" fill="#1e293b">HIDDEN</text>

  <circle cx="{bx(795):.1f}" cy="{by(330):.1f}" r="17" fill="#ffffff" stroke="#334155" stroke-width="1.8"/>
  <text x="{bx(795):.1f}" y="{by(333):.1f}" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#1e293b">REV4</text>

  <!-- Lungs (amber serous / oil, no heavy blood) -->
  <ellipse cx="{bx(400):.1f}" cy="{by(470):.1f}" rx="28" ry="20" fill="#fffbeb" stroke="#b45309" stroke-width="1.5" stroke-dasharray="3,2"/>
  <text x="{bx(400):.1f}" y="{by(473):.1f}" font-size="7.5" text-anchor="middle" fill="#92400e">Small Lung</text>
  <ellipse cx="{bx(710):.1f}" cy="{by(440):.1f}" rx="34" ry="24" fill="#fffbeb" stroke="#b45309" stroke-width="1.5" stroke-dasharray="3,2"/>
  <text x="{bx(710):.1f}" y="{by(443):.1f}" font-size="7.5" text-anchor="middle" fill="#92400e">Big Lung</text>

  <!-- 5 SURGICAL FOCAL BLOOD ZONES -->
  <!-- BL-1 STATIC_01 -->
  <circle cx="{bx(255):.1f}" cy="{by(395):.1f}" r="20" fill="#fee2e2" stroke="#dc2626" stroke-width="2.5"/>
  <text x="{bx(255):.1f}" y="{by(393):.1f}" font-size="8" font-weight="bold" text-anchor="middle" fill="#991b1b">BL-1</text>
  <text x="{bx(255):.1f}" y="{by(404):.1f}" font-size="6.8" text-anchor="middle" fill="#991b1b">WET #1</text>

  <!-- BL-2 STATIC_02 -->
  <circle cx="{bx(664):.1f}" cy="{by(234):.1f}" r="20" fill="#fee2e2" stroke="#dc2626" stroke-width="2.5"/>
  <text x="{bx(664):.1f}" y="{by(232):.1f}" font-size="8" font-weight="bold" text-anchor="middle" fill="#991b1b">BL-2</text>
  <text x="{bx(664):.1f}" y="{by(243):.1f}" font-size="6.8" text-anchor="middle" fill="#991b1b">WET #2</text>

  <!-- BL-3 Crossed-Out Eye -->
  <circle cx="{bx(110):.1f}" cy="{by(470):.1f}" r="22" fill="#fee2e2" stroke="#dc2626" stroke-width="2.5"/>
  <text x="{bx(110):.1f}" y="{by(468):.1f}" font-size="8" font-weight="bold" text-anchor="middle" fill="#991b1b">BL-3 X-EYE</text>
  <text x="{bx(110):.1f}" y="{by(479):.1f}" font-size="6.8" text-anchor="middle" fill="#991b1b">WET #3 slit</text>

  <!-- BL-4 Throat & Torn Trachea -->
  <rect x="{bx(750):.1f}" y="{by(115):.1f}" width="{135*sx:.1f}" height="{125*sy:.1f}" rx="8" fill="#fef2f2" stroke="#991b1b" stroke-width="2" stroke-dasharray="4,2"/>
  <text x="{bx(818):.1f}" y="{by(145):.1f}" font-size="8" font-weight="bold" text-anchor="middle" fill="#991b1b">BL-4 THROAT</text>
  <text x="{bx(818):.1f}" y="{by(160):.1f}" font-size="7" text-anchor="middle" fill="#7f1d1d">Old matte crust</text>
  <text x="{bx(818):.1f}" y="{by(172):.1f}" font-size="7" text-anchor="middle" fill="#7f1d1d">at torn trachea ends</text>

  <!-- BL-5 Heart Base Splices -->
  <ellipse cx="{bx(190):.1f}" cy="{by(240):.1f}" rx="34" ry="42" fill="#fef2f2" stroke="#991b1b" stroke-width="2"/>
  <text x="{bx(190):.1f}" y="{by(238):.1f}" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#991b1b">BL-5 HEART</text>
  <text x="{bx(190):.1f}" y="{by(252):.1f}" font-size="6.8" text-anchor="middle" fill="#7f1d1d">Subtle old rings</text>
  <text x="{bx(190):.1f}" y="{by(263):.1f}" font-size="6.8" text-anchor="middle" fill="#7f1d1d">at vessel splices</text>

  <!-- 4 CLINICAL SHOP MARKS -->
  <rect x="{bx(95):.1f}" y="{by(210):.1f}" width="38" height="16" rx="2" fill="#1e293b"/>
  <text x="{bx(95)+19:.1f}" y="{by(210)+11:.1f}" font-size="8" font-weight="bold" text-anchor="middle" fill="#ffffff">MN-1 V1</text>

  <rect x="{bx(85):.1f}" y="{by(145):.1f}" width="64" height="16" rx="2" fill="#1e293b"/>
  <text x="{bx(85)+32:.1f}" y="{by(145)+11:.1f}" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#ffffff">MN-2 Ø4×2→</text>

  <rect x="{bx(735):.1f}" y="{by(346):.1f}" width="54" height="16" rx="2" fill="#1e293b"/>
  <text x="{bx(735)+27:.1f}" y="{by(346)+11:.1f}" font-size="7.8" font-weight="bold" text-anchor="middle" fill="#ffffff">MN-3 REV 4</text>

  <rect x="{bx(680):.1f}" y="{by(278):.1f}" width="68" height="16" rx="2" fill="#1e293b"/>
  <text x="{bx(680)+34:.1f}" y="{by(278)+11:.1f}" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#ffffff">MN-4 CLOSED</text>

  <!-- Tarnished Equipment Tag -->
  <rect x="{bx(795):.1f}" y="{by(195):.1f}" width="72" height="18" rx="2" fill="#e2e8f0" stroke="#334155" stroke-width="1.5"/>
  <text x="{bx(795)+36:.1f}" y="{by(195)+12:.1f}" font-size="7" font-weight="bold" text-anchor="middle" fill="#1e293b">STOP TALKING</text>

  <!-- RADAR KEEP-OUT ZONE -->
  <circle cx="{bx(457):.1f}" cy="{by(580):.1f}" r="{35*sx:.1f}" fill="#dbeafe" stroke="#1d4ed8" stroke-width="2.5" stroke-dasharray="4,2"/>
  <text x="{bx(457):.1f}" y="{by(576):.1f}" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#1e3a8a">RADAR</text>
  <text x="{bx(457):.1f}" y="{by(588):.1f}" font-size="6.8" text-anchor="middle" fill="#1e3a8a">Ø70 KEEP-OUT</text>

  <!-- Legend panel on right -->
  <rect x="662" y="46" width="162" height="414" rx="6" fill="#ffffff" stroke="#334155" stroke-width="1.5"/>
  <text x="743" y="66" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#1e293b">RESTRAINT KEY</text>

  <circle cx="678" cy="88" r="7" fill="#fee2e2" stroke="#dc2626" stroke-width="2"/>
  <text x="692" y="91" font-size="8.5" font-weight="bold" fill="#991b1b">5 Blood Zones Only</text>
  <text x="672" y="106" font-size="7.8" fill="#334155">~85% old matte oxblood</text>
  <text x="672" y="118" font-size="7.8" fill="#334155">~15% wet gloss (3 pts)</text>
  <text x="672" y="130" font-size="7.8" fill="#334155">PV19 + PBr7 pigments</text>
  <text x="672" y="142" font-size="7.8" fill="#991b1b">X-27 + X-19 Smoke ONLY</text>

  <line x1="670" y1="154" x2="816" y2="154" stroke="#e2e8f0" stroke-width="1"/>
  <rect x="672" y="164" width="14" height="12" rx="2" fill="#1e293b"/>
  <text x="692" y="174" font-size="8.5" font-weight="bold" fill="#1e293b">4 Clinical Marks Only</text>
  <text x="672" y="190" font-size="7.8" fill="#334155">MN-1: V1 (rib strut)</text>
  <text x="672" y="202" font-size="7.8" fill="#334155">MN-2: Ø4.0 x2 →</text>
  <text x="672" y="214" font-size="7.8" fill="#334155">MN-3: REV 4</text>
  <text x="672" y="226" font-size="7.8" fill="#334155">MN-4: CLOSED</text>
  <text x="672" y="240" font-size="7.5" fill="#991b1b">NO tallies, NO "v2?"</text>

  <line x1="670" y1="252" x2="816" y2="252" stroke="#e2e8f0" stroke-width="1"/>
  <rect x="672" y="262" width="14" height="12" rx="2" fill="#e2e8f0" stroke="#334155"/>
  <text x="692" y="272" font-size="8.5" font-weight="bold" fill="#1e293b">Equipment Tag</text>
  <text x="672" y="287" font-size="7.8" fill="#334155">60–80 mm tarnished</text>
  <text x="672" y="299" font-size="7.8" fill="#334155">brass/alu "STOP TALKING"</text>
  <text x="672" y="311" font-size="7.8" fill="#334155">near throat or rebate</text>

  <line x1="670" y1="323" x2="816" y2="323" stroke="#e2e8f0" stroke-width="1"/>
  <circle cx="678" cy="340" r="7" fill="#dbeafe" stroke="#1d4ed8" stroke-width="2"/>
  <text x="692" y="343" font-size="8.5" font-weight="bold" fill="#1e3a8a">Radar Keep-Out</text>
  <text x="672" y="358" font-size="7.8" fill="#334155">(457, 580) Ø70 mm:</text>
  <text x="672" y="370" font-size="7.8" fill="#334155">NO metal, graphite,</text>
  <text x="672" y="382" font-size="7.8" fill="#334155">silicone, or blood.</text>

  <line x1="670" y1="396" x2="816" y2="396" stroke="#e2e8f0" stroke-width="1"/>
  <text x="743" y="414" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#b45309">EVERYWHERE ELSE:</text>
  <text x="743" y="428" font-size="7.8" text-anchor="middle" fill="#334155">B4-oil (machine grease)</text>
  <text x="743" y="440" font-size="7.8" text-anchor="middle" fill="#334155">B4-rust (oxidised steel)</text>
  <text x="743" y="452" font-size="7.8" text-anchor="middle" fill="#334155">B4-serous (amber exudate)</text>
</svg>
"""
    write_svg("focal_blood_and_marks_map.svg", svg)


def make_wall_mount_tether() -> None:
    svg = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 310" width="840" height="310" font-family="DejaVu Sans, Arial, sans-serif">
  <rect width="840" height="310" fill="#ffffff"/>
  <text x="18" y="22" font-size="13.5" font-weight="bold" fill="#1a1d21">WALL MOUNTING &amp; MANDATORY STEEL SAFETY TETHER (W24 · 10–14 kg Rated)</text>

  <!-- Left: Rear View of Artwork -->
  <rect x="18" y="38" width="460" height="256" rx="5" fill="#f8fafc" stroke="#1e293b" stroke-width="2.5"/>
  <text x="248" y="56" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#1e293b">REAR VIEW OF ARTWORK (Split 6 mm Backing Board)</text>

  <!-- Fixed Upper Cleat Rail -->
  <rect x="30" y="64" width="436" height="58" rx="3" fill="#e0f2fe" stroke="#0369a1" stroke-width="2"/>
  <text x="248" y="79" font-size="9" font-weight="bold" text-anchor="middle" fill="#0369a1">FIXED UPPER CLEAT RAIL (890 × 110 × 6 mm · Permanently Bolted)</text>

  <!-- Commercial Hangman 45kg Cleat -->
  <rect x="148" y="86" width="200" height="24" rx="2" fill="#94a3b8" stroke="#1e293b" stroke-width="1.8"/>
  <text x="248" y="102" font-size="8.8" font-weight="bold" text-anchor="middle" fill="#ffffff">Bunnings Hangman 45 kg Alu Cleat</text>

  <!-- 2x Safety Tether Anchors -->
  <circle cx="96" cy="98" r="10" fill="#fef2f2" stroke="#991b1b" stroke-width="2"/>
  <text x="96" y="101" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#991b1b">T1</text>
  <text x="96" y="118" font-size="7.2" text-anchor="middle" fill="#991b1b">X=160, Y=70</text>

  <circle cx="400" cy="98" r="10" fill="#fef2f2" stroke="#991b1b" stroke-width="2"/>
  <text x="400" y="101" font-size="7.5" font-weight="bold" text-anchor="middle" fill="#991b1b">T2</text>
  <text x="400" y="118" font-size="7.2" text-anchor="middle" fill="#991b1b">X=754, Y=70</text>

  <!-- Removable Lower Service Hatch -->
  <rect x="30" y="130" width="436" height="152" rx="3" fill="#ffffff" stroke="#64748b" stroke-width="1.8" stroke-dasharray="6,3"/>
  <text x="248" y="152" font-size="9.5" font-weight="bold" text-anchor="middle" fill="#334155">REMOVABLE LOWER SERVICE HATCH (890 × 474 × 6 mm)</text>
  <text x="248" y="168" font-size="8.2" text-anchor="middle" fill="#475569">Held by 8× frame_retainer.stl — remove hatch on bench without unbolting cleat rail!</text>
  <text x="248" y="192" font-size="8.2" font-weight="bold" text-anchor="middle" fill="#991b1b">NEVER mount safety tethers or cleat to this removable hatch!</text>

  <!-- Bottom TPU Wall Spacer Pads -->
  <rect x="36" y="256" width="38" height="20" rx="3" fill="#334155"/>
  <text x="55" y="269" font-size="7" text-anchor="middle" fill="#ffffff">TPU Pad</text>
  <rect x="422" y="256" width="38" height="20" rx="3" fill="#334155"/>
  <text x="441" y="269" font-size="7" text-anchor="middle" fill="#ffffff">TPU Pad</text>
  <text x="248" y="270" font-size="8" text-anchor="middle" fill="#475569">2× wall_spacer_pad.stl (7.5 mm TPU) keep frame plumb &amp; quiet</text>

  <!-- Right: Side Cross-Section -->
  <rect x="498" y="38" width="324" height="256" rx="5" fill="#f8fafc" stroke="#334155" stroke-width="1.8"/>
  <text x="660" y="56" font-size="10.5" font-weight="bold" text-anchor="middle" fill="#1e293b">SIDE CROSS-SECTION (8.0 mm Recess)</text>

  <!-- Wall -->
  <rect x="516" y="72" width="24" height="204" fill="#cbd5e1" stroke="#475569" stroke-width="1.5"/>
  <text x="528" y="176" font-size="9" font-weight="bold" text-anchor="middle" fill="#1e293b" transform="rotate(-90 528 176)">ROOM WALL (Stud / Ramset)</text>

  <!-- Wall cleat + board cleat interlocking -->
  <polygon points="540,104 552,104 552,134 540,144" fill="#64748b" stroke="#1e293b" stroke-width="1.2"/>
  <polygon points="552,96 564,96 564,126 552,136" fill="#94a3b8" stroke="#1e293b" stroke-width="1.2"/>

  <!-- Backing Board (6 mm) -->
  <rect x="564" y="78" width="16" height="192" fill="#e0f2fe" stroke="#0369a1" stroke-width="1.5"/>
  <text x="572" y="182" font-size="7.5" text-anchor="middle" fill="#0369a1" transform="rotate(-90 572 182)">6 mm Backing</text>

  <!-- Rear Cavity (30 mm) -->
  <rect x="580" y="78" width="64" height="192" fill="#ffffff" stroke="#94a3b8" stroke-width="1" stroke-dasharray="3,2"/>
  <text x="612" y="176" font-size="8" text-anchor="middle" fill="#475569">30 mm Cavity</text>

  <!-- Main Board (6 mm) -->
  <rect x="644" y="78" width="16" height="192" fill="#fde68a" stroke="#b45309" stroke-width="1.5"/>
  <text x="652" y="182" font-size="7.5" text-anchor="middle" fill="#92400e" transform="rotate(-90 652 182)">6 mm Main</text>

  <!-- Frame Ext + Kmart -->
  <rect x="660" y="78" width="54" height="18" fill="#334155"/>
  <rect x="660" y="252" width="54" height="18" fill="#334155"/>
  <rect x="714" y="78" width="26" height="18" fill="#78350f"/>
  <rect x="714" y="252" width="26" height="18" fill="#78350f"/>
  <text x="700" y="170" font-size="8.5" font-weight="bold" text-anchor="middle" fill="#1e293b">90 mm Frame</text>
  <text x="700" y="184" font-size="7.8" text-anchor="middle" fill="#475569">Z_wall = 0..90</text>

  <!-- Safety Wire Callout -->
  <path d="M 540 86 Q 552 72 564 86" fill="none" stroke="#dc2626" stroke-width="2"/>
  <text x="752" y="114" font-size="8.2" font-weight="bold" fill="#991b1b">1.5 mm SS</text>
  <text x="752" y="126" font-size="8.2" font-weight="bold" fill="#991b1b">Wire Tether</text>
  <text x="752" y="139" font-size="7.5" fill="#7f1d1d">Clip BEFORE</text>
  <text x="752" y="150" font-size="7.5" fill="#7f1d1d">letting go!</text>

  <rect x="508" y="276" width="304" height="16" rx="2" fill="#fef2f2"/>
  <text x="660" y="287" font-size="7.2" font-weight="bold" text-anchor="middle" fill="#991b1b">DO NOT use 3D-printed PLA/PETG cleats for full 10–14 kg piece!</text>
</svg>
"""
    write_svg("wall_mount_tether.svg", svg)


def main() -> None:
    make_phase0_study_layout()
    make_wiring_master()
    make_plumbing_series_loop()
    make_organ_casting_steps()
    make_focal_blood_and_marks_map()
    make_wall_mount_tether()
    print("All 6 custom vector SVG diagrams generated successfully.")


if __name__ == "__main__":
    main()
