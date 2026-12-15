"""
Deliverable 2: Chunky Industrial Tee / Cross / Series-Detour / End-Barb Junction Blocks
- Rigid 12 mm OD clear main -> 4 mm ID silicone organic tubing transitions.
- Aesthetically critical: heavy octagonal bosses, visible 3-tier hose barbs, dedicated
  9.5 mm jubilee-clip lands with retaining shoulders, 2-bolt compression gland flanges.
- Matches 14.0 mm pipe highway centreline datum height!
- Includes Series-Detour block (internal septum forces 100% flow through organ branch,
  solving W2 parallel-starvation physics) AND straight-through Tee/Cross blocks.
"""

import manifold3d as m3d
import params as P
import cad_lib as C

DATUM_Z = 14.0
MAIN_SOCKET_R = (P.MAIN_PIPE_OD + 0.35) / 2.0   # 12.35 mm slip bore for 12 mm OD acrylic
MAIN_THRU_R = P.MAIN_PIPE_ID / 2.0              # 10.0 mm internal fluid passage
ORING_R = MAIN_SOCKET_R + 1.65                  # groove for 12x2 mm O-ring
ORING_W = 2.3
GLAND_BOLT_OFFSET = 10.5                        # +/-Y offset for 2x M3 gland compression bolts
BLOCK_W = 24.0                                  # Y thickness of main industrial block
BLOCK_H = 24.0                                  # Z height around pipe centreline


def _make_main_socket_cut(x_face, direction, depth=15.0):
    """
    Create 12 mm pipe socket + dual O-ring grooves + conical TPU packing seat entering from x_face
    going inward along `direction` (+1 or -1).
    """
    # Slip bore
    bore = (
        C.cyl(depth + 2.0, MAIN_SOCKET_R, n=56)
        .rotate([0, 90 * direction, 0])
        .translate([x_face - direction * 2.0, 0, DATUM_Z])
    )
    # Tapered front seat for TPU compression packing ring
    taper = (
        C.cyl(4.0, MAIN_SOCKET_R + 1.7, MAIN_SOCKET_R, n=56)
        .rotate([0, 90 * direction, 0])
        .translate([x_face - direction * 0.1, 0, DATUM_Z])
    )
    # Two internal O-ring grooves
    g1 = (
        C.cyl(ORING_W, ORING_R, n=56, center_z=True)
        .rotate([0, 90, 0])
        .translate([x_face + direction * 7.0, 0, DATUM_Z])
    )
    g2 = (
        C.cyl(ORING_W, ORING_R, n=56, center_z=True)
        .rotate([0, 90, 0])
        .translate([x_face + direction * 11.8, 0, DATUM_Z])
    )
    # 2x M3 gland flange bolt holes (self-tap 2.8 mm x 11 mm deep)
    bolts = (
        C.cyl(12.0, P.M3_TAP_D / 2.0, n=24)
        .rotate([0, 90 * direction, 0])
        .translate([x_face - direction * 0.5, GLAND_BOLT_OFFSET, DATUM_Z])
        + C.cyl(12.0, P.M3_TAP_D / 2.0, n=24)
        .rotate([0, 90 * direction, 0])
        .translate([x_face - direction * 0.5, -GLAND_BOLT_OFFSET, DATUM_Z])
    )
    # Bottom weep/tell-tale notch at socket rim so any O-ring weep drips visibly downward
    weep = C.box(4.5, 2.6, 5.0).translate([x_face + direction * 1.5, 0, DATUM_Z - MAIN_SOCKET_R - 4.0])
    return bore + taper + g1 + g2 + bolts + weep


def _add_chunky_flange_ears(body, x_face, direction):
    """Heavy industrial bolted flange collar at x_face for gland compression."""
    flange = C.chamfered_box(6.0, 30.0, 24.0, ch=2.0, center=(True, True, True)).translate(
        [x_face + direction * 3.0, 0, DATUM_Z]
    )
    return body + flange


def _add_mounting_base(body, length_x):
    """Flat base foot sitting at z=0 with 2x M4 mounting ears so block bolts dead-level to plate."""
    foot = C.chamfered_box(length_x - 8.0, BLOCK_W, DATUM_Z - BLOCK_H / 2.0 + 4.0, ch=1.5)
    ears = C.chamfered_box(22.0, 44.0, 5.5, ch=1.5)
    body = body + foot + ears
    for sy in (-16.5, 16.5):
        m4 = C.cyl(12.0, P.M4_CLEAR_D / 2.0, n=28).translate([0, sy, -1.0])
        body = body - m4
    return body


def _make_branch_barb_assembly():
    """Returns (outer_solid_with_oct_boss, inner_bore_cut) oriented along +Z starting at z=0."""
    oct_boss = C.oct_prism(5.0, 15.0)
    barb_s, blen = C.barbed_port_solid(collar_od=11.5, collar_h=2.5)
    outer = oct_boss + barb_s.translate([0, 0, 4.5])
    total_len = 4.5 + blen
    bore = C.cyl(total_len + 12.0, P.BARB_BORE_ID / 2.0, n=28).translate([0, 0, -10.0])
    return outer, bore


def build_junction_tee_straight():
    """Straight-through 12 mm main + 1x 90-deg chunky barbed 4 mm branch along +Y."""
    L = 52.0
    body = C.chamfered_box(L, BLOCK_W, BLOCK_H, ch=2.0, center=(True, True, True)).translate([0, 0, DATUM_Z])
    body = _add_chunky_flange_ears(body, -L / 2.0, +1)
    body = _add_chunky_flange_ears(body, +L / 2.0, -1)
    body = _add_mounting_base(body, L)

    # Add 90-deg chunky barbed port pointing along +Y (or +Z upward? +Y is in-plane on board, prints with slight chamfer or upright!)
    # Orienting branch along +Z makes the barb print 100% vertically with zero supports and razor-sharp barb teeth!
    # Wait: on the wall board, +Z is OUTWARD toward the viewer, and +Y is UP/DOWN in the board plane.
    # For printing support-free, a +Y branch can be printed with the block lying on its side? No, let's check:
    # A 4 mm barb along +Y has tiny 0.45 mm overhangs, OR if we put the branch along +Y and print with the
    # block standing on one flange face? No, both flange faces have sockets.
    # Actually, let's orient the Tee branch along +Y (in the board plane, pointing straight down/up toward the lungs/throat!)
    # and give it a subtle flat bottom chamfer? Even better: at 5.4 mm OD, a horizontal barb has only 0.45 mm barb step —
    # easily bridged, AND in HYDRAULICS.md we recommend printing with organic tree support under horizontal barbs or 45-deg tilt.
    barb_out, barb_bore = _make_branch_barb_assembly()
    # Rotate +Z -> +Y (rotate -90 around X)
    barb_out_y = barb_out.rotate([-90, 0, 0]).translate([0, BLOCK_W / 2.0 - 1.0, DATUM_Z])
    barb_bore_y = barb_bore.rotate([-90, 0, 0]).translate([0, BLOCK_W / 2.0 - 1.0, DATUM_Z])
    body = body + barb_out_y

    # Through bore + left/right sockets
    thru = C.cyl(L + 4.0, MAIN_THRU_R, n=48, center_z=True).rotate([0, 90, 0]).translate([0, 0, DATUM_Z])
    body = body - thru - _make_main_socket_cut(-L / 2.0, +1) - _make_main_socket_cut(+L / 2.0, -1) - barb_bore_y
    return body


def build_junction_tee_detour():
    """
    Series-Detour Junction Block (solves W2 parallel-starvation physics!):
    - Looks like a chunky industrial junction block on the 12 mm pipe highway.
    - Internal 5 mm solid septum blocks direct left->right main flow.
    - Left 12 mm socket diverts 100% of flow out through Port A (-X side barb, +Y).
    - Organ vessel loops back into Port B (+X side barb, +Y) and continues into Right 12 mm socket!
    """
    L = 62.0
    body = C.chamfered_box(L, BLOCK_W, BLOCK_H, ch=2.0, center=(True, True, True)).translate([0, 0, DATUM_Z])
    body = _add_chunky_flange_ears(body, -L / 2.0, +1)
    body = _add_chunky_flange_ears(body, +L / 2.0, -1)
    body = _add_mounting_base(body, L)

    # Twin side-by-side chunky barbed ports at x = -9 mm (OUT to organ) and x = +9 mm (IN from organ)
    barb_out, barb_bore = _make_branch_barb_assembly()
    for bx in (-9.5, 9.5):
        body = body + barb_out.rotate([-90, 0, 0]).translate([bx, BLOCK_W / 2.0 - 1.0, DATUM_Z])

    # Left chamber (from -L/2 to -2.5 mm) and Right chamber (from +2.5 mm to +L/2), leaving 5 mm solid septum!
    left_ch = C.cyl(L / 2.0 - 2.5 + 2.0, MAIN_THRU_R, n=48).rotate([0, 90, 0]).translate([-L / 2.0 - 2.0, 0, DATUM_Z])
    right_ch = C.cyl(L / 2.0 - 2.5 + 2.0, MAIN_THRU_R, n=48).rotate([0, -90, 0]).translate([L / 2.0 + 2.0, 0, DATUM_Z])

    body = body - left_ch - right_ch - _make_main_socket_cut(-L / 2.0, +1) - _make_main_socket_cut(+L / 2.0, -1)
    for bx in (-9.5, 9.5):
        body = body - barb_bore.rotate([-90, 0, 0]).translate([bx, BLOCK_W / 2.0 - 1.0, DATUM_Z])
    return body


def build_junction_cross():
    """Straight-through 12 mm main + 2x opposing 90-deg chunky barbed 4 mm ports (+Y and -Y)."""
    L = 52.0
    body = C.chamfered_box(L, BLOCK_W, BLOCK_H, ch=2.0, center=(True, True, True)).translate([0, 0, DATUM_Z])
    body = _add_chunky_flange_ears(body, -L / 2.0, +1)
    body = _add_chunky_flange_ears(body, +L / 2.0, -1)

    # Mounting foot along X (since +Y and -Y have barbs, put M4 mounting tabs at x = +/-18, y = +/-14? No, underside tabs along X!)
    foot = C.chamfered_box(L - 8.0, BLOCK_W, DATUM_Z - BLOCK_H / 2.0 + 4.0, ch=1.5)
    body = body + foot
    # Mounting ears extended along X outside the barbs? Put them at x = +/-14, y = +/-17? Clear of barbs (barbs are at x=0, radius 7.5 mm)
    for sx in (-16.0, 16.0):
        ear = C.chamfered_box(12.0, 38.0, 5.5, ch=1.5).translate([sx, 0, 0])
        body = body + ear
        for sy in (-14.5, 14.5):
            body = body - C.cyl(12.0, P.M4_CLEAR_D / 2.0, n=28).translate([sx, sy, -1.0])

    barb_out, barb_bore = _make_branch_barb_assembly()
    b_pos_y = barb_out.rotate([-90, 0, 0]).translate([0, BLOCK_W / 2.0 - 1.0, DATUM_Z])
    b_neg_y = barb_out.rotate([90, 0, 0]).translate([0, -BLOCK_W / 2.0 + 1.0, DATUM_Z])
    body = body + b_pos_y + b_neg_y

    thru = C.cyl(L + 4.0, MAIN_THRU_R, n=48, center_z=True).rotate([0, 90, 0]).translate([0, 0, DATUM_Z])
    body = body - thru - _make_main_socket_cut(-L / 2.0, +1) - _make_main_socket_cut(+L / 2.0, -1)
    body = body - barb_bore.rotate([-90, 0, 0]).translate([0, BLOCK_W / 2.0 - 1.0, DATUM_Z])
    body = body - barb_bore.rotate([90, 0, 0]).translate([0, -BLOCK_W / 2.0 + 1.0, DATUM_Z])
    return body


def build_junction_end_barb():
    """End-of-highway adapter: 12 mm rigid pipe socket -> axial chunky 4 mm barbed port."""
    L = 26.0
    body = C.chamfered_box(L, BLOCK_W, BLOCK_H, ch=2.0, center=(True, True, True)).translate([0, 0, DATUM_Z])
    body = _add_chunky_flange_ears(body, -L / 2.0, +1)
    body = _add_mounting_base(body, L)

    barb_out, barb_bore = _make_branch_barb_assembly()
    # Point barb along +X (rotate +90 around Y)
    body = body + barb_out.rotate([0, 90, 0]).translate([L / 2.0 - 1.0, 0, DATUM_Z])

    # Internal tapered transition from 10 mm main ID to 2.6 mm barb bore (smooth, prevents air pockets!)
    taper_bore = (
        C.cyl(8.0, MAIN_THRU_R, P.BARB_BORE_ID / 2.0, n=40)
        .rotate([0, 90, 0])
        .translate([2.0, 0, DATUM_Z])
    )
    body = body - _make_main_socket_cut(-L / 2.0, +1, depth=15.0) - taper_bore
    body = body - barb_bore.rotate([0, 90, 0]).translate([L / 2.0 - 1.0, 0, DATUM_Z])
    return body


def build_gland_collar():
    """2-bolt PETG compression gland collar that bolts onto any junction block 12 mm socket face."""
    flange = C.chamfered_box(6.0, 30.0, 22.0, ch=2.0, center=(True, True, True)).rotate([0, 90, 0])
    # Printed flat on Z=0: thickness 6 mm along Z, span 30 mm along Y, 22 mm along X
    flange = C.chamfered_box(22.0, 30.0, 6.0, ch=2.0)
    # Compression nose projecting 2.5 mm to push the conical TPU seal into the socket taper
    nose = C.cyl(2.8, MAIN_SOCKET_R + 1.45, n=56).translate([0, 0, 5.8])
    collar = flange + nose
    # Slip bore for 12 mm OD pipe
    bore = C.cyl(14.0, (P.MAIN_PIPE_OD + 0.45) / 2.0, n=56).translate([0, 0, -1.0])
    # 2x M3 bolt clearance holes at y = +/-GLAND_BOLT_OFFSET
    b1 = C.cyl(12.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, GLAND_BOLT_OFFSET, -1.0])
    b2 = C.cyl(12.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, -GLAND_BOLT_OFFSET, -1.0])
    return collar - bore - b1 - b2


def build_junction_tpu_seal():
    """Printed TPU 95A conical compression packing ring for 12 mm rigid pipe socket."""
    r_in = (P.MAIN_PIPE_OD - 0.15) / 2.0   # 5.925 mm (snug seal on 12 mm OD pipe)
    r_out_big = MAIN_SOCKET_R + 1.65       # 7.825 mm
    r_out_small = MAIN_SOCKET_R + 0.15     # 6.325 mm
    pts = [
        (r_in, 0.0),
        (r_out_big, 0.0),
        (r_out_big, 1.5),
        (r_out_small, 5.0),
        (r_in, 5.0),
    ]
    return C.revolve_profile(pts, n=56)


def get_parts():
    return [
        ("02_junction_tee_straight", build_junction_tee_straight(), "PETG"),
        ("02_junction_tee_detour", build_junction_tee_detour(), "PETG"),
        ("02_junction_cross", build_junction_cross(), "PETG"),
        ("02_junction_end_barb", build_junction_end_barb(), "PETG"),
        ("02_junction_gland_collar", build_gland_collar(), "PETG"),
        ("02_junction_tpu_seal", build_junction_tpu_seal(), "TPU 95A"),
    ]
