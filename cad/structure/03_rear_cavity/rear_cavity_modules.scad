// ============================================================================
// HUMAN ON DISPLAY — W24 STRUCTURAL CAD (REVISED FOR 30mm CAVITY & ESP32-S3)
// 03_rear_cavity/rear_cavity_modules.scad
//
// W24 FIXES (R3-B1, R3-B8, R1-M3, R1-B6):
//   1. Horizontal / flat motor brackets for 30 mm rear cavity:
//      - motor_bracket_25mm: JGA25-370 horizontal cradle (27.5 mm tall)
//      - motor_bracket_jgy370_rightangle: 12V JGY-370 flat worm gearmotor
//        (25 mm tall, perpendicular through-board output shaft!)
//      - motor_bracket_37mm_horiz: 37 mm gearmotor recessed 6 mm into Main
//        Board cutout slot (29.5 mm rear protrusion <= 30 mm cavity!)
//      - motor_bracket_28byj48: 28BYJ-48 5V stepper perpendicular mount
//        (19 mm axial depth -> 11 mm spare for TPU pad + wiring!)
//      - motor_bracket_n20: N20 intermittent/worm mount
//   2. Split drip-shielded electronics trays (fits actual W1/W20/W22 hardware):
//      - electronics_tray_logic (also exported as electronics_tray): fits
//        69x25.4 mm ESP32-S3-DevKitC-1 + PCA9685 + P-MOSFET + 2200uF cap
//      - electronics_tray_power: fits 3x XL4015 bucks + 3x TB6612FNG/ULN2003
//        + 5A fuse + WAGO star bus
//   3. Duplicate W6 peristaltic_pump_mount REMOVED — use W11 04_pump_cradle.stl
//      + 06_pump_drip_tray.stl in lower-left wet bay (150, 460) Y-down.
// ============================================================================

$fn = 36;
eps = 0.05;

m3_clear   = 3.4;
m25_pilot  = 2.2;
wood_clear = 3.6;

part = "electronics_tray_logic";

module rrect_2d(w, h, r = 4) {
    translate([w/2, h/2])
        offset(r = r)
            square([w - 2*r, h - 2*r], center = true);
}

// 1. N20 Micro Gearmotor Bracket (perpendicular through-board, 16 mm collar)
module motor_bracket_n20() {
    base_w = 38.0; base_d = 22.0; base_t = 3.5; collar_h = 16.0;
    gb_w = 12.3; gb_d = 10.3; wall = 3.5;
    difference() {
        union() {
            linear_extrude(height = base_t) rrect_2d(base_w, base_d, r = 3);
            translate([base_w/2 - (gb_w/2 + wall), base_d/2 - (gb_d/2 + wall), 0])
                cube([gb_w + 2*wall, gb_d + 2*wall, collar_h]);
            translate([base_w/2 + gb_w/2 + wall - 1, base_d/2 - 5.5, base_t])
                cube([8.5, 11.0, collar_h - base_t]);
        }
        translate([base_w/2 - gb_w/2, base_d/2 - gb_d/2, -eps])
            cube([gb_w, gb_d, collar_h + 2*eps]);
        translate([base_w/2 + gb_w/2 - 0.5, base_d/2 - 0.8, base_t])
            cube([wall + 10.0, 1.6, collar_h]);
        translate([base_w/2 + gb_w/2 + wall + 3.2, base_d/2 - 7.0, base_t + (collar_h - base_t)/2])
            rotate([-90, 0, 0]) cylinder(d = m3_clear, h = 14.0);
        for (mx = [5.5, base_w - 5.5]) {
            hull() {
                translate([mx, base_d/2 - 1.5, -eps]) cylinder(d = wood_clear, h = base_t + 2*eps);
                translate([mx, base_d/2 + 1.5, -eps]) cylinder(d = wood_clear, h = base_t + 2*eps);
            }
        }
    }
}

// 2. 28BYJ-48 5V Stepper Perpendicular Mount (19 mm motor depth, 35 mm M3 ear pitch)
module motor_bracket_28byj48() {
    bw = 54.0; bd = 42.0; bt = 4.0;
    difference() {
        union() {
            linear_extrude(height = bt) rrect_2d(bw, bd, r = 4);
            // Raised TPU-isolated motor mounting bosses (35 mm ear pitch)
            for (dx = [-17.5, 17.5]) {
                translate([bw/2 + dx, bd/2, bt - eps])
                    cylinder(d = 9.0, h = 3.0);
            }
        }
        // Eccentric shaft pass-through opening (28BYJ-48 shaft is offset 8 mm from center)
        translate([bw/2, bd/2 + 8.0, -eps])
            cylinder(d = 12.0, h = bt + 2*eps);
        // 2x M3 stepper ear mounting holes (35.0 mm pitch)
        for (dx = [-17.5, 17.5]) {
            translate([bw/2 + dx, bd/2, -eps])
                cylinder(d = m3_clear, h = bt + 4.0);
        }
        // 4x corner MDF mounting holes (slotted +-1.5 mm for gear lash tuning)
        for (mx = [6.5, bw - 6.5]) {
            for (my = [6.5, bd - 6.5]) {
                translate([mx, my, -eps])
                    cylinder(d = wood_clear, h = bt + 2*eps);
            }
        }
    }
}

// 3. JGA25-370 Horizontal Low-Profile Bracket (27.5 mm total height <= 30 mm cavity)
module motor_bracket_25mm() {
    base_l = 68.0; base_w = 44.0; base_t = 3.0;
    motor_d = 25.4; axis_z = 14.8; face_t = 4.5;
    difference() {
        union() {
            linear_extrude(height = base_t) rrect_2d(base_l, base_w, r = 3);
            translate([0, (base_w - 30.0)/2, 0]) cube([face_t, 30.0, 27.5]);
            for (gy = [(base_w - 30.0)/2, (base_w + 30.0)/2 - 3.5]) {
                translate([face_t - 0.5, gy, base_t])
                    cube([14.0, 3.5, 12.0]);
            }
            translate([46.0, (base_w - 30.0)/2, 0]) cube([10.0, 30.0, axis_z + 2.0]);
        }
        translate([-eps, base_w/2, axis_z]) rotate([0, 90, 0]) cylinder(d = 10.5, h = face_t + 2*eps);
        for (dy = [-8.5, 8.5]) {
            translate([-eps, base_w/2 + dy, axis_z]) rotate([0, 90, 0]) cylinder(d = m3_clear, h = face_t + 2*eps);
        }
        translate([44.0, base_w/2, axis_z]) rotate([0, 90, 0]) cylinder(d = motor_d, h = 14.0);
        translate([48.5, (base_w - 32.0)/2, base_t - 1.0]) cube([5.0, 32.0, 3.0]);
        for (mx = [10.0, base_l - 8.0]) {
            for (my = [5.0, base_w - 5.0]) {
                translate([mx, my, -eps]) cylinder(d = wood_clear, h = base_t + 2*eps);
            }
        }
    }
}

// 4. JGY-370 Right-Angle Worm Gearmotor Flat Mount (lies flat <=27 mm, shaft exits through Main Board!)
// Gearbox footprint: 46 x 32 mm, 4x M3 on 33 x 18 mm pattern, output shaft boss Ø12 mm
module motor_bracket_jgy370_rightangle() {
    bw = 86.0; bd = 52.0; bt = 4.0;
    difference() {
        union() {
            linear_extrude(height = bt) rrect_2d(bw, bd, r = 4);
            // Motor tail cradle at X=58..72 (supports 24.5 mm motor body flat in cavity)
            translate([58.0, bd/2 - 15.0, 0]) cube([12.0, 30.0, 15.0]);
        }
        // Output shaft boss hole through Main Board (X=22, Y=bd/2)
        translate([22.0, bd/2, -eps]) cylinder(d = 14.0, h = bt + 2*eps);
        // 4x M3 JGY-370 gearbox face mounting holes (33 x 18 mm pattern around gearbox center X=27)
        for (dx = [-16.5, 16.5]) {
            for (dy = [-9.0, 9.0]) {
                translate([27.0 + dx, bd/2 + dy, -eps]) cylinder(d = m3_clear, h = bt + 2*eps);
            }
        }
        // Cylindrical saddle for 24.5 mm motor tail
        translate([56.0, bd/2, 16.5]) rotate([0, 90, 0]) cylinder(d = 25.0, h = 16.0);
        translate([61.5, bd/2 - 17.0, 1.5]) cube([5.0, 34.0, 3.0]);
        // 4x corner MDF mounting holes
        for (mx = [7.0, bw - 7.0]) {
            for (my = [6.5, bd - 6.5]) {
                translate([mx, my, -eps]) cylinder(d = wood_clear, h = bt + 2*eps);
            }
        }
    }
}

// 5. 37 mm Class Gearmotor Recessed Horizontal Cradle (sinks 6 mm into Main Board cutout slot -> 29.5 mm in cavity)
module motor_bracket_37mm_horiz() {
    base_l = 84.0; base_w = 56.0; base_t = 3.5;
    motor_d = 37.5; axis_z = 11.0; // Sinks 7.75 mm below Z=0 into 6 mm Main Board cutout slot!
    face_t = 5.0;
    difference() {
        union() {
            linear_extrude(height = base_t) rrect_2d(base_l, base_w, r = 4);
            translate([0, (base_w - 42.0)/2, 0]) cube([face_t, 42.0, 28.5]);
            translate([58.0, (base_w - 42.0)/2, 0]) cube([12.0, 42.0, 22.0]);
        }
        // Main Board recess window in base plate so 37 mm cylinder drops 6 mm into MDF slot
        translate([face_t + 2.0, (base_w - 38.0)/2, -eps])
            cube([base_l - face_t - 10.0, 38.0, base_t + 2*eps]);
        // Shaft boss + 37 mm motor face bolts (31 mm PCD)
        translate([-eps, base_w/2, axis_z]) rotate([0, 90, 0]) cylinder(d = 12.5, h = face_t + 2*eps);
        for (dy = [-15.5, 15.5]) {
            translate([-eps, base_w/2 + dy, axis_z]) rotate([0, 90, 0]) cylinder(d = m3_clear, h = face_t + 2*eps);
        }
        // Cylindrical rear saddle
        translate([56.0, base_w/2, axis_z]) rotate([0, 90, 0]) cylinder(d = motor_d, h = 16.0);
        for (mx = [10.0, base_l - 8.0]) {
            for (my = [5.0, base_w - 5.0]) {
                translate([mx, my, -eps]) cylinder(d = wood_clear, h = base_t + 2*eps);
            }
        }
    }
}

// 6. Drip-Shielded Electronics Tray — LOGIC & SERVO (ESP32-S3 69x25.4mm + PCA9685 + MOSFET)
module electronics_tray_logic() {
    tw = 155.0; th = 110.0; floor_t = 2.5; wall_t = 2.5; wall_h = 16.0;
    difference() {
        union() {
            linear_extrude(height = wall_h) rrect_2d(tw, th, r = 4);
            for (ex = [-7.0, tw - 7.0]) {
                for (ey = [10.0, th - 24.0]) {
                    translate([ex, ey, 0]) linear_extrude(height = 3.5) rrect_2d(14.0, 14.0, r = 3);
                }
            }
        }
        translate([wall_t, wall_t, floor_t])
            linear_extrude(height = wall_h) rrect_2d(tw - 2*wall_t, th - 2*wall_t, r = 2.5);
        // Elevated cable slots (4.5 mm drip dam!)
        for (sx = [38.0, 118.0]) {
            translate([sx - 10.0, -eps, 7.0]) cube([20.0, wall_t + 2*eps, wall_h]);
            translate([sx - 10.0, th - wall_t - eps, 7.0]) cube([20.0, wall_t + 2*eps, wall_h]);
        }
        // USB-C service port cutout on -X wall aligned with ESP32-S3 Bay
        translate([-eps, 65.0, 7.0]) cube([wall_t + 2*eps, 18.0, wall_h]);
        translate([tw - wall_t - eps, th/2 - 9.0, 7.0]) cube([wall_t + 2*eps, 18.0, wall_h]);
        for (ex = [-3.5, tw + 3.5]) {
            for (ey = [17.0, th - 17.0]) {
                translate([ex, ey, -eps]) cylinder(d = wood_clear, h = 5.0);
            }
        }
    }
    // Bay 1: PCA9685 (56 x 19 mm M2.5 pattern)
    for (dx = [0, 56.0]) for (dy = [0, 19.0]) {
        translate([16.0 + dx, 16.0 + dy, floor_t - eps])
            difference() { cylinder(d = 6.2, h = 5.0); translate([0, 0, 1.0]) cylinder(d = m25_pilot, h = 5.0); }
    }
    // Bay 2: ESP32-S3-DevKitC-1 (71 x 27 mm rail cradle — fixes R1-M3 56.5mm bug!)
    for (ry = [0, 27.0]) translate([14.0, 60.0 + ry, floor_t - eps]) cube([71.0, 3.0, 4.5]);
    for (px = [11.5, 85.5]) translate([px, 68.0, floor_t - eps]) cube([2.5, 11.0, 8.0]);
    // Bay 3: P-MOSFET Servo Kill + 2200uF Bulk Cap + NTC tie-downs
    translate([96.0, wall_t, floor_t - eps]) cube([2.5, th - 2*wall_t, 8.0]);
    for (zy = [26.0, 54.0, 82.0]) {
        translate([106.0, zy, floor_t - eps])
            difference() { cube([36.0, 6.0, 4.5]); translate([8.0, -eps, 1.5]) cube([20.0, 6.0 + 2*eps, 3.5]); }
    }
}

// 7. Drip-Shielded Electronics Tray — POWER & DRIVERS (3x XL4015 + 3x TB6612/ULN2003 + Fuse + WAGO)
module electronics_tray_power() {
    tw = 155.0; th = 110.0; floor_t = 2.5; wall_t = 2.5; wall_h = 16.0;
    difference() {
        union() {
            linear_extrude(height = wall_h) rrect_2d(tw, th, r = 4);
            for (ex = [-7.0, tw - 7.0]) for (ey = [10.0, th - 24.0]) {
                translate([ex, ey, 0]) linear_extrude(height = 3.5) rrect_2d(14.0, 14.0, r = 3);
            }
        }
        translate([wall_t, wall_t, floor_t])
            linear_extrude(height = wall_h) rrect_2d(tw - 2*wall_t, th - 2*wall_t, r = 2.5);
        for (sx = [38.0, 118.0]) {
            translate([sx - 10.0, -eps, 7.0]) cube([20.0, wall_t + 2*eps, wall_h]);
            translate([sx - 10.0, th - wall_t - eps, 7.0]) cube([20.0, wall_t + 2*eps, wall_h]);
        }
        translate([-eps, th/2 - 9.0, 7.0]) cube([wall_t + 2*eps, 18.0, wall_h]);
        translate([tw - wall_t - eps, th/2 - 9.0, 7.0]) cube([wall_t + 2*eps, 18.0, wall_h]);
        for (ex = [-3.5, tw + 3.5]) for (ey = [17.0, th - 17.0]) {
            translate([ex, ey, -eps]) cylinder(d = wood_clear, h = 5.0);
        }
    }
    // Divider between 3x XL4015 Buck Bay (X=5..80) and Motor Drivers / Fuse / WAGO Bay (X=83..150)
    translate([80.0, wall_t, floor_t - eps]) cube([2.5, th - 2*wall_t, 8.0]);
    for (zy = [22.0, 52.0, 82.0]) {
        translate([16.0, zy, floor_t - eps])
            difference() { cube([52.0, 6.0, 4.5]); translate([10.0, -eps, 1.5]) cube([32.0, 6.0 + 2*eps, 3.5]); }
        translate([94.0, zy, floor_t - eps])
            difference() { cube([46.0, 6.0, 4.5]); translate([8.0, -eps, 1.5]) cube([30.0, 6.0 + 2*eps, 3.5]); }
    }
}

// 8. 140 mm Slotted Cable Raceway
module cable_raceway_140mm() {
    rl = 140.0; rw = 20.0; rh = 14.0; wt = 2.2;
    difference() {
        union() {
            cube([rl, rw, rh]);
            translate([0, 0, rh - 2.0]) cube([rl, 4.5, 2.0]);
            translate([0, rw - 4.5, rh - 2.0]) cube([rl, 4.5, 2.0]);
        }
        translate([-eps, wt, wt]) cube([rl + 2*eps, rw - 2*wt, rh - wt - 2.0 + eps]);
        translate([-eps, 4.5, rh - 2.2]) cube([rl + 2*eps, rw - 9.0, 3.0]);
        for (sx = [14.0 : 28.0 : rl - 10.0]) {
            translate([sx - 4.0, -eps, wt + 2.0]) cube([8.0, rw + 2*eps, rh - wt]);
        }
        for (mx = [20.0, rl/2, rl - 20.0]) {
            translate([mx, rw/2, -eps]) cylinder(d = wood_clear, h = wt + 2*eps);
        }
    }
}

if (part == "motor_bracket_n20") motor_bracket_n20();
else if (part == "motor_bracket_28byj48") motor_bracket_28byj48();
else if (part == "motor_bracket_25mm") motor_bracket_25mm();
else if (part == "motor_bracket_jgy370_rightangle") motor_bracket_jgy370_rightangle();
else if (part == "motor_bracket_37mm_horiz") motor_bracket_37mm_horiz();
else if (part == "electronics_tray" || part == "electronics_tray_logic") electronics_tray_logic();
else if (part == "electronics_tray_power") electronics_tray_power();
else if (part == "cable_raceway_140mm") cable_raceway_140mm();
