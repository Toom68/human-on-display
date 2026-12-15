"""Shared CAD primitives and mesh helpers built on manifold3d + trimesh."""

import math
import numpy as np
import manifold3d as m3d
import trimesh


def manifold_to_trimesh(m: m3d.Manifold) -> trimesh.Trimesh:
    mesh = m.to_mesh()
    verts = np.asarray(mesh.vert_properties, dtype=np.float64)[:, :3]
    faces = np.asarray(mesh.tri_verts, dtype=np.int64)
    tm = trimesh.Trimesh(vertices=verts, faces=faces, process=False)
    tm.fix_normals()
    return tm


def export_stl(m: m3d.Manifold, path: str) -> dict:
    """Export manifold to binary STL and validate independently with trimesh."""
    tm = manifold_to_trimesh(m)
    tm.export(path)
    # Reload from disk to guarantee the written STL itself is valid
    reloaded = trimesh.load(path, force="mesh")
    bbox = reloaded.bounds
    dims = bbox[1] - bbox[0]
    info = {
        "file": path,
        "manifold3d_status": str(m.status()),
        "watertight": bool(reloaded.is_watertight),
        "winding_consistent": bool(reloaded.is_winding_consistent),
        "is_volume": bool(reloaded.is_volume),
        "euler_number": int(reloaded.euler_number),
        "triangles": int(len(reloaded.faces)),
        "vertices": int(len(reloaded.vertices)),
        "volume_mm3": float(reloaded.volume),
        "volume_cm3": float(reloaded.volume / 1000.0),
        "dims_mm": [round(float(d), 2) for d in dims],
        "fits_a1_mini": bool(np.all(dims <= 180.01)),
    }
    return info


def rounded_rect_cs(w: float, h: float, r: float, segs: int = 12) -> m3d.CrossSection:
    """Centered 2D rounded rectangle CrossSection of width w, height h, corner radius r."""
    r = min(r, w * 0.49, h * 0.49)
    hw, hh = w / 2.0 - r, h / 2.0 - r
    pts = []
    corners = [(hw, hh, 0.0), (-hw, hh, math.pi / 2), (-hw, -hh, math.pi), (hw, -hh, 3 * math.pi / 2)]
    for cx, cy, a0 in corners:
        for i in range(segs + 1):
            a = a0 + (math.pi / 2) * (i / segs)
            pts.append([cx + r * math.cos(a), cy + r * math.sin(a)])
    return m3d.CrossSection([pts])


def ring_slice(w_out: float, h_out: float, r_out: float, wall: float, z: float, thickness: float = 0.02) -> m3d.Manifold:
    """Thin 3D hollow rounded-rect slice at elevation z (used for lofting pleats)."""
    outer = rounded_rect_cs(w_out, h_out, r_out, segs=10)
    inner = rounded_rect_cs(w_out - 2 * wall, h_out - 2 * wall, max(1.0, r_out - wall), segs=10)
    return (outer - inner).extrude(thickness).translate([0, 0, z])


def loft_rounded_rect_shell(profiles: list, wall: float) -> m3d.Manifold:
    """
    Build an exact watertight hollow accordion shell from a list of (z, w_out, h_out, r_out).
    Constructed as outer loft minus inner loft so every pleat wall is exact and manifold.
    """
    outer_segs = []
    inner_segs = []
    for i in range(len(profiles) - 1):
        z0, w0, h0, r0 = profiles[i]
        z1, w1, h1, r1 = profiles[i + 1]
        dz = z1 - z0
        if dz <= 1e-6:
            continue
        s0_o = rounded_rect_cs(w0, h0, r0, segs=12).extrude(0.02).translate([0, 0, z0])
        s1_o = rounded_rect_cs(w1, h1, r1, segs=12).extrude(0.02).translate([0, 0, z1 - 0.02])
        outer_segs.append(m3d.Manifold.batch_hull([s0_o, s1_o]))

        s0_i = rounded_rect_cs(w0 - 2 * wall, h0 - 2 * wall, max(1.0, r0 - wall), segs=12).extrude(0.02).translate([0, 0, z0 - 0.05 if i == 0 else z0])
        s1_i = rounded_rect_cs(w1 - 2 * wall, h1 - 2 * wall, max(1.0, r1 - wall), segs=12).extrude(0.02).translate([0, 0, z1 + 0.05 if i == len(profiles) - 2 else z1 - 0.02])
        inner_segs.append(m3d.Manifold.batch_hull([s0_i, s1_i]))

    outer = m3d.Manifold.batch_boolean(outer_segs, m3d.OpType.Add)
    inner = m3d.Manifold.batch_boolean(inner_segs, m3d.OpType.Add)
    return outer - inner


def involute_gear_cs(
    module: float,
    teeth: int,
    pressure_angle_deg: float = 20.0,
    backlash: float = 0.25,
    pts_per_flank: int = 8,
) -> m3d.CrossSection:
    """Generate a mathematically accurate 2D involute gear CrossSection."""
    pa = math.radians(pressure_angle_deg)
    rp = module * teeth / 2.0
    rb = rp * math.cos(pa)
    ra = rp + module * 0.95  # slight tip relief for FDM
    rf = max(rb * 0.7, rp - 1.25 * module)

    # Angular half-tooth thickness at pitch circle (reduced by backlash)
    pitch_angle = math.pi / teeth
    half_tooth_pitch = (pitch_angle / 2.0) - (backlash / (2.0 * rp))
    inv_pa = math.tan(pa) - pa
    half_tooth_base = half_tooth_pitch + inv_pa

    def involute_pt(r, sign=1.0):
        if r <= rb:
            ang = sign * half_tooth_base
            return [r * math.cos(ang), r * math.sin(ang)]
        alpha = math.acos(rb / r)
        inv_a = math.tan(alpha) - alpha
        ang = sign * (half_tooth_base - inv_a)
        return [r * math.cos(ang), r * math.sin(ang)]

    poly = []
    step = 2.0 * math.pi / teeth
    for k in range(teeth):
        a_center = k * step
        ca, sa = math.cos(a_center), math.sin(a_center)

        def rot(pt):
            return [pt[0] * ca - pt[1] * sa, pt[0] * sa + pt[1] * ca]

        # Root point before right flank
        root_ang = -(pitch_angle - half_tooth_base) * 0.5 - half_tooth_base
        # Build tooth from -flank root -> -flank tip -> +flank tip -> +flank root
        r_start = max(rf, rb)
        # Root fillet entry
        poly.append(rot([rf * math.cos(-half_tooth_base * 1.15), rf * math.sin(-half_tooth_base * 1.15)]))
        for i in range(pts_per_flank + 1):
            r = r_start + (ra - r_start) * (i / pts_per_flank)
            poly.append(rot(involute_pt(r, sign=-1.0)))
        for i in range(pts_per_flank, -1, -1):
            r = r_start + (ra - r_start) * (i / pts_per_flank)
            poly.append(rot(involute_pt(r, sign=+1.0)))
        poly.append(rot([rf * math.cos(half_tooth_base * 1.15), rf * math.sin(half_tooth_base * 1.15)]))

    return m3d.CrossSection([poly])


def herringbone_gear(
    module: float,
    teeth: int,
    thickness: float,
    helix_angle_deg: float = 20.0,
    backlash: float = 0.25,
    bore_d: float = 5.0,
    d_flat: float = None,
) -> m3d.Manifold:
    """Create a quiet double-helical (herringbone) involute gear centered in XY, Z in [0, thickness]."""
    cs = involute_gear_cs(module, teeth, backlash=backlash)
    rp = module * teeth / 2.0
    half_h = thickness / 2.0
    twist_rad = (half_h * math.tan(math.radians(helix_angle_deg))) / rp
    twist_deg = math.degrees(twist_rad)

    lower = cs.extrude(half_h, n_divisions=12, twist_degrees=twist_deg)
    upper = lower.mirror([0, 0, 1]).translate([0, 0, thickness])
    gear = lower + upper

    if bore_d > 0:
        bore = m3d.Manifold.cylinder(thickness + 2.0, bore_d / 2.0, bore_d / 2.0, 32).translate([0, 0, -1.0])
        if d_flat is not None:
            # Keep a flat on the +X side of the bore (for D-shaft)
            flat_cut = m3d.Manifold.cube([bore_d, bore_d, thickness + 4.0], True).translate(
                [d_flat + bore_d / 2.0 - bore_d / 2.0 + (bore_d / 2.0 - d_flat), 0, thickness / 2.0]
            )
            # Simpler: intersect bore cylinder with half-space x <= bore_d/2 - d_flat
            keep = m3d.Manifold.cube([bore_d * 2, bore_d * 2, thickness + 4.0], True).translate(
                [-bore_d + (bore_d / 2.0 - d_flat), 0, thickness / 2.0]
            )
            bore = bore ^ keep
        gear = gear - bore
    return gear


def barbed_fitting(
    bore_id: float,
    tube_id: float,
    length: float = 16.0,
    n_barbs: int = 3,
    flange_od: float = None,
    flange_h: float = 2.5,
) -> m3d.Manifold:
    """Revolved multi-ribbed barbed hose fitting along +Z from z=0 to z=length."""
    r_in = bore_id / 2.0
    r_base = tube_id / 2.0 + 0.15
    r_barb = tube_id / 2.0 + 1.05
    if flange_od is None:
        flange_od = tube_id + 5.0
    r_fl = flange_od / 2.0

    # Profile in (r, z) plane
    pts = [[r_in, 0.0], [r_fl, 0.0], [r_fl, flange_h], [r_base, flange_h]]
    barb_zone = length - flange_h
    step = barb_zone / n_barbs
    for i in range(n_barbs):
        z0 = flange_h + i * step
        z_peak = z0 + step * 0.25
        z1 = z0 + step
        pts.append([r_barb, z_peak])
        pts.append([r_base if i < n_barbs - 1 else r_base - 0.35, z1])
    pts.append([r_in, length])

    cs = m3d.CrossSection([pts])
    return m3d.Manifold.revolve(cs, 36)


def tube_along_points(pts: np.ndarray, radius: float, closed: bool = False, segs: int = 14) -> m3d.Manifold:
    """Sweep a circular cross-section along a 3D polyline using hull segments (guaranteed manifold)."""
    n = len(pts)
    spheres = [m3d.Manifold.sphere(radius, segs).translate(p.tolist()) for p in pts]
    pieces = []
    count = n if closed else n - 1
    for i in range(count):
        s0 = spheres[i]
        s1 = spheres[(i + 1) % n]
        pieces.append(m3d.Manifold.batch_hull([s0, s1]))
    return m3d.Manifold.batch_boolean(pieces, m3d.OpType.Add)


def pulley_vgroove(od: float, width: float, bore_d: float, groove_depth: float = 3.2, spokes: int = 6) -> m3d.Manifold:
    """Revolved V-groove pulley with spoked web and hub, Z in [0, width]."""
    r_out = od / 2.0
    r_groove = r_out - groove_depth
    r_rim_in = r_groove - 2.0
    r_hub = max(bore_d / 2.0 + 2.5, 5.0)
    rim_pts = [
        [r_rim_in, 0.0],
        [r_out, 0.0],
        [r_out, 1.4],
        [r_groove, width / 2.0 - 0.5],
        [r_groove, width / 2.0 + 0.5],
        [r_out, width - 1.4],
        [r_out, width],
        [r_rim_in, width],
    ]
    rim = m3d.Manifold.revolve(m3d.CrossSection([rim_pts]), 48)
    hub = m3d.Manifold.cylinder(width + 1.5, r_hub, r_hub, 32)
    web = m3d.Manifold.cylinder(2.4, r_rim_in + 0.6, r_rim_in + 0.6, 40).translate([0, 0, width / 2.0 - 1.2])
    body = rim + hub + web

    # Cut lightening windows between spokes if pulley is large enough
    if r_rim_in - r_hub > 3.5:
        r_mid = (r_rim_in + r_hub) / 2.0
        hole_r = min((r_rim_in - r_hub) * 0.36, 2.0 * math.pi * r_mid / (spokes * 2.8))
        if hole_r >= 1.4:
            holes = []
            for k in range(spokes):
                a = 2.0 * math.pi * k / spokes
                holes.append(
                    m3d.Manifold.cylinder(width + 4.0, hole_r, hole_r, 20).translate(
                        [r_mid * math.cos(a), r_mid * math.sin(a), -1.0]
                    )
                )
            body = body - m3d.Manifold.batch_boolean(holes, m3d.OpType.Add)

    bore = m3d.Manifold.cylinder(width + 5.0, bore_d / 2.0, bore_d / 2.0, 28).translate([0, 0, -1.0])
    return body - bore


def link_bar(length: float, width: float, thickness: float, bore_d: float = 4.2, rib: bool = True) -> m3d.Manifold:
    """Rounded connecting rod / linkage bar along +X from x=0 to x=length, Z in [0, thickness]."""
    r = width / 2.0
    c0 = m3d.Manifold.cylinder(thickness, r, r, 28)
    c1 = m3d.Manifold.cylinder(thickness, r, r, 28).translate([length, 0, 0])
    bar = m3d.Manifold.batch_hull([c0, c1])
    if rib and length > width * 2.2:
        # Recessed weight-saving slot on front face (industrial I-beam look)
        slot_l = length - width * 1.5
        slot_w = width * 0.45
        s0 = m3d.Manifold.cylinder(thickness * 0.45, slot_w / 2.0, slot_w / 2.0, 16).translate([width * 0.75, 0, thickness * 0.65])
        s1 = m3d.Manifold.cylinder(thickness * 0.45, slot_w / 2.0, slot_w / 2.0, 16).translate([length - width * 0.75, 0, thickness * 0.65])
        bar = bar - m3d.Manifold.batch_hull([s0, s1])
    h0 = m3d.Manifold.cylinder(thickness + 2.0, bore_d / 2.0, bore_d / 2.0, 24).translate([0, 0, -1.0])
    h1 = m3d.Manifold.cylinder(thickness + 2.0, bore_d / 2.0, bore_d / 2.0, 24).translate([length, 0, -1.0])
    return bar - h0 - h1
