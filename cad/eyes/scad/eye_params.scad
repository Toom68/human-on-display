// ============================================================================
// HUMAN ON DISPLAY — W7 Eye Mechanisms Shared Parameters & Helpers
// Parametric OpenSCAD library for Bambu Lab A1 Mini (FDM, 0.4mm nozzle)
// Architecture inspired by Will Cogley's EyeMech lineage (CC BY-NC-SA 4.0)
// adapted to shallow (<40mm) single-eye rear-pushrod modules.
// All units: millimetres (mm). Coordinate system:
//   Z = 0   : front surface / bezel plane
//   +Z      : protruding forward (half-relief front dome of eyeball)
//   -Z      : depth behind front surface plane (budget <= 40.0 mm)
// ============================================================================

$fn = 64;

// --- Printer & fit tolerances (Bambu Lab A1 Mini, 0.4mm nozzle) ---
TOL_CLEAR   = 0.25;   // sliding / moving clearance (per side)
TOL_PRESS   = 0.12;   // snug fit (servo body, pivot pin press end)
TOL_LOOSE   = 0.35;   // loose pivot clearance (pushrod wire, hinge)

// --- Fasteners & wire pushrods ---
M3_CLEAR_D  = 3.4;    // M3 through-hole
M3_TAP_D    = 2.85;   // M3 self-tapping in PLA/PETG
M3_HEAD_D   = 6.0;    // M3 socket head clearance
M2_CLEAR_D  = 2.3;    // M2 through-hole / 2mm pivot pin clearance
M2_TAP_D    = 1.85;   // M2 self-tapping / snug pin fit
WIRE_HOLE_D = 1.4;    // 1.0-1.2mm steel music wire / paperclip pushrod

// --- Eyeball parameters ---
EYE_D       = 24.0;
EYE_R       = EYE_D / 2.0;          // 12.0 mm
EYE_WALL    = 2.2;
IRIS_D      = 11.0;                 // iris aperture diameter
IRIS_DEPTH  = 1.8;                  // recess for paint + clear resin/gloss cornea
EYE_Z_CTR   = -6.0;                 // eyeball center Z (front pole at +6.0 mm)

// --- Gimbal & eyelid geometry ---
YOKE_INNER_R = EYE_R + 0.8;         // 12.8 mm inner clearance over eyeball
YOKE_OUTER_R = EYE_R + 3.2;         // 15.2 mm outer radius of pan yoke
LID_INNER_R  = EYE_R + 0.65;        // 12.65 mm clearance over eyeball
LID_OUTER_R  = LID_INNER_R + 1.55;  // 14.2 mm smooth core for silicone skin stretch
LID_PIVOT_X  = 15.4;                // eyelid outer pivot pin X

// --- Kinematics lever arms ---
R_PAN_LEVER  = 11.5;                // pan pushrod lever radius on pan yoke
R_TILT_LEVER = 11.5;                // tilt pushrod lever radius on eyeball
R_LID_UPPER  = 11.0;                // upper eyelid rear lever radius
R_LID_LOWER  = 13.0;                // lower eyelid rear lever radius
R_SERVO_HORN = 10.0;                // servo horn effective radius

// --- 9g Micro Servo (SG90 / MG90S) verified dimensions ---
// Body: 22.5 x 12.0 x 22.7 mm; total height to spline top: 29.5 mm
// Mounting flange: 32.2 mm span, 2.5 mm thick, at 16.0 mm from base
// Spline: 20T, OD 4.8 mm, centered 6.0 mm from one end of 22.5 mm body
SRV_L        = 22.5;
SRV_W        = 12.0;
SRV_H_BODY   = 22.7;
SRV_H_TOTAL  = 29.5;
SRV_TAB_L    = 32.2;
SRV_TAB_Z    = 16.0;                // height from bottom of body to bottom of tabs
SRV_TAB_T    = 2.5;
SRV_HOLE_DX  = 27.5;                // mounting hole center-to-center
SRV_SPLINE_X = 6.0;                 // distance from +X end of body to spline center
SRV_SPLINE_D = 4.8;                 // 20T spline OD

// --- Module depth envelope ---
MECH_DEPTH   = 39.5;                // <= 40.0 mm behind Z=0 front surface plane
REAR_PLATE_T = 3.5;                 // removable rear service plate thickness
REAR_PLATE_Z = -MECH_DEPTH;         // -39.5 mm (inner face at -36.0 mm)
SERVO_Z_CTR  = -30.0;               // servos span Z = -36.0 to -24.0 (12.0 mm width!)

// ============================================================================
// Helper Modules
// ============================================================================

module rounded_rect_2d(w, h, r=3.0) {
    offset(r=r) offset(r=-r)
        square([w, h], center=true);
}

module rounded_plate(w, h, t, r=3.0) {
    linear_extrude(height=t)
        rounded_rect_2d(w, h, r=r);
}

// 9g Micro Servo dummy / clearance model
// Local origin: spline axis along +Z, spline base at Z=0, spline center at (0,0)
// Body extends along -Z (Z = -22.7..0), width along Y (-6..+6), length along X (-16.5..+6.0)
module sg90_servo(tol=0.0, show_horn=false, horn_ang=0) {
    // Main body
    translate([-(SRV_L - SRV_SPLINE_X) - tol, -SRV_W/2 - tol, -SRV_H_BODY - tol])
        cube([SRV_L + 2*tol, SRV_W + 2*tol, SRV_H_BODY + 2*tol]);
    // Mounting flange tabs
    translate([-(SRV_L - SRV_SPLINE_X) - (SRV_TAB_L - SRV_L)/2 - tol, -SRV_W/2 - tol, -SRV_H_BODY + SRV_TAB_Z - tol])
        cube([SRV_TAB_L + 2*tol, SRV_W + 2*tol, SRV_TAB_T + 2*tol]);
    // Top gearbox boss + spline
    cylinder(d=11.6 + 2*tol, h=4.0 + tol);
    translate([-6.0, 0, 0])
        cylinder(d=5.8 + 2*tol, h=3.2 + tol);
    translate([0, 0, 4.0])
        cylinder(d=SRV_SPLINE_D + 2*tol, h=2.8 + tol);

    if (show_horn) {
        translate([0, 0, 5.5])
            rotate([0, 0, horn_ang])
                servo_horn_single(r_arm=R_SERVO_HORN);
    }
}

// Printable / visual single-arm 9g servo horn (20T press-fit or clip-on over stock horn)
module servo_horn_single(r_arm=10.0, t=2.2) {
    difference() {
        hull() {
            cylinder(d=7.2, h=t);
            translate([r_arm, 0, 0]) cylinder(d=4.4, h=t);
        }
        // Spline bore (20T 4.8mm)
        translate([0, 0, -0.5]) cylinder(d=SRV_SPLINE_D + 0.15, h=t + 1.0);
        // Pushrod wire hole
        translate([r_arm, 0, -0.5]) cylinder(d=WIRE_HOLE_D, h=t + 1.0);
    }
}

// Printable dual-hole eyelid servo horn (asymmetric radii for natural upper/lower blink)
module servo_horn_eyelid(r_upper=10.0, r_lower=7.0, t=2.4) {
    difference() {
        hull() {
            cylinder(d=7.4, h=t);
            translate([r_upper, 0, 0]) cylinder(d=4.4, h=t);
        }
        translate([0, 0, -0.5]) cylinder(d=SRV_SPLINE_D + 0.15, h=t + 1.0);
        translate([r_upper, 0, -0.5]) cylinder(d=WIRE_HOLE_D, h=t + 1.0);
        translate([r_lower, 0, -0.5]) cylinder(d=WIRE_HOLE_D, h=t + 1.0);
    }
}

// Servo cradle pocket (mounts on rear service plate, servo lies flat with 12mm width along Z)
// Local origin: spline center at (0,0,0), spline axis along +Z, body extends -Z
module servo_cradle_saddle(wall=2.2) {
    body_x0 = -(SRV_L - SRV_SPLINE_X);
    difference() {
        union() {
            // Two end-clamping walls with M2 screw bosses matching SG90 tabs
            translate([body_x0 - 5.2, -SRV_W/2 - wall, -SRV_H_BODY])
                cube([5.2, SRV_W + 2*wall, SRV_TAB_Z]);
            translate([SRV_SPLINE_X, -SRV_W/2 - wall, -SRV_H_BODY])
                cube([5.2, SRV_W + 2*wall, SRV_TAB_Z]);
            // Bottom backing strap connecting the two walls
            translate([body_x0 - 5.2, -SRV_W/2 - wall, -SRV_H_BODY - wall])
                cube([SRV_L + 10.4, SRV_W + 2*wall, wall + 1.5]);
        }
        // Clear servo body
        sg90_servo(tol=TOL_PRESS);
        // M2 mounting screw holes at tab centers
        for (sx = [body_x0 - (SRV_TAB_L - SRV_L)/2 + 2.35, SRV_SPLINE_X + (SRV_TAB_L - SRV_L)/2 - 2.35]) {
            translate([sx, 0, -SRV_H_BODY + SRV_TAB_Z - 10.0])
                cylinder(d=M2_TAP_D, h=14.0);
        }
    }
}

// Simple 3D pushrod visualisation between two 3D points
module pushrod_vis(p1, p2, d=1.2) {
    v = p2 - p1;
    len = norm(v);
    if (len > 0.1) {
        translate(p1)
            rotate([0, acos(v[2]/len), atan2(v[1], v[0])])
                cylinder(d=d, h=len, $fn=16);
    }
}
