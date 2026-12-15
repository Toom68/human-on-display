"""
Deliverables 5 & 7: High-Point Fill/Bleed Port + Low-Point Drain Port + Baffled Header Reservoir
- Fill/Bleed Port (high point): inline 4 mm barbed tee + M16x2.0 threaded syringe-fill riser
  with bleed-relief vent slot (unscrew 1 turn to bleed air without removing cap).
- Drain Port (low point): inline 4 mm barbed tee + M14x2.0 capped drain boss housing an
  internal 4 mm drain-hose barb stub + tethered knurled cap.
- Header / Expansion Reservoir (Deliverable 7 decision: small ~42 mL baffled rear-cavity
  header reservoir, 76 x 54 x 25 mm — fits inside 30 mm rear cavity, traps micro-bubbles,
  buffers 3-6 months of silicone-wall evaporation, and reuses the M16x2.0 fill/bleed cap).
"""

import manifold3d as m3d
import params as P
import cad_lib as C

FILL_MAJOR_D = 16.0
FILL_PITCH = 2.0
DRAIN_MAJOR_D = 14.0
DRAIN_PITCH = 2.0


def build_fill_bleed_body():
    """High-point inline fill/bleed tee with M16x2.0 syringe-priming riser & bleed slot."""
    block_l = 24.0
    block_w = 22.0
    block_h = 16.0
    port_z = 8.0
    riser_h = 12.0

    body = C.chamfered_box(block_l, block_w, block_h, ch=2.0)
    # 2x M3 mounting ears along +/-Y
    ears = C.chamfered_box(16.0, 38.0, 4.5, ch=1.5)
    body = body + ears
    for sy in (-14.5, 14.5):
        body = body - C.cyl(10.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, sy, -1.0])

    # Vertical M16x2.0 threaded riser
    riser = C.printable_thread(FILL_MAJOR_D, FILL_PITCH, riser_h, internal=False).translate([0, 0, block_h - 0.5])
    body = body + riser

    # Inline 4 mm barbed ports along -X and +X
    oct_b = C.oct_prism(3.5, 13.0)
    barb_s, blen = C.barbed_port_solid(collar_od=10.5, collar_h=2.0)
    p_out = oct_b + barb_s.translate([0, 0, 3.0])
    tot_p = 3.0 + blen

    body = body + p_out.rotate([0, 90, 0]).translate([block_l / 2.0 - 1.0, 0, port_z])
    body = body + p_out.rotate([0, -90, 0]).translate([-block_l / 2.0 + 1.0, 0, port_z])

    # Internal through-bore (-X to +X)
    thru = C.cyl(block_l + 2.0 * tot_p + 4.0, P.BARB_BORE_ID / 2.0, n=28, center_z=True).rotate([0, 90, 0]).translate(
        [0, 0, port_z]
    )
    # Vertical syringe-compatible funnel bore (6.2 mm ID at top tapering to 3.2 mm at tee junction)
    vert_lower = C.cyl(block_h - port_z + 2.0, 2.0, 3.1, n=32).translate([0, 0, port_z])
    vert_upper = C.cyl(riser_h + 2.0, 3.1, 3.3, n=32).translate([0, 0, block_h - 0.5])

    # Bleed-relief vent slot cut 1.6 mm wide x 1.2 mm deep down the outer thread flank
    # (stops 2.5 mm above flange so it seals when cap is tight, vents air when unscrewed 1 turn!)
    bleed_slot = C.box(1.8, 3.5, riser_h - 1.5).translate([0, FILL_MAJOR_D / 2.0 - 0.5, block_h + 2.0])

    return body - thru - vert_lower - vert_upper - bleed_slot


def build_fill_bleed_cap():
    """Knurled M16x2.0 internal-threaded cap (fits BOTH fill/bleed port AND header reservoir)."""
    cap_h = 13.5
    outer_r = 11.2
    cap = C.knurled_cylinder(cap_h, outer_r, n_knurls=22, knurl_depth=0.7, chamfer=0.9)
    # Internal M16x2.0 thread starting 3.0 mm from closed top face (leaves 3.0 mm solid top + gasket seat)
    th = C.printable_thread(
        FILL_MAJOR_D, FILL_PITCH, cap_h - 1.5, internal=True, clearance=P.THREAD_CLEARANCE
    ).translate([0, 0, 3.0])
    # Flat gasket pocket at bottom of bore (z=3.0..5.2 mm, dia 14.0 mm)
    seat = C.cyl(2.4, 7.0, n=40).translate([0, 0, 2.8])
    return cap - th - seat


def build_fill_bleed_gasket_tpu():
    """Printed TPU 95A sealing disc for M16x2.0 fill/bleed & reservoir cap."""
    return C.cyl(2.0, 6.8, n=48)


def build_drain_body():
    """Low-point inline drain tee with M14x2.0 threaded boss & internal 4 mm drain-hose barb."""
    block_l = 24.0
    block_w = 20.0
    block_h = 15.0
    port_z = 7.5
    boss_h = 13.0

    body = C.chamfered_box(block_l, block_w, block_h, ch=2.0)
    ears = C.chamfered_box(16.0, 36.0, 4.5, ch=1.5)
    body = body + ears
    for sy in (-13.5, 13.5):
        body = body - C.cyl(10.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, sy, -1.0])

    # Threaded M14x2.0 outer shroud protecting an internal 4 mm drain-hose barb stub!
    boss = C.printable_thread(DRAIN_MAJOR_D, DRAIN_PITCH, boss_h, internal=False).translate([0, 0, block_h - 0.5])
    # Add short 2-tier drain barb rising cleanly from z=block_h to block_h + 9.5 mm
    drain_barb, _ = C.barbed_port_solid(n_barbs=2, jubilee_len=2.5, collar_od=7.0, collar_h=1.0)
    drain_barb = drain_barb.translate([0, 0, block_h - 1.0])

    # Inline 4 mm barbed ports along -X and +X
    oct_b = C.oct_prism(3.5, 12.5)
    barb_s, blen = C.barbed_port_solid(collar_od=10.0, collar_h=2.0)
    p_out = oct_b + barb_s.translate([0, 0, 3.0])
    tot_p = 3.0 + blen

    body = body + boss
    body = body + p_out.rotate([0, 90, 0]).translate([block_l / 2.0 - 1.0, 0, port_z])
    body = body + p_out.rotate([0, -90, 0]).translate([-block_l / 2.0 + 1.0, 0, port_z])

    # Annular recess inside M14 boss so a 4 mm ID / 6 mm OD drain hose slips onto the inner barb!
    annulus = C.cyl(boss_h, 4.4, n=40).translate([0, 0, block_h + 1.0])
    body = (body - annulus) + drain_barb

    # Internal fluid passages
    thru = C.cyl(block_l + 2.0 * tot_p + 4.0, P.BARB_BORE_ID / 2.0, n=28, center_z=True).rotate([0, 90, 0]).translate(
        [0, 0, port_z]
    )
    drain_bore = C.cyl(boss_h + 10.0, P.BARB_BORE_ID / 2.0, n=28).translate([0, 0, port_z])
    return body - thru - drain_bore


def build_drain_cap():
    """Knurled M14x2.0 drain cap with side tether-cord lug so cap is never dropped behind board."""
    cap_h = 15.0
    outer_r = 10.2
    cap = C.knurled_cylinder(cap_h, outer_r, n_knurls=20, knurl_depth=0.7, chamfer=0.9)
    # Side tether lug with 3.5 mm cord hole
    lug = C.chamfered_box(7.0, 7.0, 4.5, ch=1.0).translate([outer_r + 2.5, 0, 0.5])
    lug_hole = C.cyl(8.0, 1.8, n=20).translate([outer_r + 3.5, 0, -1.0])
    cap = (cap + lug) - lug_hole

    th = C.printable_thread(
        DRAIN_MAJOR_D, DRAIN_PITCH, cap_h - 1.5, internal=True, clearance=P.THREAD_CLEARANCE
    ).translate([0, 0, 3.0])
    return cap - th


def build_drain_gasket_tpu():
    """Printed TPU 95A sealing disc for M14x2.0 drain cap."""
    return C.cyl(2.0, 5.8, n=44)


# --- Deliverable 7: Rear-Cavity Baffled Header / Expansion Reservoir (~42 mL) ---
RES_W = 76.0   # X width (horizontal on board)
RES_H = 54.0   # Y height (vertical on board; +Y is UP!)
RES_D = 22.0   # Z depth of body (+ 4.5 mm lid + 1.8 mm gasket = 28.3 mm total <= 30 mm rear cavity!)
RES_WALL = 3.2
RES_BOLT_XS = (-33.0, 0.0, 33.0)
RES_BOLT_YS = (-22.0, 22.0)


def build_reservoir_body():
    """
    42 mL baffled header/expansion reservoir (fits inside 30 mm rear cavity!).
    Print flat on its back (Z=0 is rear wall, Z=22 mm is bolted lid flange).
    When mounted vertically on the rear of the MDF board:
      - +Y is UP (top M16x2.0 fill/bleed port)
      - Inlet barb at upper-left (-X, +Y) enters de-aerator chamber
      - Internal vertical baffle forces fluid down while bubbles rise to top headspace
      - Outlet barb at lower-right (+X, -Y) exits bubble-free to pump suction!
    """
    body = C.chamfered_box(RES_W, RES_H, RES_D, ch=3.0)

    # 2x M4 rear-board mounting ears on left/right sides
    for sx in (-RES_W / 2.0 - 6.0, RES_W / 2.0 + 6.0):
        ear = C.chamfered_box(14.0, 22.0, 5.0, ch=2.0).translate([sx, 0, 0.0])
        body = body + ear

    # Top M16x2.0 fill/bleed port along +Y (centred at x=0, z=RES_D/2)
    fill_neck = (
        C.printable_thread(FILL_MAJOR_D, FILL_PITCH, 10.5, internal=False)
        .rotate([-90, 0, 0])
        .translate([0, RES_H / 2.0 - 0.5, RES_D / 2.0])
    )
    body = body + fill_neck

    # Inlet (-X, upper y=+11 mm) and Outlet (+X, lower y=-12 mm) 4 mm chunky barbed ports
    barb_s, blen = C.barbed_port_solid(collar_od=10.5, collar_h=2.0)
    inlet_p = barb_s.rotate([0, -90, 0]).translate([-RES_W / 2.0 + 1.0, 11.0, RES_D / 2.0])
    outlet_p = barb_s.rotate([0, 90, 0]).translate([RES_W / 2.0 - 1.0, -12.0, RES_D / 2.0])
    body = body + inlet_p + outlet_p

    # Carve internal reservoir cavity (62 x 40 x 18.8 mm ~= 46 mL gross, ~42 mL net after baffle)
    cav_w = RES_W - 2.0 * 7.0   # 62 mm (leaves 7 mm thick bolt-flange rim)
    cav_h = RES_H - 2.0 * 7.0   # 40 mm
    cavity = C.chamfered_box(cav_w, cav_h, RES_D, ch=2.0).translate([0, 0, RES_WALL])
    body = body - cavity

    # Add internal vertical de-aerator baffle at x = -4 mm (starts from top wall down to 10 mm above bottom
    # so bubbles stay trapped in upper headspace while fluid passes underneath to lower-right outlet!)
    baffle = C.box(3.0, cav_h - 10.0, RES_D - RES_WALL - 0.5).translate([-4.0, 5.0, RES_WALL - 0.2])
    body = body + baffle

    # Raised 0.5 mm perimeter sealing rib on lid mating face (z = RES_D)
    rib_out = C.chamfered_box(cav_w + 4.0, cav_h + 4.0, 0.7, ch=2.5).translate([0, 0, RES_D - 0.1])
    rib_in = C.chamfered_box(cav_w + 2.0, cav_h + 2.0, 1.2, ch=2.0).translate([0, 0, RES_D - 0.3])
    body = body + (rib_out - rib_in)

    # Subtract fluid passages (fill neck bore, inlet bore, outlet bore)
    fill_bore = C.cyl(22.0, 3.8, n=32).rotate([-90, 0, 0]).translate([0, RES_H / 2.0 - 9.0, RES_D / 2.0])
    in_bore = C.cyl(blen + 12.0, P.BARB_BORE_ID / 2.0, n=28).rotate([0, -90, 0]).translate(
        [-RES_W / 2.0 + 9.0, 11.0, RES_D / 2.0]
    )
    out_bore = C.cyl(blen + 12.0, P.BARB_BORE_ID / 2.0, n=28).rotate([0, 90, 0]).translate(
        [RES_W / 2.0 - 9.0, -12.0, RES_D / 2.0]
    )
    body = body - fill_bore - in_bore - out_bore

    # 6x M3 self-tap holes around lid flange + 2x M4 mounting ear holes
    for bx in RES_BOLT_XS:
        for by in RES_BOLT_YS:
            body = body - C.cyl(12.0, P.M3_TAP_D / 2.0, n=24).translate([bx, by, RES_D - 11.0])
    for sx in (-RES_W / 2.0 - 7.5, RES_W / 2.0 + 7.5):
        body = body - C.cyl(10.0, P.M4_CLEAR_D / 2.0, n=28).translate([sx, 0, -1.0])

    return body


def build_reservoir_lid():
    """Bolted PETG cover plate for header reservoir (4.5 mm thick, 6x M3 bolts)."""
    lid = C.chamfered_box(RES_W, RES_H, 4.5, ch=3.0)
    for bx in RES_BOLT_XS:
        for by in RES_BOLT_YS:
            lid = lid - C.cyl(8.0, P.M3_CLEAR_D / 2.0, n=24).translate([bx, by, -1.0])
    return lid


def build_reservoir_gasket_tpu():
    """Printed TPU 95A full-perimeter face gasket for header reservoir (2.0 mm thick)."""
    outer = C.chamfered_box(RES_W, RES_H, 2.0, ch=3.0)
    cav_w = RES_W - 2.0 * 7.0
    cav_h = RES_H - 2.0 * 7.0
    inner = C.chamfered_box(cav_w, cav_h, 4.0, ch=2.0).translate([0, 0, -1.0])
    g = outer - inner
    for bx in RES_BOLT_XS:
        for by in RES_BOLT_YS:
            g = g - C.cyl(6.0, P.M3_CLEAR_D / 2.0, n=24).translate([bx, by, -1.0])
    return g


def get_parts():
    return [
        ("05_fill_bleed_body", build_fill_bleed_body(), "PETG"),
        ("05_fill_bleed_cap", build_fill_bleed_cap(), "PETG"),
        ("05_fill_bleed_gasket_tpu", build_fill_bleed_gasket_tpu(), "TPU 95A"),
        ("05_drain_body", build_drain_body(), "PETG"),
        ("05_drain_cap", build_drain_cap(), "PETG"),
        ("05_drain_gasket_tpu", build_drain_gasket_tpu(), "TPU 95A"),
        ("05_reservoir_body", build_reservoir_body(), "PETG (clear)"),
        ("05_reservoir_lid", build_reservoir_lid(), "PETG (clear)"),
        ("05_reservoir_gasket_tpu", build_reservoir_gasket_tpu(), "TPU 95A"),
    ]
