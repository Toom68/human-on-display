// ============================================================================
// HUMAN ON DISPLAY — W24 STRUCTURAL CAD (REVISED FOR TOOL ACCESS & REACH)
// 05_frame_adapter/frame_adapter.scad
//
// W24 FIXES (R1-M2, R3-B8, R1-m3):
//   1. RADIAL TELESCOPING CLIPS: Screw clips to the Kmart frame rear MDF face
//      on the bench FIRST (wide-open screwdriver access, slot reaches 8..20 mm
//      from outer edge to hit actual ~20-25 mm Kmart moulding). Then lower the
//      Kmart frame onto the Z=75 mm extension and lock from the OUTSIDE with
//      flush matte-black M3 bolts at Z=67 mm!
//   2. REMOVABLE CORNER SERVICE FEET (frame_service_foot.stl, qty 4): 32 mm
//      tall protective corner bumpers that slip onto the 4 Kmart corners when
//      laying the piece face-down for rear servicing so proud organs (Heart /
//      Ribcage at Z=95.5-101.5 mm) clear the workbench safely.
// ============================================================================

$fn = 36;
eps = 0.05;

m3_insert_d = 4.6;
wood_clear  = 3.2;  // 3.0 x 10 mm pan-head screw into Kmart MDF rear edge

part = "frame_adapter_clip_straight";

module rrect_2d(w, h, r = 3) {
    translate([w/2, h/2])
        offset(r = r)
            square([w - 2*r, h - 2*r], center = true);
}

module slot_x(x0, x1, y, d, h) {
    hull() {
        translate([x0, y, -eps]) cylinder(d = d, h = h + 2*eps);
        translate([x1, y, -eps]) cylinder(d = d, h = h + 2*eps);
    }
}

// PART 1: Straight Radial-Lock Adapter Clip (qty 16)
// Recessed inside X=8.2..24.2 mm so Kmart frame rests DIRECTLY on Z=75.0 mm extension rim
// (exact 90.0 mm total depth, zero +4 mm wedge!).
// Printed flat with Kmart-contact face on Z=0; radial M3 insert at Z=8.0 mm (= Z_wall 67.0 mm).
module frame_adapter_clip_straight() {
    cw = 26.0;
    flange_w = 16.0; // X=8.2..24.2 mm (clears 8.0 mm extension wall, hits 20-25 mm Kmart moulding)
    flange_t = 4.0;
    tab_t = 7.5;
    tab_h = 11.0;    // total depth Z=0..15.0 mm (Z_wall 75.0..60.0 mm)
    difference() {
        union() {
            // Recessed flange (flush with Kmart rear face at Z_wall=75 mm, inside 8 mm rim)
            translate([8.2, 0, 0])
                linear_extrude(height = flange_t)
                    rrect_2d(flange_w, cw, r = 2.0);
            // Telescoping rear drop-tab (fits inside 8.0 mm extension outer wall)
            translate([8.2, 2.0, flange_t - eps])
                cube([tab_t, cw - 4.0, tab_h]);
        }
        // Screw slot into Kmart MDF moulding (X=11.5..20.5 mm from outer edge)
        slot_x(11.5, 20.5, cw/2, wood_clear, flange_t + 1.0);
        // Radial M3 heat-set insert bore on outer face of drop-tab (Z=8.0 mm below Kmart face -> Z_wall=67.0)
        translate([8.2 - eps, cw/2, 8.0])
            rotate([0, 90, 0])
                cylinder(d = m3_insert_d, h = 5.8);
    }
}

// PART 2: Corner Gusset Radial-Lock Adapter Clip (qty 4)
// Recessed inside X>=8.2, Y>=8.2 mm so Kmart frame rests directly on Z=75.0 mm rim.
module frame_adapter_clip_corner() {
    arm = 58.0;
    flange_w = 16.0; // 8.2..24.2 mm from outer edge
    bt  = 4.0;
    tab_t = 7.5;
    tab_h = 11.0;    // total depth Z=0..15.0 mm (Z_wall 75.0..60.0 mm)
    difference() {
        union() {
            translate([8.2, 8.2, 0])
            linear_extrude(height = bt) {
                union() {
                    rrect_2d(arm - 8.2, flange_w, r = 2.0);
                    rrect_2d(flange_w, arm - 8.2, r = 2.0);
                    polygon([[flange_w-2, flange_w-2], [arm-20, flange_w-2], [flange_w-2, arm-20]]);
                }
            }
            // Two telescoping drop-tabs inside the 8.0 mm corner outer walls
            translate([32.0, 8.2, bt - eps])
                cube([22.0, tab_t, tab_h]);
            translate([8.2, 32.0, bt - eps])
                cube([tab_t, 22.0, tab_h]);
        }
        // Screw slots into Kmart MDF miter legs (15.5 mm from outer edge, 26..46 mm along arm)
        slot_x(26.0, 46.0, 15.5, wood_clear, bt + 1.0);
        translate([15.5, 26.0, 0])
            rotate([0, 0, 90])
                slot_x(0.0, 20.0, 0.0, wood_clear, bt + 1.0);
        // Radial M3 heat-set inserts matching corner_segment Z_wall=67.0 mm (Z=8.0 below Kmart face)
        translate([45.1, 8.2 - eps, 8.0])
            rotate([-90, 0, 0])
                cylinder(d = m3_insert_d, h = 5.8);
        translate([8.2 - eps, 45.1, 8.0])
            rotate([0, 90, 0])
                cylinder(d = m3_insert_d, h = 5.8);
    }
}

// PART 3: Printable Shim Pack (1/2/3 mm)
module frame_spacer_shim_pack() {
    shims = [1.0, 2.0, 3.0];
    for (i = [0 : 2]) {
        st = shims[i];
        translate([i * 32.0, 0, 0]) {
            difference() {
                linear_extrude(height = st) rrect_2d(26.0, 22.0, r = 2.5);
                slot_x(13.0, 27.0, 11.0, 4.0, st + 1.0);
            }
        }
    }
}

// PART 4: Removable Face-Down Corner Service Foot (qty 4, 32 mm standoff height)
// Slips onto the 4 Kmart frame corners so proud organs clear the workbench during service.
module frame_service_foot() {
    arm = 48.0;
    wall = 5.0;
    foot_h = 32.0;   // Clears >= 30 mm proud organ relief!
    pocket_d = 16.0; // Grips 15 mm Kmart frame corner
    difference() {
        union() {
            cube([arm, arm, foot_h]);
        }
        // Corner pocket for Kmart frame corner (open on +X, +Y, +Z)
        translate([wall, wall, foot_h - pocket_d])
            cube([arm, arm, pocket_d + 1]);
        // Inner diagonal cutaway so foot stays compact & prints fast
        translate([22.0, 22.0, -eps])
            cube([arm, arm, foot_h + 2*eps]);
    }
}

if (part == "frame_adapter_clip_straight") frame_adapter_clip_straight();
else if (part == "frame_adapter_clip_corner") frame_adapter_clip_corner();
else if (part == "frame_spacer_shim_pack") frame_spacer_shim_pack();
else if (part == "frame_service_foot") frame_service_foot();
