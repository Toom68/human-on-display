// ============================================================================
// HUMAN ON DISPLAY — Phase-0 A4 Study Piece (W17)
// A4 Frame-Back Depth Extension Box (292 x 205 x 38 mm)
// Split into 4 interlocking L-quadrants (each <= 152 x 108 x 38 mm) for A1 Mini
// Joined via tapered sliding dovetails + M3 internal bolt-flange tabs
// Includes rear ventilation slots and USB power cable strain-relief notch
// ============================================================================

include <params.scad>

HALF_W = BOX_OUTER_W / 2;   // 146.0 mm (fits A1 Mini 180 mm easily!)
HALF_H = BOX_OUTER_H / 2;   // 102.5 mm

// Dovetail prism profile (2D, centred at x=0, pointing +X)
module dovetail_2d(len=6.0, neck=5.0, head=8.2, expand=0) {
    polygon([
        [-0.01, -(neck/2 + expand)],
        [len + expand, -(head/2 + expand)],
        [len + expand,  (head/2 + expand)],
        [-0.01,  (neck/2 + expand)]
    ]);
}

// Generic L-corner quadrant of the A4 box:
//  - Runs from corner [0, 0] along +X to HALF_W and along +Y to HALF_H
//  - male_x / male_y toggle whether the X-end and Y-end have male dovetail tenons or female mortises
//  - has_usb_notch adds a 14 x 10 mm USB power pass-through notch on the long wall
//  - Print 2x QUAD_A (male_x=true, male_y=false) and 2x QUAD_B (male_x=false, male_y=true)
//    -> 4 quadrants interlock cleanly into the full 292 x 205 x 38 mm A4 rear box!
module frame_box_quad(male_x=true, male_y=false, has_usb_notch=false) {
    w = HALF_W;
    h = HALF_H;
    t = BOX_WALL;
    d = BOX_DEPTH;
    lip = BOX_LIP;
    dt_len = 6.0;

    difference() {
        union() {
            // Outer L-wall (X-leg and Y-leg)
            cube([w, t, d]);
            cube([t, h, d]);
            // Front inner mounting flange (lip for gluing/screwing to A4 frame & backing board)
            cube([w, t + lip, 3.2]);
            cube([t + lip, h, 3.2]);
            // Corner reinforcement gusset + M3 mounting boss
            cube([14.0, 14.0, 8.0]);

            // Full-height internal seam boss (houses dovetail + M3 bolt tab)
            translate([w - 16.0, t, 0]) cube([16.0, 10.0, d]);
            translate([t, h - 16.0, 0]) cube([10.0, 16.0, d]);

            // Male dovetail tenon on X-end (full height, slides vertically to lock)
            if (male_x) {
                translate([w, t + 5.0, 0])
                    linear_extrude(d)
                        dovetail_2d(len=dt_len, neck=3.2, head=5.4, expand=-DOVETAIL_CLEAR);
            }
            // Male dovetail tenon on Y-end
            if (male_y) {
                translate([t + 5.0, h, 0])
                    rotate([0, 0, 90])
                        linear_extrude(d)
                            dovetail_2d(len=dt_len, neck=3.2, head=5.4, expand=-DOVETAIL_CLEAR);
            }
        }

        // Female dovetail mortise on X-end (cut into full-height seam boss)
        if (!male_x) {
            translate([w, t + 5.0, -1])
                rotate([0, 0, 180])
                    linear_extrude(d + 2)
                        dovetail_2d(len=dt_len + 0.4, neck=3.2, head=5.4, expand=DOVETAIL_CLEAR);
        }
        // Female dovetail mortise on Y-end
        if (!male_y) {
            translate([t + 5.0, h, -1])
                rotate([0, 0, -90])
                    linear_extrude(d + 2)
                        dovetail_2d(len=dt_len + 0.4, neck=3.2, head=5.4, expand=DOVETAIL_CLEAR);
        }

        // M3 bolt holes through X-seam and Y-seam join bosses (behind dovetail pocket)
        translate([w - 11.5, t + 5.0, 8.0])
            rotate([0, 90, 0])
                cylinder(d=M3_CLEAR, h=12.0, center=true);
        translate([t + 5.0, h - 11.5, 8.0])
            rotate([90, 0, 0])
                cylinder(d=M3_CLEAR, h=12.0, center=true);

        // Corner M3 frame-mount hole
        translate([9.0, 9.0, -1]) cylinder(d=M3_CLEAR, h=12.0);
        // Additional lip screw holes along X and Y legs
        for (lx = [55, 110])
            translate([lx, t + lip/2, -1]) cylinder(d=M3_CLEAR, h=6.0);
        for (ly = [55])
            translate([t + lip/2, ly, -1]) cylinder(d=M3_CLEAR, h=6.0);

        // Ventilation slots along X-wall (convection cooling for Pico/ULN2003)
        for (vx = [32, 54, 76, 98]) {
            translate([vx, -1, 14.0])
                cube([14.0, t + 2, 4.0]);
            translate([vx, -1, 23.0])
                cube([14.0, t + 2, 4.0]);
        }

        // Optional USB cable pass-through notch at rear edge (bottom-right quadrant)
        if (has_usb_notch) {
            translate([24.0, -1, d - 10.5])
                cube([14.0, t + 2, 12.0]);
        }
    }
}

PART = "ALL_PREVIEW";

if (PART == "QUAD_A") frame_box_quad(male_x=true, male_y=false, has_usb_notch=true);
else if (PART == "QUAD_B") frame_box_quad(male_x=false, male_y=true, has_usb_notch=false);
else {
    // Full assembled 292 x 205 x 38 mm A4 rear box preview
    color("dimgray") frame_box_quad(male_x=true, male_y=false, has_usb_notch=true);
    translate([BOX_OUTER_W, 0, 0]) mirror([1, 0, 0])
        color("gray") frame_box_quad(male_x=false, male_y=true, has_usb_notch=false);
    translate([0, BOX_OUTER_H, 0]) mirror([0, 1, 0])
        color("gray") frame_box_quad(male_x=false, male_y=true, has_usb_notch=false);
    translate([BOX_OUTER_W, BOX_OUTER_H, 0]) rotate([0, 0, 180])
        color("dimgray") frame_box_quad(male_x=true, male_y=false, has_usb_notch=false);
}
