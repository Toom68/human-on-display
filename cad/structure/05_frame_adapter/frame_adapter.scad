// ============================================================================
// HUMAN ON DISPLAY — W6 STRUCTURAL CAD
// 05_frame_adapter/frame_adapter.scad
// Adjustable-tolerance adapter clips attaching the Kmart 61x91.5cm MDF poster
// frame (exact internal rebate dims unknown until purchased) to the front face
// (Z=75 mm) of the printed frame extension.
// Provides +/- 5 mm lateral adjustment + printable 1/2/3 mm shim pack.
// ============================================================================

$fn = 36;
eps = 0.05;

m3_clear   = 3.4;
wood_clear = 3.2;  // Short 3.0 x 10 mm pan-head screw into Kmart MDF rear edge

part = "frame_adapter_clip_straight";

module rrect_2d(w, h, r = 3) {
    translate([w/2, h/2])
        offset(r = r)
            square([w - 2*r, h - 2*r], center = true);
}

// Slotted hole along X from x0 to x1 at y, dia d
module slot_x(x0, x1, y, d, h) {
    hull() {
        translate([x0, y, -eps]) cylinder(d = d, h = h + 2*eps);
        translate([x1, y, -eps]) cylinder(d = d, h = h + 2*eps);
    }
}

// ============================================================================
// PART 1: Adjustable Straight Adapter Clip (qty 16 around perimeter)
// Bolts to printed extension front face (Z=75 mm M3 heat-set insert) with
// +/- 5 mm adjustment slot; stepped L-arm clamps into Kmart frame rear rebate
// or screws into MDF rear edge with short 10 mm screws (never pierces front).
// ============================================================================
module frame_adapter_clip_straight() {
    cw = 26.0;   // Width along frame edge (Y)
    cl = 40.0;   // Radial reach (X: 0..18 sits on printed extension, 18..40 overlaps Kmart MDF)
    base_t = 4.5;
    step_h = 8.0; // Total L-bracket height for stiff clamping

    difference() {
        union() {
            // Flat clamping plate
            linear_extrude(height = base_t)
                rrect_2d(cl, cw, r = 3);
            // Outer alignment stop rib (sits against printed extension inner wall)
            translate([16.0, 2.0, base_t - eps])
                cube([3.5, cw - 4.0, 4.0]);
            // Side stiffening ribs
            for (ry = [0, cw - 3.0]) {
                translate([4.0, ry, base_t - eps])
                    cube([cl - 8.0, 3.0, 3.5]);
            }
        }
        // +/- 5 mm lateral adjustment slot for M3 bolt into printed extension (X = 5..15)
        slot_x(5.5, 14.5, cw/2, m3_clear, base_t + 5.0);
        // +/- 4 mm lateral adjustment slot for short screw into Kmart MDF frame (X = 24..34)
        slot_x(24.5, 33.5, cw/2, wood_clear, base_t + 5.0);
    }
}

// ============================================================================
// PART 2: Adjustable Corner Gusset Adapter Clip (qty 4, one per corner)
// Ties Kmart frame mitered corners to printed extension corners AND reinforces
// the weak Kmart MDF miter joints against racking! +/- 5 mm adjustment in X & Y.
// ============================================================================
module frame_adapter_clip_corner() {
    arm = 62.0;
    aw  = 24.0;
    bt  = 5.0;

    difference() {
        union() {
            // L-shaped flat gusset plate
            linear_extrude(height = bt) {
                union() {
                    rrect_2d(arm, aw, r = 3);
                    rrect_2d(aw, arm, r = 3);
                    // Diagonal corner web for racking stiffness
                    polygon([[aw - 2, aw - 2], [arm - 12, aw - 2], [aw - 2, arm - 12]]);
                }
            }
            // Stiffening perimeter lip on inner diagonal
            translate([aw - 2, aw - 2, bt - eps])
                linear_extrude(height = 4.0)
                    polygon([[0, 0], [22, 0], [0, 22], [0, 17], [17, 0]]);
        }

        // 2x M3 slots into printed extension corner inserts (one on each arm)
        slot_x(34.0, 44.0, 10.0, m3_clear, bt + 2.0);
        translate([10.0, 34.0, 0])
            rotate([0, 0, 90])
                slot_x(0.0, 10.0, 0.0, m3_clear, bt + 2.0);

        // 2x short-screw slots into Kmart MDF frame legs (reinforces miter joint!)
        slot_x(46.0, 55.0, 17.0, wood_clear, bt + 2.0);
        translate([17.0, 46.0, 0])
            rotate([0, 0, 90])
                slot_x(0.0, 9.0, 0.0, wood_clear, bt + 2.0);
    }
}

// ============================================================================
// PART 3: Printable Shim Pack (1.0 mm, 2.0 mm, 3.0 mm shims on one plate)
// Compensates for Kmart frame rebate depth variation so face sits dead-flush.
// ============================================================================
module frame_spacer_shim_pack() {
    shims = [1.0, 2.0, 3.0];
    for (i = [0 : 2]) {
        st = shims[i];
        translate([i * 34.0, 0, 0]) {
            difference() {
                linear_extrude(height = st)
                    rrect_2d(28.0, 24.0, r = 3);
                // U-slot so shim can slip in without removing M3 bolt!
                slot_x(14.0, 29.0, 12.0, 4.0, st + 1.0);
            }
        }
    }
}

// ============================================================================
// Render selector
// ============================================================================
if (part == "frame_adapter_clip_straight") {
    frame_adapter_clip_straight();
} else if (part == "frame_adapter_clip_corner") {
    frame_adapter_clip_corner();
} else if (part == "frame_spacer_shim_pack") {
    frame_spacer_shim_pack();
}
