// HUMAN ON DISPLAY — Fit-Test Kit 01: Gear Mesh & Bearing Bore Calibration
// Worker W12 (Print Engineer) — Bambu Lab A1 Mini (180x180x180mm, 0.4mm nozzle)
// Tests:
//   - Herringbone gear pairs at m=1.50 (16T+20T), m=1.75 (16T+20T), m=2.00 (14T+18T)
//     using BOSL2 gears.scad (20 deg PA, 25 deg helix, 0.15 mm backlash, 0.4 mm chamfers)
//   - Carrier base with exact BOSL2 gear_dist() shaft posts (4.90 mm OD for 5.2 mm bore)
//   - 608ZZ (22.0 mm OD) and MR105ZZ (10.0 mm OD) bearing pocket tolerance gauges
//
// Render parts via -D 'PART="carrier"' | "m150" | "m175" | "m200"

include <BOSL2/std.scad>
include <BOSL2/gears.scad>

PART = "carrier";
$fn = 48;

pa = 20;
ha = 25;
bl = 0.15;
gear_h = 8.0;
pin_d = 4.85;
bore_d = 5.25;

// Compute exact BOSL2 centre distances (accounts for automatic profile shift)
cd_150 = gear_dist(mod=1.50, teeth1=16, teeth2=20, pressure_angle=pa, helical=ha);
cd_175 = gear_dist(mod=1.75, teeth1=16, teeth2=20, pressure_angle=pa, helical=ha);
cd_200 = gear_dist(mod=2.00, teeth1=14, teeth2=18, pressure_angle=pa, helical=ha);

module chamfered_hb_gear(mod, teeth, thickness=gear_h, shaft=bore_d) {
    // 0.4mm bottom/top chamfer via intersection with beveled cylinder
    outer_r = outer_radius(mod=mod, teeth=teeth, pressure_angle=pa, helical=ha) + 1.0;
    intersection() {
        spur_gear(
            mod=mod, teeth=teeth, thickness=thickness,
            pressure_angle=pa, helical=ha, herringbone=true,
            backlash=bl, shaft_diam=shaft, anchor=BOTTOM
        );
        union() {
            cylinder(h=0.4, r1=outer_r - 0.4, r2=outer_r);
            translate([0, 0, 0.4])
                cylinder(h=thickness - 0.8, r=outer_r);
            translate([0, 0, thickness - 0.4])
                cylinder(h=0.4, r1=outer_r, r2=outer_r - 0.4);
        }
    }
}

module gear_pair(mod, t1, t2) {
    // Place side by side separated cleanly on the build plate for printing
    r1 = outer_radius(mod=mod, teeth=t1, pressure_angle=pa, helical=ha);
    r2 = outer_radius(mod=mod, teeth=t2, pressure_angle=pa, helical=ha);
    gap = 4.0;
    chamfered_hb_gear(mod=mod, teeth=t1);
    translate([r1 + r2 + gap, 0, 0])
        chamfered_hb_gear(mod=mod, teeth=t2);
}

module carrier_plate() {
    base_x = 136;
    base_y = 84;
    base_h = 5.0;
    post_h = 10.5;

    difference() {
        union() {
            // Main plate with rounded corners
            linear_extrude(height=base_h)
                offset(r=3) offset(r=-3)
                    square([base_x, base_y]);

            // Row 1 (Y=20): Three gear pair shaft posts at exact BOSL2 gear_dist
            // Pair 1: m=1.50
            translate([16, 20, base_h - 0.1]) cylinder(h=post_h, d=pin_d);
            translate([16 + cd_150, 20, base_h - 0.1]) cylinder(h=post_h, d=pin_d);

            // Pair 2: m=1.75
            translate([60, 20, base_h - 0.1]) cylinder(h=post_h, d=pin_d);
            translate([60 + cd_175, 20, base_h - 0.1]) cylinder(h=post_h, d=pin_d);

            // Pair 3: m=2.00
            translate([16, 56, base_h - 0.1]) cylinder(h=post_h, d=pin_d);
            translate([16 + cd_200, 56, base_h - 0.1]) cylinder(h=post_h, d=pin_d);

            // Raised bosses for 608ZZ bearing gauge (height 7.5 mm total so 7mm bearing seats)
            for (i = [0:2]) {
                bx = 76 + i * 28;
                translate([bx, 56, 0])
                    cylinder(h=8.0, d=27.0);
            }
        }

        // 608ZZ bearing bores: 22.05, 22.15, 22.25 mm (through-hole with 1.5mm bottom lip)
        d608 = [22.05, 22.15, 22.25];
        for (i = [0:2]) {
            bx = 76 + i * 28;
            translate([bx, 56, 1.5])
                cylinder(h=8.0, d=d608[i]);
            translate([bx, 56, -1])
                cylinder(h=4.0, d=16.0); // finger push-out hole
        }

        // MR105ZZ bearing bores: 10.05, 10.15, 10.25 mm along top-left edge
        d105 = [10.05, 10.15, 10.25];
        for (i = [0:2]) {
            mx = 18 + i * 16;
            translate([mx, 74, 1.2])
                cylinder(h=5.0, d=d105[i]);
            translate([mx, 74, -1])
                cylinder(h=3.0, d=6.0);
        }

        // Embossed-recessed labels on top surface (0.6mm deep)
        translate([16, 5, base_h - 0.6])
            linear_extrude(height=1.0)
                text("m1.50", size=4.5, halign="left", font="Liberation Sans:style=Bold");
        translate([60, 5, base_h - 0.6])
            linear_extrude(height=1.0)
                text("m1.75", size=4.5, halign="left", font="Liberation Sans:style=Bold");
        translate([16, 38, base_h - 0.6])
            linear_extrude(height=1.0)
                text("m2.00", size=4.5, halign="left", font="Liberation Sans:style=Bold");
        translate([68, 74, base_h - 0.6])
            linear_extrude(height=1.0)
                text("608: .05  .15  .25", size=4.0, halign="left", font="Liberation Sans:style=Bold");
    }
}

if (PART == "carrier") {
    carrier_plate();
} else if (PART == "m150") {
    gear_pair(1.50, 16, 20);
} else if (PART == "m175") {
    gear_pair(1.75, 16, 20);
} else if (PART == "m200") {
    gear_pair(2.00, 14, 18);
}
