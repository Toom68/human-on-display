"""
W11 Hydraulics Hardware CAD — Reusable Manifold3D Primitives & Validation Helpers
All boolean geometry is constructed natively via manifold3d (guaranteed 2-manifold).
"""

import math
import os
import numpy as np
import manifold3d as m3d
import trimesh
import params as P


def box(sx, sy, sz, center=(True, True, False)):
    """Axis-aligned box with per-axis centering."""
    b = m3d.Manifold.cube([sx, sy, sz], center=True)
    dx = 0.0 if center[0] else sx / 2.0
    dy = 0.0 if center[1] else sy / 2.0
    dz = 0.0 if center[2] else sz / 2.0
    return b.translate([dx, dy, dz])


def chamfered_box(sx, sy, sz, ch=1.0, center=(True, True, False)):
    """Box with 45-degree chamfered vertical corners (clean industrial look)."""
    ch = min(ch, sx * 0.25, sy * 0.25)
    hx, hy = sx / 2.0, sy / 2.0
    pts = [
        (-hx + ch, -hy), (hx - ch, -hy),
        (hx, -hy + ch), (hx, hy - ch),
        (hx - ch, hy), (-hx + ch, hy),
        (-hx, hy - ch), (-hx, -hy + ch),
    ]
    cs = m3d.CrossSection([pts])
    m = m3d.Manifold.extrude(cs, sz)
    dx = 0.0 if center[0] else hx
    dy = 0.0 if center[1] else hy
    dz = -sz / 2.0 if center[2] else 0.0
    return m.translate([dx, dy, dz])


def cyl(h, r, r_top=None, n=48, center_z=False):
    """Cylinder or frustum along +Z."""
    if r_top is None:
        r_top = r
    return m3d.Manifold.cylinder(h, r, r_top, n, center=center_z)


def hex_prism(h, af, center_z=False):
    """Regular hexagonal prism with given across-flats distance."""
    r = af / math.sqrt(3.0)
    return m3d.Manifold.cylinder(h, r, r, 6, center=center_z)


def oct_prism(h, af, center_z=False):
    """Regular octagonal prism with given across-flats distance (industrial boss)."""
    r = af / (2.0 * math.cos(math.pi / 8.0))
    return m3d.Manifold.cylinder(h, r, r, 8, center=center_z).rotate([0, 0, 22.5])


def torus(R, r, n_major=48, n_minor=20):
    """Torus in XY plane centred at origin with major radius R and minor radius r."""
    pts = []
    for i in range(n_minor):
        ang = 2.0 * math.pi * i / n_minor
        pts.append((R + r * math.cos(ang), r * math.sin(ang)))
    cs = m3d.CrossSection([pts])
    return m3d.Manifold.revolve(cs, n_major)


def revolve_profile(pts_rz, n=48):
    """Revolve a closed 2D (r, z) profile around the Z axis."""
    cs = m3d.CrossSection([pts_rz])
    return m3d.Manifold.revolve(cs, n)


def barbed_port_solid(
    root_od=P.BARB_ROOT_OD,
    crest_od=P.BARB_CREST_OD,
    n_barbs=P.BARB_COUNT,
    barb_pitch=P.BARB_PITCH,
    jubilee_len=P.JUBILEE_LAND_LEN,
    jubilee_od=P.JUBILEE_LAND_OD,
    collar_od=11.0,
    collar_h=3.0,
    n=40,
):
    """
    Outer solid of a chunky industrial barbed port oriented along +Z starting at z=0:
    [z=0..collar_h] heavy flange collar
    [collar_h..collar_h+jubilee_len] recessed jubilee-clip seating land with retaining lip
    [..+n_barbs*barb_pitch] 3-tier sawtooth hose barbs
    Returns (solid, total_length).
    """
    r_col = collar_od / 2.0
    r_jub = jubilee_od / 2.0
    r_lip = (jubilee_od + 1.4) / 2.0
    r_root = root_od / 2.0
    r_crest = crest_od / 2.0

    z = 0.0
    pts = [(0.0, 0.0), (r_col, 0.0), (r_col, collar_h)]
    z = collar_h
    # Jubilee clip land with small front retaining ridge so worm-drive clamp cannot walk forward
    pts.append((r_jub, z + 0.5))
    pts.append((r_jub, z + jubilee_len - 1.2))
    pts.append((r_lip, z + jubilee_len - 0.6))
    pts.append((r_lip, z + jubilee_len))
    z += jubilee_len

    # Sawtooth barbs (90-deg locking shoulder, tapered lead-in)
    for i in range(n_barbs):
        pts.append((r_root, z))
        pts.append((r_crest, z + 0.55))
        pts.append((r_root + 0.15, z + barb_pitch))
        z += barb_pitch

    # Tip lead-in chamfer
    pts.append((r_root - 0.3, z + 0.8))
    z += 0.8
    pts.append((0.0, z))

    solid = revolve_profile(pts, n=n)
    return solid, z


def printable_thread(major_d, pitch, length, internal=False, clearance=P.THREAD_CLEARANCE, n_seg=32):
    """
    FDM-printable helical screw thread along +Z from z=0 to z=length.
    Uses a smooth sinusoidal/trapezoidal eccentric helical cross-section extruded with twist
    so it is 100% manifold, fast, and prints cleanly at 0.16-0.20 mm layers on a 0.4 mm nozzle.
    """
    d = major_d + (clearance if internal else 0.0)
    r_maj = d / 2.0
    depth = 0.48 * pitch  # shallow 48% pitch depth = 45-50 deg flanks, support-free FDM
    r_min = r_maj - depth

    # Single-start thread cross-section in XY: radius varies smoothly from r_min to r_maj around 360 deg
    pts = []
    for i in range(n_seg):
        theta = 2.0 * math.pi * i / n_seg
        # Trapezoidal wave in [0, 1] over one revolution -> becomes helical ridge when twisted!
        u = (i / n_seg)
        if u < 0.15:
            w = u / 0.15
        elif u < 0.45:
            w = 1.0
        elif u < 0.60:
            w = 1.0 - (u - 0.45) / 0.15
        else:
            w = 0.0
        r = r_min + depth * w
        pts.append((r * math.cos(theta), r * math.sin(theta)))

    cs = m3d.CrossSection([pts])
    turns = length / pitch
    twist_deg = 360.0 * turns
    n_div = max(16, int(math.ceil(turns * 16)))
    return m3d.Manifold.extrude(cs, length, n_divisions=n_div, twist_degrees=twist_deg)


def knurled_cylinder(h, r, n_knurls=24, knurl_depth=0.7, chamfer=0.8):
    """Industrial knurled cap/wheel grip cylinder along +Z."""
    pts = []
    steps = n_knurls * 4
    for i in range(steps):
        ang = 2.0 * math.pi * i / steps
        phase = i % 4
        rr = r + (knurl_depth if phase in (1, 2) else 0.0)
        pts.append((rr * math.cos(ang), rr * math.sin(ang)))
    cs = m3d.CrossSection([pts])
    body = m3d.Manifold.extrude(cs, h)
    # Trim top and bottom with chamfered cones for clean grip edges
    if chamfer > 0:
        cap_mask = revolve_profile([
            (0.0, 0.0),
            (r + knurl_depth - chamfer, 0.0),
            (r + knurl_depth + 0.5, chamfer),
            (r + knurl_depth + 0.5, h - chamfer),
            (r + knurl_depth - chamfer, h),
            (0.0, h),
        ], n=64)
        body = body ^ cap_mask
    return body


def to_trimesh(m: m3d.Manifold) -> trimesh.Trimesh:
    """Convert a manifold3d.Manifold into a trimesh.Trimesh."""
    mesh = m.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float64)
    faces = np.asarray(mesh.tri_verts, dtype=np.int64)
    return trimesh.Trimesh(vertices=verts, faces=faces, process=False)


def place_on_bed(m: m3d.Manifold) -> m3d.Manifold:
    """Translate manifold so its bounding box sits at z=0 and centred in X/Y."""
    bb = m.bounding_box()
    cx = 0.5 * (bb[0] + bb[3])
    cy = 0.5 * (bb[1] + bb[4])
    zmin = bb[2]
    return m.translate([-cx, -cy, -zmin])


def export_and_validate(m: m3d.Manifold, name: str, stl_dir: str, threemf_dir: str, material: str = "PETG"):
    """Place on print bed, export STL and 3MF, run strict trimesh validation."""
    m = place_on_bed(m)
    tm = to_trimesh(m)

    stl_path = os.path.join(stl_dir, f"{name}.stl")
    threemf_path = os.path.join(threemf_dir, f"{name}.3mf")
    tm.export(stl_path)
    tm.export(threemf_path)

    # Re-load STL from disk to validate the actual exported file!
    loaded = trimesh.load(stl_path, force="mesh")
    ext = loaded.extents
    fits_a1_mini = bool(
        ext[0] <= P.PRINTER_MAX_X and ext[1] <= P.PRINTER_MAX_Y and ext[2] <= P.PRINTER_MAX_Z
    )
    bodies = loaded.split(only_watertight=False)
    result = {
        "name": name,
        "material": material,
        "stl": stl_path,
        "threemf": threemf_path,
        "watertight": bool(loaded.is_watertight),
        "winding_consistent": bool(loaded.is_winding_consistent),
        "is_volume": bool(loaded.is_volume),
        "volume_cm3": round(float(loaded.volume) / 1000.0, 2),
        "triangles": int(len(loaded.faces)),
        "body_count": int(len(bodies)),
        "extents_mm": [round(float(ext[0]), 2), round(float(ext[1]), 2), round(float(ext[2]), 2)],
        "fits_a1_mini": fits_a1_mini,
        "pass": bool(
            loaded.is_watertight
            and loaded.is_winding_consistent
            and loaded.is_volume
            and loaded.volume > 0
            and len(bodies) == 1
            and fits_a1_mini
        ),
    }
    return result
