// ============================================================================
// HUMAN ON DISPLAY — Phase-0 A4 Study Piece (W17)
// Mini Branched Herringbone Gear Train (6 Active + 1 Static Jammed) + Carrier
// Uses BOSL2 gears.scad for true involute profiles + automatic profile shift
// ============================================================================

include <BOSL2/std.scad>
include <BOSL2/gears.scad>
include <params.scad>

// Exact BOSL2 centre distances (automatically includes profile shift for G1=16T!)
D12 = gear_dist(mod=GEAR_MOD, teeth1=G1_TEETH, teeth2=G2_TEETH, pressure_angle=GEAR_PA, helical=GEAR_HELIX);
D23 = gear_dist(mod=GEAR_MOD, teeth1=G2_TEETH, teeth2=G3_TEETH, pressure_angle=GEAR_PA, helical=GEAR_HELIX);
D14 = gear_dist(mod=GEAR_MOD, teeth1=G1_TEETH, teeth2=G4_TEETH, pressure_angle=GEAR_PA, helical=GEAR_HELIX);
D45 = gear_dist(mod=GEAR_MOD, teeth1=G4_TEETH, teeth2=G5_TEETH, pressure_angle=GEAR_PA, helical=GEAR_HELIX);
D56 = gear_dist(mod=GEAR_MOD, teeth1=G5_TEETH, teeth2=G6_TEETH, pressure_angle=GEAR_PA, helical=GEAR_HELIX);

// Layout angles (deg) keeping the entire 6-gear carrier plate <= 165 x 140 mm
A12 = 38;
A23 = -8;
A14 = -38;
A45 = -5;
A56 = 25;

// Gear XY coordinates (G1 at origin)
P1 = [0, 0];
P2 = P1 + [D12 * cos(A12), D12 * sin(A12)];
P3 = P2 + [D23 * cos(A23), D23 * sin(A23)];
P4 = P1 + [D14 * cos(A14), D14 * sin(A14)];
P5 = P4 + [D45 * cos(A45), D45 * sin(A45)];
P6 = P5 + [D56 * cos(A56), D56 * sin(A56)];

// Helper: chamfered herringbone gear with clean hub
module study_gear(teeth, bore=SHAFT_M5_ID, thick=GEAR_THICK, hub_d=14, hub_h=2.0, spokes=0, flip_helix=false) {
    ha = flip_helix ? -GEAR_HELIX : GEAR_HELIX;
    difference() {
        union() {
            // Chamfered herringbone body
            intersection() {
                spur_gear(
                    mod=GEAR_MOD, teeth=teeth, thickness=thick,
                    pressure_angle=GEAR_PA, helical=ha, herringbone=true,
                    backlash=GEAR_BACKLASH, shaft_diam=0, anchor=BOTTOM
                );
                // Top and bottom 45-deg edge chamfers (eliminates elephant's foot)
                od = (teeth + 2.6) * GEAR_MOD;
                hull() {
                    cylinder(d=od - 2*GEAR_CHAMFER, h=thick);
                    translate([0, 0, GEAR_CHAMFER])
                        cylinder(d=od + 4, h=thick - 2*GEAR_CHAMFER);
                }
            }
            // Raised hub boss
            if (hub_h > 0)
                cylinder(d=hub_d, h=thick + hub_h);
        }
        // Central bore
        if (bore > 0)
            translate([0, 0, -1]) cylinder(d=bore, h=thick + hub_h + 2);
        // Optional lightening holes (industrial aesthetic + faster print)
        if (spokes >= 3) {
            pitch_r = teeth * GEAR_MOD / 2;
            hole_r = (pitch_r - hub_d/2 - 4.5) * 0.42;
            ring_r = (pitch_r - 3.5 + hub_d/2) / 2;
            if (hole_r >= 2.5) {
                for (i = [0:spokes-1]) {
                    ang = i * 360 / spokes;
                    translate([ring_r * cos(ang), ring_r * sin(ang), -1])
                        cylinder(r=hole_r, h=thick + 2);
                }
            }
        }
    }
}

// G1: 16T Driver on 28BYJ-48 double-flat 5mm shaft + split-C slip clutch relief
module gear_G1_driver() {
    difference() {
        study_gear(G1_TEETH, bore=0, hub_d=13, hub_h=3.0, spokes=0, flip_helix=false);
        // Double-flat D-shaft socket for 28BYJ-48
        translate([0, 0, -1])
            intersection() {
                cylinder(d=STEPPER_SHAFT_D, h=GEAR_THICK + 5);
                cube([STEPPER_SHAFT_D + 2, STEPPER_FLAT_W, (GEAR_THICK + 5)*2], center=true);
            }
        // Subtle slip-clutch relief slot in upper hub so motor stalls safely if jammed
        translate([STEPPER_SHAFT_D/2 - 0.5, -0.45, GEAR_THICK - 1])
            cube([6, 0.9, 5]);
    }
}

// G2: 24T Upper Branch Idler
module gear_G2_idler() {
    study_gear(G2_TEETH, bore=SHAFT_M5_ID, hub_d=13, hub_h=1.5, spokes=5, flip_helix=true);
}

// G3: 28T Crank / Bellows Driver (includes eccentric crank pin at r=10 mm -> 20 mm stroke)
module gear_G3_crank() {
    union() {
        study_gear(G3_TEETH, bore=SHAFT_M5_ID, hub_d=14, hub_h=1.5, spokes=6, flip_helix=false);
        // Eccentric crank boss + pin (10 mm throw -> 20 mm linear stroke)
        translate([10.0, 0, GEAR_THICK - 0.5]) {
            cylinder(d=8.0, h=2.5);
            cylinder(d=4.6, h=9.5);
        }
    }
}

// G4: 20T Lower Branch Idler
module gear_G4_idler() {
    study_gear(G4_TEETH, bore=SHAFT_M5_ID, hub_d=12, hub_h=1.5, spokes=4, flip_helix=true);
}

// G5: 18T Intermittent Gear (2 consecutive teeth clipped for subtle hitching visual)
module gear_G5_intermittent() {
    difference() {
        study_gear(G5_TEETH, bore=SHAFT_M5_ID, hub_d=12, hub_h=1.5, spokes=0, flip_helix=false);
        // Clip 2 adjacent teeth at root circle (~40 deg wedge)
        root_r = (G5_TEETH/2 - 1.15) * GEAR_MOD;
        outer_r = (G5_TEETH/2 + 1.5) * GEAR_MOD;
        translate([0, 0, -1])
            linear_extrude(GEAR_THICK + 2)
                polygon([
                    [root_r*cos(-18), root_r*sin(-18)],
                    [outer_r*cos(-18), outer_r*sin(-18)],
                    [outer_r*cos(0), outer_r*sin(0)],
                    [outer_r*cos(18), outer_r*sin(18)],
                    [root_r*cos(18), root_r*sin(18)]
                ]);
    }
}

// G6: 22T Wide-Rim Slow Idler (sits adjacent to the eye socket)
module gear_G6_occluder() {
    study_gear(G6_TEETH, bore=SHAFT_M5_ID, hub_d=13, hub_h=1.5, spokes=5, flip_helix=true);
}

// G7: 20T Static Flesh-Jammed Gear (2 stripped teeth + rough hub for blood/flesh packing)
module gear_G7_jammed_static() {
    difference() {
        study_gear(G7_TEETH, bore=M3_CLEAR, hub_d=14, hub_h=2.0, spokes=4, flip_helix=false);
        // Deliberately stripped teeth (mechanical damage visual)
        for (ang = [20, 38, 195]) {
            rotate([0, 0, ang])
                translate([G7_TEETH*GEAR_MOD/2 - 0.5, -2.2, -1])
                    cube([5, 4.4, GEAR_THICK + 2]);
        }
    }
}

// Modular Carrier Plate (locks all 6 active gear centres to A1 Mini +/-0.05 mm precision)
module gear_carrier_plate() {
    plate_t = 4.0;
    boss_h  = 2.0; // Built-in thrust washer boss under each gear
    difference() {
        union() {
            // Hull-joined organic industrial plate following the branched gear train
            linear_extrude(plate_t) {
                hull() { translate(P1) circle(r=22); translate(P2) circle(r=18); }
                hull() { translate(P2) circle(r=18); translate(P3) circle(r=20); }
                hull() { translate(P1) circle(r=22); translate(P4) circle(r=18); }
                hull() { translate(P4) circle(r=18); translate(P5) circle(r=17); }
                hull() { translate(P5) circle(r=17); translate(P6) circle(r=18); }
                // Corner M3 mounting ears to bolt onto A4 backing board
                for (pt = [P1 + [-16, 16], P1 + [-16, -16], P3 + [14, 14], P6 + [12, -14]])
                    translate(pt) circle(r=6.5);
            }
            // Raised thrust bosses for idler gears G2..G6 (keep gear faces off plate!)
            for (pt = [P2, P3, P4, P5, P6])
                translate([pt[0], pt[1], plate_t])
                    cylinder(d=11.0, h=boss_h);
        }
        // G1: 28BYJ-48 shaft clearance hole + mounting ear holes
        translate([P1[0], P1[1], -1]) cylinder(d=9.5, h=plate_t + 4);
        // 28BYJ-48 mounting ears (35 mm C-C, offset 8 mm from shaft)
        for (sy = [-STEPPER_EAR_CC/2, STEPPER_EAR_CC/2])
            translate([P1[0] - STEPPER_OFFSET, P1[1] + sy, -1])
                cylinder(d=M3_CLEAR, h=plate_t + 4);
        // M5 axle holes for G2..G6 (self-tap or bolt from rear)
        for (pt = [P2, P3, P4, P5, P6])
            translate([pt[0], pt[1], -1])
                cylinder(d=SHAFT_M5_PRESS, h=plate_t + boss_h + 2);
        // Corner M3 mounting holes
        for (pt = [P1 + [-16, 16], P1 + [-16, -16], P3 + [14, 14], P6 + [12, -14]])
            translate([pt[0], pt[1], -1])
                cylinder(d=M3_CLEAR, h=plate_t + 2);
    }
}

// 2-Gear Quick Backlash Test Coupon (print FIRST in 20 min before printing full train!)
module gear_test_coupon() {
    d_test = gear_dist(mod=GEAR_MOD, teeth1=16, teeth2=20, pressure_angle=GEAR_PA, helical=GEAR_HELIX);
    // Base bar with two printed 5mm pins
    difference() {
        union() {
            linear_extrude(3.5)
                hull() {
                    circle(r=9);
                    translate([d_test, 0]) circle(r=9);
                }
            cylinder(d=4.85, h=11.5);
            translate([d_test, 0, 0]) cylinder(d=4.85, h=11.5);
        }
        // Centre relief holes for easy removal/strength
        translate([0, 0, -1]) cylinder(d=2.2, h=14);
        translate([d_test, 0, -1]) cylinder(d=2.2, h=14);
    }
}

// Selector for CLI batch export: openscad -D 'PART="G1"' -o out.stl gear_train.scad
PART = "ALL_PREVIEW";

if (PART == "G1") gear_G1_driver();
else if (PART == "G2") gear_G2_idler();
else if (PART == "G3") gear_G3_crank();
else if (PART == "G4") gear_G4_idler();
else if (PART == "G5") gear_G5_intermittent();
else if (PART == "G6") gear_G6_occluder();
else if (PART == "G7") gear_G7_jammed_static();
else if (PART == "CARRIER") gear_carrier_plate();
else if (PART == "COUPON") gear_test_coupon();
else {
    // Visual assembly preview
    color("dimgray") gear_carrier_plate();
    translate([P1[0], P1[1], 6.5]) color("silver") gear_G1_driver();
    translate([P2[0], P2[1], 6.5]) color("lightgray") gear_G2_idler();
    translate([P3[0], P3[1], 6.5]) color("silver") gear_G3_crank();
    translate([P4[0], P4[1], 6.5]) color("lightgray") gear_G4_idler();
    translate([P5[0], P5[1], 6.5]) color("darkgray") gear_G5_intermittent();
    translate([P6[0], P6[1], 6.5]) color("silver") gear_G6_occluder();
}
