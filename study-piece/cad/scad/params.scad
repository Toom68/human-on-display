// ============================================================================
// HUMAN ON DISPLAY — Phase-0 A4 Study Piece (W17)
// Shared Parametric Dimensions & Clearances (all units in mm)
// Target Printer: Bambu Lab A1 Mini (180 x 180 x 180 mm, 0.4 mm nozzle)
// ============================================================================

$fn = 48;

// --- Gear Train Parameters (per research/mechanical.md §2) ---
GEAR_MOD        = 1.75;   // FDM sweet spot (1.5-2.0 mm) for 0.4 mm nozzle
GEAR_PA         = 20;     // Pressure angle (deg)
GEAR_HELIX      = 25;     // Herringbone helix angle (deg); <=30 deg avoids droop
GEAR_BACKLASH   = 0.15;   // FDM backlash (mm); test coupon verifies 0.15 vs 0.20
GEAR_THICK      = 7.0;    // Active gear face width (mm)
GEAR_CHAMFER    = 0.4;    // Top/bottom chamfer to eliminate elephant's foot binding

// Gear Tooth Counts (6 active branched gears + 1 static jammed gear = 7 total)
G1_TEETH = 16;   // Driver on 28BYJ-48 D-shaft (profile-shifted by BOSL2)
G2_TEETH = 24;   // Upper branch idler
G3_TEETH = 28;   // Upper branch crank/bellows driver (eccentric pin)
G4_TEETH = 20;   // Lower branch idler (parallel branch off G1!)
G5_TEETH = 18;   // Lower branch intermittent gear (3 teeth removed for stall visual)
G6_TEETH = 22;   // Lower branch slow occluder idler near eye
G7_TEETH = 20;   // Static flesh-jammed gear (2 teeth stripped in CAD)

// Shaft & Bearing Clearances (PLA+ / PETG on A1 Mini)
SHAFT_M5_ID     = 5.35;   // Free-running greased bore over M5 bolt/rod
SHAFT_M5_PRESS  = 4.95;   // Press/thread fit into carrier plate boss
M3_CLEAR        = 3.3;    // M3 screw clearance hole
M3_TAP          = 2.85;   // M3 self-tapping pilot hole in PLA/PETG
M2_CLEAR        = 2.3;    // M2 / 1.2 mm pushrod clearance
M2_TAP          = 1.85;   // M2 self-tapping pilot hole

// 28BYJ-48 5V Geared Stepper Dimensions
STEPPER_BODY_D  = 28.4;   // 28 mm body + clearance
STEPPER_EAR_CC  = 35.0;   // Mounting ear centre-to-centre
STEPPER_SHAFT_D = 5.25;   // 5 mm D-shaft + slip clearance
STEPPER_FLAT_W  = 3.25;   // 3.0 mm double-flat width + clearance
STEPPER_OFFSET  = 8.0;    // Shaft offset from body centre (standard 28BYJ-48)

// --- Micro Servo Dimensions (Feetech FS90MG / SG90 / MG90S) ---
SERVO_L         = 23.0;   // Body length (22.5-22.8 mm + clearance)
SERVO_W         = 12.5;   // Body width (12.1-12.2 mm + clearance)
SERVO_EAR_CC    = 27.6;   // Mounting hole centre-to-centre
SERVO_EAR_W     = 32.5;   // Total ear-to-ear width

// --- Mini Eye Mechanism (25 mm Cabochon / 24 mm Reborn Eye) ---
EYE_OD          = 25.0;   // Outer eyeball sphere diameter
EYE_WALL        = 2.2;    // Hollow shell wall
CABOCHON_D      = 25.2;   // Seat recess for 25 mm glass dome cabochon
GIMBAL_GAP      = 0.8;    // Radial clearance between eyeball & gimbal ring

// --- Mini Lung Membrane & Bellows ---
LUNG_DOME_D     = 52.0;   // Active inflatable silicone dome diameter
LUNG_DOME_H     = 14.0;   // Half-relief dome height
LUNG_FLANGE_W   = 9.0;    // Clamping flange radial width
BELLOWS_OD      = 46.0;   // Mini TPU bellows outer pleat diameter
BELLOWS_ID      = 30.0;   // Mini TPU bellows inner pleat diameter
BELLOWS_WALL    = 0.85;   // 2-perimeter airtight TPU wall (0.4 mm nozzle)
BELLOWS_PLEATS  = 5;      // 5 pleats -> ~20 mm stroke (~25-30 mL displacement)

// --- A4 Frame-Back Depth Extension Box (IKEA FISKBO / RODALM 21x30 cm) ---
BOX_OUTER_W     = 292.0;  // Fits behind A4 (297 x 210 mm) frame outer rim
BOX_OUTER_H     = 205.0;  // Fits behind A4 frame outer rim
BOX_WALL        = 4.0;    // Perimeter wall thickness
BOX_DEPTH       = 38.0;   // Rear service cavity depth (clears 28BYJ-48 + Pico + wires)
BOX_LIP         = 8.0;    // Inner mounting flange for backing board / frame clips
DOVETAIL_CLEAR  = 0.20;   // Sliding dovetail fit clearance for A1 Mini PLA/PETG
