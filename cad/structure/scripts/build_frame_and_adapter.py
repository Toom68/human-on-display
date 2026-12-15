#!/usr/bin/env python3
"""
W24 CAD Builder — 01_frame_extension & 05_frame_adapter
Builds exact parametric STLs matching frame_extension.scad and frame_adapter.scad
using manifold3d + trimesh, then verifies watertightness and A1 Mini <=180 mm fit.
"""
import math
import os
import numpy as np
import manifold3d as m3d
import trimesh

BASE = "/home/ubuntu/repos/human-on-display/cad/structure"
SEG = 36

# --- Master Parameters (exact parity with frame_extension.scad) ---
EXT_W = 914.0
EXT_H = 610.0
EXT_DEPTH = 75.0
CLEAT_RECESS = 8.0
BACKING_T = 6.0
BOARD_CLEAR = 0.5
CAVITY_DEPTH = 30.0
MAIN_BOARD_T = 6.0
WALL_TOTAL_T = 18.0
OUTER_SHELL_T = 8.0

CORNER_ARM = 82.0
HORIZ_LEN = (EXT_W - 2 * CORNER_ARM) / 5.0  # 150.0
VERT_LEN = (EXT_H - 2 * CORNER_ARM) / 3.0   # 148.667

DT_LEN = 10.0
DT_W_BASE = 5.6
DT_W_TIP = 7.8
DT_TOL = 0.25

M3_CLEAR = 3.4
M3_CSK_D = 6.4
M3_INSERT_D = 4.6
M3_INSERT_H = 5.5
M3_NUT_AF = 5.7
WOOD_CLEAR = 3.2

Z_BACKING_BOT = CLEAT_RECESS                                  # 8.0
Z_BACKING_TOP = Z_BACKING_BOT + BACKING_T + BOARD_CLEAR       # 14.5
Z_MAIN_BOT = Z_BACKING_TOP + CAVITY_DEPTH                     # 44.5
Z_MAIN_TOP = Z_MAIN_BOT + MAIN_BOARD_T + BOARD_CLEAR          # 51.0
Z_KMART_BOLT = 67.0
EPS = 0.05


def to_trimesh(man: m3d.Manifold) -> trimesh.Trimesh:
    mesh = man.to_mesh()
    verts = np.asarray(mesh.vert_properties, dtype=np.float64)[:, :3]
    faces = np.asarray(mesh.tri_verts, dtype=np.int64)
    return trimesh.Trimesh(vertices=verts, faces=faces, process=False)


def export_checked(man: m3d.Manifold, rel_path: str):
    out = os.path.join(BASE, rel_path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tm = to_trimesh(man)
    # Shift min Z to 0 for clean bed placement
    tm.apply_translation([0, 0, -tm.bounds[0][2]])
    tm.export(out)
    ext = [round(float(x), 2) for x in tm.extents]
    ok = tm.is_watertight and tm.is_winding_consistent and tm.volume > 0 and all(x <= 180.0 for x in ext)
    print(f"[{'PASS' if ok else 'FAIL'}] {rel_path:52s} | {ext[0]:6.1f}x{ext[1]:5.1f}x{ext[2]:5.1f} mm | wt={tm.is_watertight} | vol={tm.volume/1000:.2f} cm3")
    if not ok:
        raise RuntimeError(f"Validation failed for {rel_path}")


def union_all(items):
    return m3d.Manifold.batch_boolean(items, m3d.OpType.Add)


def box(dx, dy, dz, x=0.0, y=0.0, z=0.0):
    return m3d.Manifold.cube([dx, dy, dz], center=False).translate([x, y, z])


def cyl_z(d, h, x=0.0, y=0.0, z=0.0, seg=SEG):
    return m3d.Manifold.cylinder(h, d / 2.0, d / 2.0, seg).translate([x, y, z])


def cyl_y(d, h, x=0.0, y=0.0, z=0.0, seg=SEG):
    # Cylinder along +Y starting at (x, y, z)
    return m3d.Manifold.cylinder(h, d / 2.0, d / 2.0, seg).rotate([-90, 0, 0]).translate([x, y, z])


def cyl_x(d, h, x=0.0, y=0.0, z=0.0, seg=SEG):
    # Cylinder along +X starting at (x, y, z)
    return m3d.Manifold.cylinder(h, d / 2.0, d / 2.0, seg).rotate([0, 90, 0]).translate([x, y, z])


def rrect_cs(w, h, r=3.0, seg=24):
    """2D CrossSection rounded rectangle from (0,0) to (w,h)."""
    pts = []
    r = min(r, w / 2.0 - 0.1, h / 2.0 - 0.1)
    corners = [
        (w - r, h - r, 0, math.pi / 2),
        (r, h - r, math.pi / 2, math.pi),
        (r, r, math.pi, 3 * math.pi / 2),
        (w - r, r, 3 * math.pi / 2, 2 * math.pi),
    ]
    n = max(4, seg // 4)
    for cx, cy, a0, a1 in corners:
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            pts.append([cx + r * math.cos(a), cy + r * math.sin(a)])
    return m3d.CrossSection([pts])


def slot_x(x0, x1, y, d, h, z=0.0):
    c0 = cyl_z(d, h, x0, y, z)
    c1 = cyl_z(d, h, x1, y, z)
    b = box(abs(x1 - x0), d, h, min(x0, x1), y - d / 2.0, z)
    return c0 + c1 + b


def slot_y(x, y0, y1, d, h, z=0.0):
    c0 = cyl_z(d, h, x, y0, z)
    c1 = cyl_z(d, h, x, y1, z)
    b = box(d, abs(y1 - y0), h, x - d / 2.0, min(y0, y1), z)
    return c0 + c1 + b


def profile_2d_pts():
    # (y_radial, z_height) — solid 18 mm middle structural web fully encloses dovetails & nut traps
    return [
        [0.0, 0.0],
        [OUTER_SHELL_T, 0.0],
        [OUTER_SHELL_T, Z_BACKING_TOP],
        [WALL_TOTAL_T, Z_BACKING_TOP],
        [WALL_TOTAL_T, Z_MAIN_BOT],
        [OUTER_SHELL_T, Z_MAIN_BOT],
        [OUTER_SHELL_T, EXT_DEPTH],
        [0.0, EXT_DEPTH],
    ]


def extrude_profile_x(length):
    # Profile is in (Y, Z); extrude along +X from 0..length
    cs = m3d.CrossSection([profile_2d_pts()])
    # extrude along +Z, then rotate so (x_cs->Y, y_cs->Z, z_ext->X)
    # In manifold: rotate([90,0,90]) maps (x,y,z)->(z, x, y)
    return m3d.Manifold.extrude(cs, length).rotate([90, 0, 90])


def dovetail_3d(tol=0.0):
    yc = OUTER_SHELL_T + 5.0
    pts = [
        [-0.5, yc - DT_W_BASE / 2.0 - tol],
        [DT_LEN + tol, yc - DT_W_TIP / 2.0 - tol],
        [DT_LEN + tol, yc + DT_W_TIP / 2.0 + tol],
        [-0.5, yc + DT_W_BASE / 2.0 + tol],
    ]
    cs = m3d.CrossSection([pts])
    z0 = Z_BACKING_TOP + 2.0 - tol
    h = (Z_MAIN_BOT - 2.0) - (Z_BACKING_TOP + 2.0) + 2 * tol
    return m3d.Manifold.extrude(cs, h).translate([0, 0, z0])


def joint_bolt_holes(x_center):
    cuts = []
    nut_d = M3_NUT_AF / math.cos(math.radians(30))
    for zb in [Z_BACKING_TOP + 8.0, Z_MAIN_BOT - 8.0]:
        cuts.append(cyl_y(M3_CLEAR, WALL_TOTAL_T + 2 * EPS, x_center, -EPS, zb))
        cuts.append(cyl_y(nut_d, 4.5, x_center, WALL_TOTAL_T - 4.0, zb, seg=6))
    return union_all(cuts)


def segment_mounting_holes(L):
    cuts = []
    for i in (1, 2):
        xh = L * i / 3.0
        # 1. Rear retainer insert (Z=0 face, centered in 8 mm outer wall)
        cuts.append(cyl_z(M3_INSERT_D, M3_INSERT_H + EPS, xh, OUTER_SHELL_T / 2.0, -EPS))
        # 2. Main board front-access insert in Z=44.5 mm ledge
        cuts.append(cyl_z(M3_INSERT_D, M3_INSERT_H + EPS, xh, OUTER_SHELL_T + 5.0, Z_MAIN_BOT - M3_INSERT_H))
        # 3. Radial Kmart adapter lock bolt at Z=67 mm
        cuts.append(cyl_y(M3_CLEAR, OUTER_SHELL_T + 2 * EPS, xh, -EPS, Z_KMART_BOLT))
        cuts.append(cyl_y(M3_CSK_D, 2.4 + EPS, xh, -EPS, Z_KMART_BOLT))
    return union_all(cuts)


def build_straight_segment(L, vented=False, cable_notch=False):
    body = extrude_profile_x(L) + dovetail_3d(0.0).translate([L, 0, 0])
    cuts = [
        dovetail_3d(DT_TOL),
        joint_bolt_holes(DT_LEN / 2.0),
        joint_bolt_holes(L + DT_LEN / 2.0),
        segment_mounting_holes(L),
    ]
    if vented:
        for xv in [L * 0.25, L * 0.50, L * 0.75]:
            slot = m3d.Manifold.cube([22.0, WALL_TOTAL_T + 6.0, 5.5], center=True).rotate([25, 0, 0]).translate([xv, WALL_TOTAL_T / 2.0, Z_BACKING_TOP + 15.0])
            cuts.append(slot)
    if cable_notch:
        cuts.append(box(14.0, WALL_TOTAL_T + 2 * EPS, 14.0 + EPS, L / 2.0 - 7.0, -EPS, -EPS))
        for dx in (-14.0, 14.0):
            cuts.append(cyl_y(4.2, 12.0, L / 2.0 + dx, OUTER_SHELL_T - 2.0, Z_BACKING_TOP + 10.0))
    return body - union_all(cuts)


def build_corner_segment():
    # Arm A along +X (0..CORNER_ARM), outer face Y=0, mitered at X=Y
    arm_a_raw = extrude_profile_x(CORNER_ARM)
    clip_a = m3d.Manifold.extrude(
        m3d.CrossSection([[[-0.1, -0.1], [CORNER_ARM + 1, -0.1], [CORNER_ARM + 1, WALL_TOTAL_T + 1], [WALL_TOTAL_T + 1, WALL_TOTAL_T + 1]]]),
        EXT_DEPTH + 2,
    ).translate([0, 0, -1])
    arm_a = arm_a_raw ^ clip_a

    # Arm B along +Y (0..CORNER_ARM), outer face X=0
    # Mirror/rotate Arm A so outer face is at X=0 and inner face is at X=WALL_TOTAL_T
    # extrude_profile_x gives X=0..L, Y=0..18, Z=0..75. Rotate -90 about Z -> X'=Y (0..18), Y'=-X (-L..0), then translate Y by +L
    arm_b_raw = extrude_profile_x(CORNER_ARM).rotate([0, 0, -90]).translate([0, CORNER_ARM, 0])
    clip_b = m3d.Manifold.extrude(
        m3d.CrossSection([[[-0.1, -0.1], [WALL_TOTAL_T + 1.1, WALL_TOTAL_T + 1], [WALL_TOTAL_T + 1, CORNER_ARM + 1], [-0.1, CORNER_ARM + 1]]]),
        EXT_DEPTH + 2,
    ).translate([0, 0, -1])
    arm_b = arm_b_raw ^ clip_b

    # Solid corner gusset inside 30 mm cavity
    gusset = m3d.Manifold.extrude(
        m3d.CrossSection([[[0, 0], [32, 0], [32, WALL_TOTAL_T - OUTER_SHELL_T], [WALL_TOTAL_T - OUTER_SHELL_T, 32], [0, 32]]]),
        CAVITY_DEPTH,
    ).translate([OUTER_SHELL_T, OUTER_SHELL_T, Z_BACKING_TOP])

    body = arm_a + arm_b + gusset + dovetail_3d(0.0).translate([CORNER_ARM, 0, 0])

    cuts = [
        dovetail_3d(DT_TOL).rotate([0, 0, -90]).translate([0, CORNER_ARM, 0]),
        joint_bolt_holes(CORNER_ARM + DT_LEN / 2.0),
        joint_bolt_holes(DT_LEN / 2.0).rotate([0, 0, -90]).translate([0, CORNER_ARM, 0]),
        # Rear retainer inserts
        cyl_z(M3_INSERT_D, M3_INSERT_H + EPS, CORNER_ARM * 0.55, OUTER_SHELL_T / 2.0, -EPS),
        cyl_z(M3_INSERT_D, M3_INSERT_H + EPS, OUTER_SHELL_T / 2.0, CORNER_ARM * 0.55, -EPS),
        # Main board front-access ledge inserts
        cyl_z(M3_INSERT_D, M3_INSERT_H + EPS, CORNER_ARM * 0.55, OUTER_SHELL_T + 5.0, Z_MAIN_BOT - M3_INSERT_H),
        cyl_z(M3_INSERT_D, M3_INSERT_H + EPS, OUTER_SHELL_T + 5.0, CORNER_ARM * 0.55, Z_MAIN_BOT - M3_INSERT_H),
        # Radial Kmart adapter lock bolts
        cyl_y(M3_CLEAR, OUTER_SHELL_T + 2 * EPS, CORNER_ARM * 0.55, -EPS, Z_KMART_BOLT),
        cyl_y(M3_CSK_D, 2.4 + EPS, CORNER_ARM * 0.55, -EPS, Z_KMART_BOLT),
        cyl_x(M3_CLEAR, OUTER_SHELL_T + 2 * EPS, -EPS, CORNER_ARM * 0.55, Z_KMART_BOLT),
        cyl_x(M3_CSK_D, 2.4 + EPS, -EPS, CORNER_ARM * 0.55, Z_KMART_BOLT),
    ]
    return body - union_all(cuts)


def build_retainer_clip():
    clip_w, clip_l, base_t = 22.0, 28.0, 3.5
    body = (
        box(clip_w, clip_l, base_t)
        + box(clip_w, 12.0, CLEAT_RECESS, 0, clip_l - 12.0, 0)
        + box(4.0, clip_l - 20.0, CLEAT_RECESS - base_t, clip_w / 2.0 - 2.0, 10.0, base_t)
    )
    cuts = cyl_z(M3_CLEAR, base_t + 2 * EPS, clip_w / 2.0, 4.0, -EPS) + cyl_z(M3_CSK_D, 2.2 + EPS, clip_w / 2.0, 4.0, -EPS)
    return body - cuts


def build_adapter_straight():
    # Recessed inside X=8.2..24.2 mm so Kmart frame rests DIRECTLY on Z=75.0 mm rim (exact 90.0 mm total!)
    cw, flange_w, flange_t, tab_t, tab_h = 26.0, 16.0, 4.0, 7.5, 11.0
    body = (
        m3d.Manifold.extrude(rrect_cs(flange_w, cw, 2.0), flange_t).translate([8.2, 0.0, 0.0])
        + box(tab_t, cw - 4.0, tab_h, 8.2, 2.0, flange_t - EPS)
    )
    cuts = slot_x(11.5, 20.5, cw / 2.0, WOOD_CLEAR, flange_t + 1.0, -0.5) + cyl_x(M3_INSERT_D, 5.8, 8.2 - EPS, cw / 2.0, 8.0)
    return body - cuts


def build_adapter_corner():
    # Recessed inside X>=8.2, Y>=8.2 mm so Kmart frame rests directly on Z=75.0 mm rim
    arm, flange_w, bt, tab_t, tab_h = 58.0, 16.0, 4.0, 7.5, 11.0
    diag = m3d.CrossSection([[[flange_w - 2, flange_w - 2], [arm - 20, flange_w - 2], [flange_w - 2, arm - 20]]])
    base_cs = rrect_cs(arm - 8.2, flange_w, 2.0) + rrect_cs(flange_w, arm - 8.2, 2.0) + diag
    body = (
        m3d.Manifold.extrude(base_cs, bt).translate([8.2, 8.2, 0.0])
        + box(22.0, tab_t, tab_h, 32.0, 8.2, bt - EPS)
        + box(tab_t, 22.0, tab_h, 8.2, 32.0, bt - EPS)
    )
    cuts = (
        slot_x(26.0, 46.0, 15.5, WOOD_CLEAR, bt + 1.0, -0.5)
        + slot_y(15.5, 26.0, 46.0, WOOD_CLEAR, bt + 1.0, -0.5)
        + cyl_y(M3_INSERT_D, 5.8, 45.1, 8.2 - EPS, 8.0)
        + cyl_x(M3_INSERT_D, 5.8, 8.2 - EPS, 45.1, 8.0)
    )
    return body - cuts


def build_shim_pack():
    parts = []
    for i, st in enumerate([1.0, 2.0, 3.0]):
        sh = m3d.Manifold.extrude(rrect_cs(26.0, 22.0, 2.5), st) - slot_x(13.0, 27.0, 11.0, 4.0, st + 1.0, -0.5)
        parts.append(sh.translate([i * 32.0, 0, 0]))
    return union_all(parts)


def build_service_foot():
    arm, wall, foot_h, pocket_d = 48.0, 5.0, 32.0, 16.0
    body = box(arm, arm, foot_h)
    cuts = box(arm, arm, pocket_d + 1.0, wall, wall, foot_h - pocket_d) + box(arm, arm, foot_h + 2 * EPS, 22.0, 22.0, -EPS)
    return body - cuts


def main():
    export_checked(build_corner_segment(), "01_frame_extension/frame_corner.stl")
    export_checked(build_straight_segment(HORIZ_LEN, False, False), "01_frame_extension/frame_horiz.stl")
    export_checked(build_straight_segment(HORIZ_LEN, True, False), "01_frame_extension/frame_horiz_vent.stl")
    export_checked(build_straight_segment(HORIZ_LEN, False, True), "01_frame_extension/frame_horiz_cable.stl")
    export_checked(build_straight_segment(VERT_LEN, False, False), "01_frame_extension/frame_vert.stl")
    export_checked(build_retainer_clip(), "01_frame_extension/frame_retainer.stl")

    export_checked(build_adapter_straight(), "05_frame_adapter/frame_adapter_clip_straight.stl")
    export_checked(build_adapter_corner(), "05_frame_adapter/frame_adapter_clip_corner.stl")
    export_checked(build_shim_pack(), "05_frame_adapter/frame_spacer_shim_pack.stl")
    export_checked(build_service_foot(), "05_frame_adapter/frame_service_foot.stl")


if __name__ == "__main__":
    main()
