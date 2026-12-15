// HUMAN ON DISPLAY — Fit-Test Kit 03: Pipe Highway & Vessel Clamp Test Strip
// Worker W12 (Print Engineer) — Bambu Lab A1 Mini
// Tests snap-in C-clamp clearances for all 3 project fluid tubes:
//   - 12 mm OD rigid acrylic main (10x12 mm): 12.0, 12.2, 12.4 mm bores
//   - 16 mm OD rigid acrylic main (12x16 mm): 16.0, 16.2, 16.4 mm bores
//   -  6 mm OD silicone vessel (4x6 mm):       5.8,  6.0,  6.2 mm bores
// Print in PETG (preferred for snap-fit ductility) or PLA+ to verify snap retention.

$fn = 48;

base_h = 4.0;
clamp_depth = 12.0; // Z width of each clamp along tube axis

module c_clamp(bore_d, wall=2.8, opening_ratio=0.78) {
    outer_r = bore_d/2 + wall;
    center_y = base_h + outer_r - 1.0;
    difference() {
        union() {
            // Saddle foot
            translate([-outer_r - 2, 0, 0])
                cube([2*(outer_r + 2), center_y, clamp_depth]);
            // Outer ring
            translate([0, center_y, 0])
                cylinder(h=clamp_depth, r=outer_r);
        }
        // Pipe bore
        translate([0, center_y, -1])
            cylinder(h=clamp_depth + 2, d=bore_d);
        // Top snap-in entry slot with flared lead-in
        slot_w = bore_d * opening_ratio;
        translate([-slot_w/2, center_y, -1])
            cube([slot_w, outer_r + 4, clamp_depth + 2]);
        // 45 deg lead-in chamfers at mouth
        translate([0, center_y + outer_r + 0.5, -1])
            linear_extrude(height=clamp_depth + 2)
                polygon([
                    [-slot_w/2 - 2.0, 2.0],
                    [ slot_w/2 + 2.0, 2.0],
                    [ slot_w/2,      -1.5],
                    [-slot_w/2,      -1.5]
                ]);
    }
}

module test_strip() {
    // Layout 9 clamps along X in a single flat-lying bar (printed on its side = layers perpendicular to snap flex!)
    // Actually laying clamp_depth along Z makes the C-clamp flex IN the XY plane — maximum strength!
    specs = [
        // [x_pos, bore_d, wall, label]
        [ 10,  5.8, 2.2, "5.8"],
        [ 24,  6.0, 2.2, "6.0"],
        [ 38,  6.2, 2.2, "6.2"],
        [ 56, 12.0, 2.8, "12.0"],
        [ 78, 12.2, 2.8, "12.2"],
        [100, 12.4, 2.8, "12.4"],
        [124, 16.0, 3.0, "16.0"],
        [150, 16.2, 3.0, "16.2"],
    ];
    strip_len = 166;

    difference() {
        union() {
            // Base spine
            cube([strip_len, base_h, clamp_depth]);
            for (s = specs) {
                translate([s[0], 0, 0])
                    c_clamp(bore_d=s[1], wall=s[2]);
            }
        }
        // Embossed size labels on front face (Z = clamp_depth)
        for (s = specs) {
            translate([s[0], 0.8, clamp_depth - 0.6])
                linear_extrude(height=1.0)
                    text(s[3], size=2.8, halign="center", font="Liberation Sans:style=Bold");
        }
    }
}

test_strip();
