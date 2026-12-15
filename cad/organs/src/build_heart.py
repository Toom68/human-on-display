"""HEART master: NIH 3DPX-022787 (CC0) -> 130 mm tall half-relief heightfield.
Outputs solid master + 6 mm hollow-skin master + rib-groove centrelines JSON + heightfields (build/heart.npz)."""
import numpy as np, trimesh, os
from scipy import ndimage
import hf
from common import *

HEIGHT = 130.0          # organ height (mm), incl. great-vessel stubs
PROTRUDE = 40.0         # max protrusion incl. flange (mm) — W15 ribcage envelope is 40 mm
TF = 3.0                # flange lip thickness (mm)
FW = 5.0                # flange lip width beyond silhouette (mm)
ZCUT = -2.0             # cut plane depth in source-at-130mm frame (keeps vessel stubs)
MIRROR = True           # LAYOUT.md wants apex down-LEFT; anatomical anterior view has apex down-right
WALL = 6.0              # hollow skin wall (mm)
BOARD_C = (190.0, 240.0)  # LAYOUT.md heart centre (Y-down)
# W15 ribcage (origin/w15-ribcage-devin cad/ribcage/scad): ACTIVE_RIB_YS = [46,20,-6,-32] (local Y-up) -> board y = 240 - Y;
# ribs pivot at local x = -54 and arch rightward; Bezier/polyline tip U = 80/95/90/78 -> tip local x = U - 54.
RIB_Y_BOARD = [194.0, 220.0, 246.0, 272.0]
RIB_X_END = [26.0, 41.0, 36.0, 24.0]
RIB_IDS = ['L1_upper', 'L2_main_clamp', 'L3_mid', 'L4_bent_misfit']
GROOVE_D, GROOVE_W = 1.2, 6.0


def load():
    m = trimesh.load(os.path.join(SRC, 'heart.obj'), force='mesh', skip_materials=True)
    m.apply_translation(-m.bounds.mean(0))
    m.apply_scale(HEIGHT / m.extents[1])
    m.vertices = m.vertices @ R(-np.pi / 2, [0, 1, 0])[:3, :3].T   # source +X = anterior -> +Z
    m.vertices[:, 1] *= -1                                         # Y down (grid frame)
    if MIRROR:
        m.vertices[:, 0] *= -1
    m.invert() if MIRROR else None
    return m


def build():
    m = load()
    Z, (x0, y0) = hf.depth_map(m, RES, pad=FW + 6)
    Zf = np.nan_to_num(Z, nan=-1e9)
    org = clean_mask(Zf > ZCUT + 0.3, 1, 80)
    raw = np.where(org, Zf - ZCUT, 0.0)
    raw = masked_smooth(raw, org, 0.6)
    k = (PROTRUDE - TF) / raw.max()
    ny, nx = raw.shape
    # local origin: centre of organ footprint bbox
    jj, ii = np.nonzero(org)
    cx = x0 + RES * (ii.min() + ii.max()) / 2
    cy = y0 + RES * (jj.min() + jj.max()) / 2
    ox, oy = x0 - cx, y0 - cy
    X = ox + RES * np.arange(nx)[None, :]
    Y = oy + RES * np.arange(ny)[:, None]
    # rib grooves (in local coords, Y down; board y -> local y = y - 240)
    groove = np.zeros_like(raw)
    lines = []
    for n, yb in enumerate(RIB_Y_BOARD):
        yl = yb - BOARD_C[1]
        row = int(round((yl - oy) / RES))
        cols = np.nonzero(org[row])[0]
        xl0 = ox + RES * cols.min() + 2.0
        xl1 = min(RIB_X_END[n] - 2.0, ox + RES * cols.max() - 2.0)
        xs = np.clip(X, xl0, xl1)
        d = np.hypot(X - xs, Y - yl)
        taper = np.clip((xl1 - X) / 8.0, 0, 1) * np.clip((X - xl0 + 2) / 4.0, 0, 1)
        prof = np.where(d < GROOVE_W / 2, 0.5 * (1 + np.cos(np.pi * d / (GROOVE_W / 2))), 0.0)
        groove = np.maximum(groove, GROOVE_D * prof * np.maximum(taper, (d > 0)*0))
        lines.append((n, yb, yl, xl0, xl1))
    Horg = np.where(org, TF + k * raw - groove, 0.0)
    flange = ndimage.binary_closing(ndimage.binary_dilation(org, disk(int(FW / RES))), disk(4))
    flange = ndimage.binary_fill_holes(flange)
    H = np.where(org, Horg, np.where(flange, TF, 0.0))
    # hollow skin
    G = np.where(org, Horg, 0.0)
    C = hf.sphere_erode(G, WALL, RES)
    core = ndimage.binary_opening(C > 0.8, iterations=2)
    C = np.where(core, C, 0.0)
    np.savez_compressed(os.path.join(BUILD, 'heart.npz'), H=H, C6=C, org=org, flange=flange,
                        origin=np.array([ox, oy]), res=RES, tf=TF)
    cells = cells_of(flange)
    solid = hf.heightfield_solid(H, 0.0, cells, RES, (ox, oy))
    hollow = hf.heightfield_solid(H, C, cells, RES, (ox, oy))
    export(solid, 'heart', 'heart_master_solid.stl')
    export(hollow, 'heart', 'heart_master_hollow_6mm.stl')
    # groove centreline JSON (sample the groove floor)
    out = dict(description='Heart rib-groove centrelines (groove floor). local = heart master frame, origin at '
               'footprint bbox centre, X right, Y DOWN (LAYOUT.md convention), Z forward off board (flange back = 0). '
               'board = LAYOUT.md Y-down board coords (heart centre (190,240)). STL files are exported Y-UP: '
               'stl_y = -local_y.', groove_depth_mm=GROOVE_D, groove_width_mm=GROOVE_W,
               rib_source='origin/w15-ribcage-devin cad/ribcage/scad/ribcage_params.scad ACTIVE_RIB_YS=[46,20,-6,-32] (Y-up local) -> board y 194/220/246/272; tips from ribcage_parts.scad RIB1-4_PTS',
               mirrored_from_anatomical=MIRROR, grooves=[])
    from scipy.ndimage import map_coordinates
    for n, yb, yl, xl0, xl1 in lines:
        xs = np.arange(xl0, xl1 + 1e-6, 2.0)
        zs = map_coordinates(H, [(yl - oy) / RES * np.ones_like(xs), (xs - ox) / RES], order=1)
        out['grooves'].append(dict(id=RIB_IDS[n], board_y=yb, points_local=[[round(float(a), 2), round(yl, 2), round(float(z), 2)] for a, z in zip(xs, zs)],
                                   points_board=[[round(float(a + BOARD_C[0]), 2), yb, round(float(z), 2)] for a, z in zip(xs, zs)]))
    write_json('heart_rib_grooves.json', out)
    info = dict(k_depth=float(k), footprint_w=float(RES * (ii.max() - ii.min())), footprint_h=float(RES * (jj.max() - jj.min())),
                max_protrusion=float(H.max()), hollow_open_back_area_cm2=float(core.sum() * RES * RES / 100))
    print(info)
    return info


if __name__ == '__main__':
    build()
