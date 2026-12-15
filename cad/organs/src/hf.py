"""Heightfield toolkit for organ masters + moulds.

Every organ master, mould block and lid in this package is a *heightfield solid*
(a surface z = f(x, y) over a flat base). Heightfields are by construction free of
undercuts along the mould pull axis (Z) and print with zero overhangs when the
flat base sits on the bed. Features (cones, bolt holes, ears, barbs) are added with
manifold3d booleans afterwards.
"""
import numpy as np
import numba
import trimesh
from scipy import ndimage

# ----------------------------------------------------------------------------- raster
@numba.njit(cache=True)
def _raster(V, F, W, H, zbuf, fid):
    for f in range(F.shape[0]):
        a, b, c = F[f, 0], F[f, 1], F[f, 2]
        x0, y0, z0 = V[a, 0], V[a, 1], V[a, 2]
        x1, y1, z1 = V[b, 0], V[b, 1], V[b, 2]
        x2, y2, z2 = V[c, 0], V[c, 1], V[c, 2]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        xmin = max(int(np.floor(min(x0, min(x1, x2)))), 0)
        xmax = min(int(np.ceil(max(x0, max(x1, x2)))), W - 1)
        ymin = max(int(np.floor(min(y0, min(y1, y2)))), 0)
        ymax = min(int(np.ceil(max(y0, max(y1, y2)))), H - 1)
        for py in range(ymin, ymax + 1):
            for px in range(xmin, xmax + 1):
                l0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / den
                l1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / den
                l2 = 1.0 - l0 - l1
                if l0 < -1e-6 or l1 < -1e-6 or l2 < -1e-6:
                    continue
                z = l0 * z0 + l1 * z1 + l2 * z2
                if z > zbuf[py, px]:
                    zbuf[py, px] = z
                    fid[py, px] = f


def raster(V, F, W, H):
    """Orthographic z-buffer. V already in pixel units (x right, y down image rows), larger z = nearer."""
    zbuf = np.full((H, W), -1e30)
    fid = np.full((H, W), -1, dtype=np.int64)
    _raster(np.ascontiguousarray(V, dtype=np.float64), np.ascontiguousarray(F, dtype=np.int64), W, H, zbuf, fid)
    return zbuf, fid


def depth_map(mesh, res, pad=2.0):
    """Front (max-z) heightfield of a mesh on an XY grid of node spacing `res` mm.
    Returns (Z, origin) where Z[j, i] is height at node (x0 + i*res, y0 + j*res); NaN = empty."""
    lo, hi = mesh.bounds
    x0, y0 = lo[0] - pad, lo[1] - pad
    nx = int(np.ceil((hi[0] - lo[0] + 2 * pad) / res)) + 1
    ny = int(np.ceil((hi[1] - lo[1] + 2 * pad) / res)) + 1
    V = np.column_stack([(mesh.vertices[:, 0] - x0) / res, (mesh.vertices[:, 1] - y0) / res, mesh.vertices[:, 2]])
    z, f = raster(V, mesh.faces, nx, ny)
    Z = np.where(f >= 0, z, np.nan)
    return Z, (x0, y0)

# ----------------------------------------------------------------------------- offsets
def sphere_erode(Hf, t, res, outside=0.0):
    """Inner offset surface of heightfield Hf by distance t (spherical structuring element):
    C(p) = min_q [Hf(q) - sqrt(t^2 - |p-q|^2)]. Every point of C is >= t from the Hf surface."""
    r = int(np.ceil(t / res))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1] * res
    d2 = xx ** 2 + yy ** 2
    fp = d2 <= t * t
    s = np.where(fp, np.sqrt(np.maximum(t * t - d2, 0)), 0.0)
    return ndimage.grey_erosion(Hf, footprint=fp, structure=s, mode='constant', cval=outside)


def sphere_dilate(Hf, t, res, outside=0.0):
    r = int(np.ceil(t / res))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1] * res
    d2 = xx ** 2 + yy ** 2
    fp = d2 <= t * t
    s = np.where(fp, np.sqrt(np.maximum(t * t - d2, 0)), 0.0)
    return ndimage.grey_dilation(Hf, footprint=fp, structure=s, mode='constant', cval=outside)

# ----------------------------------------------------------------------------- solids
def _fix_pinches(cm):
    """Remove diagonal-only cell contacts (non-manifold vertices) by filling a cell."""
    cm = cm.copy()
    for _ in range(100):
        a = cm[:-1, :-1]; b = cm[:-1, 1:]; c = cm[1:, :-1]; d = cm[1:, 1:]
        p1 = a & d & ~b & ~c
        p2 = b & c & ~a & ~d
        if not (p1.any() or p2.any()):
            break
        j, i = np.nonzero(p1)
        cm[j, i + 1] = True
        j, i = np.nonzero(p2)
        cm[j, i] = True
    return cm


def heightfield_solid(top, bottom, cells, res, origin=(0.0, 0.0), min_thick=0.05):
    """Watertight solid between node grids `bottom` <= z <= `top` over the boolean cell mask
    `cells` (shape (ny-1, nx-1)). Node (j, i) sits at (x0 + i*res, y0 + j*res)."""
    ny, nx = top.shape
    cells = _fix_pinches(np.asarray(cells, bool))
    if np.isscalar(bottom):
        bottom = np.full_like(top, float(bottom))
    used = np.zeros((ny, nx), bool)
    used[:-1, :-1] |= cells; used[:-1, 1:] |= cells; used[1:, :-1] |= cells; used[1:, 1:] |= cells
    top = np.where(used, np.maximum(top, bottom + min_thick), top)
    idx = -np.ones((ny, nx), np.int64)
    nj, ni = np.nonzero(used)
    n = len(nj)
    idx[nj, ni] = np.arange(n)
    x = origin[0] + ni * res
    y = origin[1] + nj * res
    V = np.vstack([np.column_stack([x, y, top[nj, ni]]), np.column_stack([x, y, bottom[nj, ni]])])
    cj, ci = np.nonzero(cells)
    v00 = idx[cj, ci]; v01 = idx[cj, ci + 1]; v10 = idx[cj + 1, ci]; v11 = idx[cj + 1, ci + 1]
    # node (j,i): x grows with i, y grows with j -> CCW seen from +z is 00,01,11 / 00,11,10
    Ft = np.vstack([np.column_stack([v00, v01, v11]), np.column_stack([v00, v11, v10])])
    Fb = Ft[:, ::-1] + n
    walls = []
    pad = np.pad(cells, 1)
    # boundary edges: for each cell side whose neighbour is empty
    # bottom side (j): edge v00->v01 ; neighbour cell (j-1)
    sides = [
        (~pad[0:-2, 1:-1], lambda j, i: (idx[j, i], idx[j, i + 1])),          # neighbour at j-1: edge 00->01
        (~pad[2:, 1:-1],   lambda j, i: (idx[j + 1, i + 1], idx[j + 1, i])),  # neighbour at j+1: edge 11->10
        (~pad[1:-1, 0:-2], lambda j, i: (idx[j + 1, i], idx[j, i])),          # neighbour at i-1: edge 10->00
        (~pad[1:-1, 2:],   lambda j, i: (idx[j, i + 1], idx[j + 1, i + 1])),  # neighbour at i+1: edge 01->11
    ]
    for nb, fn in sides:
        m = cells & nb
        j, i = np.nonzero(m)
        if len(j) == 0:
            continue
        a, b = fn(j, i)
        # top edge a->b runs CCW around the cell; outward wall: (b, a, a') and (b, a', b')
        walls.append(np.column_stack([b, a, a + n]))
        walls.append(np.column_stack([b, a + n, b + n]))
    F = np.vstack([Ft, Fb] + walls)
    m = trimesh.Trimesh(V, F, process=True)
    if m.volume < 0:
        m.invert()
    return m

# ----------------------------------------------------------------------------- manifold bridge
import manifold3d as mf


def to_mf(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))


def from_mf(M):
    mm = M.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=True)


def cyl(r, h, x=0, y=0, z=0, seg=48, r2=None):
    return mf.Manifold.cylinder(h, r, r if r2 is None else r2, seg).translate((x, y, z))


def box(x0, y0, z0, x1, y1, z1):
    return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def teardrop_x(r, length, x, y, z):
    """Horizontal hole along X with a 45deg teardrop roof (prints support-free, +Z = up)."""
    c = mf.Manifold.cylinder(length, r, r, 32).rotate((0, 90, 0))
    sq = mf.Manifold.cube((length, r * np.sqrt(2), r * np.sqrt(2))).translate((0, -r * np.sqrt(2) / 2, -r * np.sqrt(2) / 2))
    sq = sq.rotate((45, 0, 0))
    return (c + sq).translate((x, y, z))


def teardrop_y(r, length, x, y, z):
    return teardrop_x(r, length, 0, 0, 0).rotate((0, 0, 90)).translate((x, y, z))

# ----------------------------------------------------------------------------- validation
def validate(m, name, bed=180.0):
    ext = m.extents
    rep = dict(file=name, watertight=bool(m.is_watertight), winding_consistent=bool(m.is_winding_consistent),
               volume_cm3=round(float(m.volume) / 1000, 3), bbox_mm=[round(float(e), 2) for e in ext],
               triangles=int(len(m.faces)), fits_a1_mini=bool(max(ext) <= bed + 1e-6))
    try:
        rep['manifold3d_ok'] = to_mf(m).status() == mf.Error.NoError
    except Exception as e:  # pragma: no cover
        rep['manifold3d_ok'] = False
    return rep
