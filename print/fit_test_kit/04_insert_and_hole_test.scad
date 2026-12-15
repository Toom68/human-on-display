// HUMAN ON DISPLAY — Fit-Test Kit 04: Heat-Set Insert & Fastener Hole Calibration
// Worker W12 (Print Engineer) — Bambu Lab A1 Mini
// Row 1 (Heat-set brass inserts, 7 mm deep + 0.5 mm lead-in chamfer):
//   M3 (nom 4.0): 3.8, 4.0, 4.2 mm
//   M4 (nom 5.6): 5.4, 5.6, 5.8 mm
//   M5 (nom 6.4): 6.2, 6.4, 6.6 mm
// Row 2 (Direct screw self-tap / clearance through-holes):
//   M3: 2.8, 3.2, 3.4 mm
//   M4: 3.8, 4.2, 4.4 mm
//   M5: 4.8, 5.2, 5.4 mm

$fn = 36;

block_x = 136;
block_y = 48;
block_h = 10.0;

insert_holes = [
    [12, 3.8, "3.8"], [26, 4.0, "4.0"], [40, 4.2, "4.2"],
    [56, 5.4, "5.4"], [70, 5.6, "5.6"], [84, 5.8, "5.8"],
    [100, 6.2, "6.2"], [114, 6.4, "6.4"], [128, 6.6, "6.6"],
];

screw_holes = [
    [12, 2.8, "2.8"], [26, 3.2, "3.2"], [40, 3.4, "3.4"],
    [56, 3.8, "3.8"], [70, 4.2, "4.2"], [84, 4.4, "4.4"],
    [100, 4.8, "4.8"], [114, 5.2, "5.2"], [128, 5.4, "5.4"],
];

difference() {
    linear_extrude(height=block_h)
        offset(r=2.5) offset(r=-2.5)
            square([block_x, block_y]);

    // Row 1 (Y=35): Heat-set insert blind pockets (7.5 mm deep + top lead-in chamfer)
    for (h = insert_holes) {
        translate([h[0], 35, block_h - 7.5])
            cylinder(h=8.0, d=h[1]);
        // Lead-in chamfer
        translate([h[0], 35, block_h - 0.6])
            cylinder(h=0.7, d1=h[1], d2=h[1] + 0.9);
        // Label
        translate([h[0], 42.0, block_h - 0.6])
            linear_extrude(height=1.0)
                text(h[2], size=3.2, halign="center", font="Liberation Sans:style=Bold");
    }

    // Row 2 (Y=14): Direct screw through-holes
    for (h = screw_holes) {
        translate([h[0], 14, -1])
            cylinder(h=block_h + 2, d=h[1]);
        translate([h[0], 4.5, block_h - 0.6])
            linear_extrude(height=1.0)
                text(h[2], size=3.2, halign="center", font="Liberation Sans:style=Bold");
    }

    // Group headers in middle strip
    translate([26, 23.0, block_h - 0.6])
        linear_extrude(height=1.0)
            text("M3", size=3.8, halign="center", font="Liberation Sans:style=Bold");
    translate([70, 23.0, block_h - 0.6])
        linear_extrude(height=1.0)
            text("M4", size=3.8, halign="center", font="Liberation Sans:style=Bold");
    translate([114, 23.0, block_h - 0.6])
        linear_extrude(height=1.0)
            text("M5", size=3.8, halign="center", font="Liberation Sans:style=Bold");
}
