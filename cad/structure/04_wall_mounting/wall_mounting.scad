// ============================================================================
// HUMAN ON DISPLAY — W24 STRUCTURAL CAD (WALL MOUNTING)
// 04_wall_mounting/wall_mounting.scad
//
// W24 FIX (W22 / R3-B8):
//   PRIMARY WALL MOUNT: COMMERCIAL ALUMINIUM FRENCH CLEAT (MANDATORY FOR FULL BUILD!)
//     - Verified Primary (research/mechanical.md): Hangman 45KG Heavy Duty Picture &
//       Mirror Hanger (45 kg rated, ~6.4-7.0 mm engaged depth, includes bubble level &
//       Walldog anchors):
//       Bunnings: https://www.bunnings.com.au/hangman-45kg-picture-mirror-picture-hanger_p0390342
//       Price: A$20.96 (verified 2026-12-16)
//     - Optional 18" (457 mm, spans 450 mm AU studs) Hangman heavy-duty cleat: UNVERIFIED
//       in-store variant; verify SKU/price at Bunnings before purchase.
//     - Recess compatibility: nests inside the 8.0 mm rear frame recess (Z=0..8 mm)
//       bolted to the FIXED 110 mm upper backing rail (Y=12..122 mm) with M5 bolts
//       + 20 mm steel fender washers.
//
//   SECONDARY / BACKUP / STUDY-PIECE ONLY:
//     - french_cleat_wall.stl & french_cleat_board.stl (PETG, oriented ON SIDE
//       with bevel profile in XY plane per W22 COMMUNITY_VALIDATION.md so pull-out
//       never loads Z-layers) are retained ONLY as backup / light study-piece mounts.
//       DO NOT use as sole primary mount for the full build.
//
//   MANDATORY SAFETY TETHER:
//     - safety_tether_anchor.stl (qty 2, PETG 100% infill, 7.7 mm low-profile height
//       so it nests inside the 8.0 mm rear cleat recess!): bolted to the FIXED upper
//       backing rail at X=160 & X=754 mm, Y=70 mm (Y=12..122 mm rail, NEVER on the
//       removable lower hatch!) with M4 bolts + 20 mm steel fender washers.
//   VIBRATION-ISOLATING PLUMB BUMPERS:
//     - wall_spacer_pad.stl (qty 2, TPU 95A, 7.5 mm thick to match 8.0 mm recess).
// ============================================================================

$fn = 36;
eps = 0.05;

cleat_l   = 175.0;
cleat_h   = 44.0;
cleat_t   = 7.5;   // Fits inside W24 8.0 mm rear cleat recess (0.5 mm clearance)
bevel_h   = 11.0;

part = "safety_tether_anchor";

module cleat_bar_profile(is_wall = true) {
    if (is_wall) {
        polygon([[0, 0], [cleat_t, 0], [cleat_t, cleat_h - bevel_h], [0, cleat_h]]);
    } else {
        polygon([[0, bevel_h], [cleat_t, 0], [cleat_t, cleat_h], [0, cleat_h]]);
    }
}

module french_cleat_segment(is_wall = true) {
    difference() {
        rotate([90, 0, 90]) linear_extrude(height = cleat_l) cleat_bar_profile(is_wall);
        for (hx = [22.0, cleat_l/2, cleat_l - 22.0]) {
            hz = is_wall ? 16.0 : (cleat_h - 16.0);
            if (is_wall) {
                translate([hx, -eps, hz]) rotate([-90, 0, 0]) cylinder(d = 5.4, h = cleat_t + 2*eps);
                translate([hx, cleat_t - 2.8, hz]) rotate([-90, 0, 0]) cylinder(d1 = 5.4, d2 = 10.5, h = 3.0);
            } else {
                translate([hx, -eps, hz]) rotate([-90, 0, 0]) cylinder(d = 5.4, h = cleat_t + 2*eps);
                translate([hx, -eps, hz]) rotate([-90, 0, 0]) cylinder(d1 = 10.5, d2 = 5.4, h = 3.0);
            }
        }
    }
}

// Mandatory Steel-Wire Safety Tether Anchor (7.7 mm total height — fits inside 8.0 mm rear recess!)
// Bolted to Fixed Upper Cleat Rail at X=160 & X=754 mm, Y=70 mm.
module safety_tether_anchor() {
    w = 34.0; d = 24.0; t = 2.2; loop_h = 5.5;
    difference() {
        union() {
            cube([w, d, t]);
            translate([w/2 - 7.0, d/2 - 5.0, t - eps]) cube([14.0, 10.0, loop_h]);
        }
        // Wire rope pass-through (Ø3.0 mm for 1.5 mm stainless wire rope)
        translate([w/2 - 8.0, d/2, t + loop_h/2]) rotate([0, 90, 0]) cylinder(d = 3.0, h = 16.0);
        // 2x M4 through-bolt holes (use 20 mm steel fender washers inside cavity!)
        for (mx = [6.5, w - 6.5]) {
            translate([mx, d/2, -eps]) cylinder(d = 4.4, h = t + 2*eps);
        }
    }
}

if (part == "french_cleat_wall") french_cleat_segment(is_wall = true);
else if (part == "french_cleat_board") french_cleat_segment(is_wall = false);
else if (part == "safety_tether_anchor") safety_tether_anchor();
