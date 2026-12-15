"""
Deliverable 1: Pipe Highway Flange Clamps (Dual-Rail + Single-Rail + TPU Gasket + Thumbscrew Cap)
- Holds 12 mm OD clear rigid acrylic/PC mains straight & level at 14.0 mm centreline datum height.
- Dual-rail spacing: 26.0 mm centre-to-centre (supply + return).
- Gasket strategy: accepts printed TPU 95A C-sleeve gasket OR 2x standard 12x2 mm O-rings in dual grooves.
- Tool-free-ish service: captive M3 hex nuts in base + side-slotted keyhole cap + knurled M3 thumbscrew caps.
"""

import manifold3d as m3d
import params as P
import cad_lib as C

DATUM_Z = 14.0          # pipe centreline height above layer plate (mm)
CLAMP_W = 22.0          # width along pipe axis (X)
BORE_R = (P.MAIN_PIPE_OD + 2.0 * (P.TPU_LINER_THICK - P.TPU_CRUSH)) / 2.0  # 14.7 mm OD -> 7.35 mm R
ORING_GROOVE_R = BORE_R + 1.1
ORING_GROOVE_W = 2.4
ORING_OFFSETS = (-5.5, 5.5)


def _pipe_saddle_cutout(y_pos):
    """Pipe bore + dual O-ring/gasket-rib retaining grooves along X at (y=y_pos, z=DATUM_Z)."""
    bore = C.cyl(CLAMP_W + 4.0, BORE_R, n=56, center_z=True).rotate([0, 90, 0]).translate([0, y_pos, DATUM_Z])
    cut = bore
    for ox in ORING_OFFSETS:
        g = C.cyl(ORING_GROOVE_W, ORING_GROOVE_R, n=56, center_z=True).rotate([0, 90, 0]).translate([ox, y_pos, DATUM_Z])
        cut = cut + g
    return cut


def build_dual_clamp_base():
    half_sp = P.HIGHWAY_RAIL_SPACING / 2.0  # 13.0 mm
    rail_ys = (-half_sp, half_sp)
    m3_ys = (-24.5, 0.0, 24.5)
    m4_ys = (-34.5, 34.5)

    # Main chunky saddle block up to split plane z = DATUM_Z - 0.3 (0.6 mm clamp gap when tightened)
    split_z = DATUM_Z - 0.3
    body = C.chamfered_box(CLAMP_W, 58.0, split_z, ch=1.5)

    # Lower M4 mounting ears extending to y = +/-40 mm
    ears = C.chamfered_box(CLAMP_W - 2.0, 80.0, 5.5, ch=1.5)
    body = body + ears

    # Decorative industrial side ribs on the saddle block
    for sx in (-CLAMP_W / 2.0 + 1.5, CLAMP_W / 2.0 - 1.5):
        rib = C.box(3.0, 56.0, split_z - 1.5).translate([sx, 0, 0])
        body = body + rib

    # Subtract pipe saddles + O-ring grooves
    for ry in rail_ys:
        body = body - _pipe_saddle_cutout(ry)

    # M3 clamp bolt holes + underside captive hex nut pockets
    for my in m3_ys:
        hole = C.cyl(split_z + 4.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, my, -1.0])
        nut = C.hex_prism(P.M3_NUT_H + 1.0, P.M3_NUT_AF).translate([0, my, -0.5])
        body = body - hole - nut

    # M4 plate-mounting through-holes + slight top washer seat
    for my in m4_ys:
        hole = C.cyl(12.0, P.M4_CLEAR_D / 2.0, n=28).translate([0, my, -1.0])
        body = body - hole

    # Bottom acoustic-isolation recess (accepts 1 mm TPU washer/pad if desired)
    recess = C.box(CLAMP_W - 6.0, 44.0, 0.8).translate([0, 0, -0.1])
    body = body - recess
    return body


def build_dual_clamp_cap():
    half_sp = P.HIGHWAY_RAIL_SPACING / 2.0
    rail_ys = (-half_sp, half_sp)
    m3_ys = (-24.5, 0.0, 24.5)

    cap_bottom = DATUM_Z + 0.3
    cap_h = 11.5  # rises 11.8 mm above pipe centreline -> >= 4.4 mm wall over bore
    cap = C.chamfered_box(CLAMP_W, 58.0, cap_h, ch=1.5).translate([0, 0, cap_bottom])

    # Raised industrial bridge spine across both saddles (chunky visual)
    spine = C.chamfered_box(10.0, 52.0, 2.2, ch=1.0).translate([0, 0, cap_bottom + cap_h - 0.2])
    cap = cap + spine

    # Subtract upper pipe saddles + O-ring grooves
    for ry in rail_ys:
        cap = cap - _pipe_saddle_cutout(ry)

    # Side-slotted keyhole M3 ears (+X open slot so loosening thumbscrews 3 turns lets cap slide off!)
    for my in m3_ys:
        hole = C.cyl(cap_h + 6.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, my, cap_bottom - 1.0])
        slot = C.box(CLAMP_W / 2.0 + 3.0, P.M3_CLEAR_D + 0.2, cap_h + 6.0, center=(False, True, False)).translate(
            [0.0, my, cap_bottom - 1.0]
        )
        # Washer/thumbscrew recess on top face (retains thumbscrew against accidental slide until loosened 3 turns!)
        pocket = C.cyl(2.4, 4.2, n=28).translate([0, my, cap_bottom + cap_h - 2.0])
        cap = cap - hole - slot - pocket

    # Flip cap upside-down so flat top sits cleanly on print bed (support-free!)
    return cap.rotate([180, 0, 0])


def build_single_clamp_base():
    m3_ys = (-11.5, 11.5)
    m4_ys = (-21.0, 21.0)
    split_z = DATUM_Z - 0.3

    body = C.chamfered_box(CLAMP_W, 32.0, split_z, ch=1.5)
    ears = C.chamfered_box(CLAMP_W - 2.0, 52.0, 5.5, ch=1.5)
    body = body + ears

    body = body - _pipe_saddle_cutout(0.0)

    for my in m3_ys:
        hole = C.cyl(split_z + 4.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, my, -1.0])
        nut = C.hex_prism(P.M3_NUT_H + 1.0, P.M3_NUT_AF).translate([0, my, -0.5])
        body = body - hole - nut

    for my in m4_ys:
        hole = C.cyl(12.0, P.M4_CLEAR_D / 2.0, n=28).translate([0, my, -1.0])
        body = body - hole

    return body


def build_single_clamp_cap():
    m3_ys = (-11.5, 11.5)
    cap_bottom = DATUM_Z + 0.3
    cap_h = 11.5

    cap = C.chamfered_box(CLAMP_W, 32.0, cap_h, ch=1.5).translate([0, 0, cap_bottom])
    spine = C.chamfered_box(10.0, 26.0, 2.2, ch=1.0).translate([0, 0, cap_bottom + cap_h - 0.2])
    cap = cap + spine
    cap = cap - _pipe_saddle_cutout(0.0)

    for my in m3_ys:
        hole = C.cyl(cap_h + 6.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, my, cap_bottom - 1.0])
        slot = C.box(CLAMP_W / 2.0 + 3.0, P.M3_CLEAR_D + 0.2, cap_h + 6.0, center=(False, True, False)).translate(
            [0.0, my, cap_bottom - 1.0]
        )
        pocket = C.cyl(2.4, 4.2, n=28).translate([0, my, cap_bottom + cap_h - 2.0])
        cap = cap - hole - slot - pocket

    return cap.rotate([180, 0, 0])


def build_clamp_gasket_tpu():
    """Printed TPU 95A split C-sleeve gasket with dual retention ribs that lock into clamp grooves."""
    length = CLAMP_W - 0.6
    r_in = (P.MAIN_PIPE_OD - 0.2) / 2.0  # 5.9 mm (snug grip on 12 mm OD acrylic)
    r_out = BORE_R + 0.15               # 7.5 mm (0.15 mm crush when clamp closed)
    r_rib = ORING_GROOVE_R - 0.15

    sleeve = C.cyl(length, r_out, n=56, center_z=True)
    for oz in ORING_OFFSETS:
        rib = C.cyl(ORING_GROOVE_W - 0.4, r_rib, n=56, center_z=True).translate([0, 0, oz])
        sleeve = sleeve + rib

    bore = C.cyl(length + 4.0, r_in, n=56, center_z=True)
    # Axial 3.0 mm C-split so gasket snaps sideways over an already-installed pipe!
    split = C.box(r_rib + 4.0, 3.0, length + 4.0, center=(False, True, True))
    return sleeve - bore - split


def build_m3_thumbscrew_cap():
    """Knurled press-fit thumbwheel cap for standard M3 hex-head bolt (tool-free clamp service)."""
    h = 9.0
    knob = C.knurled_cylinder(h, 6.8, n_knurls=18, knurl_depth=0.6, chamfer=0.8)
    # Shoulder boss at bottom that seats into cap's 4.2 mm radius retention pocket
    boss = C.cyl(2.0, 3.9, n=32).translate([0, 0, -1.8])
    knob = knob + boss
    # Press-fit hex socket for M3 hex bolt head (5.5 mm nominal AF -> 5.65 mm socket)
    hex_sock = C.hex_prism(3.8, 5.65).translate([0, 0, h - 3.6])
    # Through-hole for M3 shank
    shank = C.cyl(h + 6.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, 0, -3.0])
    return knob - hex_sock - shank


def get_parts():
    return [
        ("01_clamp_dual_base", build_dual_clamp_base(), "PETG"),
        ("01_clamp_dual_cap", build_dual_clamp_cap(), "PETG"),
        ("01_clamp_single_base", build_single_clamp_base(), "PETG"),
        ("01_clamp_single_cap", build_single_clamp_cap(), "PETG"),
        ("01_clamp_gasket_tpu", build_clamp_gasket_tpu(), "TPU 95A"),
        ("01_clamp_thumbscrew_m3", build_m3_thumbscrew_cap(), "PETG"),
    ]
