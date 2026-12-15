// HUMAN ON DISPLAY — Fit-Test Kit 02: Servo Pocket Calibration Block
// Worker W12 (Print Engineer) — Bambu Lab A1 Mini
// Tests:
//   - 3x 9g Micro Servo (SG90 / MG90S / Feetech FS90MG) pockets:
//       TIGHT   22.8 x 12.2 mm
//       NOMINAL 23.1 x 12.5 mm
//       LOOSE   23.4 x 12.8 mm
//     with wire relief slot and 27.5 mm M2 mounting holes (1.8 mm pilot)
//   - 1x Standard Servo (MG996R ribcage actuator) pocket:
//       NOMINAL 41.0 x 20.1 mm with 49.5 x 10.0 mm M3 mounting holes (2.8 mm pilot)

$fn = 36;

block_x = 122;
block_y = 66;
block_h = 12.0;

module servo_pocket_9g(cx, cy, w, d, label) {
    // Main rectangular through-cutout
    translate([cx - w/2, cy - d/2, -1])
        cube([w, d, block_h + 2]);
    // Wire relief notch on one short side (3.5 x 6.0 mm)
    translate([cx + w/2 - 0.5, cy - 3.0, -1])
        cube([4.0, 6.0, block_h + 2]);
    // Mounting ear pilot holes (27.5 mm centre-to-centre along X)
    translate([cx - 27.5/2, cy, -1])
        cylinder(h=block_h + 2, d=1.8);
    translate([cx + 27.5/2, cy, -1])
        cylinder(h=block_h + 2, d=1.8);
    // Label
    translate([cx, cy - d/2 - 6.5, block_h - 0.6])
        linear_extrude(height=1.0)
            text(label, size=4.0, halign="center", font="Liberation Sans:style=Bold");
}

module servo_pocket_mg996r(cx, cy) {
    w = 41.0;
    d = 20.1;
    translate([cx - w/2, cy - d/2, -1])
        cube([w, d, block_h + 2]);
    // Wire relief notch
    translate([cx + w/2 - 0.5, cy - 4.0, -1])
        cube([4.5, 8.0, block_h + 2]);
    // 4x M3 mounting pilot holes (49.5 mm X, 10.0 mm Y)
    for (sx = [-1, 1], sy = [-1, 1]) {
        translate([cx + sx * 49.5/2, cy + sy * 5.0, -1])
            cylinder(h=block_h + 2, d=2.8);
    }
    translate([cx, cy - d/2 - 6.5, block_h - 0.6])
        linear_extrude(height=1.0)
            text("MG996R 41.0x20.1", size=4.0, halign="center", font="Liberation Sans:style=Bold");
}

difference() {
    linear_extrude(height=block_h)
        offset(r=3) offset(r=-3)
            square([block_x, block_y]);

    // Row 1 (Y=46): 3x 9g micro servo pockets
    servo_pocket_9g(22, 46, 22.8, 12.2, "9g 22.8");
    servo_pocket_9g(61, 46, 23.1, 12.5, "9g 23.1");
    servo_pocket_9g(100, 46, 23.4, 12.8, "9g 23.4");

    // Row 2 (Y=18): MG996R pocket
    servo_pocket_mg996r(61, 18);
}
