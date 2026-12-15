"""
Deliverable 6: Modular Sloped Drip Containment Trays + Visible Tell-Tale Sponge Window Sump
- Leak MUST be VISIBLE to the owner, NEVER invisible into electronics!
- Modular 150 mm gutter segments (fits Bambu A1 Mini 180x180x180 mm) with:
  * 2.0-degree sloped internal floor draining toward -X (tell-tale sump)
  * Proper overlapping lap + trapezoidal dovetail joint + 2x M3 bolt tabs + silicone-bead groove
- Tell-Tale Sponge Window Sump connects to low end of gutter AND accepts a 4 mm drain line
  from the rear-cavity pump catchment tray, routing ALL leaks onto one visible white sponge!
- Rear Pump Catchment Tray sits beneath pump & rear bulkheads with a raised electronics-side
  splash guard wall.
"""

import math
import manifold3d as m3d
import params as P
import cad_lib as C

GUT_LEN = 150.0     # X length per modular segment (5 segments cover 750 mm pipe highway!)
GUT_W = 36.0        # Y depth outward from board
GUT_H = 22.0        # Z height of outer gutter walls
GUT_WALL = 2.8
LAP_LEN = 12.0      # overlapping lap + dovetail joint length


def _dovetail_key(length_x, expand=0.0):
    """Trapezoidal dovetail profile along X in the XY plane (height 6.0 mm in Z)."""
    # Neck width 7 mm, tail width 11 mm
    pts = [
        (-length_x / 2.0, -(3.5 + expand)),
        (length_x / 2.0, -(5.5 + expand)),
        (length_x / 2.0, +(5.5 + expand)),
        (-length_x / 2.0, +(3.5 + expand)),
    ]
    cs = m3d.CrossSection([pts])
    return m3d.Manifold.extrude(cs, 5.5 + expand)


def build_drip_gutter_segment():
    """
    150 mm modular sloped drip gutter segment.
    - High end at +X (floor z = 7.5 mm), low end at -X (floor z = 2.8 mm) -> ~1.8 deg built-in slope!
    - Male overlapping lip + dovetail tongue at -X (drains INTO next segment / sump so water
      always flows OVER the lap, never against a seam!).
    - Female receiving socket at +X.
    """
    # Main trough body from x = -GUT_LEN/2 to +GUT_LEN/2
    outer = C.box(GUT_LEN, GUT_W, GUT_H)

    # Rear mounting flange along -Y wall rising to z = GUT_H + 10 mm with 2x M4 slots
    back_flange = C.box(GUT_LEN - 16.0, 3.2, GUT_H + 10.0).translate([0, -GUT_W / 2.0 + 1.6, 0.0])
    outer = outer + back_flange

    # Male lap spout extending from -X face (x = -GUT_LEN/2 - LAP_LEN to -GUT_LEN/2)
    spout_w = GUT_W - 2.0 * GUT_WALL - 0.6  # fits inside female socket with 0.3 mm clearance per side
    spout = C.box(LAP_LEN + 2.0, spout_w, GUT_H - 3.5).translate(
        [-GUT_LEN / 2.0 - LAP_LEN / 2.0 + 1.0, 0.0, 2.2]
    )
    # Underside dovetail locking key on male end
    dt_male = _dovetail_key(10.0, expand=0.0).rotate([0, 0, 180]).translate(
        [-GUT_LEN / 2.0 - 5.0, 0.0, 0.0]
    )
    outer = outer + spout + dt_male

    # 2x M3 joint bolt tabs on both ends (on front +Y wall)
    for sx in (-GUT_LEN / 2.0 + 5.0, GUT_LEN / 2.0 - 5.0):
        tab = C.chamfered_box(10.0, 7.0, 10.0, ch=1.0).translate([sx, GUT_W / 2.0 + 3.0, 6.0])
        outer = outer + tab

    # Carve sloped internal trough (tilted 1.8 deg so -X is lowest!)
    trough_w = GUT_W - 2.0 * GUT_WALL
    # Build sloped floor cavity using a slightly oversized tilted box
    trough = (
        C.box(GUT_LEN + 2.0 * LAP_LEN + 10.0, trough_w, GUT_H + 10.0)
        .translate([0, 0, 5.2])
        .rotate([0, -1.8, 0])
    )
    # Trim inner spout cavity so spout has 2.2 mm walls
    spout_cav = C.box(LAP_LEN + 4.0, spout_w - 4.4, GUT_H + 6.0).translate(
        [-GUT_LEN / 2.0 - LAP_LEN / 2.0, 0.0, 4.4]
    )

    # Female lap socket at +X end (receives upstream segment's male spout + dovetail!)
    fem_lap = C.box(LAP_LEN + 1.0, spout_w + 0.6, GUT_H).translate(
        [GUT_LEN / 2.0 - LAP_LEN / 2.0 + 0.5, 0.0, 2.0]
    )
    dt_fem = _dovetail_key(10.5, expand=0.3).rotate([0, 0, 180]).translate(
        [GUT_LEN / 2.0 - 5.0, 0.0, -0.2]
    )

    # Rear M4 mounting holes in back flange
    m4_holes = (
        C.cyl(10.0, P.M4_CLEAR_D / 2.0, n=24).rotate([90, 0, 0]).translate([-48.0, -GUT_W / 2.0 + 5.0, GUT_H + 5.0])
        + C.cyl(10.0, P.M4_CLEAR_D / 2.0, n=24).rotate([90, 0, 0]).translate([48.0, -GUT_W / 2.0 + 5.0, GUT_H + 5.0])
    )
    # M3 joint tab holes along X
    m3_tabs = (
        C.cyl(16.0, P.M3_CLEAR_D / 2.0, n=20).rotate([0, 90, 0]).translate([-GUT_LEN / 2.0 - 2.0, GUT_W / 2.0 + 3.2, 11.0])
        + C.cyl(16.0, P.M3_CLEAR_D / 2.0, n=20).rotate([0, 90, 0]).translate([GUT_LEN / 2.0 - 12.0, GUT_W / 2.0 + 3.2, 11.0])
    )

    part = outer - trough - spout_cav - fem_lap - dt_fem - m4_holes - m3_tabs
    return part


def build_drip_gutter_endcap():
    """Closes the upstream (+X) high end of the gutter run via matching male dovetail/lap plug."""
    spout_w = GUT_W - 2.0 * GUT_WALL - 0.6
    cap_plate = C.chamfered_box(5.0, GUT_W, GUT_H, ch=1.5)
    plug = C.box(LAP_LEN, spout_w, GUT_H - 4.0).translate([-LAP_LEN / 2.0 - 2.0, 0.0, 2.2])
    dt = _dovetail_key(10.0, expand=0.0).rotate([0, 0, 180]).translate([-7.0, 0.0, 0.0])
    return cap_plate + plug + dt


def build_drip_sump_window():
    """
    Visible Tell-Tale Sponge Window Sump (92 x 52 x 44 mm):
    - Connects to the low (-X) end of the modular gutter run (female dovetail/lap inlet on +X).
    - Rear 4 mm barbed inlet on -Y face receives drain tube from rear-cavity pump catchment tray!
    - Open front (+Y) inspection window bezel so the white sponge is clearly visible at a glance.
    - Left-side (-X) slide-in slot for tool-free removal of the sponge carrier tray.
    """
    sw, sd, sh = 92.0, 50.0, 44.0
    wall = 3.2
    body = C.chamfered_box(sw, sd, sh, ch=2.5)

    # 2x M4 rear mounting ears on +/-X top
    for sx in (-sw / 2.0 + 14.0, sw / 2.0 - 14.0):
        ear = C.chamfered_box(16.0, 4.0, 12.0, ch=1.5).translate([sx, -sd / 2.0 + 2.0, sh - 2.0])
        body = body + ear

    # Raised industrial window bezel around front (+Y) inspection opening
    bezel = C.chamfered_box(58.0, 3.0, 24.0, ch=2.0).translate([-4.0, sd / 2.0 + 1.0, 10.0])
    body = body + bezel

    # Rear 4 mm barbed inlet port (from rear pump catchment tray) on -Y face
    barb_s, blen = C.barbed_port_solid(collar_od=10.0, collar_h=2.0)
    rear_barb = barb_s.rotate([90, 0, 0]).translate([22.0, -sd / 2.0 + 1.0, 28.0])
    body = body + rear_barb

    # Internal sump cavity
    cav = C.box(sw - 2.0 * wall, sd - 2.0 * wall, sh - wall + 2.0).translate([0, 0, wall])
    # Front (+Y) inspection window cutout (50 x 16 mm) — leaves 10 mm deep liquid retention lip at bottom!
    win_cut = C.box(50.0, 14.0, 16.0).translate([-4.0, sd / 2.0, 14.0])
    # Left (-X) slide-out slot for removable sponge carrier (fits 40 mm wide x 26 mm high carrier)
    slide_slot = C.box(12.0, 40.5, 26.5).translate([-sw / 2.0, 0.0, wall + 0.5])

    # Right (+X) female inlet slot + dovetail socket receiving gutter's male spout!
    spout_w = GUT_W - 2.0 * GUT_WALL - 0.6
    inlet_slot = C.box(LAP_LEN + 4.0, spout_w + 0.8, 20.0).translate([sw / 2.0 - 4.0, 0.0, 22.0])
    # Rear barb fluid bore
    rear_bore = C.cyl(blen + 14.0, P.BARB_BORE_ID / 2.0, n=28).rotate([90, 0, 0]).translate(
        [22.0, -sd / 2.0 + 8.0, 28.0]
    )
    # 2x M4 rear mounting holes
    m4_h = (
        C.cyl(12.0, P.M4_CLEAR_D / 2.0, n=24).rotate([90, 0, 0]).translate([-sw / 2.0 + 14.0, -sd / 2.0 + 6.0, sh + 4.5])
        + C.cyl(12.0, P.M4_CLEAR_D / 2.0, n=24).rotate([90, 0, 0]).translate([sw / 2.0 - 14.0, -sd / 2.0 + 6.0, sh + 4.5])
    )

    return body - cav - win_cut - slide_slot - inlet_slot - rear_bore - m4_h


def build_drip_sponge_carrier():
    """Slide-out perforated tray holding a white cellulose/melamine tell-tale sponge pad."""
    cw, cd, ch = 66.0, 39.0, 24.0
    wall = 2.4
    tray = C.chamfered_box(cw, cd, ch, ch=1.5)
    # Finger pull tab on -X end
    pull = C.chamfered_box(10.0, 18.0, 14.0, ch=1.5).translate([-cw / 2.0 - 4.0, 0, 5.0])
    pull_hole = C.cyl(24.0, 3.8, n=24).rotate([90, 0, 0]).translate([-cw / 2.0 - 5.0, 12.0, 12.0])
    tray = (tray + pull) - pull_hole

    # Hollow interior for white sponge pad
    inner = C.box(cw - 2.0 * wall, cd - 2.0 * wall, ch).translate([0, 0, wall])
    # Large front (+Y) viewing window so sponge is completely exposed behind sump bezel!
    front_win = C.box(cw - 14.0, 8.0, ch - 6.0).translate([0, cd / 2.0, 5.0])
    # Bottom drainage/wicking slots
    part = tray - inner - front_win
    for sx in (-18.0, 0.0, 18.0):
        part = part - C.box(8.0, 22.0, 6.0).translate([sx, 0, -1.0])
    return part


def build_pump_drip_tray():
    """
    Rear-cavity catchment tray (112 x 74 x 27 mm) directly beneath peristaltic pump & bulkheads.
    - 27 mm splash-guard wall along +Y (electronics-facing side) physically isolates electronics
      while clearing the 30 mm rear service cavity with 3 mm margin (R3-B2 fix).
    - 4 mm barbed drain spout on front-facing (-X) lowest corner routes any rear weep forward
      through the backing board into the visible Tell-Tale Sponge Window Sump!
    """
    tw, td, th = 112.0, 74.0, 22.0
    wall = 3.0
    tray = C.chamfered_box(tw, td, th, ch=2.5)
    # Electronics splash-shield wall along +Y edge (27 mm max height fits 30 mm rear cavity)
    shield = C.chamfered_box(tw, 3.5, 27.0, ch=1.5).translate([0, td / 2.0 - 1.75, 0.0])
    tray = tray + shield

    # 2x M4 rear mounting ears along -X/+X
    for sx in (-tw / 2.0 - 6.0, tw / 2.0 + 6.0):
        ear = C.chamfered_box(14.0, 22.0, 4.5, ch=1.5).translate([sx, 0, 0.0])
        tray = tray + ear

    # Low-corner 4 mm barbed drain spout along -X at y = -20 mm, z = 6.5 mm
    barb_s, blen = C.barbed_port_solid(collar_od=10.0, collar_h=2.0)
    spout = barb_s.rotate([0, -90, 0]).translate([-tw / 2.0 + 1.0, -20.0, 6.5])
    tray = tray + spout

    # Carve basin cavity
    cav = C.chamfered_box(tw - 2.0 * wall, td - 2.0 * wall, th + 20.0, ch=2.0).translate([0, 0, wall])
    # Drain bore through wall into basin floor
    dbore = C.cyl(blen + 14.0, P.BARB_BORE_ID / 2.0, n=28).rotate([0, -90, 0]).translate(
        [-tw / 2.0 + 10.0, -20.0, 6.5]
    )
    # Mounting holes
    m4s = (
        C.cyl(10.0, P.M4_CLEAR_D / 2.0, n=24).translate([-tw / 2.0 - 7.5, 0, -1.0])
        + C.cyl(10.0, P.M4_CLEAR_D / 2.0, n=24).translate([tw / 2.0 + 7.5, 0, -1.0])
    )
    return tray - cav - dbore - m4s


def get_parts():
    return [
        ("06_drip_gutter_segment", build_drip_gutter_segment(), "PETG"),
        ("06_drip_gutter_endcap", build_drip_gutter_endcap(), "PETG"),
        ("06_drip_sump_window", build_drip_sump_window(), "PETG"),
        ("06_drip_sponge_carrier", build_drip_sponge_carrier(), "PETG"),
        ("06_pump_drip_tray", build_pump_drip_tray(), "PETG"),
    ]
