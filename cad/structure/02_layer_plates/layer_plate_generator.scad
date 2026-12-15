// ============================================================================
// HUMAN ON DISPLAY — W6 STRUCTURAL CAD
// 02_layer_plates/layer_plate_generator.scad
// Parametric layer plate generator (Main Board Drill Jig, Plate 1 Mid Layer,
// Plate 2 Front Layer), interlocking puzzle joints, splice keys, and exact
// 10 mm / 20 mm / 30 mm standoffs. All parts <= 165 mm for Bambu A1 Mini.
// ============================================================================

$fn = 36;

// --- Master Parameters ---
tile_w        = 150.0;  // Tile pitch X (6 tiles = 900 mm main board width)
tile_h        = 150.0;  // Tile pitch Y (4 tiles = 600 mm main board height)
plate1_t      = 3.5;    // Mid machinery plate thickness (mm)
plate2_t      = 3.0;    // Front machinery plate thickness (mm)
grid_pitch    = 25.0;   // Universal M3 / pilot hole grid pitch (mm)

// Puzzle-dovetail interlocking tab parameters
tab_len       = 8.0;    // Protrusion length (tile_w + tab_len = 158 mm <= 180 mm)
tab_neck      = 10.0;
tab_tip       = 15.0;
tab_tol       = 0.22;   // Print clearance per side (mm)

// Fastener holes
m3_clear      = 3.4;
m3_insert_d   = 4.6;
pilot_d       = 2.5;    // Wood-screw pilot guide dia

eps = 0.05;

// Select part via -D 'part="..."'
part = "plate1_tile_A_heart";

// ============================================================================
// 2D Puzzle Tab Primitive (protrudes along +X from X=0, centered at Y=0)
// ============================================================================
module puzzle_tab_2d(tol = 0) {
    polygon([
        [-eps,            -tab_neck/2 - tol],
        [tab_len + tol,   -tab_tip/2  - tol],
        [tab_len + tol,    tab_tip/2  + tol],
        [-eps,             tab_neck/2 + tol]
    ]);
}

// 2D rounded rectangle centered at (cx, cy)
module rrect_2d(cx, cy, w, h, r = 8) {
    rr = min(r, min(w, h)/2 - 0.5);
    translate([cx, cy])
        offset(r = rr)
            square([w - 2*rr, h - 2*rr], center = true);
}

// ============================================================================
// Parametric Layer Plate Tile Generator
// cutouts: list of [cx, cy, w, h, shape] (shape=0: rounded rect, shape=1: ellipse)
// edges:   [north, east, south, west] where 1=male tab, -1=female socket, 0=outer border
// hole_mode: "clear" (3.4mm M3), "insert" (4.6mm heat-set), "pilot" (2.5mm drill guide)
// ============================================================================
module layer_plate_tile(
    t = plate1_t,
    cutouts = [],
    edges = [1, 1, -1, -1],
    hole_mode = "clear",
    boss_h = 2.0
) {
    hd = (hole_mode == "insert") ? m3_insert_d :
         (hole_mode == "pilot")  ? pilot_d : m3_clear;

    // 2D tile silhouette with interlocking puzzle tabs & border registration notches
    module tile_2d() {
        difference() {
            union() {
                square([tile_w, tile_h]);
                // East (+X) male tabs
                if (edges[1] == 1) {
                    for (yt = [tile_h * 0.30, tile_h * 0.70])
                        translate([tile_w, yt]) puzzle_tab_2d(0);
                }
                // North (+Y) male tabs
                if (edges[0] == 1) {
                    for (xt = [tile_w * 0.30, tile_w * 0.70])
                        translate([xt, tile_h]) rotate([0, 0, 90]) puzzle_tab_2d(0);
                }
            }
            // West (-X) female sockets
            if (edges[3] == -1) {
                for (yt = [tile_h * 0.30, tile_h * 0.70])
                    translate([0, yt]) puzzle_tab_2d(tab_tol);
            }
            // South (-Y) female sockets
            if (edges[2] == -1) {
                for (xt = [tile_w * 0.30, tile_w * 0.70])
                    translate([xt, 0]) rotate([0, 0, 90]) puzzle_tab_2d(tab_tol);
            }
            // Outer border registration notches (where edge == 0)
            if (edges[2] == 0)
                translate([tile_w/2, 0]) square([10, 3], center = true);
            if (edges[3] == 0)
                translate([0, tile_h/2]) square([3, 10], center = true);
            if (edges[0] == 0)
                translate([tile_w/2, tile_h]) square([10, 3], center = true);
            if (edges[1] == 0)
                translate([tile_w, tile_h/2]) square([3, 10], center = true);

            // Parameter-driven large cutout regions
            for (c = cutouts) {
                if (c[4] == 1) {
                    translate([c[0], c[1]]) scale([c[2]/100, c[3]/100]) circle(d = 100);
                } else {
                    rrect_2d(c[0], c[1], c[2], c[3], r = 10);
                }
            }
        }
    }

    difference() {
        union() {
            linear_extrude(height = t)
                tile_2d();

            // Perimeter stiffening rim (2 mm extra height, 5 mm wide around tile edges)
            // Adds significant bending stiffness to thin 3-3.5 mm printed plates!
            if (boss_h > 0) {
                difference() {
                    linear_extrude(height = t + boss_h)
                        difference() {
                            tile_2d();
                            offset(r = -6.0) square([tile_w, tile_h]);
                        }
                    // Keep puzzle tab tips flush at thickness t so tabs slide cleanly
                    if (edges[1] == 1)
                        translate([tile_w - 0.5, -1, t]) cube([tab_len + 2, tile_h + 2, boss_h + 1]);
                    if (edges[0] == 1)
                        translate([-1, tile_h - 0.5, t]) cube([tile_w + 2, tab_len + 2, boss_h + 1]);
                }
            }
        }

        // Universal 25 mm structural grid of M3 / insert / pilot holes
        for (gx = [grid_pitch/2 : grid_pitch : tile_w - grid_pitch/2 + 0.1]) {
            for (gy = [grid_pitch/2 : grid_pitch : tile_h - grid_pitch/2 + 0.1]) {
                translate([gx, gy, -eps])
                    cylinder(d = hd, h = t + boss_h + 2*eps);
            }
        }

        // Dedicated splice-key alignment bolt holes (10 mm from each interlocking edge)
        // Pairs with plate_splice_key.stl (20 mm hole center-to-center across seam)
        if (edges[1] != 0)
            for (ys = [tile_h * 0.50])
                translate([tile_w - 10.0, ys, -eps]) cylinder(d = m3_clear, h = t + boss_h + 2*eps);
        if (edges[3] != 0)
            for (ys = [tile_h * 0.50])
                translate([10.0, ys, -eps]) cylinder(d = m3_clear, h = t + boss_h + 2*eps);
        if (edges[0] != 0)
            for (xs = [tile_w * 0.50])
                translate([xs, tile_h - 10.0, -eps]) cylinder(d = m3_clear, h = t + boss_h + 2*eps);
        if (edges[2] != 0)
            for (xs = [tile_w * 0.50])
                translate([xs, 10.0, -eps]) cylinder(d = m3_clear, h = t + boss_h + 2*eps);
    }
}

// ============================================================================
// Exact-Height Spacer Standoff (10 mm, 20 mm, or 30 mm rear-cavity brace)
// ============================================================================
module spacer_standoff(h = 10.0, body_od = 11.0, flange_od = 16.0, bore_d = m3_clear) {
    difference() {
        union() {
            // Bottom load-spreading flange
            cylinder(d = flange_od, h = 2.5);
            // Hexagonal main body (easy to grip with fingers/pliers during assembly)
            cylinder(d = body_od / cos(30), h = h, $fn = 6);
            // Top load-spreading flange
            translate([0, 0, h - 2.5])
                cylinder(d = flange_od, h = 2.5);
        }
        // Through bore for M3 bolt / threaded rod
        translate([0, 0, -eps])
            cylinder(d = bore_d, h = h + 2*eps);
    }
}

// ============================================================================
// Assembly Splice Key (bridges across tile seams with 2x M3 bolts, 20 mm pitch)
// ============================================================================
module plate_splice_key() {
    key_l = 34.0;
    key_w = 16.0;
    key_t = 3.5;
    difference() {
        linear_extrude(height = key_t)
            rrect_2d(0, 0, key_l, key_w, r = 4);
        for (dx = [-10.0, 10.0]) {
            translate([dx, 0, -eps])
                cylinder(d = m3_clear, h = key_t + 2*eps);
            // Hex nut pocket on back face
            translate([dx, 0, key_t - 2.4])
                cylinder(d = 5.7 / cos(30), h = 2.5, $fn = 6);
        }
    }
}

// ============================================================================
// Main Board Corner-Registering Drill Jig (150x150 mm, 2.5 mm pilot bushings)
// ============================================================================
module main_board_drill_jig() {
    jig_t = 6.0;
    lip_h = 8.0;
    lip_t = 4.0;
    difference() {
        union() {
            cube([tile_w, tile_h, jig_t]);
            // Registration lips along West (X=0) and South (Y=0) board edges
            translate([-lip_t, -lip_t, 0])
                cube([tile_w + lip_t, lip_t, jig_t + lip_h]);
            translate([-lip_t, 0, 0])
                cube([lip_t, tile_h, jig_t + lip_h]);
        }
        // 25 mm grid of 2.6 mm drill pilot guide holes
        for (gx = [grid_pitch/2 : grid_pitch : tile_w - grid_pitch/2 + 0.1]) {
            for (gy = [grid_pitch/2 : grid_pitch : tile_h - grid_pitch/2 + 0.1]) {
                translate([gx, gy, -eps])
                    cylinder(d = 2.6, h = jig_t + 2*eps);
            }
        }
        // Weight-saving finger grip window in center (preserves all grid holes)
        for (wx = [50, 100]) {
            for (wy = [50, 100]) {
                translate([wx, wy, -eps])
                    cylinder(d = 14.0, h = jig_t + 2*eps);
            }
        }
    }
}

// ============================================================================
// Render selector
// ============================================================================
if (part == "plate1_tile_A_heart") {
    // Mid layer, left-mid zone (D5 Heart at ~190,240 & Ratchet cutout)
    layer_plate_tile(
        t = plate1_t,
        cutouts = [
            [75, 80, 68, 82, 1],   // Heart half-relief & ribcage actuation opening
            [125, 35, 36, 36, 1]   // Ratchet drive shaft opening
        ],
        edges = [1, 1, -1, 0],
        hole_mode = "clear"
    );
} else if (part == "plate1_tile_B_eyes_center") {
    // Mid layer, center zone (D5 Dominant eye + Hidden eye dark inlet)
    layer_plate_tile(
        t = plate1_t,
        cutouts = [
            [60, 105, 58, 46, 1],  // Dominant eye servo gimbal clearance
            [95, 45, 72, 48, 0]    // Hidden eye dark inlet (matches D5 cavity 85x60)
        ],
        edges = [1, 1, -1, -1],
        hole_mode = "clear"
    );
} else if (part == "plate1_tile_C_lungs_right") {
    // Mid layer, right zone (D5 Bellows + Big lung airway/crank clearance)
    layer_plate_tile(
        t = plate1_t,
        cutouts = [
            [45, 95, 52, 74, 0],   // Bellows linkage & crank throw window
            [105, 50, 58, 68, 1]   // Lung rear inflation manifold opening
        ],
        edges = [1, 0, -1, -1],
        hole_mode = "clear"
    );
} else if (part == "plate2_tile_A_front_left") {
    // Front layer, Z=80 mm, wide organic/gear viewing windows
    layer_plate_tile(
        t = plate2_t,
        cutouts = [
            [75, 75, 96, 92, 0]    // Large viewing window for heart/gears/pipes
        ],
        edges = [1, 1, 0, 0],
        hole_mode = "clear",
        boss_h = 1.5
    );
} else if (part == "plate2_tile_B_front_right") {
    // Front layer, Z=80 mm, lung & REV4 eye window
    layer_plate_tile(
        t = plate2_t,
        cutouts = [
            [55, 65, 72, 82, 0],   // Lung inflation clearance window
            [118, 105, 42, 42, 1]  // REV4 eye + occluding gear window
        ],
        edges = [0, 0, -1, -1],
        hole_mode = "clear",
        boss_h = 1.5
    );
} else if (part == "standoff_10mm") {
    spacer_standoff(h = 10.0, body_od = 11.0, flange_od = 15.0);
} else if (part == "standoff_20mm") {
    spacer_standoff(h = 20.0, body_od = 11.0, flange_od = 15.0);
} else if (part == "standoff_30mm_cavity") {
    spacer_standoff(h = 30.0, body_od = 13.0, flange_od = 18.0, bore_d = 4.2);
} else if (part == "plate_splice_key") {
    plate_splice_key();
} else if (part == "main_board_drill_jig") {
    main_board_drill_jig();
}
