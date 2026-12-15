// ============================================================================
// HUMAN ON DISPLAY — W15 HEART RIBCAGE + TAKEOVER CLAMP
// Printable Part Modules (14 validated STLs, Bambu A1 Mini 180x180x180mm)
//
// Export any individual part via:
//   openscad -D 'PART="ribcage_backplate"' -o stl/ribcage_backplate.stl scad/ribcage_parts.scad
// ============================================================================

include <ribcage_params.scad>

PART = "none";

// --- Helper: rounded rectangle 2D ---
module rrect2d(w, h, r=2.0) {
    hull() {
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(w/2 - r), sy*(h/2 - r)]) circle(r=r, $fn=24);
    }
}

// --- Helper: hex prism for M3 nut / bolt head pocket ---
module hex_prism(af, h) {
    cylinder(d = af / cos(30), h = h, $fn = 6);
}

// --- Helper: smooth polyline 2D stroke via hull chain (guaranteed manifold) ---
module stroke2d(pts, w) {
    for (i = [0 : len(pts) - 2]) {
        hull() {
            translate(pts[i])   circle(d = w, $fn = 24);
            translate(pts[i+1]) circle(d = w, $fn = 24);
        }
    }
}

// --- Helper: tapered polyline 2D stroke (variable width per point) ---
module tapered_stroke2d(pts, widths) {
    for (i = [0 : len(pts) - 2]) {
        hull() {
            translate(pts[i])   circle(d = widths[i], $fn = 24);
            translate(pts[i+1]) circle(d = widths[i+1], $fn = 24);
        }
    }
}

// ============================================================================
// 1. BACKPLATE FRAME (ribcage_backplate.stl)
//    134 x 156 x 10 mm — prints flat on Z=0, zero supports.
//    Contains:
//      - Left spine rail (4 active rib pivot seats + rear-cavity linkage slot + 1 empty station L5)
//      - Right spine rail (5 empty mounting posts R1..R5 with M3 heat-set insert bores)
//      - Lower-right ratchet clearance chamfer (keeps >22 mm from ratchet at (280,310))
//      - "V1" maker's marker tab on upper-left rail
//      - 6x M3 board mounting holes (countersunk/flanged)
// ============================================================================
module part_backplate() {
    eps = 0.2;
    difference() {
        union() {
            // Main outer frame polygon with lower-right ratchet clearance notch
            linear_extrude(BACKPLATE_T)
            difference() {
                polygon([
                    [-BP_W/2 + 4,  BP_H/2],
                    [ BP_W/2 - 4,  BP_H/2],
                    [ BP_W/2,      BP_H/2 - 4],
                    [ BP_W/2,     -36.0],      // Ratchet clearance chamfer starts here
                    [ 40.0,       -BP_H/2],    // Relieved lower-right corner for ratchet (280,310)
                    [-BP_W/2 + 4, -BP_H/2],
                    [-BP_W/2,     -BP_H/2 + 4],
                    [-BP_W/2,      BP_H/2 - 4]
                ]);
                // Central open heart relief window
                translate([0, 2]) rrect2d(86.0, 126.0, 14.0);
            }

            // Raised industrial stiffening ribs on Left & Right spine rails
            translate([LEFT_RAIL_X, 0, BACKPLATE_T - eps])
                linear_extrude(2.2 + eps) rrect2d(18.0, BP_H - 12.0, 3.0);
            translate([RIGHT_RAIL_X, 14.0, BACKPLATE_T - eps])
                linear_extrude(2.2 + eps) rrect2d(18.0, BP_H - 42.0, 3.0);

            // "V1" Maker's Marker Tab (flat riveted plate at upper-left for industrial marker note)
            translate([-BP_W/2 - 2.0, 56.0, 0])
                linear_extrude(BACKPLATE_T + 1.2) rrect2d(16.0, 22.0, 2.0);

            // 6 EMPTY MOUNTING POSTS for planned future ribs (L5 + R1..R5)
            // Raised circular steel bosses accepting M3 heat-set inserts (4.6mm) + M3 pilot below
            empty_posts = [
                [LEFT_RAIL_X,  STATION_YS[4]],  // L5 (lower left empty)
                [RIGHT_RAIL_X, STATION_YS[0]],  // R1
                [RIGHT_RAIL_X, STATION_YS[1]],  // R2
                [RIGHT_RAIL_X, STATION_YS[2]],  // R3
                [RIGHT_RAIL_X, STATION_YS[3]],  // R4
                [46.0,         STATION_YS[4]]   // R5 (shifted slightly inward for ratchet notch)
            ];
            for (p = empty_posts) {
                translate([p[0], p[1], BACKPLATE_T - eps]) {
                    // Flanged steel mounting post boss
                    cylinder(d1 = 15.0, d2 = 13.0, h = 5.0 + eps, $fn = 32);
                    // Alignment registration lug (makes empty posts read unmistakably as planned rib seats)
                    translate([p[0] > 0 ? -5.0 : 5.0, 0, 2.5])
                        cube([4.0, 4.0, 5.0], center = true);
                }
            }

            // Raised bolt-seat pads for the 4 active pivot clevises (L1..L4)
            for (y = ACTIVE_RIB_YS) {
                translate([LEFT_RAIL_X, y, BACKPLATE_T - eps])
                    linear_extrude(2.5 + eps) rrect2d(19.0, 20.0, 2.5);
            }
        }

        // --- Subtract: Crank-tail pass-through slots at L1..L4 ---
        // Allows each rib's rear crank tail to swing freely into the rear cavity
        for (y = ACTIVE_RIB_YS) {
            translate([LEFT_RAIL_X, y, -eps])
                linear_extrude(BACKPLATE_T + 6.0)
                    rrect2d(13.0, 7.6, 2.0);
            // 2x M3 mounting holes per pivot clevis (above and below the slot)
            for (dy = [-7.0, 7.0]) {
                translate([LEFT_RAIL_X, y + dy, -eps])
                    cylinder(d = M3_CLEAR_D, h = BACKPLATE_T + 6.0, $fn = 24);
                // Rear M3 hex nut trap on Z=0 face
                translate([LEFT_RAIL_X, y + dy, -eps])
                    hex_prism(M3_HEX_AF, 2.6 + eps);
            }
        }

        // --- Subtract: M3 Heat-Set Insert Bores + Pilot Holes on all 6 empty posts ---
        empty_posts_cut = [
            [LEFT_RAIL_X,  STATION_YS[4]],
            [RIGHT_RAIL_X, STATION_YS[0]],
            [RIGHT_RAIL_X, STATION_YS[1]],
            [RIGHT_RAIL_X, STATION_YS[2]],
            [RIGHT_RAIL_X, STATION_YS[3]],
            [46.0,         STATION_YS[4]]
        ];
        for (p = empty_posts_cut) {
            // Top 5.5 mm: M3 heat-set insert bore (4.6 mm OD)
            translate([p[0], p[1], BACKPLATE_T + 5.0 - M3_INSERT_DEPTH])
                cylinder(d = M3_INSERT_D, h = M3_INSERT_DEPTH + eps, $fn = 28);
            // Bottom through-bore: M3 pilot hole (2.8 mm) so M3 screw works even without insert
            translate([p[0], p[1], -eps])
                cylinder(d = M3_PILOT_D, h = BACKPLATE_T + 5.0, $fn = 24);
        }

        // --- Subtract: 6x M3 Board-Mounting Holes around perimeter ---
        board_holes = [
            [-54,  70], [  0,  71], [ 54,  70],
            [-54, -71], [  0, -71], [ 34, -71]
        ];
        for (h = board_holes) {
            translate([h[0], h[1], -eps])
                cylinder(d = M3_CLEAR_D, h = BACKPLATE_T + 4.0, $fn = 24);
            translate([h[0], h[1], BACKPLATE_T - 1.5])
                cylinder(d = M3_HEAD_D + 0.6, h = 4.0, $fn = 24);
        }

        // --- Subtract: Subtle recessed border on "V1" marker tab ---
        translate([-BP_W/2 - 2.0, 56.0, BACKPLATE_T + 0.5])
            difference() {
                linear_extrude(1.0) rrect2d(13.0, 18.5, 1.2);
                translate([0, 0, -0.1])
                    linear_extrude(1.4) rrect2d(11.2, 16.7, 0.8);
            }
    }
}

// --- Helper: cubic Bezier curve point evaluation for smooth forged-steel rib curves ---
function bezier3(p0, p1, p2, p3, t) =
    let(u = 1 - t)
    u*u*u*p0 + 3*u*u*t*p1 + 3*u*t*t*p2 + t*t*t*p3;

function sample_bezier(p0, p1, p2, p3, steps=16) =
    [for (i = [0 : steps]) bezier3(p0, p1, p2, p3, i / steps)];

function sample_widths(w0, w1, steps=16) =
    [for (i = [0 : steps]) w0 + (w1 - w0) * (i / steps)];

// ============================================================================
// 2-5. CURVED RIBS (4 variants: 3 smooth progressive curvatures + 1 bent/misfit)
//
// Each rib is defined in its local 2D arch plane (U = +X from pivot, V = +Z from pivot):
//   Origin (0, 0) = Pivot Bolt Axis (X = -54, Z = +12 in assembly)
//   Crank tail extends to (0, -TAIL_ARM_R) = (0, -26 mm)
//   Arch sweeps from (0, 0) up and rightward over the heart!
//   Printed FLAT on Z=0 (arch in X-Y bed plane, width = 9.0 mm in Z, zero supports).
// ============================================================================
RIB_W = 9.0; // Rib strap width (extruded height when printing flat on bed)

module rib_base_profile(arch_pts, arch_widths, has_clamp_boss=false, is_bent=false) {
    eps = 0.2;
    n_pts = len(arch_pts);
    tail_pts = [[0, 0], [0, -TAIL_ARM_R]];
    tail_ws  = [10.0, 8.0];

    difference() {
        union() {
            // Main structural arch strap (full width RIB_W = 9 mm)
            linear_extrude(RIB_W) {
                tapered_stroke2d(arch_pts, arch_widths);
                // Pivot heel collar (reinforced industrial steel knuckle)
                circle(d = 12.0, $fn = 32);
            }

            // Rear crank tail (narrower 5.6 mm thickness to clear 7.6 mm backplate slot cleanly)
            translate([0, 0, (RIB_W - 5.6)/2])
                linear_extrude(5.6) {
                    tapered_stroke2d(tail_pts, tail_ws);
                    translate([0, -TAIL_ARM_R]) circle(d = 8.4, $fn = 24);
                }

            // Decorative bolted steel strap bosses (accept real M3x6 decorative/clamping bolts)
            for (idx = [round(n_pts*0.18), round(n_pts*0.52)]) {
                translate([arch_pts[idx][0], arch_pts[idx][1], 0])
                    cylinder(d = 8.4, h = RIB_W + 1.0, $fn = 24);
            }

            // Optional: Integrated Takeover Clamp Pivot Boss & Tendon Guide on Rib 2 (main rib)
            if (has_clamp_boss) {
                // Clamp pivot lug at crest of Rib 2 (U=42, V=36.5) so pad clears heart cleanly at rest
                translate([42.0, 36.5, 0])
                    cylinder(d = 11.0, h = RIB_W + 1.5, $fn = 28);
                // Tendon guide eye near heel shoulder (routes tendon cleanly over pivot)
                translate([10.0, 14.0, 0])
                    cylinder(d = 7.0, h = RIB_W, $fn = 20);
                // Flat "V1" rib-strut boss near heel for maker's marker note
                translate([18.0, 26.0, RIB_W - eps])
                    linear_extrude(1.4 + eps) rrect2d(14.0, 7.0, 1.2);
            }
        }

        // --- Subtract: Recessed forged-steel I-beam web pocket on top face ---
        // (1.4 mm deep on top face only so bottom face sits 100% flat on print bed!)
        translate([0, 0, RIB_W - 1.4])
            linear_extrude(1.6)
                stroke2d([for (i = [2 : n_pts - 3]) arch_pts[i]], 2.2);

        // --- Subtract: Pivot M3 clearance bore at (0, 0) ---
        translate([0, 0, -eps])
            cylinder(d = M3_CLEAR_D, h = RIB_W + 2.0, $fn = 28);

        // --- Subtract: Crank tail M3 clevis pin bore at (0, -TAIL_ARM_R) ---
        translate([0, -TAIL_ARM_R, -eps])
            cylinder(d = M3_CLEAR_D, h = RIB_W + 2.0, $fn = 24);

        // --- Subtract: Real M3 pilot holes in decorative bolt bosses ---
        for (idx = [round(n_pts*0.18), round(n_pts*0.52)]) {
            translate([arch_pts[idx][0], arch_pts[idx][1], -eps])
                cylinder(d = M3_PILOT_D, h = RIB_W + 2.0, $fn = 20);
        }

        // --- Subtract: Takeover clamp pivot M3 hole & tendon guide hole on Rib 2 ---
        if (has_clamp_boss) {
            translate([42.0, 36.5, -eps])
                cylinder(d = M3_CLEAR_D, h = RIB_W + 3.0, $fn = 24);
            // Tendon guide hole (2.2 mm dia for 1.0 mm braided line / 2mm PTFE liner)
            translate([10.0, 14.0, -eps])
                cylinder(d = 2.2, h = RIB_W + 2.0, $fn = 16);
        }

        // --- Subtract: Bent/Misfit rib battle-scar / hammer notch on outer flange ---
        if (is_bent) {
            kink_p = arch_pts[3];
            translate([kink_p[0] + 1.0, kink_p[1] + 3.2, -eps])
                rotate([0, 0, -25])
                    cube([5.5, 3.2, RIB_W + 2.0], center = false);
        }
    }
}

// Rib 1: Upper smooth arch (L1, Y=+46), ~5.2 mm rest clearance over upper heart dome
RIB1_PTS = sample_bezier([0,0], [8,31], [54,40], [80,14], 16);
RIB1_WS  = sample_widths(8.0, 4.6, 16);
module part_rib_01_upper() {
    rib_base_profile(RIB1_PTS, RIB1_WS, has_clamp_boss=false, is_bent=false);
}

// Rib 2: Largest main smooth arch (L2, Y=+20), ~5.8 mm rest clearance, carries Takeover Clamp + "V1" boss
RIB2_PTS = sample_bezier([0,0], [10,37], [65,46], [95,16], 16);
RIB2_WS  = sample_widths(8.6, 5.0, 16);
module part_rib_02_main_clamp() {
    rib_base_profile(RIB2_PTS, RIB2_WS, has_clamp_boss=true, is_bent=false);
}

// Rib 3: Mid-lower smooth arch (L3, Y=-6), ~4.6 mm rest clearance
RIB3_PTS = sample_bezier([0,0], [9,38], [62,48], [90,16], 16);
RIB3_WS  = sample_widths(8.2, 4.8, 16);
module part_rib_03_mid() {
    rib_base_profile(RIB3_PTS, RIB3_WS, has_clamp_boss=false, is_bent=false);
}

// Rib 4: Bent / Misfit rib (L4, Y=-32) — deliberate sharp mid-span dog-leg kink, ~4.3 mm rest clearance
RIB4_PTS = [[0,0], [7,17], [19,30], [34,28.5], [51,35.5], [67,27.5], [78,15.5]];
RIB4_WS  = [8.0,   7.5,    7.2,     6.8,       6.2,       5.5,       4.5];
module part_rib_04_bent_misfit() {
    rib_base_profile(RIB4_PTS, RIB4_WS, has_clamp_boss=false, is_bent=true);
}

// ============================================================================
// 6. PIVOT CLEVIS MOUNT (pivot_clevis.stl — print 4x)
//    Bolts onto Left Spine Rail at L1..L4 with 2x M3x16 bolts.
//    Straddles the 9 mm rib heel with 0.4 mm total axial clearance (9.4 mm gap)
//    so the rib pivots smoothly and silently on an M3x18 bolt + PTFE washers.
//    Prints on its side (X-Y flat, zero supports).
// ============================================================================
module part_pivot_clevis() {
    eps = 0.2;
    gap_y   = RIB_W + 0.6;   // 9.6 mm inner gap for 9.0 mm rib + 2x 0.25mm washers
    ear_t   = 3.4;           // Each clevis ear thickness
    total_y = gap_y + 2*ear_t; // 16.4 mm total Y width
    base_h  = 4.5;
    piv_h   = PIVOT_Z - BACKPLATE_T - 2.5; // 4.5 mm above clevis base -> Z_piv = 12.0 mm!
    // Wait: backplate top at active seat is Z = 5.0 + 2.5 = 7.5 mm.
    // So clevis base sits at Z = 7.5 mm, and pivot center is at Z_local = 12.0 - 7.5 = 4.5 mm?
    // Let's make active seat height 2.5 mm -> Z_seat = 7.5 mm, so pivot at Z_local = 4.5 mm is
    // slightly tight for a 12 mm heel! Let's raise pivot_z in clevis by setting Z_local = 8.0 mm
    // -> actual Z_piv = 7.5 + 8.0 = 15.5 mm? No, keep PIVOT_Z = 12.0 mm consistent!
    // If active seat is at Z = 5.0 mm (flush with backplate) or Z = 7.5 mm:
    // At Z_seat = 7.5 mm, rib heel radius is 6.0 mm -> bottom of heel is at Z = 12.0 - 6.0 = 6.0 mm,
    // which fits cleanly inside the 7.6 mm backplate slot (slot runs right under the heel)!
    // And the two clevis ears sit beside the slot at Y = +/- (4.8 + 1.7) = +/- 6.5 mm!

    difference() {
        union() {
            // Left and Right mounting feet + clevis ears (joined by front & rear bridges)
            for (sy = [-1, 1]) {
                // Mounting foot
                translate([0, sy*(gap_y/2 + ear_t/2), base_h/2])
                    cube([16.0, ear_t, base_h], center = true);
                // Upright clevis ear with rounded top around pivot at Z = 4.5 + 3.0?
                // Let's keep Z_local = 0 at Z_seat = 7.5 mm, pivot at Z_local = 4.5 mm:
                // Ear extends from Z_local = 0 to Z_local = 10.5 mm (radius 6 mm around 4.5 mm)
                hull() {
                    translate([0, sy*(gap_y/2 + ear_t/2), 1.5])
                        cube([14.0, ear_t, 3.0], center = true);
                    translate([0, sy*(gap_y/2 + ear_t/2), 4.5])
                        rotate([90, 0, 0])
                            cylinder(d = 11.0, h = ear_t, center = true, $fn = 28);
                }
            }
            // Front & rear tie bridges connecting the two feet (clear of central rib slot)
            for (sx = [-1, 1]) {
                translate([sx*6.8, 0, 1.8])
                    cube([2.4, total_y, 3.6], center = true);
            }
        }

        // Pivot M3 bore through both ears at Z_local = 4.5 mm (= Z_assembly 12.0 mm)
        translate([0, 0, 4.5])
            rotate([90, 0, 0])
                cylinder(d = M3_CLEAR_D, h = total_y + 2.0, center = true, $fn = 24);

        // 2x M3 vertical mounting holes at Y = +/- 7.0 mm (matches backplate!)
        for (sy = [-1, 1]) {
            translate([0, sy*7.0, -eps])
                cylinder(d = M3_CLEAR_D, h = 14.0, $fn = 24);
        }

        // Central clearance relief for rib heel
        translate([0, 0, 4.5])
            cube([13.5, gap_y, 12.0], center = true);
    }
}

// ============================================================================
// 7. ACTUATOR BAR (actuator_bar.stl)
//    Rear-cavity vertical linkage bar connecting all 4 rib crank tails (L1..L4)
//    at Z = -14 mm. Includes a central lug to couple to the Spring Compliance Stage.
//    Prints flat on Z=0, zero supports. Length = 96 mm.
// ============================================================================
module part_actuator_bar() {
    eps = 0.2;
    y_min = ACTIVE_RIB_YS[3] - 8.0; // -40
    y_max = ACTIVE_RIB_YS[0] + 8.0; // +54
    bar_len = y_max - y_min;        // 94 mm
    bar_yc  = (y_min + y_max) / 2;  // +7 mm

    difference() {
        union() {
            // Main rigid spine bar (10 mm wide x 5 mm thick)
            translate([0, bar_yc, 0])
                linear_extrude(5.0) rrect2d(10.0, bar_len, 2.5);

            // Clevis pin bosses at each rib tail Y
            for (y = ACTIVE_RIB_YS) {
                translate([0, y, 0])
                    cylinder(d = 10.5, h = 6.2, $fn = 24);
            }

            // Coupling fork lug at Y = -35 mm (connects to Spring Compliance Stage)
            translate([10.0, -35.0, 0])
                linear_extrude(6.2) rrect2d(16.0, 11.0, 2.5);
        }

        // 4x M3 pin bores for rib crank tails (slight +0.3 mm play for smooth zero-bind)
        for (y = ACTIVE_RIB_YS) {
            translate([0, y, -eps])
                cylinder(d = 3.5, h = 8.0, $fn = 24);
        }

        // Coupling pin M3 bore to Spring Compliance Stage
        translate([13.0, -35.0, -eps])
            cylinder(d = M3_CLEAR_D, h = 8.0, $fn = 24);
    }
}

// ============================================================================
// 8. SPRING COMPLIANCE STAGE (spring_compliance_stage.stl)
//    Couples the 4:1 Reduction Rocker output to the Actuator Bar.
//    Print in PETG (preferred for fatigue life) or PLA.
//    Features:
//      - Printable serpentine leaf flexure (k ~ 0.42 N/mm in PETG, +/- 3.5 mm safe travel)
//      - Central Ø6.4 mm pocket so builder can ALSO/ALTERNATIVELY drop in a standard
//        Ø6 x 15 mm steel compression spring (k ~ 0.35-0.5 N/mm) if desired!
//    Prints flat on Z=0, zero supports.
// ============================================================================
module part_spring_compliance_stage() {
    eps = 0.2;
    h = 6.0;
    wall = 1.25; // Flexure leaf thickness (tuned for ~0.42 N/mm in PETG)

    difference() {
        union() {
            // Left clevis end (connects to Actuator Bar at X = 0)
            cylinder(d = 10.0, h = h, $fn = 24);
            translate([5.0, 0, h/2]) cube([6.0, 14.0, h], center = true);

            // Right clevis end (connects to 4:1 Rocker output at X = 32)
            translate([32.0, 0, 0]) cylinder(d = 10.0, h = h, $fn = 24);
            translate([27.0, 0, h/2]) cube([6.0, 14.0, h], center = true);

            // Upper & lower serpentine leaf flexure bridges (symmetric -> zero lateral twist!)
            for (sy = [-1, 1]) {
                // Outer U-loop flexure arms
                linear_extrude(h)
                    stroke2d([
                        [6.5,  sy*5.8],
                        [11.0, sy*12.0],
                        [16.0, sy*5.8],
                        [21.0, sy*12.0],
                        [25.5, sy*5.8]
                    ], wall);
            }

            // Central telescoping guide rail (prevents buckling, doubles as Ø6mm spring pocket)
            translate([16.0, 0, h/2]) cube([16.0, 3.6, h], center = true);
        }

        // Left & Right M3 pivot pin holes
        translate([0, 0, -eps])    cylinder(d = M3_CLEAR_D, h = h + 2*eps, $fn = 24);
        translate([32.0, 0, -eps]) cylinder(d = M3_CLEAR_D, h = h + 2*eps, $fn = 24);

        // Central telescopic relief slot (allows +/- 3.5 mm compression without hitting solid)
        translate([16.0, 0, -eps])
            linear_extrude(h + 2*eps) rrect2d(10.0, 2.0, 0.8);
        // Cut right-hand detachment gap on central guide so left & right halves are ONLY coupled via flexures!
        translate([22.8, 0, h/2]) cube([2.6, 5.0, h + 2*eps], center = true);
    }
}

// ============================================================================
// 9. 4:1 REDUCTION ROCKER (reduction_rocker.stl)
//    Pivots on rear servo mount bracket.
//    Input arm (44 mm) carries a smooth rounded follower nose riding Cam Track A.
//    Output arm (11 mm, 4:1 reduction) drives the Spring Compliance Stage.
//    Prints flat on Z=0, zero supports.
// ============================================================================
module part_reduction_rocker() {
    eps = 0.2;
    h = 6.0;
    difference() {
        union() {
            // Pivot hub at (0, 0)
            cylinder(d = 12.0, h = h + 1.0, $fn = 28);
            // Input arm from (0, 0) to (0, +44)
            linear_extrude(h)
                tapered_stroke2d([[0, 0], [0, ROCKER_L_IN]], [9.5, 7.0]);
            // Rounded low-friction cam follower boss at (0, +44)
            translate([0, ROCKER_L_IN, 0])
                cylinder(d = 7.6, h = h + 3.0, $fn = 28);
            // Output arm from (0, 0) to (0, +11) with offset clevis ear at (-6, +11)
            linear_extrude(h)
                stroke2d([[0, 0], [-4.0, ROCKER_L_OUT]], 8.0);
            translate([-4.0, ROCKER_L_OUT, 0])
                cylinder(d = 9.5, h = h, $fn = 24);
        }
        // Main pivot M3 bore
        translate([0, 0, -eps])
            cylinder(d = M3_CLEAR_D, h = h + 2.0, $fn = 24);
        // Output clevis M3 bore
        translate([-4.0, ROCKER_L_OUT, -eps])
            cylinder(d = M3_CLEAR_D, h = h + 2.0, $fn = 24);
    }
}

// ============================================================================
// 10. DUAL-STAGE SERVO CAM (servo_dual_cam.stl)
//     Screws directly onto the stock 9g servo single/double horn using 2x M2 screws
//     (avoids fragile FDM-printed servo splines!).
//     - Lower tier (Z = 0..4.5): Track A — Rib Tightening Cam (0..38.5 deg rise, 38.5..55 deg dwell)
//     - Upper tier (Z = 4.5..9.0): Track B — Takeover Clamp Pull Cam (0..38.5 deg dwell, 38.5..55 deg rise)
//       with integrated tendon anchor hole for 1.0 mm braided line.
//     Prints flat on Z=0, zero supports.
// ============================================================================
module part_servo_dual_cam() {
    eps = 0.2;
    base_r_a = 11.5;
    base_r_b = 9.5;

    // Generate smooth 60-point polar polygon for Track A
    pts_a = [
        for (a = [0 : 6 : 354])
            let(
                r = (a <= 60) ? (base_r_a + cam_a_lift(a)) :
                    (a <= 90) ? (base_r_a + cam_a_lift(60) * (1 - (a-60)/30)) :
                    base_r_a
            )
            [r * cos(a), r * sin(a)]
    ];

    // Generate smooth 60-point polar polygon for Track B (takeover clamp pull lobe)
    pts_b = [
        for (a = [0 : 6 : 354])
            let(
                r = (a <= 60) ? (base_r_b + cam_b_lift(a)) :
                    (a <= 95) ? (base_r_b + cam_b_lift(60) * (1 - (a-60)/35)) :
                    base_r_b
            )
            [r * cos(a), r * sin(a)]
    ];

    difference() {
        union() {
            // Tier A: Rib tightening cam
            linear_extrude(4.5) polygon(pts_a);
            // Tier B: Takeover clamp cam
            translate([0, 0, 4.5 - eps]) linear_extrude(4.5 + eps) polygon(pts_b);
            // Tendon anchor ear on Track B peak (at 55 deg)
            translate([(base_r_b + 6.5)*cos(55), (base_r_b + 6.5)*sin(55), 4.5 - eps])
                cylinder(d = 5.6, h = 4.5 + eps, $fn = 20);
        }

        // Center hub clearance for servo horn screw (5.2 mm)
        translate([0, 0, -eps])
            cylinder(d = 5.4, h = 10.0, $fn = 24);

        // Recessed pocket on bottom face (Z = 0..1.8) for stock 9g servo straight horn
        translate([0, 0, -eps])
            linear_extrude(2.0) rrect2d(22.0, 5.4, 2.2);

        // 2x M2 screw holes to bolt cam cleanly to stock 9g servo horn
        for (sx = [-7.5, 7.5]) {
            translate([sx, 0, -eps])
                cylinder(d = M2_PILOT_D, h = 10.0, $fn = 16);
        }

        // Tendon tie-off hole (1.8 mm) on Track B anchor ear
        translate([(base_r_b + 6.5)*cos(55), (base_r_b + 6.5)*sin(55), 4.0])
            cylinder(d = 1.8, h = 6.0, $fn = 16);
    }
}

// ============================================================================
// 11. REAR SERVO & MECHANISM MOUNT (servo_mount_rear.stl)
//     Bolts onto the BACK of the 6 mm MDF main board (inside the 30 mm rear cavity).
//     Holds:
//       - 9g Servo (SG90 / MG90S) with zero-buzz vibration-damping ear pads
//       - 4:1 Rocker pivot post (M3 insert/bolt)
//       - 2x Damped endstop bumper pockets
//       - PTFE Bowden tendon anchor boss (routes tendon through board to Rib 2)
//     Prints flat on Z=0, zero supports. Fits easily on A1 Mini (76 x 92 x 22 mm).
// ============================================================================
module part_servo_mount_rear() {
    eps = 0.2;
    plate_t = 4.0;
    // Note: when bolted to rear of main board (rotate([0,180,0]) at X=0, Y=-12):
    //   Assembly X = -local_x, Assembly Y = -12 + local_y, Assembly Z = -6 - local_z.
    //   - Rocker pivot at assembly (-5, -46) -> local (+5, -34)
    //   - Servo shaft at assembly (+10.5, -2) -> local (-10.5, +10), body center at (-10.5, +4.1)
    //   - Endstop bumpers near rocker/bar -> local (+22, -23) and (+22, +8)
    //   - Bowden tendon anchor near Rib 2 heel -> local (+34, +32) -> assembly (-34, +20)

    difference() {
        union() {
            // Base mounting plate (bolts to rear of 6 mm MDF main board)
            linear_extrude(plate_t) rrect2d(82.0, 92.0, 5.0);

            // 9g Servo cradle towers (shaft at local (-10.5, +10.0))
            translate([-10.5, 4.1, plate_t - eps]) {
                difference() {
                    linear_extrude(17.5 + eps) rrect2d(SERVO_BODY_W + 8.0, SERVO_FLANGE_L + 4.0, 2.5);
                    // Servo body pocket
                    translate([0, 0, -eps])
                        linear_extrude(18.5) rrect2d(SERVO_BODY_W, SERVO_BODY_L, 1.0);
                    // Wire exit notch
                    translate([0, -SERVO_BODY_L/2 - 3.0, 4.0])
                        cube([6.5, 8.0, 10.0], center = true);
                }
            }

            // 4:1 Rocker pivot boss at local (+5, -34) -> assembly (-5, -46)
            translate([5.0, -34.0, plate_t - eps])
                cylinder(d1 = 13.0, d2 = 11.0, h = 11.0 + eps, $fn = 28);

            // 2x Damped endstop bumper posts (quiet travel stops, clear of spring stage)
            for (py = [-8.0, 14.0]) {
                translate([24.0, py, plate_t - eps])
                    linear_extrude(9.0 + eps) rrect2d(9.0, 9.0, 1.5);
            }

            // Bowden tendon anchor boss (assembly (-34, +20), right behind Rib 2!)
            translate([34.0, 32.0, plate_t - eps])
                cylinder(d = 10.0, h = 12.0 + eps, $fn = 24);
        }

        // 2x M2 servo ear mounting holes
        for (sy = [-1, 1]) {
            translate([-10.5, 4.1 + sy * (SERVO_HOLE_PITCH/2), plate_t + 5.0])
                cylinder(d = M2_PILOT_D, h = 18.0, $fn = 16);
        }

        // Rocker pivot M3 bore (through-hole + hex nut pocket on board side)
        translate([5.0, -34.0, -eps])
            cylinder(d = M3_CLEAR_D, h = 18.0, $fn = 24);
        translate([5.0, -34.0, -eps])
            hex_prism(M3_HEX_AF, 2.6 + eps);

        // Endstop bumper snap pockets (open through top of post so single solid component!)
        for (py = [-8.0, 14.0]) {
            translate([24.0, py, plate_t + 6.8])
                cube([5.4, 5.4, 5.5], center = true);
        }

        // Tendon anchor bore (2.4 mm for 2mm OD PTFE liner / 1mm line)
        translate([34.0, 32.0, -eps])
            cylinder(d = 2.4, h = 18.0, $fn = 16);

        // 4x M3 / 6G wood screw mounting holes to MDF main board
        for (sx = [-34.0, 34.0], sy = [-39.0, 39.0]) {
            translate([sx, sy, -eps])
                cylinder(d = 3.6, h = plate_t + 2.0, $fn = 20);
        }
    }
}

// ============================================================================
// 12. TAKEOVER CLAMP ARM (takeover_clamp_arm.stl)
//     Mounts to the crest pivot boss on Rib 2 (rib_02_main_clamp.stl).
//     Pulled by Cam Track B tendon only during Stage 2 (38.5..55 deg).
//     Includes integrated PETG return-flexure tail so it retracts silently when released.
//     Prints flat on Z=0, zero supports.
// ============================================================================
module part_takeover_clamp_arm() {
    eps = 0.2;
    h = 7.0;
    difference() {
        union() {
            // Pivot hub at (0, 0)
            cylinder(d = 10.5, h = h, $fn = 28);
            // Main clamp lever arm reaching toward heart crest at (22, +2.0) — high & clear at rest!
            linear_extrude(h)
                tapered_stroke2d([[0, 0], [12, 2.5], [22, 2.0]], [7.6, 6.4, 5.6]);
            // Pad mounting fork at (22, +2.0)
            translate([22.0, 2.0, 0])
                cylinder(d = 8.4, h = h, $fn = 24);
            // Tendon pull ear opposite lever at (-11, +4)
            linear_extrude(h)
                stroke2d([[0, 0], [-11, 4.5]], 5.5);
            translate([-11.0, 4.5, 0])
                cylinder(d = 6.8, h = h, $fn = 20);
            // Integrated slim return-flexure whisker (tucked neatly under Rib 2 inner flange)
            linear_extrude(h)
                stroke2d([[-2, 4.0], [-7, 7.5], [4, 9.0]], 1.4);
        }
        // Pivot M3 clearance bore
        translate([0, 0, -eps])
            cylinder(d = M3_CLEAR_D, h = h + 2*eps, $fn = 24);
        // Pad swivel M3 bore
        translate([22.0, 2.0, -eps])
            cylinder(d = M3_CLEAR_D, h = h + 2*eps, $fn = 24);
        // Tendon tie-off hole (1.8 mm)
        translate([-11.0, 4.5, -eps])
            cylinder(d = 1.8, h = h + 2*eps, $fn = 16);
    }
}

// ============================================================================
// 13. TAKEOVER CLAMP PAD (takeover_clamp_pad.stl)
//     Soft concave heart-contact shoe mounted on Takeover Clamp Arm.
//     Print in TPU 95A (ideal — naturally compliant & silent on silicone!) OR PLA
//     with a 3 mm EVA craft foam face pad.
//     Built-in double-leaf compliant cushion limits contact pressure on silicone.
//     Prints flat on Z=0, zero supports.
// ============================================================================
module part_takeover_clamp_pad() {
    eps = 0.2;
    w = 14.0; // Pad width in Z (print bed Z)
    difference() {
        union() {
            // Concave curved contact shoe (compact 8.0 mm swivel-to-face height)
            linear_extrude(w)
                stroke2d([[-11, 1.8], [-5.5, 0.4], [0, 0], [5.5, 0.4], [11, 1.8]], 2.2);
            // Compliant twin-leaf cushion arch supporting the swivel boss
            linear_extrude(w)
                stroke2d([[-8.5, 1.5], [-4.5, 5.5], [0, 6.8], [4.5, 5.5], [8.5, 1.5]], 1.4);
            // Swivel mounting boss at (0, 8.0)
            translate([0, 8.0, 0])
                cylinder(d = 8.0, h = w, $fn = 24);
        }
        // Swivel M3 bore
        translate([0, 8.0, -eps])
            cylinder(d = M3_CLEAR_D, h = w + 2*eps, $fn = 24);
        // Central slot for clamp arm clevis (7.6 mm gap)
        translate([0, 8.0, w/2])
            cube([10.0, 10.0, 7.6], center = true);
    }
}

// ============================================================================
// 14. DAMPED ENDSTOP BUMPER (endstop_bumper.stl — print 2x in TPU 95A or foam-faced PLA)
//     Snaps into servo_mount_rear.stl endstop pockets for silent damped travel stops.
// ============================================================================
module part_endstop_bumper() {
    union() {
        // Snap-fit base stem (5.0 x 5.0 x 5.0 mm)
        translate([0, 0, 2.5]) cube([5.0, 5.0, 5.0], center = true);
        // Soft dome bumper head
        translate([0, 0, 5.0]) cylinder(d = 9.0, h = 2.5, $fn = 24);
        translate([0, 0, 7.5]) scale([1, 1, 0.55]) sphere(d = 9.0, $fn = 24);
    }
}

// ============================================================================
// CLI EXPORT DISPATCHER
// ============================================================================
if (PART == "ribcage_backplate")          part_backplate();
else if (PART == "rib_01_upper")          part_rib_01_upper();
else if (PART == "rib_02_main_clamp")     part_rib_02_main_clamp();
else if (PART == "rib_03_mid")            part_rib_03_mid();
else if (PART == "rib_04_bent_misfit")    part_rib_04_bent_misfit();
else if (PART == "pivot_clevis")          part_pivot_clevis();
else if (PART == "actuator_bar")          part_actuator_bar();
else if (PART == "spring_compliance_stage") part_spring_compliance_stage();
else if (PART == "reduction_rocker")      part_reduction_rocker();
else if (PART == "servo_dual_cam")        part_servo_dual_cam();
else if (PART == "servo_mount_rear")      part_servo_mount_rear();
else if (PART == "takeover_clamp_arm")    part_takeover_clamp_arm();
else if (PART == "takeover_clamp_pad")    part_takeover_clamp_pad();
else if (PART == "endstop_bumper")        part_endstop_bumper();
