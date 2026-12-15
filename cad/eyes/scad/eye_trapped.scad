// ============================================================================
// HUMAN ON DISPLAY — W7 Trapped Eye Module (Pan-Only, Ultra-Compact)
// Position on board: (505, 360) area (half-buried inside gear cluster)
// Envelope: 38.0 x 38.0 mm chamfered front bezel (clears adjacent gears),
//           44.0 x 54.0 mm rear service plate behind board, 38.5 mm depth behind Z=0
// Servo: 1x 9g (SG90/MG90S), pan +/-32 deg via direct rear pushrod
//
// Printable parts (set PART):
//   "housing"    : Ultra-compact chamfered bezel + Y-axis pivot bosses + standoffs
//   "rear_plate" : Removable rear service plate with 1 integrated pan servo cradle
//   "assembly"   : Full posed visualisation (reuses eyeball_24mm("trapped"))
// ============================================================================

include <eye_params.scad>
use <eyeball_24mm.scad>

PART    = "assembly";
PAN_ANG = 0;   // -32 .. +32 deg

T_DEPTH    = 38.5;
T_REAR_Z   = -T_DEPTH;
T_SRV_Z    = -29.0;
T_R_LEVER  = 10.5;
T_R_HORN   = 8.0;

// --- Servo placement (lying flat, 12mm along Z, spline along +Y, horn pointing +X) ---
module place_trapped_servo() {
    // Body X in [-14.0, +8.5], spline at X=+2.5, horn (r=8mm) tip at X=+10.5
    // Spline base at Y=-5.5, body Y in [-28.2, -5.5]
    translate([2.5, -5.5, T_SRV_Z])
        rotate([-90, 0, 0])
            children();
}

// --- 1. Ultra-Compact Chamfered Front Housing ---
module trapped_housing() {
    difference() {
        union() {
            // Compact 38x38 mm chamfered octagonal front bezel (Z = -4.5 .. 0)
            translate([0, 0, -4.5])
                linear_extrude(height=4.5)
                    offset(r=2.0) offset(r=-2.0)
                        polygon([
                            [-12, -19], [12, -19], [19, -12], [19, 12],
                            [12, 19], [-12, 19], [-19, 12], [-19, -12]
                        ]);

            // Rear sub-flange (behind board at Z = -12..-4.5) widening to rear plate standoffs
            translate([0, -5.0, -10.0])
                rounded_plate(44.0, 52.0, 5.5, r=3.5);

            // 4 corner standoffs to rear service plate (Z = -35.0 .. -10.0)
            for (sx = [-17.0, 17.0], sy = [-26.0, 16.0]) {
                translate([sx, sy, T_REAR_Z + REAR_PLATE_T])
                    cylinder(d=8.4, h=25.0);
            }

            // Internal Y-axis pan pivot bosses (Y = +/-14.8, Z = EYE_Z_CTR)
            for (sy = [-1, 1]) {
                translate([-4.5, sy * 13.8 - (sy > 0 ? 0 : 4.2), -11.0])
                    cube([9.0, 4.2, 8.5]);
            }
        }

        // Tight 26.8 mm front aperture clearing 24mm eyeball
        translate([0, 0, -14.0])
            cylinder(d=26.8, h=17.0);
        translate([0, 0, -1.8])
            cylinder(d1=26.8, d2=29.2, h=2.0);

        // Y-axis pan pivot bores (M2 clearance)
        translate([0, 0, EYE_Z_CTR])
            rotate([90, 0, 0])
                cylinder(d=M2_CLEAR_D, h=40.0, center=true);

        // 4 corner M3 rear service plate screw holes
        for (sx = [-17.0, 17.0], sy = [-26.0, 16.0]) {
            translate([sx, sy, T_REAR_Z + REAR_PLATE_T - 0.5])
                cylinder(d=M3_TAP_D, h=12.0);
        }

        // 2x M3 board mounting holes on rear sub-flange
        for (sx = [-17.0, 17.0]) {
            translate([sx, -5.0, -12.0])
                cylinder(d=M3_CLEAR_D, h=10.0);
        }
    }
}

// --- 2. Removable Rear Service Plate (1x 9g Pan Servo Cradle) ---
module trapped_rear_plate() {
    difference() {
        union() {
            translate([0, -5.0, T_REAR_Z])
                rounded_plate(44.0, 54.0, REAR_PLATE_T, r=3.5);

            place_trapped_servo() servo_cradle_saddle(wall=2.0);
        }

        translate([-35, -45, T_REAR_Z - 10]) cube([70, 90, 10]);

        place_trapped_servo() sg90_servo(tol=TOL_PRESS);

        // 4 corner M3 clearance holes
        for (sx = [-17.0, 17.0], sy = [-26.0, 16.0]) {
            translate([sx, sy, T_REAR_Z - 1])
                cylinder(d=M3_CLEAR_D, h=REAR_PLATE_T + 3);
        }

        // Cable exit slot
        translate([0, 10.0, T_REAR_Z - 1])
            linear_extrude(height=REAR_PLATE_T + 2)
                rounded_rect_2d(14.0, 8.0, r=2.5);
    }
}

// --- Assembly Visualisation ---
module trapped_assembly(pan=0) {
    pan_srv_ang = asin(max(-0.95, min(0.95, T_R_LEVER * sin(pan) / T_R_HORN)));

    color([0.22, 0.22, 0.24]) trapped_housing();
    color([0.26, 0.29, 0.31]) trapped_rear_plate();

    translate([0, 0, EYE_Z_CTR])
        rotate([0, pan, 0])
            color([0.86, 0.84, 0.78]) eyeball_shell("trapped");

    color([0.15, 0.35, 0.75, 0.85])
        place_trapped_servo() sg90_servo(show_horn=true, horn_ang=-pan_srv_ang);

    color([0.85, 0.85, 0.88])
        pushrod_vis([10.5, 0.0, T_SRV_Z + T_R_HORN * sin(pan_srv_ang)],
                    [T_R_LEVER * cos(pan), 0, EYE_Z_CTR - 7.2 + T_R_LEVER * sin(pan)]);
}

if (PART == "housing") {
    rotate([180, 0, 0]) trapped_housing();
} else if (PART == "rear_plate") {
    translate([0, 5.0, -T_REAR_Z]) trapped_rear_plate();
} else {
    trapped_assembly(PAN_ANG);
}
