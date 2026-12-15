"""FLESH patches F1-F4: procedural membrane / adipose sculpts + 2-part press moulds.
Each patch = sheet between B (underside, faces the board/gear) and T = B + t (visible face).
B = mid-surface solved as a loaded membrane (Poisson: lap(B) = load) pinned at anchors -> sags between them.
t = thickness field: 0.6 mm feathered edges, thicker interior, fat lumps, hole rims. Volume tuned to target."""
import numpy as np, os, json
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve
import manifold3d as mf
import hf
from common import *
from mould import M4_CLR, SPRUE_D, VENT_D, CONE, perimeter_points

FR = 0.3            # grid resolution (mm)
EDGE_T = 0.6
BASE, TOPW, MARG = 5.0, 5.0, 14.0


def blob(shape, rx, ry, rough, seed):
    rng = np.random.default_rng(seed)
    ny, nx = shape
    Y, X = (np.mgrid[0:ny, 0:nx] - np.array([ny, nx])[:, None, None] / 2) * FR
    r = np.hypot(X / rx, Y / ry)
    n = ndimage.gaussian_filter(rng.standard_normal(shape), 6 / FR)
    n /= np.abs(n).max()
    return (r + rough * n) < 1.0, X, Y


def poisson(mask, fixed, fixed_val, load):
    """Solve lap(u) = load on mask with u = fixed_val on `fixed` and u = 0 outside mask."""
    mask = mask.copy(); mask[[0, -1], :] = False; mask[:, [0, -1]] = False
    idx = -np.ones(mask.shape, int)
    free = mask & ~fixed
    jj, ii = np.nonzero(free); n = len(jj); idx[jj, ii] = np.arange(n)
    rows, cols, vals = [np.arange(n)], [np.arange(n)], [np.full(n, -4.0)]
    rhs = np.full(n, load * FR * FR)
    for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        j2, i2 = jj + dj, ii + di
        k = idx[j2, i2]
        ok = k >= 0
        rows.append(np.arange(n)[ok]); cols.append(k[ok]); vals.append(np.ones(ok.sum()))
        fx = fixed[j2, i2] & ~ok
        rhs[fx] -= fixed_val[j2, i2][fx]
    A = sparse.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    u = np.where(fixed, fixed_val, 0.0)
    u[jj, ii] = spsolve(A, rhs)
    return u


def ellipse(X, Y, cx, cy, a, b, ang):
    c, s = np.cos(ang), np.sin(ang)
    u = (X - cx) * c + (Y - cy) * s; v = -(X - cx) * s + (Y - cy) * c
    return (u / a) ** 2 + (v / b) ** 2 < 1


def gear_mask(X, Y, cx, cy, r_root, r_tip, teeth):
    a = np.arctan2(Y - cy, X - cx); r = np.hypot(X - cx, Y - cy)
    prof = r_root + (r_tip - r_root) * np.clip(1.6 * np.cos(teeth * a / 1.0) + 0.3, 0, 1)
    return r < prof


def lumps(shape, X, Y, mask, n, rmin, rmax, hmin, hmax, seed):
    rng = np.random.default_rng(seed)
    out = np.zeros(shape)
    jj, ii = np.nonzero(ndimage.binary_erosion(mask, iterations=int(6 / FR)))
    for _ in range(n):
        k = rng.integers(len(jj)); cx, cy = X[jj[k], ii[k]], Y[jj[k], ii[k]]
        r = rng.uniform(rmin, rmax); h = rng.uniform(hmin, hmax)
        sx = r * rng.uniform(0.7, 1.3)
        out = np.maximum(out, h * np.exp(-(((X - cx) / sx) ** 2 + ((Y - cy) / r) ** 2) * 1.6))
    return out


def finish(spec, mask, X, Y, B, core_t, extra, holes, target):
    """Thickness = feathered core + extras; holes cut with feathered rims; scale core to hit target volume."""
    b = int(MARG / FR) // 3
    mask = mask & ~holes
    mask[:b] = mask[-b:] = False; mask[:, :b] = mask[:, -b:] = False
    mask = ndimage.binary_opening(mask, iterations=1)
    d = ndimage.distance_transform_edt(mask) * FR
    ramp = np.clip(d / 4.0, 0, 1) ** 0.8          # 0.6 mm edge -> full over 4 mm
    def tfield(s):
        return np.where(mask, EDGE_T + max(s * core_t - EDGE_T, 0.0) * ramp + s * extra * np.clip(d / 2.0, 0, 1), 0.0)
    lo, hi = 0.2, 6.0
    for _ in range(50):
        s = (lo + hi) / 2
        v = tfield(s).sum() * FR * FR / 1000
        lo, hi = (s, hi) if v < target else (lo, s)
    t = tfield(s)
    return mask, t, v, s


def F1(seed=1):
    shape = (int(92 / FR), int(126 / FR))
    mask, X, Y = blob(shape, 48, 33, 0.18, seed)
    anchors = [(-36, -18), (34, -21), (31, 19), (-33, 18)]
    fixed = np.zeros(shape, bool); fv = np.zeros(shape)
    for ax, ay in anchors:
        a = np.hypot(X - ax, Y - ay) < 5.5
        fixed |= a; fv[a] = 7.0
    B = poisson(mask | fixed, fixed, fv, load=0.004)
    rng = np.random.default_rng(seed + 10)
    holes = np.zeros(shape, bool)
    gy, gx = np.gradient(B)
    for _ in range(9):
        while True:
            cx, cy = rng.uniform(-30, 30), rng.uniform(-18, 18)
            if min(np.hypot(cx - a, cy - b) for a, b in anchors) > 14: break
        j, i = int((cy + shape[0] * FR / 2) / FR), int((cx + shape[1] * FR / 2) / FR)
        ang = np.arctan2(gy[j, i], gx[j, i]) + np.pi / 2
        holes |= ellipse(X, Y, cx, cy, rng.uniform(2.5, 6.5), rng.uniform(1.2, 3.0), ang)
    for ax, ay in anchors:
        holes |= np.hypot(X - ax, Y - ay) < 2.1                    # Ø4.2 post holes
    rim = np.zeros(shape)
    for ax, ay in anchors:
        rim = np.maximum(rim, 1.6 * np.clip(1 - (np.hypot(X - ax, Y - ay) - 2.1) / 4.5, 0, 1))
    hd = ndimage.distance_transform_edt(~holes) * FR
    rim = np.maximum(rim, 0.5 * np.clip(1 - hd / 2.5, 0, 1))      # rolled hole rims
    extra = rim + lumps(shape, X, Y, mask, 3, 3, 6, 0.6, 1.2, seed + 3)
    return dict(name='F1_web', B=B, X=X, Y=Y, mask=mask, extra=extra, core=1.2, holes=holes, target=6.0,
                anchors=[dict(x=a, y=b, post_hole_d=4.2, height=7.0) for a, b in anchors],
                note='Membrane stretched between 4 posts (M4 standoffs / gear axles). Post holes 4.2 mm.')


def F2(seed=2):
    shape = (int(100 / FR), int(108 / FR))
    mask, X, Y = blob(shape, 43, 39, 0.15, seed)
    gear = ndimage.binary_closing(gear_mask(X, Y, 0, 0, 22.0, 26.0, 14), iterations=2)
    fixed = gear.copy(); fv = np.where(gear, 7.0, 0.0)
    B = poisson(mask | gear, fixed, fv, load=0.02)
    B = ndimage.gaussian_filter(B, 0.6 / FR) * (mask | gear)
    holes = np.hypot(X, Y) < 3.0                                   # axle Ø6
    rng = np.random.default_rng(seed)
    for _ in range(3):
        a = rng.uniform(0, 2 * np.pi); rr = rng.uniform(31, 36)
        holes |= ellipse(X, Y, rr * np.cos(a), rr * np.sin(a), rng.uniform(2, 4), rng.uniform(1, 2), a + np.pi / 2)
    extra = lumps(shape, X, Y, gear, 7, 3, 7, 0.8, 2.0, seed + 5)
    return dict(name='F2_gearcap', B=B, X=X, Y=Y, mask=mask | gear, extra=extra, core=1.0, holes=holes, target=8.0,
                gear=dict(root_r=22.0, tip_r=26.0, teeth=14, face_height=7.0, axle_hole_d=6.0),
                note='Drapes over a ~52 mm OD gear (7 mm face) - underside is a gear-shaped socket; flesh "grown into" a jammed gear.')


def F3(seed=3):
    shape = (int(82 / FR), int(102 / FR))
    mask, X, Y = blob(shape, 39, 28, 0.22, seed)
    B = poisson(mask, np.zeros(shape, bool), np.zeros(shape), load=-0.006)   # gentle dome (lies over flat plate)
    holes = ellipse(X, Y, 14, 6, 3.0, 1.6, 0.6) | ellipse(X, Y, -18, -9, 2.2, 1.2, -0.4)
    extra = lumps(shape, X, Y, mask, 16, 3.5, 8, 1.2, 3.2, seed + 7)
    return dict(name='F3_fatpad', B=B, X=X, Y=Y, mask=mask, extra=extra, core=1.6, holes=holes, target=10.0,
                note='Adipose pad: lobulated fat lumps, lies over a flat plate/gear-field gap; translucent yellow fat pigment.')


def F4(seed=4):
    shape = (int(92 / FR), int(88 / FR))
    rng = np.random.default_rng(seed)
    ny, nx = shape
    Y, X = (np.mgrid[0:ny, 0:nx] - np.array([ny, nx])[:, None, None] / 2) * FR
    top = -36 + 2 * np.sin(X / 9)
    lobes = 30 + 7 * np.sin(X / 6.5 + 1) + 4 * np.sin(X / 3.1)
    width = 38 - 6 * np.clip((Y + 36) / 70, 0, 1)
    mask = (Y > top) & (Y < lobes) & (np.abs(X) < width)
    mask = ndimage.binary_opening(mask, iterations=3)
    anchors = [(-28, -31), (27, -31)]
    fixed = np.zeros(shape, bool); fv = np.zeros(shape)
    for ax, ay in anchors:
        a = np.hypot(X - ax, Y - ay) < 5
        fixed |= a; fv[a] = 6.0
    B = poisson(mask | fixed, fixed, fv, load=0.006)
    folds = 1.4 * np.clip((Y + 30) / 60, 0, 1) * np.sin(X / 4.2 + 0.3 * np.sin(Y / 7)) ** 2
    B = (B + folds) * mask
    holes = ellipse(X, Y, -10, 16, 3.5, 1.4, 1.4) | ellipse(X, Y, 15, 22, 2.5, 1.1, 1.7)
    for ax, ay in anchors:
        holes |= np.hypot(X - ax, Y - ay) < 2.1
    rim = sum(1.2 * np.clip(1 - (np.hypot(X - ax, Y - ay) - 2.1) / 4.0, 0, 1) for ax, ay in anchors)
    extra = rim + lumps(shape, X, Y, mask, 5, 2.5, 5, 0.5, 1.2, seed + 9) + 0.5 * folds
    return dict(name='F4_drape', B=B, X=X, Y=Y, mask=mask, extra=extra, core=1.0, holes=holes, target=7.0,
                anchors=[dict(x=a, y=b, post_hole_d=4.2, height=6.0) for a, b in anchors],
                note='Hangs from 2 posts at the top edge, gravity folds + ragged lobed lower edge (mount with Y-down = down).')


def press_mould(p, mask, B, T, origin):
    """Lower half: z in [-BASE, B]; upper half: z in [T, ztop]. Outside the patch T = B (land)."""
    name = p['name']
    jj, ii = np.nonzero(mask)
    x0 = origin[0] + FR * ii.min() - MARG; x1 = origin[0] + FR * ii.max() + MARG
    y0 = origin[1] + FR * jj.min() - MARG; y1 = origin[1] + FR * jj.max() + MARG
    pad = int(MARG / FR) + 2
    Bp, Tp, mp = np.pad(B, pad), np.pad(T, pad), np.pad(mask, pad)
    o = (origin[0] - pad * FR, origin[1] - pad * FR)
    ny, nx = Bp.shape
    Xg = o[0] + FR * np.arange(nx)[None, :]; Yg = o[1] + FR * np.arange(ny)[:, None]
    # spew/overflow groove 3 mm outside the outline in the lower half
    full = ndimage.binary_fill_holes(mp)
    ring = ndimage.binary_dilation(full, disk(int(4.2 / FR))) & ~ndimage.binary_dilation(full, disk(int(1.8 / FR)))
    Bl = np.where(ring, Bp - 1.5, Bp)
    xc = Xg[0, :-1] + FR / 2; yc = Yg[:-1, 0] + FR / 2
    cells = (xc[None, :] > x0) & (xc[None, :] < x1) & (yc[:, None] > y0) & (yc[:, None] < y1)
    zb = Bl.min() - BASE
    ztop = Tp.max() + TOPW
    low = hf.to_mf(hf.heightfield_solid(Bl, zb, cells, FR, o))
    up = hf.to_mf(hf.heightfield_solid(np.full_like(Tp, ztop), Tp, cells, FR, o))
    bolts = perimeter_points(x0, y0, x1, y1, 7.0, 40.0, skip_corner=18.0)
    c = 7.5
    cones = [(x0 + c, y0 + c), (x1 - c, y1 - c), (x1 - c, y0 + c), (x0 + c, y1 - c)]
    k = CONE
    low = low + mf.Manifold.batch_boolean([hf.cyl(k['r0'] - 1, k['h'] - 1, x, y, 0, r2=k['r1'] - 0.5) for x, y in cones], mf.OpType.Add)
    up = up - mf.Manifold.batch_boolean([hf.cyl(k['r0'] - 1 + k['clr'], k['h'] - 0.6, x, y, -0.01, r2=k['r1'] - 0.5 + k['clr'] - 0.2) for x, y in cones], mf.OpType.Add)
    bc = mf.Manifold.batch_boolean([hf.cyl(M4_CLR / 2, 200, x, y, -100) for x, y in bolts], mf.OpType.Add)
    low, up = low - bc, up - bc
    # sprue at thickest point, vents at local maxima of T (air traps under the upper half when poured upper-up)
    th = np.where(mp, Tp - Bp, 0)
    j, i = np.unravel_index(np.argmax(ndimage.gaussian_filter(th, 2)), th.shape)
    sx, sy = o[0] + FR * i, o[1] + FR * j
    Tm = np.where(mp, Tp, -1e9)
    peaks = (Tm == ndimage.maximum_filter(Tm, size=int(12 / FR))) & mp & ndimage.binary_erosion(mp, iterations=int(2 / FR))
    pj, pi = np.nonzero(peaks)
    order = np.argsort(Tm[pj, pi])[::-1]
    vents = []
    for q in order:
        vx, vy = o[0] + FR * pi[q], o[1] + FR * pj[q]
        if np.hypot(vx - sx, vy - sy) > 8 and all(np.hypot(vx - a, vy - b) > 8 for a, b in vents):
            vents.append((vx, vy))
        if len(vents) >= 6: break
    feed = [hf.cyl(SPRUE_D / 2, 200, sx, sy, -100)] + [hf.cyl(VENT_D / 2, 200, x, y, -100) for x, y in vents]
    up = up - mf.Manifold.batch_boolean(feed, mf.OpType.Add)
    lm = hf.from_mf(low); lm.apply_translation([0, 0, -lm.bounds[0, 2]])
    export(lm, 'flesh', f'{name}_press_mould_lower.stl')
    um = hf.from_mf(up); um.apply_transform(np.diag([1, 1, -1, 1.0])); um.apply_translation([0, 0, -um.bounds[0, 2]])
    export(um, 'flesh', f'{name}_press_mould_upper.stl', grid_frame=False)
    return dict(sprue=(round(sx, 1), round(sy, 1)), vents=[(round(a, 1), round(b, 1)) for a, b in vents])


def build(fn):
    p = fn()
    mask, t, v, s_ = finish(p, p['mask'], p['X'], p['Y'], p['B'], p['core'], p['extra'], p['holes'], p['target'])
    Bc = p['B'].copy()
    T = np.where(mask, Bc + t, Bc)
    origin = (float(p['X'][0, 0]), float(p['Y'][0, 0]))
    cells = mask[:-1, :-1] & mask[1:, 1:] & mask[1:, :-1] & mask[:-1, 1:]
    mesh = hf.heightfield_solid(np.where(mask, Bc + t, 0), np.where(mask, Bc, 0), cells, FR, origin)
    export(mesh, 'flesh', f"{p['name']}_master.stl")
    feed = press_mould(p, mask, Bc, T, origin)
    info = dict(name=p['name'], silicone_cm3=round(float(mesh.volume) / 1000, 2), target_cm3=p['target'],
                size_mm=[round(float(e), 1) for e in mesh.extents], min_edge_thickness_mm=EDGE_T,
                max_thickness_mm=round(float(t.max()), 2), thickness_scale=round(float(s_), 3), note=p['note'], feed=feed)
    for k in ('anchors', 'gear'):
        if k in p: info[k] = p[k]
    print(info)
    return info


if __name__ == '__main__':
    infos = [build(f) for f in (F1, F2, F3, F4)]
    write_json('flesh_info.json', infos)
