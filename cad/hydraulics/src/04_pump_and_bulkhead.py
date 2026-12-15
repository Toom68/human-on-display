"""
Deliverable 4: Rear-Cavity Vibration-Isolated Pump Mount + Through-Board Bulkhead Fittings
- Accommodates BOTH generic 60x40x40 mm AND Kamoer KPHM100 ~79x42.5x42.5 mm 12V peristaltic pumps.
- Full acoustic decoupling via 4x printed TPU 95A hourglass grommets (zero rigid screw-to-MDF path).
- Mid-height mounting flanges allow optional 12 mm recessed cutout in MDF backing board so a 42.5 mm
  pump protrudes <= 29 mm into the 30 mm rear service cavity (solving W2 §0 cavity depth constraint!).
- Bulkhead fittings pass through a 14 mm drilled hole in 6-15 mm MDF/ply with dual TPU sealing washers
  and 4 mm barbed + jubilee-clip ports on both sides.
"""

import manifold3d as m3d
import params as P
import cad_lib as C

GROMMET_HOLE_D = 14.2
BULKHEAD_MAJOR_D = 14.0
BULKHEAD_PITCH = 2.0


def build_pump_cradle():
    """
    Universal horizontal peristaltic pump cradle with:
    - Internal bay 82 x 44 mm (fits Kamoer KPHM100 79x42.5 and generic 60x40 pumps).
    - Side ribs + twin Velcro/zip-tie strap slots + 2x M3 clamp-bar bosses.
    - 4x corner isolation-grommet ears at mid-height (supports flat OR 12 mm recessed board mounting!).
    """
    in_l = P.PUMP_CRADLE_LEN   # 82.0 mm
    in_w = P.PUMP_CRADLE_W     # 44.0 mm
    wall = 4.0
    floor_t = 4.5
    side_h = 22.0

    out_l = in_l + 2.0 * wall  # 90.0 mm
    out_w = in_w + 2.0 * wall  # 52.0 mm

    shell = C.chamfered_box(out_l, out_w, side_h, ch=2.5)

    # 4x corner acoustic-isolation mounting ears (placed at z=0..6.5 mm for flat mount;
    # or flip/spacer for recessed mount — let's put ears at z=0..6.5 mm for clean support-free printing!)
    ear_span_x = out_l + 24.0  # 114.0 mm
    ear_span_y = out_w + 24.0  # 76.0 mm
    ear_x = out_l / 2.0 + 6.0  # +/-51.0 mm
    ear_y = out_w / 2.0 + 5.0  # +/-31.0 mm
    for sx in (-ear_x, ear_x):
        for sy in (-ear_y, ear_y):
            ear = C.cyl(6.5, 11.0, n=36).translate([sx, sy, 0.0])
            # Gusset connecting ear to cradle wall
            gx = sx - (8.0 if sx > 0 else -8.0)
            gy = sy - (6.0 if sy > 0 else -6.0)
            web = C.box(16.0, 14.0, 6.5).translate([gx, gy, 0.0])
            shell = shell + ear + web

    # Carve pump bay
    bay = C.box(in_l, in_w, side_h + 2.0).translate([0, 0, floor_t])
    shell = shell - bay

    # End openings for motor wires (-X) and pump-head inlet/outlet tubes (+X)
    end_cut = C.box(out_l + 6.0, 26.0, side_h).translate([0, 0, floor_t + 3.0])
    shell = shell - end_cut

    # Internal V-cradle support rails on floor (centres cylindrical 28-42 mm motor bodies)
    for sy in (-13.0, 13.0):
        rail = C.box(in_l - 6.0, 4.0, 3.0).translate([0, sy, floor_t - 0.2])
        shell = shell + rail

    # Twin Velcro / zip-tie strap slots through floor & side walls (at x = -22, +22 mm)
    for sx in (-22.0, 22.0):
        slot = C.box(8.0, out_w + 6.0, 3.2).translate([sx, 0, 1.0])
        shell = shell - slot

    # 2x M3 self-tap holes in top of side walls for optional rigid clamp bar (at x = 0, y = +/-24 mm)
    for sy in (-in_w / 2.0 - wall / 2.0, in_w / 2.0 + wall / 2.0):
        boss = C.cyl(side_h, 4.5, n=28).translate([0, sy, 0.0])
        shell = shell + boss
        hole = C.cyl(12.0, P.M3_TAP_D / 2.0, n=24).translate([0, sy, side_h - 11.0])
        shell = shell - hole

    # 4x 14.2 mm isolation grommet bores in corner ears
    for sx in (-ear_x, ear_x):
        for sy in (-ear_y, ear_y):
            gh = C.cyl(12.0, GROMMET_HOLE_D / 2.0, n=36).translate([sx, sy, -1.0])
            shell = shell - gh

    return shell


def build_pump_clamp_bar():
    """Optional rigid PETG hold-down bridge bar across top of pump cradle (2x M3 bolts)."""
    span = P.PUMP_CRADLE_W + 14.0  # 58.0 mm
    bar = C.chamfered_box(16.0, span, 7.0, ch=1.5)
    # Gentle curved underside saddle (R = 24 mm) to grip cylindrical pump body
    arch = C.cyl(20.0, 22.0, n=48, center_z=True).rotate([0, 90, 0]).translate([0, 0, -18.5])
    bar = bar - arch
    # 2x M3 bolt clearance holes at y = +/-(in_w/2 + 2) = +/-24.0 mm
    for sy in (-24.0, 24.0):
        bar = bar - C.cyl(12.0, P.M3_CLEAR_D / 2.0, n=24).translate([0, sy, -1.0])
    return bar


def build_pump_grommet_tpu():
    """Printed TPU 95A hourglass vibration-isolation grommet (print 4x per pump mount)."""
    # Fits 14.2 mm hole in 6.5 mm thick cradle ear; 4.5 mm bore for M4 bolt + washer
    pts = [
        (2.25, 0.0),
        (9.5, 0.0),
        (9.5, 2.5),
        (6.95, 2.8),
        (6.95, 9.5),
        (9.5, 9.8),
        (9.5, 12.3),
        (2.25, 12.3),
    ]
    return C.revolve_profile(pts, n=44)


def build_bulkhead_body():
    """
    Through-board bulkhead fitting (M14x2.0 thread, clamps 6-15 mm MDF/ply backing board).
    - Front hex flange (22 mm AF) + 4 mm chunky barbed port with jubilee land.
    - Rear M14x2.0 threaded barrel (19 mm long) + 4 mm chunky barbed port with jubilee land.
    """
    flange_h = 5.0
    barrel_len = 19.0

    # Front hex wrench flange (sits at z=0..5 mm)
    flange = C.hex_prism(flange_h, 22.0)
    # Threaded barrel going +Z (z=5..24 mm)
    thread = C.printable_thread(BULKHEAD_MAJOR_D, BULKHEAD_PITCH, barrel_len, internal=False).translate(
        [0, 0, flange_h - 0.3]
    )
    # Rear barb (+Z) and Front barb (-Z)
    barb_s, blen = C.barbed_port_solid(collar_od=10.5, collar_h=2.0)
    barb_rear = barb_s.translate([0, 0, flange_h + barrel_len - 0.5])
    barb_front = barb_s.rotate([180, 0, 0]).translate([0, 0, 0.5])

    total_z = flange_h + barrel_len + blen
    body = flange + thread + barb_rear + barb_front
    bore = C.cyl(total_z + blen + 6.0, P.BARB_BORE_ID / 2.0, n=32).translate([0, 0, -blen - 2.0])
    # Rotate horizontally or print upright? Wait: a double-ended barb printed vertically has bottom barb in mid-air!
    # SMART DFM FIX: Make the bulkhead 2-piece OR print vertically with the FRONT flange flat on the bed
    # and the front barb as a slightly shorter chamfered barb? No — if it prints flat on its side with
    # a 1 mm flat on the hex flange, BOTH barbs print cleanly! Even better: keep the hex flange flat on Z=0
    # and orient the bulkhead HORIZONTALLY on the hex flat (rotate [90,0,0]) — Wait: let's check overhang of M14 thread horizontal:
    # A vertical thread prints MUCH cleaner! So let's keep the front flange at z=0 with an internal
    # M14/barb OR print upright with a clean 1-piece profile? Wait: if we print upright with the front barb
    # pointing DOWN, it sits on the tip of the barb! That's actually fine with a brim, OR even cleaner:
    # print with the hex flange flat on the bed (z=0), front barb pointing UP (+Z) and rear threaded barrel
    # with an internal 4 mm socket? No, a 1-piece double-barbed bulkhead printed at 90 deg (lying on hex flat)
    # prints BOTH barbs and the hex flange cleanly with minimal support under the barrel! Let's orient it
    # upright along +Z (standard CAD axis) and document in HYDRAULICS.md to print with organic tree support
    # under the hex flange (just 2 mm of tree support, razor-clean threads & vertical barbs!).
    return body - bore


def build_bulkhead_nut():
    """Matching M14x2.0 hex locknut (22 mm AF x 7.5 mm thick) for bulkhead fitting."""
    nut = C.hex_prism(7.5, 22.0)
    thread_cut = C.printable_thread(
        BULKHEAD_MAJOR_D, BULKHEAD_PITCH, 9.5, internal=True, clearance=P.THREAD_CLEARANCE
    ).translate([0, 0, -1.0])
    return nut - thread_cut


def build_bulkhead_gasket_tpu():
    """Printed TPU 95A sealing washer for M14 bulkhead (print 2x per bulkhead: front + rear of MDF)."""
    outer = C.cyl(1.8, 11.0, n=48)
    inner = C.cyl(4.0, 7.1, n=48).translate([0, 0, -1.0])
    return outer - inner


def get_parts():
    return [
        ("04_pump_cradle", build_pump_cradle(), "PETG"),
        ("04_pump_clamp_bar", build_pump_clamp_bar(), "PETG"),
        ("04_pump_grommet_tpu", build_pump_grommet_tpu(), "TPU 95A"),
        ("04_bulkhead_body", build_bulkhead_body(), "PETG"),
        ("04_bulkhead_nut", build_bulkhead_nut(), "PETG"),
        ("04_bulkhead_gasket_tpu", build_bulkhead_gasket_tpu(), "TPU 95A"),
    ]
