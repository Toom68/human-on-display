// ============================================================================
// HUMAN ON DISPLAY — W6 STRUCTURAL CAD
// 04_wall_mounting/wall_mounting.scad
// Modular 150 mm French Cleat system (fits inside Z=0..12 mm rear recess),
// 3 sections = 450 mm (AU stud spacing), 4 sections = 600 mm (AU stud spacing).
// Rated for 12 kg artwork (PETG, 6 perimeters, >=40% gyroid; or Bunnings
// aluminium/timber cleat alternative documented in STRUCTURE.md).
// ============================================================================

$fn = 36;
eps = 0.05;

sec_len  = 150.0;  // 150 mm modular section (fits A1 Mini 180 mm bed)
cleat_h  = 48.0;   // Vertical height of each cleat half (mm)
cleat_t  = 10.0;   // Thickness (fits inside 12.0 mm rear frame recess!)
bevel_h  = 10.0;   // 45-deg bevel vertical height (= cleat_t)
m5_clear = 5.5;    // M5 bolt / 10G wall screw clearance
csk_d    = 11.0;   // Countersink head dia
csk_h    = 4.0;    // Countersink depth

key_l    = 8.0;    // Alignment tenon length
key_w    = 14.0;   // Alignment tenon height
key_t    = 5.0;    // Alignment tenon thickness
key_tol  = 0.25;

part = "french_cleat_wall_section";

// 2D cross-section of a single French cleat rail:
// X = 0..cleat_t (0 = flat mounting face, cleat_t = outer face)
// Y = 0..cleat_h (0 = flat base, cleat_h = sharp 45-deg engagement tip)
module cleat_profile_2d() {
    polygon([
        [0, 0],
        [cleat_t, 0],
        [cleat_t, cleat_h - bevel_h],   // top of outer face (Y=38)
        [0, cleat_h]                    // 45-deg beveled top edge (Y=48)
    ]);
}

module french_cleat_section(is_wall = true) {
    difference() {
        union() {
            // Extrude cleat profile along X = 0..sec_len
            rotate([90, 0, 90])
                linear_extrude(height = sec_len)
                    cleat_profile_2d();
            // Male alignment tenon on +X end (centered in solid lower body)
            translate([sec_len - eps, (cleat_t - key_t)/2, 12.0])
                cube([key_l + eps, key_t, key_w]);
        }

        // Female alignment mortise on X=0 end
        translate([-eps, (cleat_t - key_t)/2 - key_tol, 12.0 - key_tol])
            cube([key_l + key_tol + eps, key_t + 2*key_tol, key_w + 2*key_tol]);

        // 3x mounting holes at X = 25, 75, 125 mm (50 mm pitch across joined rails!)
        for (hx = [25.0, 75.0, 125.0]) {
            // Through hole along Y (thickness axis: Y=0 is mounting face, Y=cleat_t is exposed face)
            translate([hx, -eps, 18.0])
                rotate([-90, 0, 0])
                    cylinder(d = m5_clear, h = cleat_t + 2*eps);
            // Countersink on exposed face (Y = cleat_t) so screw heads never foul mating cleat
            translate([hx, cleat_t - csk_h, 18.0])
                rotate([-90, 0, 0])
                    cylinder(d1 = m5_clear, d2 = csk_d, h = csk_h + eps);
            // Optional secondary alignment hole on wall half for masonry/toggle versatility
            if (is_wall) {
                translate([hx, cleat_t - 0.8, 30.0])
                    rotate([-90, 0, 0])
                        cylinder(d = 2.0, h = 1.0); // subtle witness dimple marking wall-side
            }
        }
    }
}

// ============================================================================
// Secondary Safety Tether Anchor (bolted through backing board with 2x M5)
// Prevents accidental knock-off even if bumped upward off the French cleat.
// ============================================================================
module safety_tether_anchor() {
    bw = 54.0;
    bh = 28.0;
    bt = 8.0;
    difference() {
        union() {
            // Flat bolt plate
            translate([0, 0, 0])
                cube([bw, bh, bt]);
            // Raised tether eyelet boss at center
            translate([bw/2, bh/2, 0])
                cylinder(d = 20.0, h = 10.0);
        }
        // 2x M5 through-bolt holes (36 mm center-to-center)
        for (bx = [9.0, bw - 9.0]) {
            translate([bx, bh/2, -eps])
                cylinder(d = m5_clear, h = bt + 2*eps);
        }
        // Steel wire / carabiner eyelet hole (6.5 mm dia, horizontal through raised boss)
        translate([bw/2, bh/2, -eps])
            cylinder(d = 7.0, h = 11.0);
    }
}

// ============================================================================
// Bottom Wall-Leveling Spacer Pad (10 mm thick, keeps piece dead-plumb)
// ============================================================================
module wall_spacer_pad() {
    difference() {
        cylinder(d = 32.0, h = cleat_t);
        translate([0, 0, -eps])
            cylinder(d = 4.2, h = cleat_t + 2*eps);
        translate([0, 0, cleat_t - 3.5])
            cylinder(d = 8.5, h = 3.6);
    }
}

// ============================================================================
// Render selector
// ============================================================================
if (part == "french_cleat_wall_section") {
    french_cleat_section(is_wall = true);
} else if (part == "french_cleat_piece_section") {
    french_cleat_section(is_wall = false);
} else if (part == "safety_tether_anchor") {
    safety_tether_anchor();
} else if (part == "wall_spacer_pad") {
    wall_spacer_pad();
}
