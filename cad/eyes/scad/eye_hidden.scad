// ============================================================================
// HUMAN ON DISPLAY — W7 Hidden Eye Reveal Module (Rotate-Out Swing Arm)
// Position on board: dark cavity inlet at (440, 330)
// Envelope: 60.0 x 56.0 mm face, 39.0 mm depth behind Z=0 front surface plane
// Mechanism: Direct-drive Z-axis rotary swing arm (1x 9g servo, whisper-quiet,
//            zero linear-rail stiction). Eyeball hides completely behind the
//            opaque left shroud when someone is present, and swings into the
//            dark recessed viewing window when the room is empty.
//
// Printable parts (set PART):
//   "housing"    : Dark-cavity front bezel with opaque left hiding shroud + standoffs
//   "swing_arm"  : Stepped curved reveal arm (20T spline hub -> eyeball M3 boss)
//   "rear_plate" : Removable rear service plate with vertical Z-axis servo cradle
//   "assembly"   : Full posed visualisation (REVEAL = 0.0 retracted .. 1.0 peeking)
// ============================================================================

include <eye_params.scad>
use <eyeball_24mm.scad>

PART   = "assembly";
REVEAL = 1.0;   // 0.0 = retracted behind shroud, 1.0 = peeking in cavity window

H_MOD_W   = 60.0;
H_MOD_H   = 56.0;
H_DEPTH   = 39.0;
H_REAR_Z  = -H_DEPTH;

PIV_X     = -10.0;
PIV_Y     = -16.0;
ARM_R     = 20.0;
EYE_HID_Z = -16.5;   // front pole at Z = -4.5 mm (0.5 mm clear behind Z=-4..0 cover plate!)
ANG_HIDE  = 128.0;   // deg from +X (eyeball center at X=-22.3, Y=-0.2, 100% hidden behind shroud)
ANG_PEEK  =  42.0;   // deg from +X (eyeball center at X=+4.9,  Y=-2.6, centered in window)

// Servo placement: spline pointing +Z, base at Z = -35.5 (sits on inner face of rear plate)
// Wait: 35.5 - 29.5 = -6.0 mm spline top, so spline base at Z = -35.5 + 22.7 = -12.8 mm!
SRV_SPLINE_Z = -12.8;

module place_hidden_servo() {
    translate([PIV_X, PIV_Y, SRV_SPLINE_Z])
        rotate([0, 0, 180])
            children();
}

// --- 1. Dark-Cavity Housing with Opaque Left Hiding Shroud ---
module hidden_housing() {
    difference() {
        union() {
            // Front bezel & opaque left shroud plate (Z = -4.0 .. 0.0)
            translate([0, 0, -4.0])
                rounded_plate(H_MOD_W, H_MOD_H, 4.0, r=4.0);

            // 4 corner standoffs to rear service plate (Z = -35.5 .. -4.0)
            for (sx = [-24.5, 24.5], sy = [-22.5, 22.5]) {
                translate([sx, sy, H_REAR_Z + REAR_PLATE_T])
                    cylinder(d=9.0, h=31.5);
            }

            // Light-baffle side wall on right & top to keep cavity pitch dark inside
            translate([24.0, -22.0, -35.5]) cube([4.0, 44.0, 31.5]);
            translate([-24.0, 22.0, -35.5]) cube([48.0, 4.0, 31.5]);
        }

        // Recessed viewing window on the RIGHT side ONLY (X in [-4, +20], Y in [-15, +11])
        // Left side (X in [-30, -4]) stays SOLID OPAQUE to completely hide retracted eyeball!
        translate([8.0, -2.0, -6.0])
            linear_extrude(height=8.0)
                rounded_rect_2d(24.0, 26.0, r=6.0);

        // Bevel on viewing window front edge
        translate([8.0, -2.0, -1.6])
            linear_extrude(height=2.0, scale=1.08)
                rounded_rect_2d(24.0, 26.0, r=6.0);

        // 4 corner M3 rear service plate screw holes
        for (sx = [-24.5, 24.5], sy = [-22.5, 22.5]) {
            translate([sx, sy, H_REAR_Z + REAR_PLATE_T - 0.5])
                cylinder(d=M3_TAP_D, h=14.0);
        }

        // 4 front board-mounting holes (M3 at +/-24.5, +/-11.0)
        for (sx = [-24.5, 24.5], sy = [-11.0, 11.0]) {
            translate([sx, sy, -5.5])
                cylinder(d=M3_CLEAR_D, h=7.0);
        }
    }
}

// --- 2. Stepped Swing-Out Reveal Arm ---
// Local origin: servo spline center at (0, 0, 0) (corresponding to Z = SRV_SPLINE_Z + 5.0 = -7.8)
// Arm extends along +X by ARM_R = 20.0 mm and steps down to Z_local = -20.2 (module Z = -28.0)
// to hold eyeball("hidden") rear M3 boss cleanly!
module hidden_swing_arm() {
    z_step = (EYE_HID_Z - 11.5) - (SRV_SPLINE_Z + 5.0); // -28.0 - (-7.8) = -20.2 mm
    difference() {
        union() {
            // Servo spline hub at Z_local = -2.5 .. +1.0
            translate([0, 0, -2.5])
                cylinder(d=9.4, h=3.5);

            // Upper radial arm (clear of servo gearbox boss)
            hull() {
                translate([0, 0, -2.5]) cylinder(d=8.0, h=3.2);
                translate([ARM_R, 0, -2.5]) cylinder(d=8.0, h=3.2);
            }

            // Vertical drop strut at X = ARM_R (outside servo body radius)
            translate([ARM_R - 4.0, -3.5, z_step - 3.0])
                cube([8.0, 7.0, -z_step + 3.5]);

            // Eyeball mounting pad at (ARM_R, 0, z_step - 3.0 .. z_step)
            translate([ARM_R, 0, z_step - 3.2])
                cylinder(d=11.0, h=3.2);

            // Anti-rotation key rib mating with eyeball("hidden") rear slot
            translate([ARM_R - 1.0, -4.2, z_step - 0.2])
                cube([2.0, 8.4, 2.0]);
        }

        // 20T servo spline bore (4.8mm + slight fit)
        translate([0, 0, -3.5])
            cylinder(d=SRV_SPLINE_D + 0.15, h=5.5);
        // Center M2 servo horn retaining screw bore
        translate([0, 0, -3.5])
            cylinder(d=2.4, h=6.0);

        // M3 clearance hole for bolting eyeball("hidden") onto the pad
        translate([ARM_R, 0, z_step - 4.5])
            cylinder(d=M3_CLEAR_D, h=6.0);
    }
}

// --- 3. Removable Rear Service Plate (1x Vertical Z-Axis Servo Cradle) ---
module hidden_rear_plate() {
    difference() {
        union() {
            translate([0, 0, H_REAR_Z])
                rounded_plate(H_MOD_W, H_MOD_H, REAR_PLATE_T, r=4.0);

            // Vertical servo cradle rising from rear plate (Z = -35.5 .. -17.0)
            place_hidden_servo()
                servo_cradle_saddle(wall=2.2);
        }

        translate([-40, -40, H_REAR_Z - 10]) cube([80, 80, 10]);

        // Clear servo pocket + M2 tab screw holes
        place_hidden_servo() {
            sg90_servo(tol=TOL_PRESS);
            body_x0 = -(SRV_L - SRV_SPLINE_X);
            for (sx = [body_x0 - (SRV_TAB_L - SRV_L)/2 + 2.35,
                       SRV_SPLINE_X + (SRV_TAB_L - SRV_L)/2 - 2.35]) {
                translate([sx, 0, -SRV_H_BODY + SRV_TAB_Z - 10.0])
                    cylinder(d=M2_TAP_D, h=14.0);
            }
        }

        // 4 corner M3 clearance holes
        for (sx = [-24.5, 24.5], sy = [-22.5, 22.5]) {
            translate([sx, sy, H_REAR_Z - 1])
                cylinder(d=M3_CLEAR_D, h=REAR_PLATE_T + 3);
        }

        // Cable exit slot
        translate([12.0, -14.0, H_REAR_Z - 1])
            linear_extrude(height=REAR_PLATE_T + 2)
                rounded_rect_2d(12.0, 8.0, r=2.5);
    }
}

// --- Full Assembly Visualisation ---
module hidden_assembly(reveal=1.0) {
    ang = ANG_HIDE + reveal * (ANG_PEEK - ANG_HIDE);

    color([0.16, 0.16, 0.18]) hidden_housing();
    color([0.22, 0.25, 0.28]) hidden_rear_plate();

    color([0.15, 0.35, 0.75, 0.85])
        place_hidden_servo() sg90_servo(show_horn=false);

    translate([PIV_X, PIV_Y, SRV_SPLINE_Z + 5.0])
        rotate([0, 0, ang]) {
            color([0.60, 0.63, 0.68]) hidden_swing_arm();
            translate([ARM_R, 0, EYE_HID_Z - (SRV_SPLINE_Z + 5.0)])
                color([0.88, 0.86, 0.80]) eyeball_shell("hidden");
        }
}

if (PART == "housing") {
    rotate([180, 0, 0]) hidden_housing();
} else if (PART == "swing_arm") {
    // Print on its flat side (Y-axis down) for maximum bending strength and zero supports!
    rotate([90, 0, 0]) translate([0, 4.0, 0]) hidden_swing_arm();
} else if (PART == "rear_plate") {
    translate([0, 0, -H_REAR_Z]) hidden_rear_plate();
} else {
    hidden_assembly(REVEAL);
}
