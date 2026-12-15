"""
Deliverable 3: Throat Artery Diaphragm Shutoff Valve (5 printable parts)
- Two-part bolted bonnet + body sandwiching a printed TPU 95A diaphragm/seat gasket.
- Zero dynamic stem-seal leak path: liquid never contacts the threaded spindle!
- Functional shutoff: screwing the 8-spoke industrial handwheel down presses the TPU
  diaphragm onto an internal raised weir/seat, holding <0.3 bar dead-tight.
- Note per W2 §1.1: Mount ONLY on the dead-end throat artery branch (never inline in
  the main series loop downstream of the positive-displacement peristaltic pump).
"""

import math
import manifold3d as m3d
import params as P
import cad_lib as C

BODY_SQ = 30.0          # 30x30 mm bolted square flange body
BODY_H = 17.0           # body height up to diaphragm flange plane
BOLT_XY = 11.2          # 4x M3 bonnet bolts at (+/-11.2, +/-11.2)
CHAMBER_R = 7.5         # circular diaphragm chamber radius
PORT_Z = 8.5            # inlet/outlet barb centreline height
STEM_MAJOR_D = 10.0     # M10x1.75 coarse printable stem thread
STEM_PITCH = 1.75


def build_valve_body():
    # Main chamfered square valve body
    body = C.chamfered_box(BODY_SQ, BODY_SQ, BODY_H, ch=2.5)

    # Bottom mounting ears along +/-Y (2x M3)
    ears = C.chamfered_box(16.0, 44.0, 4.5, ch=1.5)
    body = body + ears
    for sy in (-17.5, 17.5):
        body = body - C.cyl(10.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, sy, -1.0])

    # Raised 0.6 mm circular sealing bead around chamber rim to bite into TPU diaphragm
    bead = C.torus(CHAMBER_R + 1.4, 0.55, n_major=48, n_minor=16).translate([0, 0, BODY_H])
    body = body + bead

    # Chunky inlet (-X) and outlet (+X) barbed ports with octagonal collars & jubilee lands
    oct_b = C.oct_prism(4.0, 13.5)
    barb_s, blen = C.barbed_port_solid(collar_od=10.5, collar_h=2.0)
    port_outer = oct_b + barb_s.translate([0, 0, 3.5])
    total_plen = 3.5 + blen

    body = body + port_outer.rotate([0, 90, 0]).translate([BODY_SQ / 2.0 - 1.0, 0, PORT_Z])
    body = body + port_outer.rotate([0, -90, 0]).translate([-BODY_SQ / 2.0 + 1.0, 0, PORT_Z])

    # Carve top diaphragm chamber (from z = PORT_Z + 1.0 to BODY_H + 1.0)
    chamber = C.cyl(BODY_H - PORT_Z + 2.0, CHAMBER_R, n=48).translate([0, 0, PORT_Z + 1.0])
    body = body - chamber

    # Add back the raised central shutoff weir/seat across Y (x in [-1.8, +1.8], top at z = BODY_H - 1.6)
    # When TPU diaphragm is unpressed, fluid flows over the 1.6 mm gap; when stem presses down,
    # the diaphragm seals dead-tight across the weir crest!
    weir = C.box(3.6, CHAMBER_R * 2.0 + 1.0, BODY_H - 1.6 - PORT_Z + 2.0).translate([0, 0, PORT_Z - 1.0])
    # Smooth rounded crest on top of weir so it seals without cutting TPU
    weir_crest = C.cyl(CHAMBER_R * 2.0 + 1.0, 1.8, n=28, center_z=True).rotate([90, 0, 0]).translate(
        [0, 0, BODY_H - 1.6]
    )
    weir_trimmed = (weir + weir_crest) ^ C.cyl(BODY_H + 2.0, CHAMBER_R + 0.5, n=48)
    body = body + weir_trimmed

    # Inlet & outlet horizontal bores stopping on their respective sides of the weir,
    # plus vertical riser ports up into the left (-X) and right (+X) halves of the chamber!
    bore_l = C.cyl(total_plen + 14.0, P.BARB_BORE_ID / 2.0, n=28).rotate([0, -90, 0]).translate([-4.0, 0, PORT_Z])
    bore_r = C.cyl(total_plen + 14.0, P.BARB_BORE_ID / 2.0, n=28).rotate([0, 90, 0]).translate([4.0, 0, PORT_Z])
    riser_l = C.cyl(BODY_H - PORT_Z + 1.0, 2.0, n=24).translate([-4.5, 0, PORT_Z])
    riser_r = C.cyl(BODY_H - PORT_Z + 1.0, 2.0, n=24).translate([4.5, 0, PORT_Z])
    body = body - bore_l - bore_r - riser_l - riser_r

    # 4x M3 bonnet bolt holes (self-tap 2.8 mm x 12 mm deep from top flange)
    for sx in (-BOLT_XY, BOLT_XY):
        for sy in (-BOLT_XY, BOLT_XY):
            bh = C.cyl(13.0, P.M3_TAP_D / 2.0, n=24).translate([sx, sy, BODY_H - 12.0])
            body = body - bh

    return body


def build_valve_diaphragm_tpu():
    """Printed TPU 95A combined perimeter gasket + flexible central shutoff diaphragm."""
    # Perimeter gasket flange (1.8 mm thick)
    flange = C.chamfered_box(BODY_SQ, BODY_SQ, 1.8, ch=2.5)
    # Recessed thinner flexible membrane zone (1.0 mm thick inside radius 7.5 mm)
    mem_cut = C.cyl(2.0, CHAMBER_R - 0.5, n=48).translate([0, 0, 1.0])
    # Central thickened sealing pad (2.6 mm thick total, projects 0.8 mm down toward weir)
    pad = C.cyl(2.6, 4.2, n=36).translate([0, 0, -0.4])
    part = (flange - mem_cut) + pad

    # 4x M3 bolt clearance holes
    for sx in (-BOLT_XY, BOLT_XY):
        for sy in (-BOLT_XY, BOLT_XY):
            part = part - C.cyl(6.0, P.M3_CLEAR_D / 2.0, n=24).translate([sx, sy, -1.5])
    return part


def build_valve_bonnet():
    """Bolted upper bonnet with chunky octagonal turret & internal M10x1.75 stem thread."""
    flange_h = 5.5
    turret_h = 13.0
    total_h = flange_h + turret_h

    flange = C.chamfered_box(BODY_SQ, BODY_SQ, flange_h, ch=2.5)
    turret = C.oct_prism(turret_h, 17.0).translate([0, 0, flange_h - 0.5])
    bonnet = flange + turret

    # Underside relief recess for stem compressor foot
    foot_recess = C.cyl(3.2, 6.2, n=40).translate([0, 0, -0.2])
    # Internal M10x1.75 coarse printable thread all the way through turret
    thread_cut = C.printable_thread(
        STEM_MAJOR_D, STEM_PITCH, total_h + 2.0, internal=True, clearance=P.THREAD_CLEARANCE
    ).translate([0, 0, -0.5])
    bonnet = bonnet - foot_recess - thread_cut

    # 4x M3 clearance holes
    for sx in (-BOLT_XY, BOLT_XY):
        for sy in (-BOLT_XY, BOLT_XY):
            bonnet = bonnet - C.cyl(flange_h + 4.0, P.M3_CLEAR_D / 2.0, n=24).translate([sx, sy, -1.0])

    return bonnet


def build_valve_stem():
    """Threaded M10x1.75 rising-stem plunger with rounded diaphragm foot & 5 mm square wheel tang."""
    foot_h = 2.6
    thread_len = 16.0
    tang_h = 6.5

    # Smooth wide foot that presses TPU diaphragm cleanly onto weir without puncturing
    foot = C.cyl(foot_h, 5.6, 5.2, n=40)
    thread = C.printable_thread(STEM_MAJOR_D, STEM_PITCH, thread_len, internal=False).translate([0, 0, foot_h - 0.3])
    # Neck shoulder + 5x5 mm square drive tang for handwheel
    neck = C.cyl(2.0, 4.2, n=32).translate([0, 0, foot_h + thread_len - 0.5])
    tang = C.box(5.0, 5.0, tang_h).translate([0, 0, foot_h + thread_len + 1.2])

    stem = foot + thread + neck + tang
    # Central M3 self-tap hole in top of tang to retain handwheel
    ret_hole = C.cyl(8.0, P.M3_TAP_D / 2.0, n=24).translate([0, 0, foot_h + thread_len + tang_h - 6.0])
    return stem - ret_hole


def build_valve_handwheel():
    """Iconic 8-spoke industrial cast-iron-style handwheel (38 mm OD, matches d5.py!)."""
    rim_R = 16.5        # 33 mm centreline -> ~39 mm outer diameter
    rim_r = 2.8
    hub_h = 7.0

    # Outer torus rim with subtle flat bottom so it prints flat & clean with zero supports!
    rim = C.torus(rim_R, rim_r, n_major=64, n_minor=24).translate([0, 0, rim_r])
    # Trim bottom 0.6 mm flat for crisp bed adhesion
    flat_cut = C.box(50.0, 50.0, 4.0).translate([0, 0, -3.4])
    rim = rim - flat_cut

    # 8 chunky radial spokes + outer grip nubs (matching d5.py's 8-spoke wheel!)
    hub = C.cyl(hub_h, 6.2, 5.8, n=36).translate([0, 0, 0.6])
    wheel = rim + hub
    for i in range(8):
        ang_deg = i * 45.0
        spoke = C.box(rim_R, 2.8, 3.6, center=(False, True, False)).translate([3.5, 0, 1.2]).rotate([0, 0, ang_deg])
        nub = C.cyl(3.8, 1.8, n=16).translate([rim_R + rim_r + 0.6, 0, 1.0]).rotate([0, 0, ang_deg])
        wheel = wheel + spoke + nub

    # 5.3x5.3 mm square drive socket (from bottom) + M3 retaining screw hole & counterbore (from top)
    sq_sock = C.box(5.35, 5.35, 5.2).translate([0, 0, 0.4])
    m3_thru = C.cyl(12.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, 0, 0.0])
    m3_cb = C.cyl(2.6, P.M3_HEAD_D / 2.0, n=28).translate([0, 0, hub_h - 1.8])
    return wheel - sq_sock - m3_thru - m3_cb


def get_parts():
    return [
        ("03_valve_body", build_valve_body(), "PETG"),
        ("03_valve_bonnet", build_valve_bonnet(), "PETG"),
        ("03_valve_diaphragm_tpu", build_valve_diaphragm_tpu(), "TPU 95A"),
        ("03_valve_stem", build_valve_stem(), "PETG"),
        ("03_valve_handwheel", build_valve_handwheel(), "PETG"),
    ]
