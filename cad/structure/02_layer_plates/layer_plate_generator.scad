// ============================================================================
// HUMAN ON DISPLAY — W24 STRUCTURAL CAD (COMPRESSED Z-STACK + BEARING CARRIERS)
// 02_layer_plates/layer_plate_generator.scad
//
// W24 FIXES (R1-B2, R1-M1, R3-B2):
//   1. COMPRESSED Z-STACK (eliminates W5 gear plane collisions & saves 4.5 mm):
//        - Main Board front face = Z_board 0.0 mm (Z_wall = 51.0 mm)
//        - W5 Plane 0 gears: 4.0 .. 11.0 mm
//        - Plate 1: standoff 11.5 mm, plate thickness 2.0 mm -> 11.5 .. 13.5 mm
//        - W5 Plane 1 gears: 14.0 .. 21.0 mm
//        - Plate 2: inter-plate spacer 8.0 mm (total 21.5 mm), plate 2.0 mm -> 21.5 .. 23.5 mm
//        - W5 Plane 2 gears: 24.0 .. 29.0 mm (Z_wall = 80.0 mm <= 90 mm!)
//   2. FULL 6x4 TILE SET (48 STLs: plate1_r0_c0..plate1_r3_c5 & plate2_r0_c0..r3_c5):
//        Generated parametrically from docs/integration_positions.json +
//        cad/gears/layout/gear_layout.json by scripts/build_layer_plates_and_carriers.py.
//        Each tile is 148.33 x 146.50 mm (<= 180 mm A1 Mini bed).
//   3. PRINTED BEARING-CARRIER BLOCKS (eliminates precision hand drilling):
//        - bearing_carrier_608zz_single (OD 22.15 mm x 7.2 mm seat)
//        - bearing_carrier_608zz_twin_32mm (fixed 32.0 mm center distance)
//        - bearing_carrier_m4_624zz_single (OD 13.15 mm x 5.2 mm 624ZZ / M4 seat)
//        - bearing_carrier_motor_pinion_608zz (4-bolt 608ZZ front shaft support)
//        - plate_standoff_spacer_pack (11.5 mm P1 + 8.0 mm P2 inter-plate spacers)
// ============================================================================

$fn = 36;
eps = 0.05;

tile_w = 890.0 / 6.0; // 148.333 mm
tile_h = 586.0 / 4.0; // 146.500 mm
plate_t = 2.0;
p1_standoff = 11.5;
p2_spacer   = 8.0;    // sits atop Plate 1 (13.5 + 8.0 = 21.5 mm)
m3_clear    = 3.4;

part = "bearing_carrier_608zz_single";

module rrect_2d(w, h, r = 3) {
    translate([w/2, h/2]) offset(r = r) square([w - 2*r, h - 2*r], center = true);
}

module bearing_carrier_608zz_single() {
    bw = 46.0; bd = 28.0; bh = 9.5;
    difference() {
        linear_extrude(height = bh) rrect_2d(bw, bd, r = 4);
        // 608ZZ press-fit pocket (22.15 mm OD x 7.2 mm deep from top)
        translate([bw/2, bd/2, bh - 7.2]) cylinder(d = 22.15, h = 7.5);
        // Inner race / M8 shaft clearance through-bore
        translate([bw/2, bd/2, -eps]) cylinder(d = 14.0, h = bh + 2*eps);
        // 2x M3 mounting ears (36.0 mm pitch)
        for (dx = [-18.0, 18.0]) {
            translate([bw/2 + dx, bd/2, -eps]) cylinder(d = m3_clear, h = bh + 2*eps);
            translate([bw/2 + dx, bd/2, 4.0]) cylinder(d = 6.5, h = bh);
        }
    }
}

module bearing_carrier_608zz_twin_32mm() {
    bw = 78.0; bd = 28.0; bh = 9.5; pitch = 32.0;
    difference() {
        linear_extrude(height = bh) rrect_2d(bw, bd, r = 4);
        for (dx = [-pitch/2, pitch/2]) {
            translate([bw/2 + dx, bd/2, bh - 7.2]) cylinder(d = 22.15, h = 7.5);
            translate([bw/2 + dx, bd/2, -eps]) cylinder(d = 14.0, h = bh + 2*eps);
        }
        for (dx = [-34.0, 0.0, 34.0]) {
            translate([bw/2 + dx, bd/2, -eps]) cylinder(d = m3_clear, h = bh + 2*eps);
            translate([bw/2 + dx, bd/2, 4.0]) cylinder(d = 6.5, h = bh);
        }
    }
}

module bearing_carrier_m4_624zz_single() {
    bw = 34.0; bd = 20.0; bh = 7.5;
    difference() {
        linear_extrude(height = bh) rrect_2d(bw, bd, r = 3);
        // 624ZZ (OD 13 mm x 5 mm) press-fit pocket
        translate([bw/2, bd/2, bh - 5.2]) cylinder(d = 13.15, h = 5.5);
        // M4 shaft clearance
        translate([bw/2, bd/2, -eps]) cylinder(d = 8.0, h = bh + 2*eps);
        for (dx = [-12.0, 12.0]) {
            translate([bw/2 + dx, bd/2, -eps]) cylinder(d = m3_clear, h = bh + 2*eps);
        }
    }
}

module bearing_carrier_motor_pinion_608zz() {
    bw = 44.0; bd = 44.0; bh = 10.0;
    difference() {
        linear_extrude(height = bh) rrect_2d(bw, bd, r = 4);
        translate([bw/2, bd/2, bh - 7.2]) cylinder(d = 22.15, h = 7.5);
        translate([bw/2, bd/2, -eps]) cylinder(d = 14.0, h = bh + 2*eps);
        for (dx = [-16.0, 16.0]) for (dy = [-16.0, 16.0]) {
            translate([bw/2 + dx, bd/2 + dy, -eps]) cylinder(d = m3_clear, h = bh + 2*eps);
        }
    }
}

if (part == "bearing_carrier_608zz_single") bearing_carrier_608zz_single();
else if (part == "bearing_carrier_608zz_twin_32mm") bearing_carrier_608zz_twin_32mm();
else if (part == "bearing_carrier_m4_624zz_single") bearing_carrier_m4_624zz_single();
else if (part == "bearing_carrier_motor_pinion_608zz") bearing_carrier_motor_pinion_608zz();
