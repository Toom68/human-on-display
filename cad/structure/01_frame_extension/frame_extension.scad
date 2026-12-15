// ============================================================================
// HUMAN ON DISPLAY — W6 STRUCTURAL CAD
// 01_frame_extension/frame_extension.scad
// Modular matte-black depth extension behind Kmart 61x91.5cm poster frame.
// All parts <= 160 mm for Bambu Lab A1 Mini (180x180x180 mm build volume).
// ============================================================================

$fn = 36;

// --- Master Parameters (adjust after measuring purchased Kmart frame & board) ---
ext_w         = 914.0;  // Outer width of printed extension (mm)
ext_h         = 610.0;  // Outer height of printed extension (mm)
ext_depth     = 75.0;   // Depth of printed extension: Z=0 (wall) to Z=75 (frame rear)

board_w       = 900.0;  // Store-cut backing & main board width (mm)
board_h       = 600.0;  // Store-cut backing & main board height (mm)
backing_t     = 9.0;    // Backing board thickness (6-9 mm MDF/ply)
board_clear   = 0.5;    // Fit clearance for store-cut boards
cavity_depth  = 30.0;   // Rear service cavity depth between backing & main board
main_board_t  = 6.0;    // Main board thickness (mm)

cleat_recess  = 12.0;   // Rear recess Z=0..12 mm hides 10 mm wall French cleat
wall_total_t  = 18.0;   // Total radial thickness of extension profile (mm)
outer_shell_t = 4.5;    // Solid outer wall thickness outside board edge (mm)
ledge_w       = 11.0;   // Support ledge width under boards (mm)

// --- Modular Tiling ---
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
m3_insert_d   = 4.6;    // M3 heat-set insert bore (Voron/CNCKitchen standard)
m3_insert_h   = 5.5;    // M3 heat-set insert depth
m3_nut_af     = 5.7;    // M3 hex nut across-flats (with clearance)
m3_nut_h      = 2.8;    // M3 hex nut pocket thickness
wood_pilot_d  = 3.6;    // Clearance for 3.5 mm (6G) wood screws into MDF

// Derived Z levels
z_backing_bot = cleat_recess;                                 // 12.0 mm
z_backing_top = z_backing_bot + backing_t + board_clear;      // 21.5 mm
z_main_bot    = z_backing_top + cavity_depth;                 // 51.5 mm
z_main_top    = z_main_bot + main_board_t + board_clear;      // 58.0 mm

eps = 0.05;

// Select part via -D 'part="..."'
part = "corner";

// ============================================================================
// 2D Cross-Section Profile (Y = 0 is OUTER face, Y = wall_total_t is INNER face;
// Z = 0 is WALL side, Z = ext_depth is FRONT/FRAME side)
// ============================================================================
module profile_2d() {
    // Solid outer shell + rear lip + backing stop ledge + main-board stop ledge + front rim
    polygon([
        [0, 0],                                         // outer wall bottom (Z=0)
        [wall_total_t - 4, 0],                          // rear lip inner bottom
        [wall_total_t - 4, z_backing_bot],              // rear lip top (backing board rear face)
        [outer_shell_t, z_backing_bot],                 // backing board capture channel bottom
        [outer_shell_t, z_backing_top],                 // backing board capture channel top
        [wall_total_t, z_backing_top],                  // backing board stop ledge (Z=21.5)
        [wall_total_t, z_backing_top + 6.0],            // ledge thickness (6 mm)
        [outer_shell_t + 3.0, z_backing_top + 10.0],    // 45-deg print-friendly chamfer into cavity
        [outer_shell_t + 3.0, z_main_bot - 6.0],        // cavity inner wall
        [wall_total_t, z_main_bot - 2.0],               // 45-deg chamfer up to main board ledge
        [wall_total_t, z_main_bot],                     // main board support ledge (Z=51.5)
        [outer_shell_t, z_main_bot],                    // main board pocket bottom
        [outer_shell_t, z_main_top],                    // main board pocket top (Z=58.0)
        [wall_total_t, z_main_top + 4.0],               // chamfer into front rim
        [wall_total_t, ext_depth],                      // front rim inner top (Z=75.0)
        [0, ext_depth]                                  // outer wall top (Z=75.0)
    ]);
}

// Dovetail 2D shape in (X=protrusion, Y=across wall thickness)
module dovetail_2d(tol = 0) {
    // Centered on Y = outer_shell_t + 5.5 (inside solid structural web)
    yc = outer_shell_t + 5.5;
    polygon([
        [-eps,           yc - dt_w_base/2 - tol],
        [dt_len + tol,   yc - dt_w_tip/2  - tol],
        [dt_len + tol,   yc + dt_w_tip/2  + tol],
        [-eps,           yc + dt_w_base/2 + tol]
    ]);
}

// Dovetail 3D block spanning two Z bands (rear band Z=22..46, front band Z=59..73)
// so it stays 100% inside the solid structural web without colliding with board pockets.
module dovetail_3d(tol = 0) {
    for (zb = [[z_backing_top + 1.0, z_backing_top + 22.0],
               [z_main_top + 4.0,    ext_depth - 2.0]]) {
        translate([0, 0, zb[0] - tol])
            linear_extrude(height = (zb[1] - zb[0]) + 2 * tol)
                dovetail_2d(tol);
    }
}

// Cross-bolt holes locking a dovetail joint (two M3 bolts along Y through the dovetail)
module joint_bolt_holes(x_center) {
    for (z_bolt = [z_backing_top + 12.0, ext_depth - 8.0]) {
        // Through-hole from inner face to outer recess (countersunk on inner face)
        translate([x_center, -eps, z_bolt])
            rotate([-90, 0, 0])
                cylinder(d = m3_clear, h = wall_total_t + 2*eps);
        // Counterbore on outer face (hidden when painted/plugged, or hex nut pocket on inner face)
        translate([x_center, wall_total_t - 4.0, z_bolt])
            rotate([-90, 0, 0])
                cylinder(d = m3_nut_af / cos(30), h = 4.5, $fn = 6);
    }
}

// Standard mounting holes along a straight segment of length L (along X: 0..L)
module segment_mounting_holes(L) {
    n_holes = 2;
    for (i = [1 : n_holes]) {
        xh = L * i / (n_holes + 1);
        // 1. Rear retainer clip M3 heat-set insert (Z=0 face, going +Z)
        translate([xh, (wall_total_t - 4)/2, -eps])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);
        // 2. Front Kmart frame adapter M3 heat-set insert (Z=ext_depth face, going -Z)
        translate([xh, wall_total_t/2, ext_depth - m3_insert_h])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);
        // 3. Main board retention screw hole through main-board ledge (vertical Z)
        translate([xh, wall_total_t - 4.5, z_main_bot - 7.0])
            cylinder(d = wood_pilot_d, h = 8.0);
    }
}

// ============================================================================
// PART 1: Straight Segment (plain, vented, or cable-notch)
// ============================================================================
module straight_segment(L, vented = false, cable_notch = false) {
    difference() {
        union() {
            // Extrude profile along X = 0..L
            translate([0, 0, 0])
                rotate([90, 0, 90])
                    linear_extrude(height = L)
                        profile_2d();
            // Male dovetail on +X end
            translate([L, 0, 0])
                dovetail_3d(tol = 0);
        }

        // Female dovetail socket on X=0 end
        translate([0, 0, 0])
            dovetail_3d(tol = dt_tol);

        // Joint locking bolts near both ends (x = dt_len/2 and x = L + dt_len/2)
        joint_bolt_holes(dt_len / 2);
        joint_bolt_holes(L + dt_len / 2);

        // Standard mounting holes (retainer inserts, front adapter inserts, board screws)
        segment_mounting_holes(L);

        // Optional: Hidden Chimney Ventilation Slots (opens into 30 mm rear cavity)
        if (vented) {
            for (xv = [L*0.25, L*0.50, L*0.75]) {
                // Angled slot (30 deg) acts as light/dust baffle
                translate([xv, -eps, z_backing_top + 14.0])
                    rotate([25, 0, 0])
                        cube([22.0, wall_total_t + 6.0, 5.5], center = true);
            }
        }

        // Optional: Power Cable Pass-Through Notch (at rear edge Z=0..16 mm)
        if (cable_notch) {
            // U-notch through outer wall at center of segment
            translate([L/2 - 7.0, -eps, -eps])
                cube([14.0, wall_total_t + 2*eps, 16.0 + eps]);
            // Zip-tie strain-relief holes flanking the notch
            for (dx = [-14.0, 14.0]) {
                translate([L/2 + dx, outer_shell_t + 4.0, z_backing_top + 8.0])
                    rotate([90, 0, 0])
                        cylinder(d = 4.2, h = 10.0, center = true);
            }
        }
    }
}

// ============================================================================
// PART 2: Universal 90-Degree Corner Segment (4 identical corners tile CW!)
// Arm A runs along +X from (0,0) to (corner_arm, 0) with MALE dovetail at X=corner_arm
// Arm B runs along +Y from (0,0) to (0, corner_arm) with FEMALE dovetail at Y=corner_arm
// ============================================================================
module corner_segment() {
    difference() {
        union() {
            // Arm A along +X (0 .. corner_arm), outer face at Y=0
            intersection() {
                rotate([90, 0, 90])
                    linear_extrude(height = corner_arm)
                        profile_2d();
                // 45-degree miter clip with small overlap so union is cleanly manifold
                translate([0, 0, -1])
                linear_extrude(height = ext_depth + 2)
                    polygon([[-0.1, -0.1], [corner_arm + 1, -0.1], [corner_arm + 1, wall_total_t + 1], [wall_total_t + 1, wall_total_t + 1]]);
            }
            // Arm B along +Y (0 .. corner_arm), outer face at X=0
            intersection() {
                translate([0, corner_arm, 0])
                    rotate([90, 0, 0])
                        linear_extrude(height = corner_arm)
                            profile_2d();
                translate([0, 0, -1])
                linear_extrude(height = ext_depth + 2)
                    polygon([[-0.1, -0.1], [wall_total_t + 1.1, wall_total_t + 1], [wall_total_t + 1, corner_arm + 1], [-0.1, corner_arm + 1]]);
            }
            // Solid corner gusset reinforcement inside the 30mm cavity (Z=21.5..51.5)
            // Adds massive torsional/racking stiffness at all 4 corners!
            translate([outer_shell_t, outer_shell_t, z_backing_top])
                linear_extrude(height = cavity_depth)
                    polygon([
                        [0, 0],
                        [34, 0],
                        [34, wall_total_t - outer_shell_t],
                        [wall_total_t - outer_shell_t, 34],
                        [0, 34]
                    ]);
            // Male dovetail on +X arm end
            translate([corner_arm, 0, 0])
                dovetail_3d(tol = 0);
        }

        // Female dovetail socket on +Y arm end (facing -Y into arm)
        translate([0, corner_arm, 0])
            rotate([0, 0, -90])
                dovetail_3d(tol = dt_tol);

        // Locking bolts for both dovetails
        joint_bolt_holes(corner_arm + dt_len / 2);
        translate([0, corner_arm, 0])
            rotate([0, 0, -90])
                joint_bolt_holes(dt_len / 2);

        // Front corner adapter M3 heat-set inserts (2 per corner)
        translate([corner_arm * 0.55, wall_total_t/2, ext_depth - m3_insert_h])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);
        translate([wall_total_t/2, corner_arm * 0.55, ext_depth - m3_insert_h])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);

        // Rear retainer clip M3 inserts (2 per corner)
        translate([corner_arm * 0.55, (wall_total_t - 4)/2, -eps])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);
        translate([(wall_total_t - 4)/2, corner_arm * 0.55, -eps])
            cylinder(d = m3_insert_d, h = m3_insert_h + eps);
    }
}

// ============================================================================
// PART 3: Removable Rear Backing-Board Retainer Clip (qty 12)
// Bolts into rear lip M3 inserts at Z=0, holds 9 mm backing board in channel
// ============================================================================
module rear_retainer_clip() {
    clip_w = 24.0;
    clip_l = 32.0;
    base_t = 4.5;
    step_h = cleat_recess - base_t; // Reaches Z=12 mm backing board rear face

    difference() {
        union() {
            // Base plate sitting flush at Z=0 on frame rear lip
            cube([clip_w, clip_l, base_t]);
            // Stepped finger pressing against backing board at Z=12 mm
            translate([0, clip_l - 14.0, 0])
                cube([clip_w, 14.0, cleat_recess]);
            // Stiffening rib
            translate([clip_w/2 - 2.0, 12.0, base_t])
                cube([4.0, clip_l - 22.0, step_h]);
        }
        // M3 mounting screw hole (countersunk so it stays below Z=0 wall plane!)
        translate([clip_w/2, 8.0, -eps])
            cylinder(d = m3_clear, h = base_t + 2*eps);
        translate([clip_w/2, 8.0, -eps])
            cylinder(d = 6.6, h = 2.6 + eps);
    }
}

// ============================================================================
// Render selector
// ============================================================================
if (part == "corner") {
    corner_segment();
} else if (part == "horiz") {
    straight_segment(horiz_len, vented = false, cable_notch = false);
} else if (part == "horiz_vent") {
    straight_segment(horiz_len, vented = true, cable_notch = false);
} else if (part == "horiz_cable") {
    straight_segment(horiz_len, vented = false, cable_notch = true);
} else if (part == "vert") {
    straight_segment(vert_len, vented = false, cable_notch = false);
} else if (part == "retainer") {
    rear_retainer_clip();
}
