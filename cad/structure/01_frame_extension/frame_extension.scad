// ============================================================================
// HUMAN ON DISPLAY — W24 STRUCTURAL CAD (REVISED FOR BUILDABILITY & <=90mm Z)
// 01_frame_extension/frame_extension.scad
// Modular matte-black PETG depth extension behind Kmart 61x91.5cm poster frame.
//
// W24 FIXES (R1-B1, R1-M2, R3-B2, R3-B8):
//   1. DOUBLE-OPEN STEPPED REBATE: Both rear (Z=0..14.5) and front (Z=44.5..75)
//      have full 898 x 594 mm open pockets (8.0 mm solid outer wall).
//      Store-cut 890 x 586 mm boards (+-2 mm Bunnings tolerance = 4 mm/side
//      clearance) drop straight into an already-assembled perimeter frame:
//        - Main Board (6 mm) drops in from the FRONT onto Z=44.5 mm ledge,
//          bolted from the front into M3 heat-set inserts in the ledge.
//        - Backing Board (6 mm, split into 110 mm fixed upper cleat rail +
//          474 mm removable lower service hatch) drops in from the REAR onto
//          the Z=14.5 mm ledge, held by 12x rear retainer clips.
//   2. COMPRESSED Z-STACK: Cleat recess 8.0 mm (fits 7.0 mm Bunnings Hangman
//      aluminium French cleat) + 6 mm backing + 30 mm cavity + 6 mm main board
//      -> Main Board front face at Z_wall = 50.5 mm (reclaims 7.0 mm vs W6!).
//   3. RADIAL KMART ADAPTER BOLTS: Countersunk M3 holes at Z=67 mm allow the
//      Kmart frame (with pre-mounted adapter clips) to telescope onto the front
//      rim and lock from the outside with full screwdriver access.
//   4. MATERIAL: Print in matte-black PETG (NEVER PLA+ — creep hazard in
//      Brisbane summers under 11-14 kg load).
// All parts <= 165 mm for Bambu Lab A1 Mini (180x180x180 mm build volume).
// ============================================================================

$fn = 36;

// --- Master Parameters (measure purchased Kmart frame & boards first) ---
ext_w         = 914.0;  // Outer width of printed extension (mm)
ext_h         = 610.0;  // Outer height of printed extension (mm)
ext_depth     = 75.0;   // Depth of printed extension: Z=0 (wall) to Z=75 (frame rear)

board_w       = 890.0;  // Store-cut backing & main board width (mm, +-2mm Bunnings tol)
board_h       = 586.0;  // Store-cut backing & main board height (mm, +-2mm Bunnings tol)
backing_t     = 6.0;    // Backing board thickness (6 mm MDF/ply, split rail + hatch)
board_clear   = 0.5;    // Fit clearance
cavity_depth  = 30.0;   // Rear service cavity depth between backing & main board
main_board_t  = 6.0;    // Main board thickness (6 mm MDF/ply)

cleat_recess  = 8.0;    // Rear recess Z=0..8 mm hides 7.0 mm Hangman Al French cleat
wall_total_t  = 18.0;   // Total radial thickness of middle structural web (mm)
outer_shell_t = 8.0;    // Solid outer wall at front & rear open pockets (898x594 opening)

// --- Modular Tiling (20 segments total) ---
corner_arm    = 82.0;   // Corner outer arm length (mm)
horiz_segs    = 5;      // 5 * 150.0 mm = 750.0 mm (+ 2*82 = 914 mm)
vert_segs     = 3;      // 3 * 148.67 mm = 446.0 mm (+ 2*82 = 610 mm)

horiz_len     = (ext_w - 2 * corner_arm) / horiz_segs; // 150.0 mm
vert_len      = (ext_h - 2 * corner_arm) / vert_segs;  // 148.667 mm

// --- Dovetail & Fastener Parameters ---
dt_len        = 10.0;   // Dovetail protrusion length (mm)
dt_w_base     = 7.0;    // Dovetail neck width (mm)
dt_w_tip      = 10.5;   // Dovetail tip width (mm)
dt_tol        = 0.25;   // Print clearance per side (mm)

m3_clear      = 3.4;    // M3 clearance hole dia
m3_csk_d      = 6.4;    // M3 countersunk / socket head recess
m3_insert_d   = 4.6;    // M3 heat-set insert bore (Voron/CNCKitchen M3x5x4.6)
m3_insert_h   = 5.5;    // M3 heat-set insert depth
m3_nut_af     = 5.7;    // M3 hex nut across-flats (with clearance)

// Derived Z levels
z_backing_bot = cleat_recess;                                 //  8.0 mm
z_backing_top = z_backing_bot + backing_t + board_clear;      // 14.5 mm
z_main_bot    = z_backing_top + cavity_depth;                 // 44.5 mm
z_main_top    = z_main_bot + main_board_t + board_clear;      // 51.0 mm (front face ~50.5 mm)
z_kmart_bolt  = 67.0;                                         // Radial Kmart clip lock bolt

eps = 0.05;
part = "corner";

// ============================================================================
// 2D Cross-Section Profile (Y=0 OUTER face, Y=wall_total_t INNER cavity face)
// Double-open stepped rebate: NO rear lip at Z=0..14.5, NO front lip at Z=44.5..75!
// ============================================================================
module profile_2d() {
    polygon([
        [0, 0],                                         // outer wall bottom (Z=0)
        [outer_shell_t, 0],                             // rear open pocket inner edge (898x594)
        [outer_shell_t, z_backing_top],                 // rear pocket top (Z=14.5)
        [wall_total_t, z_backing_top],                  // backing board stop ledge (10 mm wide)
        [wall_total_t, z_backing_top + 6.0],            // lower ledge solid web (Z=20.5)
        [outer_shell_t + 4.0, z_backing_top + 10.0],    // 45-deg chamfer into cavity
        [outer_shell_t + 4.0, z_main_bot - 10.0],       // cavity inner wall (12 mm thick)
        [wall_total_t, z_main_bot - 6.0],               // 45-deg chamfer up to main ledge
        [wall_total_t, z_main_bot],                     // main board support ledge (Z=44.5, 10 mm wide)
        [outer_shell_t, z_main_bot],                    // front open pocket bottom (898x594)
        [outer_shell_t, ext_depth],                     // front open pocket top (Z=75.0)
        [0, ext_depth]                                  // outer wall top (Z=75.0)
    ]);
}

// Dovetail 2D shape in (X=protrusion, Y=across structural web)
module dovetail_2d(tol = 0) {
    yc = outer_shell_t + 4.5; // Y = 12.5 mm, centered inside middle structural web
    polygon([
        [-eps,           yc - dt_w_base/2 - tol],
        [dt_len + tol,   yc - dt_w_tip/2  - tol],
        [dt_len + tol,   yc + dt_w_tip/2  + tol],
        [-eps,           yc + dt_w_base/2 + tol]
    ]);
}

// Single tall dovetail block inside middle cavity web (Z = 16.5 .. 42.5 mm, 26 mm tall)
module dovetail_3d(tol = 0) {
    z0 = z_backing_top + 2.0;
    z1 = z_main_bot - 2.0;
    translate([0, 0, z0 - tol])
        linear_extrude(height = (z1 - z0) + 2 * tol)
            dovetail_2d(tol);
}

// Cross-bolt holes locking a dovetail joint (2x M3 bolts along Y)
module joint_bolt_holes(x_center) {
    for (z_bolt = [z_backing_top + 8.0, z_main_bot - 8.0]) {
        translate([x_center, -eps, z_bolt])
            rotate([-90, 0, 0])
                cylinder(d = m3_clear, h = wall_total_t + 2*eps);
        translate([x_center, wall_total_t - 4.0, z_bolt])
            rotate([-90, 0, 0])
                cylinder(d = m3_nut_af / cos(30), h = 4.5, $fn = 6);
    }
}

// Standard mounting holes along straight segment (L along X)
module segment_mounting_holes(L) {
    for (i = [1 : 2]) {
        xh = L * i / 3;
        // 1. Rear retainer clip M3 heat-set insert (Z=0 face, centered in 8mm outer wall)
        translate([xh, outer_shell_t / 2, -eps])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);
        // 2. Main board FRONT-ACCESS M3 heat-set insert in Z=44.5 mm ledge (going -Z)
        translate([xh, outer_shell_t + 5.0, z_main_bot - m3_insert_h])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);
        // 3. Radial Kmart frame adapter lock bolt (at Z=67 mm, countersunk on outer face)
        translate([xh, -eps, z_kmart_bolt])
            rotate([-90, 0, 0])
                cylinder(d = m3_clear, h = outer_shell_t + 2*eps);
        translate([xh, -eps, z_kmart_bolt])
            rotate([-90, 0, 0])
                cylinder(d = m3_csk_d, h = 2.4 + eps);
    }
}

module straight_segment(L, vented = false, cable_notch = false) {
    difference() {
        union() {
            rotate([90, 0, 90])
                linear_extrude(height = L)
                    profile_2d();
            translate([L, 0, 0])
                dovetail_3d(tol = 0);
        }
        dovetail_3d(tol = dt_tol);
        joint_bolt_holes(dt_len / 2);
        joint_bolt_holes(L + dt_len / 2);
        segment_mounting_holes(L);

        if (vented) {
            for (xv = [L*0.25, L*0.50, L*0.75]) {
                translate([xv, -eps, z_backing_top + 15.0])
                    rotate([25, 0, 0])
                        cube([22.0, wall_total_t + 6.0, 5.5], center = true);
            }
        }
        if (cable_notch) {
            translate([L/2 - 7.0, -eps, -eps])
                cube([14.0, wall_total_t + 2*eps, 14.0 + eps]);
            for (dx = [-14.0, 14.0]) {
                translate([L/2 + dx, outer_shell_t + 4.0, z_backing_top + 10.0])
                    rotate([90, 0, 0])
                        cylinder(d = 4.2, h = 10.0, center = true);
            }
        }
    }
}

module corner_segment() {
    difference() {
        union() {
            intersection() {
                rotate([90, 0, 90])
                    linear_extrude(height = corner_arm)
                        profile_2d();
                translate([0, 0, -1])
                linear_extrude(height = ext_depth + 2)
                    polygon([[-0.1, -0.1], [corner_arm + 1, -0.1], [corner_arm + 1, wall_total_t + 1], [wall_total_t + 1, wall_total_t + 1]]);
            }
            intersection() {
                translate([0, corner_arm, 0])
                    rotate([90, 0, 0])
                        linear_extrude(height = corner_arm)
                            profile_2d();
                translate([0, 0, -1])
                linear_extrude(height = ext_depth + 2)
                    polygon([[-0.1, -0.1], [wall_total_t + 1.1, wall_total_t + 1], [wall_total_t + 1, corner_arm + 1], [-0.1, corner_arm + 1]]);
            }
            // Solid corner gusset inside 30 mm rear cavity (Z=14.5..44.5)
            translate([outer_shell_t, outer_shell_t, z_backing_top])
                linear_extrude(height = cavity_depth)
                    polygon([[0,0], [32,0], [32, wall_total_t - outer_shell_t], [wall_total_t - outer_shell_t, 32], [0,32]]);
            translate([corner_arm, 0, 0])
                dovetail_3d(tol = 0);
        }
        translate([0, corner_arm, 0])
            rotate([0, 0, -90])
                dovetail_3d(tol = dt_tol);
        joint_bolt_holes(corner_arm + dt_len / 2);
        translate([0, corner_arm, 0])
            rotate([0, 0, -90])
                joint_bolt_holes(dt_len / 2);

        // Rear retainer inserts (2 per corner)
        translate([corner_arm * 0.55, outer_shell_t / 2, -eps])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);
        translate([outer_shell_t / 2, corner_arm * 0.55, -eps])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);

        // Main board front-access ledge inserts (2 per corner)
        translate([corner_arm * 0.55, outer_shell_t + 5.0, z_main_bot - m3_insert_h])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);
        translate([outer_shell_t + 5.0, corner_arm * 0.55, z_main_bot - m3_insert_h])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);

        // Radial Kmart corner adapter lock bolts (Z=67 mm)
        translate([corner_arm * 0.55, -eps, z_kmart_bolt])
            rotate([-90, 0, 0]) cylinder(d = m3_clear, h = outer_shell_t + 2*eps);
        translate([corner_arm * 0.55, -eps, z_kmart_bolt])
            rotate([-90, 0, 0]) cylinder(d = m3_csk_d, h = 2.4 + eps);
        translate([-eps, corner_arm * 0.55, z_kmart_bolt])
            rotate([0, 90, 0]) cylinder(d = m3_clear, h = outer_shell_t + 2*eps);
        translate([-eps, corner_arm * 0.55, z_kmart_bolt])
            rotate([0, 90, 0]) cylinder(d = m3_csk_d, h = 2.4 + eps);
    }
}

// Rear Backing-Board Retainer Clip (qty 12, stepped to Z=8.0 mm backing board rear face)
module rear_retainer_clip() {
    clip_w = 22.0;
    clip_l = 28.0;
    base_t = 3.5;
    difference() {
        union() {
            cube([clip_w, clip_l, base_t]);
            translate([0, clip_l - 12.0, 0])
                cube([clip_w, 12.0, cleat_recess]);
            translate([clip_w/2 - 2.0, 10.0, base_t])
                cube([4.0, clip_l - 20.0, cleat_recess - base_t]);
        }
        translate([clip_w/2, 4.0, -eps])
            cylinder(d = m3_clear, h = base_t + 2*eps);
        translate([clip_w/2, 4.0, -eps])
            cylinder(d = 6.4, h = 2.2 + eps);
    }
}

if (part == "corner") corner_segment();
else if (part == "horiz") straight_segment(horiz_len, false, false);
else if (part == "horiz_vent") straight_segment(horiz_len, true, false);
else if (part == "horiz_cable") straight_segment(horiz_len, false, true);
else if (part == "vert") straight_segment(vert_len, false, false);
else if (part == "retainer") rear_retainer_clip();
