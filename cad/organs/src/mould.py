"""Generic 2-part heightfield mould: cavity block (front of organ) + swappable lids (solid / core).
Organ frame (grid): X right, Y down, Z forward; organ back/parting plane z=0; organ occupies 0<=z<=H.
Block = solid between H and ZTOP inside a rectangle (cavity opens towards -Z = towards the lid).
Lid = plate -LT<=z<=0 (+ core boss 0<=z<=C for hollow casts).
Print: block upside-down (outer face on bed, cavity up); lids back-on-bed (parting face/boss up).
All features are vertical holes, upward-opening pockets, cones narrowing upward or 45deg teardrops -> no supports."""
import numpy as np, trimesh
import manifold3d as mf
from scipy import ndimage
from skimage import measure
import hf
from common import *

FLOOR = 4.0       # block wall above highest organ point
MARGIN = 16.0     # rectangle margin around flange
LT = 6.0          # lid plate thickness
BOLT_INSET = 7.0
M4_CLR = 4.5
SPRUE_D = 7.0
VENT_D = 2.5
CLAMP_LAND = 10.0
CONE = dict(h=5.0, r0=5.0, r1=2.5, clr=0.2)


def pad_to_rect(arrs, origin, res, margin):
    pad = int(np.ceil(margin / res)) + 1
    out = [np.pad(a, pad) for a in arrs]
    return out, (origin[0] - pad * res, origin[1] - pad * res)


def rect_cells(shape, origin, res, x0, y0, x1, y1):
    ny, nx = shape
    xc = origin[0] + res * (np.arange(nx - 1) + 0.5)
    yc = origin[1] + res * (np.arange(ny - 1) + 0.5)
    return (xc[None, :] > x0) & (xc[None, :] < x1) & (yc[:, None] > y0) & (yc[:, None] < y1)


def perimeter_points(x0, y0, x1, y1, inset, pitch, skip_corner=22.0):
    pts = []
    for (ax, ay, bx, by) in [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]:
        L = np.hypot(bx - ax, by - ay)
        n = max(1, int(round((L - 2 * skip_corner) / pitch)))
        for t in np.linspace(skip_corner, L - skip_corner, n + 1) if n > 0 else [L / 2]:
            px = ax + (bx - ax) * t / L; py = ay + (by - ay) * t / L
            # inset towards the centre
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if ay == by: py += inset if py < cy else -inset
            else: px += inset if px < cx else -inset
            pts.append((px, py))
    # dedupe
    out = []
    for p in pts:
        if all(np.hypot(p[0] - q[0], p[1] - q[1]) > 5 for q in out): out.append(p)
    return out


def flange_vents(flange, org, origin, res, n=8):
    m = ndimage.binary_erosion(flange & ~ndimage.binary_dilation(org, disk(int(1.5 / res))), disk(int(1.5 / res)))
    cs = measure.find_contours(np.pad(ndimage.binary_erosion(flange, disk(int(2.0 / res))), 1).astype(float), 0.5)
    c = max(cs, key=len) - 1
    idx = np.linspace(0, len(c), n, endpoint=False).astype(int)
    pts = [(origin[0] + res * c[k, 1], origin[1] + res * c[k, 0]) for k in idx]
    return pts


def core_vents(C, origin, res, max_n=6):
    """Air traps under a core boss when the mould is poured lid-up: local MINIMA of C (dimples in the
    core surface are local high points of the cavity ceiling)."""
    core = C > 0
    inner = ndimage.binary_erosion(core, disk(int(4 / res)))
    sz = int(10 / res) | 1
    mn = ndimage.minimum_filter(np.where(core, C, 1e9), size=sz)
    mean = ndimage.uniform_filter(np.where(core, C, 0.0), size=sz) / np.maximum(ndimage.uniform_filter(core.astype(float), size=sz), 1e-6)
    cand = inner & (C <= mn + 1e-6) & (mean - C > 0.8)
    lab, n = ndimage.label(cand)
    pts = []
    if n:
        com = ndimage.center_of_mass(cand, lab, range(1, n + 1))
        depth = ndimage.mean(mean - C, lab, range(1, n + 1))
        for k in np.argsort(depth)[::-1][:max_n]:
            j, i = com[k]
            pts.append((origin[0] + res * i, origin[1] + res * j))
    return pts


class Mould:
    def __init__(self, name, H, flange, org, origin, res=RES, cores=None, pins=(), pin_d=3.4, tf=0.0):
        (H, flange, org, *cs), o = pad_to_rect([H, flange.astype(np.uint8), org.astype(np.uint8)] + [c for c in (cores or {}).values()], origin, res, MARGIN)
        self.name, self.H, self.flange, self.org, self.o, self.res = name, H, flange.astype(bool), org.astype(bool), o, res
        self.cores = dict(zip((cores or {}).keys(), cs))
        self.pins, self.pin_d, self.tf = list(pins), pin_d, tf
        jj, ii = np.nonzero(self.flange)
        self.x0 = o[0] + res * ii.min() - MARGIN; self.x1 = o[0] + res * ii.max() + MARGIN
        self.y0 = o[1] + res * jj.min() - MARGIN; self.y1 = o[1] + res * jj.max() + MARGIN
        self.ztop = float(H.max()) + FLOOR
        self.bolts = perimeter_points(self.x0, self.y0, self.x1, self.y1, BOLT_INSET, 42.0)
        c = 8.0
        self.cones = [(self.x0 + c, self.y0 + c), (self.x1 - c, self.y1 - c), (self.x1 - c, self.y0 + c), (self.x0 + c, self.y1 - c)]
        Hf = np.where(self.org, self.H, 0)
        j, i = np.unravel_index(np.argmax(Hf), Hf.shape)
        self.sprue_solid = (o[0] + res * i, o[1] + res * j)
        self.vents_flange = flange_vents(self.flange, self.org, o, res)
        self.cells = rect_cells(H.shape, o, res, self.x0, self.y0, self.x1, self.y1)

    # ------------------------------------------------------------------ parts (organ frame, manifold)
    def block(self):
        ny, nx = self.H.shape
        bot = np.where(self.flange, self.H, 0.0)
        b = hf.to_mf(hf.heightfield_solid(np.full_like(self.H, self.ztop), bot, self.cells, self.res, self.o))
        cuts = [hf.cyl(M4_CLR / 2, self.ztop + 2, x, y, -1) for x, y in self.bolts]
        # counterbores from the outer face so standard M4x30 bolts reach (10 mm clamp land left)
        cuts += [hf.cyl(4.75, self.ztop, x, y, CLAMP_LAND) for x, y in self.bolts if self.ztop > CLAMP_LAND + 4]
        k = CONE
        cuts += [hf.cyl(k['r0'] + k['clr'], k['h'] + 0.4, x, y, -0.01, r2=k['r1'] + k['clr'] - 0.4 * (k['r0'] - k['r1']) / k['h']) for x, y in self.cones]
        b = b - mf.Manifold.batch_boolean(cuts, mf.OpType.Add)
        if self.pins:   # pins that form the flange bolt holes in the silicone (stand on the flange pocket floor)
            b = b + mf.Manifold.batch_boolean([hf.cyl(self.pin_d / 2, self.tf + 0.01, x, y, 0) for x, y in self.pins], mf.OpType.Add)
        return b

    def lid(self, core=None):
        top = np.zeros_like(self.H) if core is None else self.cores[core]
        l = hf.to_mf(hf.heightfield_solid(top, -LT, self.cells, self.res, self.o))
        k = CONE
        l = l + mf.Manifold.batch_boolean([hf.cyl(k['r0'], k['h'], x, y, 0, r2=k['r1']) for x, y in self.cones], mf.OpType.Add)
        cuts = [hf.cyl(M4_CLR / 2, 60, x, y, -LT - 1) for x, y in self.bolts]
        if core is None:
            sx, sy = self.sprue_solid; vents = self.vents_flange
        else:
            C = self.cores[core]
            j, i = np.unravel_index(np.argmax(np.where(C > 0, ndimage.distance_transform_edt(C > 0) * C, 0)), C.shape)
            sx, sy = self.o[0] + self.res * i, self.o[1] + self.res * j
            vents = self.vents_flange + core_vents(C, self.o, self.res)
        cuts.append(hf.cyl(SPRUE_D / 2, 80, sx, sy, -LT - 1))
        cuts.append(hf.cyl(SPRUE_D, SPRUE_D / 2 + 0.01, sx, sy, -LT - 0.01, r2=SPRUE_D / 2))   # pour funnel (45deg)
        cuts += [hf.cyl(VENT_D / 2, 80, x, y, -LT - 1) for x, y in vents]
        self.last_feed = dict(sprue=(round(sx, 1), round(sy, 1)), vents=[(round(x, 1), round(y, 1)) for x, y in vents])
        return l - mf.Manifold.batch_boolean(cuts, mf.OpType.Add)

    # ------------------------------------------------------------------ print-frame export
    def export_block(self, M, sub, fname):
        m = hf.from_mf(M)
        m.apply_transform(np.diag([1, 1, -1, 1.0]))      # grid->STL y flip + 180deg about X: outer face on bed
        m.apply_translation([0, 0, -m.bounds[0, 2]])
        return export(m, sub, fname, grid_frame=False), m

    def export_lid(self, M, sub, fname):
        m = hf.from_mf(M)
        m.apply_translation([0, 0, LT])
        return export(m, sub, fname, grid_frame=True), m
