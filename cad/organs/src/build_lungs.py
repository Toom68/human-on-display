"""LUNG masters: NIH 3DPX-023883 (CC BY 4.0, BoardCerts) -> right 150 mm / left 110 mm half-relief.
Solid master + inflatable hollow masters (2.5 / 3.0 mm wall) + backing plate (air barb, M3 nut traps)
+ clamp collar. Heightfields saved to build/lung_R.npz, build/lung_L.npz for the mould builder."""
import numpy as np, trimesh, os, json
from scipy import ndimage
from skimage import measure
import manifold3d as mf
import hf
from common import *

TF, FW = 5.0, 10.0           # rear flange thickness / width (FABRICATION.md 1.6: 5-6 mm rear flange)
WALLS = (2.5, 3.0)
INFL = 15.0                  # forward inflation target (mm)
PLATE_T, COLLAR_T = 6.0, 8.0
M3_CLR, NUT_AF, NUT_H = 3.4, 6.0, 2.6
BOLT_PITCH = 24.0
# pair-scale (both lungs 240 mm tall, source centred) landmarks, Y down, +Z anterior
ZCUT = -5.0
CARINA_Y, TRACHEA_HW = -8.0, 10.0
SIDES = {
    # name: (sign of x, target height, protrusion incl. flange, board centre, layout rotation note, stubs)
    'R': dict(sign=-1, target=150.0, protrude=30.0, board=(710, 440), name='lung_R_big',
              note='LAYOUT lungBIG (710,440): rotate slightly off vertical when mounting (suggest 8-12 deg)',
              stubs=[('pulmonary_artery', (-27, 0), (-2.5, -13), 5.5), ('pulmonary_vein', (-25, 30), (-2.5, 35), 4.5)]),
    'L': dict(sign=1, target=110.0, protrude=26.0, board=(400, 470), name='lung_L_small',
              note='LAYOUT lungSMALL (400,470): lying ~sideways (rotate ~70-90 deg when mounting)',
              stubs=[('pulmonary_artery', (27, -2), (2.5, -15), 5.5), ('pulmonary_vein', (26, 32), (2.5, 37), 4.5)]),
}


def load_pair():
    cache = os.path.join(BUILD, 'lung_pair.npz')
    if os.path.exists(cache):
        d = np.load(cache)
        return trimesh.Trimesh(d['v'], d['f'], process=False)
    m = trimesh.load(os.path.join(SRC, 'lung.obj'), force='mesh', skip_materials=True)
    m.apply_translation(-m.bounds.mean(0))
    m.apply_scale(240.0 / m.extents[1])
    m.vertices[:, 1] *= -1
    np.savez(cache, v=m.vertices, f=m.faces)
    return m


def stub_field(X, Y, p0, p1, r):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0; L = np.linalg.norm(d); u = d / L
    t = (X - p0[0]) * u[0] + (Y - p0[1]) * u[1]
    perp = np.abs((X - p0[0]) * u[1] - (Y - p0[1]) * u[0])
    inside = (t >= 0) & (t <= L) & (perp < r)
    return np.where(inside, 0.9 * r + np.sqrt(np.maximum(r * r - perp ** 2, 0)), 0.0), inside


def ring_points(mask, offset_px, pitch_mm):
    ring = ndimage.binary_dilation(mask, disk(offset_px))
    cs = measure.find_contours(np.pad(ring, 1).astype(float), 0.5)
    c = max(cs, key=len) - 1
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))] * RES
    n = max(6, int(seg[-1] / pitch_mm))
    s = np.linspace(0, seg[-1], n, endpoint=False)
    return np.column_stack([np.interp(s, seg, c[:, 1]), np.interp(s, seg, c[:, 0])])  # (i, j) px


def plate_and_collar(nm, H, org, flange, origin, holes, inlet, core, ox, oy):
    ny, nx = H.shape
    X = ox + RES * np.arange(nx)[None, :]; Y = oy + RES * np.arange(ny)[:, None]
    outline = ndimage.binary_dilation(flange, disk(int(1.0 / RES)))
    # two board-mounting ears (wood screws) at the left/right extremes, outside the clamp collar
    jj, ii = np.nonzero(outline)
    ears = []
    for i in (ii.min(), ii.max()):
        j = int(np.median(jj[ii == i]))
        di = -1 if i == ii.min() else 1
        ears.append((ox + RES * (i + di * int(6 / RES)), oy + RES * j))
    pm_mask = outline.copy()
    for ex, ey in ears:
        pm_mask |= (X - ex) ** 2 + (Y - ey) ** 2 <= 8.0 ** 2
    pm_mask = ndimage.binary_closing(pm_mask, disk(int(8 / RES)))
    pm_mask = ndimage.binary_fill_holes(pm_mask)
    # plate in organ grid frame: z in [-PLATE_T, 0]
    plate = hf.to_mf(hf.heightfield_solid(np.zeros_like(H), -PLATE_T, cells_of(pm_mask), RES, (ox, oy)))
    cut = [hf.cyl(2.2, PLATE_T + 2, ex, ey, -PLATE_T - 1) for ex, ey in ears]
    cut += [hf.cyl(2.2, 2.2, ex, ey, -2.2, r2=4.4) for ex, ey in ears]   # countersink on front face
    for (hx, hy) in holes:
        cut.append(hf.cyl(M3_CLR / 2, PLATE_T + 2, hx, hy, -PLATE_T - 1))
        cut.append(mf.Manifold.cylinder(NUT_H, NUT_AF / np.sqrt(3), NUT_AF / np.sqrt(3), 6).translate((hx, hy, -PLATE_T - 0.01)))
    ix, iy = inlet
    cut.append(hf.cyl(1.75, PLATE_T + 2, ix, iy, -PLATE_T - 1))
    # air-distribution grooves on the front face (stop the membrane sealing the inlet on exhale)
    for ang in (0, 90):
        L = 0
        for s in np.arange(0, 80, RES):
            px = ix + s * np.cos(np.radians(ang)); py = iy + s * np.sin(np.radians(ang))
            j = int(round((py - oy) / RES)); i = int(round((px - ox) / RES))
            if not (0 <= j < ny and 0 <= i < nx and core[j, i]): break
            L = s
        L2 = 0
        for s in np.arange(0, 80, RES):
            px = ix - s * np.cos(np.radians(ang)); py = iy - s * np.sin(np.radians(ang))
            j = int(round((py - oy) / RES)); i = int(round((px - ox) / RES))
            if not (0 <= j < ny and 0 <= i < nx and core[j, i]): break
            L2 = s
        L, L2 = max(L - 4, 0), max(L2 - 4, 0)
        g = hf.box(-L2, -1.0, -1.0, L, 1.0, 0.5)
        cut.append(g.rotate((0, 0, ang)).translate((ix, iy, 0)))
    plate = plate - mf.Manifold.batch_boolean(cut, mf.OpType.Add)
    # barb (6 mm ID tube, A08 lung branch) on the back face pointing -Z
    barb = hf.cyl(6.0, 3.0, ix, iy, -PLATE_T - 3.0)                              # boss
    barb += hf.cyl(3.5, 14.0, ix, iy, -PLATE_T - 17.0)                           # shank OD 7.0
    for zt in (-PLATE_T - 9.0, -PLATE_T - 15.0):
        barb += hf.cyl(3.5, 2.5, ix, iy, zt, r2=3.9)                            # ribs to OD 7.8 (tip side narrow)
    barb -= hf.cyl(1.75, 30, ix, iy, -PLATE_T - 20)
    plate = plate + barb
    plate -= hf.cyl(1.75, 30, ix, iy, -PLATE_T - 20)
    # print frame: front face on bed, barb up
    pm = hf.from_mf(plate)
    pm.apply_transform(np.diag([1, 1, -1, 1.0]))   # grid->STL (y flip) then 180deg about X
    pm.apply_translation([0, 0, -pm.bounds[0, 2]])
    export(pm, 'lungs', f'{nm}_backing_plate.stl', grid_frame=False)
    # collar: ring over flange, inner edge 0.4 mm off the silhouette
    ring = ndimage.binary_opening(outline & ~ndimage.binary_dilation(org, disk(1)), disk(4))
    col = hf.to_mf(hf.heightfield_solid(np.full_like(H, TF + COLLAR_T), TF, cells_of(ring), RES, (ox, oy)))
    col -= mf.Manifold.batch_boolean([hf.cyl(M3_CLR / 2, 30, hx, hy, 0) for hx, hy in holes], mf.OpType.Add)
    cm = hf.from_mf(col)
    cm.apply_translation([0, 0, -TF])
    export(cm, 'lungs', f'{nm}_clamp_collar.stl')
    return pm, cm


def build_side(pair, key):
    cfg = SIDES[key]
    sg = cfg['sign']
    # 1) iterate scale until the lung body (stubs excluded) is exactly target tall
    s = cfg['target'] / 200.0
    for _ in range(3):
        m = pair.copy(); m.vertices = m.vertices * s
        Z, (x0, y0) = hf.depth_map(m, RES, pad=FW + 6)
        ny, nx = Z.shape
        X = x0 + RES * np.arange(nx)[None, :]; Y = y0 + RES * np.arange(ny)[:, None]
        Zf = np.nan_to_num(Z, nan=-1e9)
        keep = (sg * X > 0.0) & ~((np.abs(X) < TRACHEA_HW * s) & (Y < CARINA_Y * s))
        org = clean_mask((Zf > ZCUT * s + 0.3) & keep, 1, 200)
        lab, n = ndimage.label(org)
        org = lab == (1 + np.argmax(ndimage.sum(org, lab, range(1, n + 1))))
        jj = np.nonzero(org.any(1))[0]
        hgt = RES * (jj.max() - jj.min())
        if abs(hgt - cfg['target']) < 0.6:
            break
        s *= cfg['target'] / hgt
    raw = masked_smooth(np.where(org, Zf - ZCUT * s, 0.0), org, 0.6)
    k = (cfg['protrude'] - TF) / raw.max()
    Hl = k * raw
    # 3) pleura texture (lobule polygons + fine noise), faded near silhouette
    edge = ndimage.distance_transform_edt(org) * RES
    tex = pleura_texture(org.shape, RES, cell_mm=7.0 * s / 0.75, groove_mm=0.7, depth=0.35, seed=7 if key == 'R' else 11)
    Hl = Hl + tex * np.clip((edge - 1.5) / 3.0, 0, 1)
    # 4) vessel stubs (pulmonary artery above / vein below bronchus) — procedural, source model has none
    stubm = np.zeros_like(org)
    for nmv, p0, p1, r in cfg['stubs']:
        f, ins = stub_field(X, Y, np.array(p0) * s, np.array(p1) * s, r * s)
        Hl = np.where(f > Hl, f, Hl)
        stubm |= ins
    org = org | stubm
    Horg = np.where(org, TF + np.maximum(Hl, 0.3), 0.0)
    flange = ndimage.binary_fill_holes(ndimage.binary_closing(ndimage.binary_dilation(org, disk(int(FW / RES))), disk(6)))
    H = np.where(org, Horg, np.where(flange, TF, 0.0))
    # local origin = organ bbox centre
    jj, ii = np.nonzero(org)
    cx = x0 + RES * (ii.min() + ii.max()) / 2; cy = y0 + RES * (jj.min() + jj.max()) / 2
    ox, oy = x0 - cx, y0 - cy
    # flange bolt ring (mid-flange)
    rp = ring_points(org, int(FW / 2 / RES), BOLT_PITCH)
    holes = [(ox + RES * i, oy + RES * j) for i, j in rp]
    G = np.where(org, Horg, 0.0)
    Cs = {}
    for t in WALLS:
        C = hf.sphere_erode(G, t, RES)
        core = ndimage.binary_opening(C > 0.6, iterations=2)
        Cs[t] = np.where(core, C, 0.0)
    core = Cs[WALLS[0]] > 0
    dt = ndimage.distance_transform_edt(core)
    j, i = np.unravel_index(np.argmax(dt), dt.shape)
    inlet = (ox + RES * i, oy + RES * j)
    nm = cfg['name']
    np.savez_compressed(os.path.join(BUILD, f'lung_{key}.npz'), H=H, C25=Cs[2.5], C30=Cs[3.0], org=org, flange=flange,
                        origin=np.array([ox, oy]), res=RES, tf=TF, holes=np.array(holes), inlet=np.array(inlet))
    cells = cells_of(flange)
    hole_cut = mf.Manifold.batch_boolean([hf.cyl(M3_CLR / 2, 20, hx, hy, -5) for hx, hy in holes], mf.OpType.Add)
    out = {}
    for tag, bot in [('solid', 0.0), ('hollow_2p5mm', Cs[2.5]), ('hollow_3p0mm', Cs[3.0])]:
        mm = hf.from_mf(hf.to_mf(hf.heightfield_solid(H, bot, cells, RES, (ox, oy))) - hole_cut)
        export(mm, 'lungs', f'{nm}_master_{tag}.stl')
    plate_and_collar(nm, H, org, flange, (ox, oy), holes, inlet, core, ox, oy)
    area = {t: float((Cs[t] > 0).sum() * RES * RES) for t in WALLS}
    info = dict(name=nm, scale_from_source_pair240=float(s), depth_compression_k=float(k),
                organ_w=float(RES * (ii.max() - ii.min())), organ_h=float(RES * (jj.max() - jj.min())),
                max_protrusion=float(H.max()), flange_bolts=len(holes),
                inflatable_area_cm2={str(t): round(a / 100, 1) for t, a in area.items()},
                inflation_volume_paraboloid_ml_at_15mm={str(t): round(0.5 * a * INFL / 1000, 1) for t, a in area.items()},
                air_inlet_local_mm=[round(inlet[0], 1), round(inlet[1], 1)], board_centre=cfg['board'], placement_note=cfg['note'])
    print(info)
    return info


if __name__ == '__main__':
    pair = load_pair()
    infos = [build_side(pair, k) for k in ('R', 'L')]
    write_json('lungs_info.json', infos)
