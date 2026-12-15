// ============================================================================
// HUMAN ON DISPLAY — W7 Simplified Pan/Tilt Eye Module (REV4 & Crossed-Out)
// Positions on board: REV4 (795, 330), Crossed-Out (110, 470)
// Envelope: 58.0 x 58.0 mm face, 39.5 mm depth behind Z=0 front surface plane
// Servos: 2x 9g (SG90/MG90S) on removable rear service plate (NO eyelids)
// Range: Pan +/-35 deg, Tilt +/-25 deg (Crossed-out offset applied in firmware)
//
// Printable parts (set PART):
//   "housing"    : Front bezel (with REV4 occluding gear mount holes) + standoffs
//   "rear_plate" : Removable rear service plate with 2 integrated servo cradles
//   "assembly"   : Full posed visualisation (reuses eyeball_24mm & pan_yoke)
// ============================================================================

include <eye_params.scad>
use <eyeball_24mm.scad>
use <eye_dominant.scad>

PART     = "assembly";
PAN_ANG  = 0;
TILT_ANG = 0;

S_MOD_W   = 58.0;
S_MOD_H   = 58.0;
S_BOLT_XY = 23.5;

// --- 1. Simplified Front Housing (no eyelid bosses, tighter 27mm aperture) ---
module simple_housing() {
    difference() {
        union() {
            // Front bezel plate (Z = -4.5 .. 0.0)
            translate([0, 0, -4.5])
                rounded_plate(S_MOD_W, S_MOD_H, 4.5, r=4.0);

            // 4 corner standoffs to rear service plate (Z = -36.0 .. -4.5)
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([sx * S_BOLT_XY, sy * S_BOLT_XY, -36.0])
                    cylinder(d=9.4, h=31.5);
            }

            // Internal Pan Yoke vertical pivot bosses (Y = +/-18.5, Z = EYE_Z_CTR)
            for (sy = [-1, 1]) {
                translate([-5.5, sy * 17.5 - (sy > 0 ? 0 : 4.5), -11.5])
                    cube([11.0, 4.5, 9.0]);
            }
        }

        // Central aperture (27.2 mm clears 24 mm eyeball cleanly without eyelids)
        translate([0, 0, -15.0])
            cylinder(d=27.2, h=18.0);
        // Chamfered front socket rim
        translate([0, 0, -2.0])
            cylinder(d1=27.2, d2=30.0, h=2.2);

        // Pan Yoke vertical pivot bores (M2 clearance along Y)
        translate([0, 0, EYE_Z_CTR])
            rotate([90, 0, 0])
                cylinder(d=M2_CLEAR_D, h=48.0, center=true);

        // 4 corner M3 rear service plate screw holes (self-tapping from rear)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * S_BOLT_XY, sy * S_BOLT_XY, -36.5])
                cylinder(d=M3_TAP_D, h=14.0);
        }

        // 4 front board-mounting / REV4 occluding-gear bracket holes (M3 at +/-23.5, +/-12.0)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * S_BOLT_XY, sy * 12.0, -6.0])
                cylinder(d=M3_CLEAR_D, h=8.0);
        }
    }
}

// --- 2. Removable Rear Service Plate (2x 9g Servo Cradles: Pan & Tilt) ---
module simple_rear_plate() {
    difference() {
        union() {
            translate([0, 0, REAR_PLATE_Z])
                rounded_plate(S_MOD_W, S_MOD_H, REAR_PLATE_T, r=4.0);

            // Pan & Tilt servo cradles clipped strictly to 58x58 mm footprint
            intersection() {
                translate([0, 0, REAR_PLATE_Z])
                    rounded_plate(S_MOD_W, S_MOD_H, 25.0, r=4.0);
                union() {
                    place_pan_servo()  servo_cradle_saddle(wall=2.0);
                    place_tilt_servo() servo_cradle_saddle(wall=2.0);
                }
            }
        }

        translate([-40, -40, REAR_PLATE_Z - 10]) cube([80, 80, 10]);

        place_pan_servo()  sg90_servo(tol=TOL_PRESS);
        place_tilt_servo() sg90_servo(tol=TOL_PRESS);

        // 4 corner M3 clearance holes + standoff clearance above inner face
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * S_BOLT_XY, sy * S_BOLT_XY, REAR_PLATE_Z + REAR_PLATE_T])
                cylinder(d=10.2, h=20.0);
            translate([sx * S_BOLT_XY, sy * S_BOLT_XY, REAR_PLATE_Z - 1])
                cylinder(d=M3_CLEAR_D, h=REAR_PLATE_T + 3);
        }

        // Open rear ventilation / cable routing cutout in unused -X,-Y quadrant
        translate([-13.0, -13.0, REAR_PLATE_Z - 1])
            linear_extrude(height=REAR_PLATE_T + 2)
                rounded_rect_2d(18.0, 18.0, r=4.0);
    }
}

// --- Full Assembly Visualisation ---
module simple_assembly(pan=0, tilt=0) {
    pan_srv_ang  = asin(max(-0.95, min(0.95, R_PAN_LEVER * sin(pan) / R_SERVO_HORN)));
    tilt_srv_ang = asin(max(-0.95, min(0.95, R_TILT_LEVER * sin(tilt) / R_SERVO_HORN)));

    color([0.20, 0.20, 0.22]) simple_housing();
    color([0.25, 0.28, 0.30]) simple_rear_plate();

    translate([0, 0, EYE_Z_CTR]) {
        rotate([0, pan, 0]) {
            color([0.65, 0.68, 0.72]) dominant_pan_yoke();
            rotate([-tilt, 0, 0])
                color([0.84, 0.83, 0.76]) eyeball_shell("gimbal"); // slightly cloudier REV4 tone
        }
    }

    color([0.15, 0.35, 0.75, 0.85]) {
        place_pan_servo()  sg90_servo(show_horn=true, horn_ang=180 + pan_srv_ang);
        place_tilt_servo() sg90_servo(show_horn=true, horn_ang=180 - tilt_srv_ang);
    }

    color([0.85, 0.85, 0.88]) {
        pushrod_vis([11.5, -1.0, SERVO_Z_CTR + R_SERVO_HORN*sin(pan_srv_ang)],
                    [R_PAN_LEVER*cos(pan), 0, EYE_Z_CTR - 9.8 + R_PAN_LEVER*sin(pan)]);
        pushrod_vis([-1.0, 11.5, SERVO_Z_CTR + R_SERVO_HORN*sin(tilt_srv_ang)],
                    [0, R_TILT_LEVER*cos(tilt), EYE_Z_CTR - 7.2 + R_TILT_LEVER*sin(tilt)]);
    }
}

if (PART == "housing") {
    rotate([180, 0, 0]) simple_housing();
} else if (PART == "rear_plate") {
    translate([0, 0, -REAR_PLATE_Z]) simple_rear_plate();
} else {
    simple_assembly(PAN_ANG, TILT_ANG);
}
