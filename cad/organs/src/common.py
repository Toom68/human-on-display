import os, json, numpy as np, trimesh
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get('ORGAN_SRC', os.path.expanduser('~/organ_src'))
BUILD = os.path.join(ROOT, 'build')        # intermediate heightfields (gitignored)
STL = os.path.join(ROOT, 'stl')
RENDERS = os.path.join(ROOT, 'renders')
DATA = os.path.join(ROOT, 'data')
for d in (BUILD, STL, RENDERS, DATA):
    os.makedirs(d, exist_ok=True)

RES = 0.4  # mm heightfield node pitch for organs

R = trimesh.transformations.rotation_matrix
YFLIP = np.diag([1.0, -1.0, 1.0, 1.0])  # grid frame (Y down) -> STL frame (Y up)


SIMPLIFY_TOL = 0.02   # mm, manifold-preserving decimation (far below FDM resolution)


def export(mesh, sub, name, grid_frame=True):
    """Write binary STL. Grid-frame meshes (Y down) are mirrored to Y-up for slicers."""
    import hf
    m = hf.from_mf(hf.to_mf(mesh).simplify(SIMPLIFY_TOL))
    if grid_frame:
        m.apply_transform(YFLIP)
    p = os.path.join(STL, sub)
    os.makedirs(p, exist_ok=True)
    f = os.path.join(p, name)
    m.export(f)
    return f


def masked_smooth(A, mask, sigma):
    w = ndimage.gaussian_filter(mask.astype(float), sigma)
    s = ndimage.gaussian_filter(np.where(mask, A, 0.0), sigma)
    return np.where(mask, s / np.maximum(w, 1e-6), 0.0)


def cells_of(mask):
    return mask[:-1, :-1] | mask[1:, 1:] | mask[1:, :-1] | mask[:-1, 1:]


def clean_mask(m, open_px=1, min_area_px=60):
    m = ndimage.binary_opening(m, iterations=open_px) if open_px else m
    lab, n = ndimage.label(m)
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        keep = np.isin(lab, 1 + np.nonzero(sizes >= min_area_px)[0])
        m = keep
    return m


def disk(r_px):
    yy, xx = np.mgrid[-r_px:r_px + 1, -r_px:r_px + 1]
    return xx ** 2 + yy ** 2 <= r_px ** 2


def pleura_texture(shape, res, cell_mm, groove_mm, depth, seed, noise_amp=0.12):
    """Faint polygonal lobule network (Voronoi edges) + fine noise (mm)."""
    rng = np.random.default_rng(seed)
    ny, nx = shape
    W, Hh = nx * res, ny * res
    n = int(W * Hh / (cell_mm ** 2)) + 8
    pts = rng.uniform([0, 0], [W, Hh], (n, 2))
    yy, xx = np.mgrid[0:ny, 0:nx] * res
    d, _ = cKDTree(pts).query(np.column_stack([xx.ravel(), yy.ravel()]), k=2)
    edge = (d[:, 1] - d[:, 0]).reshape(shape)
    g = np.clip(1 - edge / groove_mm, 0, 1) ** 2 * depth
    noise = ndimage.gaussian_filter(rng.standard_normal(shape), 1.2 / res)
    noise = noise / (np.abs(noise).max() + 1e-9) * noise_amp
    return -g + noise


def write_json(name, obj):
    with open(os.path.join(DATA, name), 'w') as f:
        json.dump(obj, f, indent=1)
