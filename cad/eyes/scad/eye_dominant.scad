// ============================================================================
// HUMAN ON DISPLAY — W7 Dominant Eye Module (Pan/Tilt + 1-Servo Eyelids)
// Position on board: (370, 140)
// Envelope: 60.0 x 60.0 mm face, 39.5 mm depth behind Z=0 front surface plane
// Servos: 3x 9g (SG90/MG90S) on removable rear service plate
// Range: Pan +/-35 deg, Tilt +/-25 deg, Eyelids full blink / squint / wide
//
// Printable parts (set PART):
//   "housing"      : Front bezel + gimbal/eyelid pivot frame + 4 standoffs
//   "pan_yoke"     : Outer pan gimbal cradle (rear-wrapping, clears eyelids)
//   "eyelid_upper" : Smooth upper eyelid core (silicone skin stretched over)
//   "eyelid_lower" : Smooth lower eyelid core (silicone skin stretched over)
//   "rear_plate"   : Removable rear service plate with 3 integrated servo cradles
//   "horn_single"  : Printable 20T servo horn (r=10mm) for pan/tilt
//   "horn_eyelid"  : Printable 20T dual-hole eyelid servo horn (r=10mm & 7mm)
//   "assembly"     : Full posed visualisation (for rendering only)
// ============================================================================

include <eye_params.scad>
use <eyeball_24mm.scad>

PART     = "assembly";
PAN_ANG  = 0;     // -35 .. +35 deg
TILT_ANG = 0;     // -25 .. +25 deg
LID_OPEN = 0.75;  // 0.0 = closed blink, 0.35 = squint, 0.75 = neutral, 1.0 = wide

MOD_W = 60.0;
MOD_H = 60.0;
BOLT_XY = 24.5;

// --- 1. Front Housing & Pivot Frame ---
module dominant_housing() {
    difference() {
        union() {
            // Front bezel plate (Z = -4.5 .. 0.0)
            translate([0, 0, -4.5])
                rounded_plate(MOD_W, MOD_H, 4.5, r=4.0);

            // 4 corner standoffs to rear service plate (Z = -36.0 .. -4.5)
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([sx * BOLT_XY, sy * BOLT_XY, -36.0])
                    cylinder(d=9.6, h=31.5);
            }

            // Internal Pan Yoke vertical pivot bosses (Y = +/-18.5, Z = EYE_Z_CTR)
            for (sy = [-1, 1]) {
                translate([-5.5, sy * 17.5 - (sy > 0 ? 0 : 4.5), -11.5])
                    cube([11.0, 4.5, 9.0]);
            }

            // Internal Eyelid horizontal pivot bosses (X = +/-19.0, Z = EYE_Z_CTR)
            for (sx = [-1, 1]) {
                translate([sx * 18.8 - (sx > 0 ? 0 : 4.5), -5.5, -11.5])
                    cube([4.5, 11.0, 9.0]);
            }
        }

        // Central front aperture clearing eyeball + eyelid cores + silicone skin
        translate([0, 0, -15.0])
            cylinder(d=33.0, h=18.0);

        // Chamfered front lip around aperture
        translate([0, 0, -1.8])
            cylinder(d1=33.0, d2=35.5, h=2.0);

        // Pan Yoke vertical pivot bores (M2 clearance / pin along Y)
        translate([0, 0, EYE_Z_CTR])
            rotate([90, 0, 0])
                cylinder(d=M2_CLEAR_D, h=48.0, center=true);

        // Eyelid horizontal pivot bores (M2 clearance / pin along X)
        translate([0, 0, EYE_Z_CTR])
            rotate([0, 90, 0])
                cylinder(d=M2_CLEAR_D, h=50.0, center=true);

        // 4 corner M3 rear service plate screw holes (self-tapping from rear)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * BOLT_XY, sy * BOLT_XY, -36.5])
                cylinder(d=M3_TAP_D, h=14.0);
        }

        // 4 board-mounting holes (M3 countersunk from front at +/-24.5, +/-13.0)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * BOLT_XY, sy * 13.0, -6.0])
                cylinder(d=M3_CLEAR_D, h=8.0);
            translate([sx * BOLT_XY, sy * 13.0, -2.0])
                cylinder(d=M3_HEAD_D, h=3.0);
        }
    }
}

// --- 2. Pan Yoke (Outer Gimbal Cradle) ---
// Local origin at eyeball center (0, 0, 0); placed at Z = EYE_Z_CTR in assembly
module dominant_pan_yoke() {
    difference() {
        union() {
            // Rear C-arc in XZ plane (Z <= 0, keeps front clear for eyelids)
            difference() {
                rotate([90, 0, 0])
                    cylinder(r=YOKE_OUTER_R, h=5.0, center=true);
                rotate([90, 0, 0])
                    cylinder(r=YOKE_INNER_R, h=6.0, center=true);
                translate([-20, -10, 1.8]) cube([40, 20, 20]);
            }

            // Rear vertical arch in YZ plane connecting to top/bottom pan pivots
            difference() {
                rotate([0, 90, 0])
                    cylinder(r=YOKE_OUTER_R + 1.8, h=5.0, center=true);
                rotate([0, 90, 0])
                    cylinder(r=YOKE_INNER_R + 1.5, h=6.0, center=true);
                translate([-10, -20, 1.5]) cube([20, 40, 22]);
            }

            // Top & bottom Y-axis pan pivot bosses
            for (sy = [-1, 1]) {
                translate([0, sy * 15.8, 0])
                    rotate([90, 0, 0])
                        cylinder(d=5.8, h=3.2, center=true);
            }

            // Left & right X-axis tilt pivot ears (hold eyeball M2 pins)
            for (sx = [-1, 1]) {
                translate([sx * 13.7, 0, 0])
                    rotate([0, 90, 0])
                        cylinder(d=5.4, h=2.4, center=true);
            }

            // Rear pan pushrod clevis lug at X = +R_PAN_LEVER, Y = 0, Z = -9.5 (module Z = -15.5)
            hull() {
                translate([R_PAN_LEVER - 1.5, 0, -8.5])
                    rotate([90, 0, 0]) cylinder(d=4.8, h=4.2, center=true);
                translate([R_PAN_LEVER, 0, -9.8])
                    rotate([90, 0, 0]) cylinder(d=4.4, h=3.6, center=true);
            }
        }

        // Clear eyeball interior sphere
        sphere(r=YOKE_INNER_R, $fn=48);

        // Y-axis pan pivot bores (M2 clearance)
        rotate([90, 0, 0])
            cylinder(d=M2_CLEAR_D, h=40.0, center=true);

        // X-axis tilt pivot bores (M2 clearance)
        rotate([0, 90, 0])
            cylinder(d=M2_CLEAR_D, h=34.0, center=true);

        // Pushrod wire hole in rear pan lug
        translate([R_PAN_LEVER, 0, -9.8])
            rotate([90, 0, 0])
                cylinder(d=WIRE_HOLE_D, h=8.0, center=true);
    }
}

// --- 3 & 4. Upper & Lower Eyelid Cores ---
// Smooth thin spherical shells for stretching thin silicone skin over.
// Local origin at eyeball center (0, 0, 0); placed at Z = EYE_Z_CTR in assembly.
module eyelid_core(is_upper=true) {
    piv_x   = is_upper ? 15.7 : 17.5;
    tab_y   = is_upper ? R_LID_UPPER : -R_LID_LOWER;
    sign_y  = is_upper ? 1 : -1;

    difference() {
        union() {
            // Spherical shell segment
            intersection() {
                difference() {
                    sphere(r=LID_OUTER_R, $fn=64);
                    sphere(r=LID_INNER_R, $fn=64);
                }
                // Angular wedge: front-upper or front-lower lid segment
                // Trim to front hemisphere and clean horizontal edge
                if (is_upper) {
                    translate([-14.5, 0.4, -3.5]) cube([29.0, 16.0, 19.0]);
                } else {
                    translate([-14.5, -16.4, -3.5]) cube([29.0, 16.0, 19.0]);
                }
            }

            // Side pivot arms connecting shell to concentric X-axis pivot bosses
            for (sx = [-1, 1]) {
                hull() {
                    translate([sx * (LID_OUTER_R - 0.8), sign_y * 2.5, 0])
                        rotate([0, 90, 0]) cylinder(d=3.4, h=1.8, center=true);
                    translate([sx * piv_x, 0, 0])
                        rotate([0, 90, 0]) cylinder(d=4.8, h=1.5, center=true);
                }
            }

            // Rear pushrod actuation lever tab at X = -5.5, Y = tab_y, Z = -7.5 (module Z = -13.5)
            hull() {
                translate([-5.5, sign_y * (LID_OUTER_R - 1.5), -2.5])
                    rotate([0, 90, 0]) cylinder(d=3.6, h=2.8, center=true);
                translate([-5.5, tab_y, -7.5])
                    rotate([0, 90, 0]) cylinder(d=4.4, h=2.8, center=true);
            }
        }

        // Clear eyeball + clearance
        sphere(r=LID_INNER_R, $fn=48);

        // Concentric X-axis pivot bore (M2 clearance)
        rotate([0, 90, 0])
            cylinder(d=M2_CLEAR_D, h=42.0, center=true);

        // Pushrod wire hole in rear actuation tab
        translate([-5.5, tab_y, -7.5])
            rotate([0, 90, 0])
                cylinder(d=WIRE_HOLE_D, h=6.0, center=true);
    }
}

// --- Servo placement transforms (consistent between rear_plate and assembly) ---
module place_pan_servo() {
    // Spline along +Y, spline base at Y=-6.5, horn plane at Y=-1.0, X=+21.5, Z=SERVO_Z_CTR
    translate([21.5, -6.5, SERVO_Z_CTR])
        rotate([-90, 0, 0])
            children();
}

module place_tilt_servo() {
    // Spline along +X, spline base at X=-6.5, horn plane at X=-1.0, Y=+21.5, Z=SERVO_Z_CTR
    translate([-6.5, 21.5, SERVO_Z_CTR])
        rotate([0, 90, 0])
            rotate([0, 0, 90])
                children();
}

module place_eyelid_servo() {
    // Spline along +X, spline base at X=-6.5, horn plane at X=-1.0, Y=-11.0, Z=SERVO_Z_CTR
    translate([-6.5, -11.0, SERVO_Z_CTR])
        rotate([0, 90, 0])
            rotate([0, 0, 90])
                children();
}

// --- 5. Removable Rear Service Plate (3x 9g Servo Cradles) ---
module dominant_rear_plate() {
    difference() {
        union() {
            // Base plate Z = -39.5 .. -36.0
            translate([0, 0, REAR_PLATE_Z])
                rounded_plate(MOD_W, MOD_H, REAR_PLATE_T, r=4.0);

            // 3 integrated servo cradles clipped strictly to 60x60 mm footprint
            intersection() {
                translate([0, 0, REAR_PLATE_Z])
                    rounded_plate(MOD_W, MOD_H, 25.0, r=4.0);
                union() {
                    place_pan_servo()    servo_cradle_saddle(wall=2.0);
                    place_tilt_servo()   servo_cradle_saddle(wall=2.0);
                    place_eyelid_servo() servo_cradle_saddle(wall=2.0);
                }
            }
        }

        // Trim any cradle protrusion below Z = REAR_PLATE_Z
        translate([-40, -40, REAR_PLATE_Z - 10]) cube([80, 80, 10]);

        // Clear all 3 servo pockets cleanly
        place_pan_servo()    sg90_servo(tol=TOL_PRESS);
        place_tilt_servo()   sg90_servo(tol=TOL_PRESS);
        place_eyelid_servo() sg90_servo(tol=TOL_PRESS);

        // Clear 4 corner standoffs above the rear plate inner face (Z > -36.0)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * BOLT_XY, sy * BOLT_XY, REAR_PLATE_Z + REAR_PLATE_T])
                cylinder(d=10.4, h=20.0);
            translate([sx * BOLT_XY, sy * BOLT_XY, REAR_PLATE_Z - 1])
                cylinder(d=M3_CLEAR_D, h=REAR_PLATE_T + 3);
        }

        // Rear cable routing slot (center-right)
        translate([12.0, 14.0, REAR_PLATE_Z - 1])
            linear_extrude(height=REAR_PLATE_T + 2)
                rounded_rect_2d(14.0, 10.0, r=3.0);
    }
}

// --- Full Assembly Visualisation (with posed eyeball, eyelids, servos & pushrods) ---
module dominant_assembly(pan=0, tilt=0, lid_open=0.75) {
    // Kinematic angles (0.0 = blink closed, 0.35 = squint, 0.75 = neutral open, 1.0 = startled wide)
    upper_rot = -2 + lid_open * 52;   // -2 deg (closed) to +50 deg (wide)
    lower_rot =  2 - lid_open * 38;   // +2 deg (closed) to -36 deg (wide)
    pan_srv_ang  = asin(clamp_val(R_PAN_LEVER * sin(pan) / R_SERVO_HORN, -0.95, 0.95));
    tilt_srv_ang = asin(clamp_val(R_TILT_LEVER * sin(tilt) / R_SERVO_HORN, -0.95, 0.95));
    lid_srv_ang  = (0.5 - lid_open) * 44;

    color([0.18, 0.18, 0.20]) dominant_housing();
    color([0.22, 0.25, 0.28]) dominant_rear_plate();

    translate([0, 0, EYE_Z_CTR]) {
        // Pan yoke
        rotate([0, pan, 0]) {
            color([0.65, 0.68, 0.72]) dominant_pan_yoke();
            // Eyeball (tilts inside pan yoke)
            rotate([-tilt, 0, 0])
                color([0.92, 0.90, 0.85]) eyeball_shell("gimbal");
        }
        // Eyelids (concentric on X-axis)
        rotate([-upper_rot, 0, 0])
            color([0.78, 0.48, 0.45]) eyelid_core(true);
        rotate([-lower_rot, 0, 0])
            color([0.72, 0.42, 0.40]) eyelid_core(false);
    }

    // 3x SG90/MG90S servos
    color([0.15, 0.35, 0.75, 0.85]) {
        place_pan_servo()    sg90_servo(show_horn=true, horn_ang=180 + pan_srv_ang);
        place_tilt_servo()   sg90_servo(show_horn=true, horn_ang=180 - tilt_srv_ang);
        place_eyelid_servo() sg90_servo(show_horn=true, horn_ang=lid_srv_ang);
    }

    // Visual pushrods
    color([0.85, 0.85, 0.88]) {
        // Pan pushrod
        pushrod_vis([11.5, -1.0, SERVO_Z_CTR + R_SERVO_HORN*sin(pan_srv_ang)],
                    [R_PAN_LEVER*cos(pan), 0, EYE_Z_CTR - 9.8 + R_PAN_LEVER*sin(pan)]);
        // Tilt pushrod
        pushrod_vis([-1.0, 11.5, SERVO_Z_CTR + R_SERVO_HORN*sin(tilt_srv_ang)],
                    [0, R_TILT_LEVER*cos(tilt), EYE_Z_CTR - 7.2 + R_TILT_LEVER*sin(tilt)]);
        // Upper & lower lid pushrods
        pushrod_vis([-1.0, -1.0, SERVO_Z_CTR + R_SERVO_HORN*sin(lid_srv_ang)],
                    [-5.5, R_LID_UPPER, EYE_Z_CTR - 7.5 + R_LID_UPPER*sin(upper_rot - 15)]);
        pushrod_vis([-1.0, -4.0, SERVO_Z_CTR + 7.0*sin(lid_srv_ang)],
                    [-5.5, -R_LID_LOWER, EYE_Z_CTR - 7.5 - R_LID_LOWER*sin(lower_rot + 10)]);
    }
}

function clamp_val(v, lo, hi) = max(lo, min(hi, v));

// --- Standalone Part Dispatcher (in print orientation, Z=0 on build plate) ---
if (PART == "housing") {
    // Print face-down (front bezel at Z=0, standoffs growing +Z)
    rotate([180, 0, 0]) dominant_housing();
} else if (PART == "pan_yoke") {
    // Print flat on rear arch
    translate([0, 0, 16.5]) dominant_pan_yoke();
} else if (PART == "eyelid_upper") {
    translate([0, 0, 3.5]) eyelid_core(true);
} else if (PART == "eyelid_lower") {
    translate([0, 0, 3.5]) eyelid_core(false);
} else if (PART == "rear_plate") {
    translate([0, 0, -REAR_PLATE_Z]) dominant_rear_plate();
} else if (PART == "horn_single") {
    servo_horn_single(r_arm=R_SERVO_HORN);
} else if (PART == "horn_eyelid") {
    servo_horn_eyelid(r_upper=10.0, r_lower=7.0);
} else {
    dominant_assembly(PAN_ANG, TILT_ANG, LID_OPEN);
}
