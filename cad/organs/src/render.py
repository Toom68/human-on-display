"""Software renderer (numba z-buffer, orthographic, Lambert + rim) for multi-view sheets."""
import numpy as np, trimesh, os, sys, glob
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import hf
from common import STL, RENDERS, R

LIGHT = np.array([-0.4, 0.5, 0.75]); LIGHT /= np.linalg.norm(LIGHT)


def shade(mesh, Rm, px=600, color=(0.75, 0.45, 0.42), margin=0.06):
    V = mesh.vertices @ Rm[:3, :3].T
    N = mesh.face_normals @ Rm[:3, :3].T
    lo, hi = V.min(0), V.max(0)
    span = max(hi[0] - lo[0], hi[1] - lo[1]) * (1 + 2 * margin)
    s = px / span
    c = (lo + hi) / 2
    P = np.column_stack([(V[:, 0] - c[0]) * s + px / 2, -(V[:, 1] - c[1]) * s + px / 2, V[:, 2]])
    z, f = hf.raster(P, mesh.faces, px, px)
    img = np.ones((px, px, 3))
    ok = f >= 0
    n = N[f[ok]]
    lam = np.clip(n @ LIGHT, 0, 1)
    spec = np.clip(n @ (LIGHT + [0, 0, 1]) / np.linalg.norm(LIGHT + [0, 0, 1]), 0, 1) ** 30
    col = np.array(color)[None, :] * (0.25 + 0.75 * lam[:, None]) + 0.25 * spec[:, None]
    img[ok] = np.clip(col, 0, 1)
    return img, 1 / s


VIEWS = {
    'front': np.eye(4),
    'front-3/4': R(np.radians(-35), [0, 1, 0]) @ R(np.radians(25), [1, 0, 0]),
    'side': R(np.radians(-90), [0, 1, 0]),
    'top': R(np.radians(90), [1, 0, 0]),
    'back': R(np.pi, [0, 1, 0]),
}


def sheet(files, out, title, views=('front', 'front-3/4', 'side', 'back'), color=(0.75, 0.45, 0.42), px=420):
    ms = [trimesh.load(f) for f in files]
    fig, ax = plt.subplots(len(ms), len(views), figsize=(3.2 * len(views), 3.3 * len(ms)), squeeze=False)
    for r, (f, m) in enumerate(zip(files, ms)):
        for c, v in enumerate(views):
            img, mmpx = shade(m, VIEWS[v], px, color)
            ax[r, c].imshow(img); ax[r, c].set_xticks([]); ax[r, c].set_yticks([])
            if r == 0: ax[r, c].set_title(v)
            if c == 0: ax[r, c].set_ylabel(os.path.basename(f).replace('.stl', ''), fontsize=7)
        ax[r, -1].text(0.98, 0.02, '%.0f x %.0f x %.0f mm' % tuple(m.extents), transform=ax[r, -1].transAxes, ha='right', fontsize=7)
    fig.suptitle(title, y=0.995)
    fig.tight_layout(rect=[0, 0, 1, max(0.92, 1.0 - 0.5 / (3.3 * len(ms)))])
    fig.savefig(out, dpi=90); plt.close(fig)


def turntable(f, out, n=8, color=(0.75, 0.45, 0.42), px=300, tilt=20):
    m = trimesh.load(f)
    fig, ax = plt.subplots(1, n, figsize=(2.4 * n, 2.6))
    for i in range(n):
        Rm = R(np.radians(tilt), [1, 0, 0]) @ R(2 * np.pi * i / n, [0, 1, 0])
        img, _ = shade(m, Rm, px, color)
        ax[i].imshow(img); ax[i].axis('off'); ax[i].set_title('%d°' % (360 * i / n), fontsize=8)
    fig.suptitle(os.path.basename(f)); fig.tight_layout(); fig.savefig(out, dpi=90); plt.close(fig)
