"""
Part B: Throat Voice Machinery + Silent Throat-Strain Collar + Artery Valve Wheel
(Worker W9 — Human on Display).
Generates 8 validated printable STLs (all <= 180x180x180 mm for Bambu A1 Mini)
plus assembled reference STLs.
"""

import json
import math
import os
import numpy as np
import manifold3d as m3d

from cad_utils import (
    barbed_fitting,
    export_stl,
    link_bar,
    loft_rounded_rect_shell,
    pulley_vgroove,
    rounded_rect_cs,
    tube_along_points,
)

OUT_DIR = "/home/ubuntu/work/human-on-display/cad/pneumatics/stl/throat_voice"
ASM_DIR = "/home/ubuntu/work/human-on-display/cad/pneumatics/stl/assemblies"


def make_voice_chassis_base():
    """
    B01: Compact steampunk voice-machine chassis base plate (78 x 58 x 14 mm, PETG).
    Holds: mini bellows on right (+X), reed box upper-left (-X, +Y),
    drive pulley lower-left (-22, -16), driven pulley lower-right (+18, -14).
    """
    base = rounded_rect_cs(78.0, 58.0, 6.0, segs=10).extrude(5.0)
    # Decorative perimeter raised frame rim (steampunk cast-iron look)
    rim_out = rounded_rect_cs(76.0, 56.0, 5.5, segs=10)
    rim_in = rounded_rect_cs(70.0, 50.0, 4.0, segs=10)
    rim = (rim_out - rim_in).extrude(2.0).translate([0, 0, 5.0])

    # Pulley axle bosses rising along +Z
    boss_drive = m3d.Manifold.cylinder(11.0, 5.5, 5.5, 24).translate([-22.0, -15.0, 4.0])
    boss_driven = m3d.Manifold.cylinder(11.0, 5.0, 5.0, 24).translate([18.0, -14.0, 4.0])
    # Mini-bellows bottom seat pedestal at (+18, +10)
    bellows_seat = rounded_rect_cs(32.0, 22.0, 5.0, segs=8).extrude(4.0).translate([18.0, 10.0, 4.0])
    # Reed-box mounting pad at (-17, +11)
    reed_pad = rounded_rect_cs(30.0, 28.0, 4.0, segs=8).extrude(3.0).translate([-17.0, 11.0, 4.0])

    # 8 decorative rivet domes along border
    rivets = []
    for rx, ry in [(-35, 0), (35, 0), (0, -25), (0, 25), (-20, 25), (20, 25), (-20, -25), (20, -25)]:
        rivets.append(m3d.Manifold.sphere(1.5, 12).translate([rx, ry, 7.0]))

    body = base + rim + boss_drive + boss_driven + bellows_seat + reed_pad + m3d.Manifold.batch_boolean(rivets, m3d.OpType.Add)

    # Cuts: 4x M3 board mount holes at corners, M4 pulley axle bores, M3 reed box screw holes
    cuts = [
        m3d.Manifold.cylinder(18.0, 2.05, 2.05, 20).translate([-22.0, -15.0, -1.0]),
        m3d.Manifold.cylinder(18.0, 2.05, 2.05, 20).translate([18.0, -14.0, -1.0]),
        m3d.Manifold.cylinder(12.0, 1.6, 1.6, 16).translate([-17.0, 11.0, -1.0]),
        m3d.Manifold.cylinder(12.0, 1.6, 1.6, 16).translate([18.0, 10.0, -1.0]),
    ]
    for mx, my in [(-32.0, -22.0), (32.0, -22.0), (-32.0, 22.0), (32.0, 22.0)]:
        cuts.append(m3d.Manifold.cylinder(12.0, 1.7, 1.7, 16).translate([mx, my, -1.0]))

    return body - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def make_voice_mini_bellows():
    """
    B02: Mini 5-pleat voice bellows (30 x 20 x 34 mm, TPU 95A, support-free).
    Prints upright along Z. Overhang angle ~42 deg.
    """
    w_out, d_out, r_out = 30.0, 20.0, 5.5
    pleat = 3.2
    w_in, d_in, r_in = w_out - 2 * pleat, d_out - 2 * pleat, r_out - pleat
    wall = 1.0
    n_pleats = 5
    pitch = 5.6
    cuff = 3.0

    profiles = [(0.0, w_in + 2.0, d_in + 2.0, r_in + 1.0), (cuff, w_in + 2.0, d_in + 2.0, r_in + 1.0)]
    z = cuff
    for _ in range(n_pleats):
        profiles.append((z + pitch / 2.0, w_out, d_out, r_out))
        profiles.append((z + pitch, w_in, d_in, r_in))
        z += pitch
    profiles.append((z + cuff, w_in + 2.0, d_in + 2.0, r_in + 1.0))

    shell = loft_rounded_rect_shell(profiles, wall=wall)
    # Bottom and top lip flanges for gluing/seating into chassis and top cap
    flange_o = rounded_rect_cs(w_out, d_out, r_out, segs=10)
    flange_i = rounded_rect_cs(w_in, d_in, r_in, segs=10)
    lip = (flange_o - flange_i).extrude(1.6)
    total_h = profiles[-1][0]
    return shell + lip + lip.translate([0, 0, total_h - 1.6])


def make_voice_reed_box():
    """
    B03: Steampunk organ reed windchest (PETG).
    Compact (~32 x 36 x 34 mm including graduated organ resonator stubs + torn-trachea airway port).
    """
    # Main ribbed Victorian windchest body (28 x 26 x 22 mm, Z=0..22)
    chest = rounded_rect_cs(28.0, 26.0, 3.5, segs=8).extrude(22.0)
    # Bottom mounting lip
    base_lip = rounded_rect_cs(32.0, 30.0, 4.0, segs=8).extrude(3.0)
    # Front bolted inspection plate (at +Z face, Z=21..24)
    cover = rounded_rect_cs(22.0, 18.0, 2.5, segs=8).extrude(3.0).translate([0, 0, 21.0])
    # 4 decorative brass-look bolt heads on inspection plate
    bolts = []
    for bx in [-8.0, 8.0]:
        for by in [-6.0, 6.0]:
            bolts.append(m3d.Manifold.cylinder(1.8, 1.4, 1.4, 6).translate([bx, by, 23.8]))

    # 4 graduated organ reed resonator pipe stubs rising along +Y from top of chest
    pipes = []
    pipe_specs = [(-9.0, 3.2, 16.0), (-3.0, 2.9, 13.5), (3.0, 2.6, 11.0), (9.0, 2.3, 8.5)]
    pipe_cuts = []
    for px, pr, ph in pipe_specs:
        # Pipe cylinder along +Y from y=12 to y=12+ph at Z=13
        p_cyl = m3d.Manifold.cylinder(ph, pr, pr, 20).rotate([-90, 0, 0]).translate([px, 11.5, 13.0])
        # Pipe collar ring at base
        p_col = m3d.Manifold.cylinder(2.5, pr + 0.9, pr + 0.9, 20).rotate([-90, 0, 0]).translate([px, 12.0, 13.0])
        pipes.extend([p_cyl, p_col])
        # Hollow bore + organ-pipe mouth notch on front (+Z)
        pipe_cuts.append(m3d.Manifold.cylinder(ph + 2.0, pr - 0.9, pr - 0.9, 16).rotate([-90, 0, 0]).translate([px, 11.0, 13.0]))
        pipe_cuts.append(m3d.Manifold.cube([pr * 1.4, 3.0, 3.0], True).translate([px, 16.0, 13.0 + pr]))

    # Torn-trachea airway port: 10 mm OD barbed + flanged collar pointing -X (upper-left toward torn trachea)
    trachea_port = barbed_fitting(bore_id=6.0, tube_id=9.5, length=14.0, n_barbs=3, flange_od=15.0, flange_h=2.5)
    trachea_port = trachea_port.rotate([0, -90, 0]).translate([-14.0, 4.0, 12.0])

    # Side wind-duct connector pointing +X toward mini bellows
    wind_duct = m3d.Manifold.cylinder(10.0, 4.2, 4.2, 20).rotate([0, 90, 0]).translate([13.0, -2.0, 10.0])

    body = chest + base_lip + cover + trachea_port + wind_duct + m3d.Manifold.batch_boolean(bolts + pipes, m3d.OpType.Add)

    # Internal reed-chamber hollow + airway port bore + M3 bottom mount hole
    cuts = pipe_cuts + [
        m3d.Manifold.cylinder(26.0, 3.0, 3.0, 20).rotate([0, -90, 0]).translate([-4.0, 4.0, 12.0]),
        m3d.Manifold.cylinder(16.0, 2.5, 2.5, 18).rotate([0, 90, 0]).translate([10.0, -2.0, 10.0]),
        m3d.Manifold.cylinder(8.0, 1.5, 1.5, 16).translate([0, 0, -1.0]),
    ]
    return body - m3d.Manifold.batch_boolean(cuts, m3d.OpType.Add)


def make_voice_pulleys_and_linkage():
    """
    B04: Print-plate kit of drive pulley (OD 28), driven pulley (OD 20 + eccentric pin),
    mini-bellows top cap plate, and connecting linkage arm (PETG).
    """
    p_drive = pulley_vgroove(od=28.0, width=8.0, bore_d=4.2, groove_depth=2.8, spokes=6)

    p_driven = pulley_vgroove(od=20.0, width=8.0, bore_d=4.2, groove_depth=2.5, spokes=5)
    # Add eccentric crank pin on front face of driven pulley at r = 5.5 mm
    ecc_pin = m3d.Manifold.cylinder(5.5, 1.8, 1.8, 18).translate([5.5, 0, 7.5])
    p_driven = (p_driven + ecc_pin).translate([34.0, 0, 0])

    # Mini-bellows top cap plate (32 x 22 x 4 mm) with front clevis pin
    cap = rounded_rect_cs(32.0, 22.0, 5.5, segs=10).extrude(3.5)
    cap_pin = m3d.Manifold.cylinder(5.0, 1.8, 1.8, 18).translate([0, 0, 3.0])
    cap = (cap + cap_pin).translate([0, 30.0, 0])

    # Connecting link (24 mm c-c)
    link = link_bar(length=24.0, width=7.0, thickness=3.5, bore_d=3.9, rib=False).translate([24.0, 30.0, 0])

    return p_drive + p_driven + cap + link


def make_voice_slipped_belt():
    """
    B05: Draped SLIPPED-OFF slack drive belt (TPU 95A, 3.0 mm cord diameter).
    Modeled in its realistic hanging slack pose: still looped loosely over the
    lower-left drive pulley (-22, -15), slipped off the right driven pulley (+18, -14),
    and drooping downward in a gravity catenary!
    """
    # Closed 3D spline points in voice-chassis local frame (Z ~ 18 mm, pulley groove plane)
    raw_pts = [
        [-32.0, -15.0, 18.0],
        [-28.0, -6.0, 18.0],
        [-20.0, -3.5, 18.0],
        [-8.0, -6.5, 18.5],
        [4.0, -11.0, 19.5],
        [12.0, -18.0, 20.5],   # Slipped off driven pulley, sagging in front
        [9.0, -28.0, 20.0],    # Bottom of hanging slack loop
        [-2.0, -33.0, 19.2],
        [-14.0, -31.0, 18.5],
        [-25.0, -26.0, 18.0],
        [-31.0, -21.0, 18.0],
    ]
    # Smooth closed Catmull-Rom interpolation for organic rubber-belt drape
    pts = np.array(raw_pts, dtype=np.float64)
    n = len(pts)
    dense = []
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for t in np.linspace(0.0, 1.0, 5, endpoint=False):
            t2, t3 = t * t, t * t * t
            pt = 0.5 * (
                (2 * p1)
                + (-p0 + p2) * t
                + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                + (-p0 + 3 * p1 - 3 * p2 + p3) * t3
            )
            dense.append(pt)
    belt = tube_along_points(np.array(dense), radius=1.55, closed=True, segs=12)
    # Shift to sit flat near Z=0 for clean printing
    bb = belt.bounding_box()
    return belt.translate([0, 0, -bb[2]])


def make_throat_strain_collar():
    """
    B06: Plated-shut throat silent constriction collar (PETG).
    Consists of two opposing curved armor plates (fixed left/upper plate + pivoting right/lower jaw plate)
    straddling a ~30 mm OD silicone throat tube. Printed side-by-side on one bed plate.
    """
    # Fixed curved armor plate (half-collar arching over Z=0..26, inner R=16, outer R=21, height=44)
    outer_c = m3d.Manifold.cylinder(42.0, 21.0, 21.0, 36)
    inner_c = m3d.Manifold.cylinder(46.0, 16.0, 16.0, 36).translate([0, 0, -2.0])
    # Keep front half-arch (+Y side, spanning 150 deg)
    half_box = m3d.Manifold.cube([50.0, 28.0, 50.0], True).translate([0, 14.0, 21.0])
    arch = (outer_c - inner_c) ^ half_box
    # Mounting flange ears at X = ±22, Y = 0..5
    flange = m3d.Manifold.cube([54.0, 6.0, 42.0], True).translate([0, 2.0, 21.0])
    # Central plate cutout in flange so throat tube passes through
    flange = flange - m3d.Manifold.cylinder(46.0, 16.0, 16.0, 36).translate([0, 0, -2.0])
    # Decorative armor bands + rivets
    band1 = (m3d.Manifold.cylinder(5.0, 22.4, 22.4, 36) - inner_c) ^ half_box
    band2 = band1.translate([0, 0, 31.0])
    band1 = band1.translate([0, 0, 6.0])
    fixed_plate = arch + flange + band1 + band2
    # 4x M3 mounting/hinge holes in flange
    f_cuts = []
    for fx in [-23.0, 23.0]:
        for fz in [7.0, 35.0]:
            f_cuts.append(m3d.Manifold.cylinder(14.0, 1.65, 1.65, 16).rotate([90, 0, 0]).translate([fx, 8.0, fz]))
    fixed_plate = fixed_plate - m3d.Manifold.batch_boolean(f_cuts, m3d.OpType.Add)

    # Pivoting constriction jaw plate (sits below/beside fixed plate, pivots 3.5 mm inward when driven by rear servo cam)
    jaw_arch = ((m3d.Manifold.cylinder(22.0, 21.5, 21.5, 36) - m3d.Manifold.cylinder(26.0, 15.5, 15.5, 36).translate([0, 0, -2.0])) ^ m3d.Manifold.cube([50.0, 28.0, 26.0], True).translate([0, 14.0, 11.0]))
    # Hinge ear on -X side, pushrod drive lug extending to -Y (through board slot) on +X side
    hinge_ear = m3d.Manifold.cylinder(22.0, 4.5, 4.5, 20).translate([-20.5, 2.0, 0.0])
    drive_tab = m3d.Manifold.cube([10.0, 18.0, 12.0], True).translate([19.5, -5.0, 11.0])
    jaw = jaw_arch + hinge_ear + drive_tab
    jaw_cuts = [
        m3d.Manifold.cylinder(28.0, 1.65, 1.65, 18).translate([-20.5, 2.0, -3.0]),  # M3 hinge pin bore
        m3d.Manifold.cylinder(16.0, 1.65, 1.65, 18).rotate([0, 90, 0]).translate([14.0, -10.0, 11.0]),  # Pushrod clevis pin
    ]
    jaw = jaw - m3d.Manifold.batch_boolean(jaw_cuts, m3d.OpType.Add)

    # Place side-by-side on build plate (Z=0)
    return fixed_plate + jaw.translate([0, -34.0, 0])


def make_throat_servo_cam_mount():
    """
    B07: Rear-board 9g micro-servo (SG90/MG90S) bracket + silent eccentric cam (3.5 mm throw)
    + guided pushrod (PETG). Mounts inside the 30 mm rear service cavity behind the board.
    """
    # Servo bracket (fits 23.0 x 12.5 mm SG90/MG90S body, 32 mm mounting ear pitch)
    blk = m3d.Manifold.cube([44.0, 22.0, 14.0], True).translate([0, 0, 7.0])
    servo_cut = m3d.Manifold.cube([23.4, 12.8, 18.0], True).translate([0, 0, 8.0])
    ear_l = m3d.Manifold.cylinder(18.0, 1.05, 1.05, 14).translate([-14.0, 0, -1.0])
    ear_r = m3d.Manifold.cylinder(18.0, 1.05, 1.05, 14).translate([14.0, 0, -1.0])
    # Board mounting flanges
    flange = m3d.Manifold.cube([58.0, 22.0, 4.0], True).translate([0, 0, 2.0])
    bm_l = m3d.Manifold.cylinder(10.0, 1.7, 1.7, 16).translate([-25.0, 0, -1.0])
    bm_r = m3d.Manifold.cylinder(10.0, 1.7, 1.7, 16).translate([25.0, 0, -1.0])
    bracket = (blk + flange) - servo_cut - ear_l - ear_r - bm_l - bm_r

    # Silent eccentric cam disc (OD 20 mm, eccentric offset 3.5 mm -> 7 mm peak-to-peak or 3.5 mm half-turn)
    cam = m3d.Manifold.cylinder(5.5, 10.0, 10.0, 36).translate([3.5, 0, 0])
    cam_hub = m3d.Manifold.cylinder(8.0, 4.5, 4.5, 24)
    cam = (cam + cam_hub) - m3d.Manifold.cylinder(12.0, 2.4, 2.4, 20).translate([0, 0, -1.0])
    # 2x M2 screw holes to bolt onto stock SG90/MG90S servo horn
    cam = cam - m3d.Manifold.cylinder(10.0, 1.0, 1.0, 14).translate([6.5, 0, -1.0]) - m3d.Manifold.cylinder(10.0, 1.0, 1.0, 14).translate([-6.5, 0, -1.0])
    cam = cam.translate([-16.0, 26.0, 0])

    # Guided pushrod (38 mm long, passes through 12 mm slot in backing board)
    rod = link_bar(length=38.0, width=7.0, thickness=4.5, bore_d=3.3, rib=False).translate([6.0, 26.0, 0])

    return bracket + cam + rod


def make_artery_valve_wheel():
    """
    B08: Throat Artery CLOSED Valve Wheel assembly (PETG).
    1) Pipe-branch valve bonnet saddle (clamps onto 12 mm OD clear rigid pipe / 10 mm tube)
       with hexagonal packing nut and closed-position stem.
    2) Ø30 mm 6-spoke scalloped industrial handwheel.
    Printed side-by-side on one bed plate, joins with one M3x12 bolt.
    """
    # 1) Valve bonnet & pipe saddle (centered at XY=(0,0), pipe runs along X at Z=8)
    saddle = m3d.Manifold.cube([22.0, 20.0, 16.0], True).translate([0, 0, 8.0])
    # Pipe clamp channel along X (12.2 mm dia for 12 mm OD rigid pipe)
    pipe_bore = m3d.Manifold.cylinder(28.0, 6.1, 6.1, 28).rotate([0, 90, 0]).translate([-14.0, 0, 7.5])
    # Hex packing nut + bonnet rising along +Z
    bonnet = m3d.Manifold.cylinder(7.0, 7.5, 6.5, 24).translate([0, 0, 15.0])
    hex_nut = m3d.Manifold.cylinder(5.0, 6.8, 6.8, 6).translate([0, 0, 21.0])
    # Short valve stem (CLOSED = screwed all the way down, only 5 mm exposed!)
    stem = m3d.Manifold.cylinder(6.0, 3.2, 3.2, 20).translate([0, 0, 25.0])
    # Flange bolt collars on left/right of saddle
    fl_l = m3d.Manifold.cylinder(2.5, 9.2, 9.2, 24).rotate([0, 90, 0]).translate([-11.0, 0, 7.5])
    fl_r = m3d.Manifold.cylinder(2.5, 9.2, 9.2, 24).rotate([0, 90, 0]).translate([8.5, 0, 7.5])

    valve_body = (saddle + bonnet + hex_nut + stem + fl_l + fl_r) - pipe_bore
    # M3 screw hole down center of stem to attach handwheel
    valve_body = valve_body - m3d.Manifold.cylinder(12.0, 1.45, 1.45, 16).translate([0, 0, 20.0])

    # 2) Ø30 mm 6-spoke scalloped industrial handwheel (at X=+32, Z=0..7)
    r_rim = 15.0
    rim = m3d.Manifold.cylinder(5.0, r_rim, r_rim, 48) - m3d.Manifold.cylinder(8.0, r_rim - 3.0, r_rim - 3.0, 48).translate([0, 0, -1.5])
    # Scalloped grip nubs around outer rim (12x)
    nubs = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        nubs.append(m3d.Manifold.cylinder(5.0, 1.8, 1.8, 14).translate([(r_rim - 0.3) * math.cos(a), (r_rim - 0.3) * math.sin(a), 0]))
    hub = m3d.Manifold.cylinder(7.0, 4.8, 4.8, 24)
    spokes = []
    for k in range(6):
        a = 60.0 * k
        sp = m3d.Manifold.cube([r_rim - 1.5, 2.6, 3.6], True).translate([(r_rim - 1.5) / 2.0, 0, 2.5]).rotate([0, 0, a])
        spokes.append(sp)
    wheel = (rim + hub + m3d.Manifold.batch_boolean(nubs + spokes, m3d.OpType.Add))
    wheel = wheel - m3d.Manifold.cylinder(10.0, 1.7, 1.7, 16).translate([0, 0, -1.0])
    wheel = wheel.translate([32.0, 0, 0])

    return valve_body + wheel


def build_all_part_b():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(ASM_DIR, exist_ok=True)

    parts = {
        "B01_voice_chassis_base_petg.stl": make_voice_chassis_base(),
        "B02_voice_mini_bellows_tpu.stl": make_voice_mini_bellows(),
        "B03_voice_reed_box_petg.stl": make_voice_reed_box(),
        "B04_voice_pulleys_and_linkage_petg.stl": make_voice_pulleys_and_linkage(),
        "B05_voice_slipped_belt_tpu.stl": make_voice_slipped_belt(),
        "B06_throat_strain_collar_petg.stl": make_throat_strain_collar(),
        "B07_throat_servo_cam_mount_petg.stl": make_throat_servo_cam_mount(),
        "B08_artery_valve_wheel_petg.stl": make_artery_valve_wheel(),
    }

    report = {"files": []}
    for fname, solid in parts.items():
        info = export_stl(solid, os.path.join(OUT_DIR, fname))
        report["files"].append(info)
        status = "PASS" if (info["watertight"] and info["fits_a1_mini"]) else "FAIL"
        print(f"[{status}] {fname:40s} dims={info['dims_mm']} vol={info['volume_cm3']:.2f}cm3 tris={info['triangles']}")

    # Build assembled Part B Voice Machine reference STL (compact ~80 x 60 x 38 mm)
    chassis = parts["B01_voice_chassis_base_petg.stl"]
    mini_b = parts["B02_voice_mini_bellows_tpu.stl"].rotate([0, 0, 0]).translate([18.0, 10.0, 7.5])
    # Wait: orient mini bellows standing along +Z or along +Y? Standing along +Z gives height 34+7.5=41.5mm;
    # better: orient mini bellows along +Y (vertical in board plane, just like main bellows!) so Z depth is only 28 mm!
    mini_b_asm = parts["B02_voice_mini_bellows_tpu.stl"].rotate([-90, 0, 0]).translate([18.0, -4.0, 18.0])
    reed_asm = parts["B03_voice_reed_box_petg.stl"].translate([-17.0, 10.0, 6.5])
    p_drive_asm = pulley_vgroove(28.0, 8.0, 4.2, 2.8, 6).translate([-22.0, -15.0, 14.0])
    p_driven_asm = pulley_vgroove(20.0, 8.0, 4.2, 2.5, 5).translate([18.0, -14.0, 14.0])
    belt_asm = parts["B05_voice_slipped_belt_tpu.stl"].translate([0.0, 0.0, 15.5])
    link_asm = link_bar(24.0, 7.0, 3.5, 3.9, False).rotate([0, 0, 85]).translate([23.0, -14.0, 22.0])

    asm_voice = m3d.Manifold.batch_boolean(
        [chassis, mini_b_asm, reed_asm, p_drive_asm, p_driven_asm, belt_asm, link_asm],
        m3d.OpType.Add,
    )
    asm_v_info = export_stl(asm_voice, os.path.join(ASM_DIR, "ASM_throat_voice_complete.stl"))
    report["assembly_voice"] = asm_v_info
    print(f"[ASM ] ASM_throat_voice_complete.stl          dims={asm_v_info['dims_mm']} watertight={asm_v_info['watertight']}")

    # Assembled Artery Valve Wheel reference STL
    saddle = m3d.Manifold.cube([22.0, 20.0, 16.0], True).translate([0, 0, 8.0])
    pipe_bore = m3d.Manifold.cylinder(28.0, 6.1, 6.1, 28).rotate([0, 90, 0]).translate([-14.0, 0, 7.5])
    bonnet = m3d.Manifold.cylinder(7.0, 7.5, 6.5, 24).translate([0, 0, 15.0])
    hex_nut = m3d.Manifold.cylinder(5.0, 6.8, 6.8, 6).translate([0, 0, 21.0])
    stem = m3d.Manifold.cylinder(6.0, 3.2, 3.2, 20).translate([0, 0, 25.0])
    r_rim = 15.0
    rim = m3d.Manifold.cylinder(5.0, r_rim, r_rim, 48) - m3d.Manifold.cylinder(8.0, r_rim - 3.0, r_rim - 3.0, 48).translate([0, 0, -1.5])
    hub = m3d.Manifold.cylinder(7.0, 4.8, 4.8, 24)
    spokes = [m3d.Manifold.cube([r_rim - 1.5, 2.6, 3.6], True).translate([(r_rim - 1.5) / 2.0, 0, 2.5]).rotate([0, 0, 60.0 * k]) for k in range(6)]
    wheel_mounted = (rim + hub + m3d.Manifold.batch_boolean(spokes, m3d.OpType.Add)).translate([0, 0, 29.0])
    asm_valve = (saddle + bonnet + hex_nut + stem + wheel_mounted) - pipe_bore
    asm_val_info = export_stl(asm_valve, os.path.join(ASM_DIR, "ASM_artery_valve_complete.stl"))
    report["assembly_valve"] = asm_val_info
    print(f"[ASM ] ASM_artery_valve_complete.stl          dims={asm_val_info['dims_mm']} watertight={asm_val_info['watertight']}")

    with open(os.path.join(OUT_DIR, "part_b_validation.json"), "w") as f:
        json.dump(report, f, indent=2)
    return report


if __name__ == "__main__":
    build_all_part_b()
