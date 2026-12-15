// ============================================================================
// HUMAN ON DISPLAY — W7 Printable Paintable 24mm Eyeball Shell
// Variants:
//   "gimbal"  : 2-axis pan/tilt eyeball (Dominant, REV4, Crossed-out)
//               X-axis M2 pivot bores + rear tilt pushrod lug (+Y)
//   "trapped" : 1-axis pan-only eyeball (Trapped eye)
//               Y-axis M2 pivot bores + rear pan pushrod lug (+X)
//   "hidden"  : Fixed/swung eyeball (Hidden reveal eye)
//               Solid rear M3 bolt boss + anti-rotation keyway slot
// Print orientation: flat rear face on build plate, 0.12mm layer height, PLA.
// ============================================================================

include <eye_params.scad>

PART = "gimbal"; // "gimbal" | "trapped" | "hidden"

module eyeball_shell(variant="gimbal") {
    difference() {
        union() {
            // Main 24mm sphere shell, truncated cleanly at rear Z = -9.5 for printability
            intersection() {
                sphere(r=EYE_R, $fn=72);
                translate([-20, -20, -9.5]) cube([40, 40, 30]);
            }

            if (variant == "gimbal") {
                // Rear tilt pushrod clevis lug at Y = +R_TILT_LEVER, Z = -7.2
                hull() {
                    translate([0, R_TILT_LEVER - 3.8, -6.0])
                        rotate([0, 90, 0]) cylinder(d=4.8, h=4.2, center=true);
                    translate([0, R_TILT_LEVER, -7.2])
                        rotate([0, 90, 0]) cylinder(d=4.4, h=3.6, center=true);
                }
            }

            if (variant == "trapped") {
                // Rear pan pushrod clevis lug at X = +10.5, Z = -7.2
                hull() {
                    translate([10.5 - 3.5, 0, -6.0])
                        rotate([90, 0, 0]) cylinder(d=4.8, h=4.2, center=true);
                    translate([10.5, 0, -7.2])
                        rotate([90, 0, 0]) cylinder(d=4.4, h=3.6, center=true);
                }
            }

            if (variant == "hidden") {
                // Rear M3 mounting boss for hidden swing arm
                translate([0, 0, -11.5])
                    cylinder(d=9.0, h=4.0);
            }
        }

        // Hollow interior (low rotational inertia)
        if (variant != "hidden") {
            translate([0, 0, 0.4])
                sphere(r=EYE_R - EYE_WALL, $fn=64);
            // Open rear cavity so no trapped internal supports
            translate([0, 0, -14.0])
                cylinder(d=12.8, h=8.5);
        } else {
            // Hidden variant: hollow front cavity, keep rear boss completely solid
            translate([0, 0, 2.0])
                sphere(r=EYE_R - EYE_WALL - 1.2, $fn=48);
        }

        // Recessed 11mm iris aperture on front pole (+Z) for painting + clear resin cornea
        translate([0, 0, EYE_R - IRIS_DEPTH - 0.6])
            cylinder(d=IRIS_D, h=5.0);
        // Subtle inner pupil guide dimple (3.8 mm, 0.6 mm deeper)
        translate([0, 0, EYE_R - IRIS_DEPTH - 1.2])
            cylinder(d=3.8, h=2.0);

        if (variant == "gimbal") {
            // Side horizontal tilt pivot bores (X-axis, M2 / 2mm steel pin)
            rotate([0, 90, 0])
                cylinder(d=M2_TAP_D, h=EYE_D + 4, center=true);
            // Pushrod wire hole through rear tilt lug
            translate([0, R_TILT_LEVER, -7.2])
                rotate([0, 90, 0])
                    cylinder(d=WIRE_HOLE_D, h=8.0, center=true);
        }

        if (variant == "trapped") {
            // Vertical pan pivot bores (Y-axis, M2 / 2mm steel pin)
            rotate([90, 0, 0])
                cylinder(d=M2_TAP_D, h=EYE_D + 4, center=true);
            // Pushrod wire hole through rear pan lug
            translate([10.5, 0, -7.2])
                rotate([90, 0, 0])
                    cylinder(d=WIRE_HOLE_D, h=8.0, center=true);
        }

        if (variant == "hidden") {
            // Rear M3 threaded bore + anti-rotation slot
            translate([0, 0, -12.5])
                cylinder(d=M3_TAP_D, h=8.0);
            translate([-1.2, -5.0, -12.0])
                cube([2.4, 10.0, 2.2]);
        }
    }
}

// Standalone export in print orientation (rear flat at Z=0)
if (PART == "gimbal") {
    translate([0, 0, 9.5]) eyeball_shell("gimbal");
} else if (PART == "trapped") {
    translate([0, 0, 9.5]) eyeball_shell("trapped");
} else if (PART == "hidden") {
    translate([0, 0, 11.5]) eyeball_shell("hidden");
}
