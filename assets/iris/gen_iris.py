"""Procedural iris texture generator for HUMAN ON DISPLAY eyes.
PRINT SIZE: 11mm diameter iris for the 24mm printed eyeballs (W7) under 10-12mm cabochons (W19 correction).
1200px = ~2800dpi at 11mm — more than print resolution, downscale-free.
Dominant+crossed eyes use complete acrylic reborn doll eyes (materials research); printed irises are
for REV4, trapped, hidden. Variants still generated for all five in case plans change.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import os

def polar_noise(seed, size, radial_freqs, angular_falloff=0.5):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64)
    cx = cy = size / 2
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx**2 + dy**2) / (size / 2)  # 0..1
    th = np.arctan2(dy, dx)
    img = np.zeros((size, size))
    # radial fibers: sum of angular noise modulated along radius
    for freq, amp in radial_freqs:
        noise = rng.normal(0, 1, (size // 4, size // 4))
        noise_img = np.array(Image.fromarray((noise * 127 + 128).astype(np.uint8)).resize((size, size), Image.BILINEAR), dtype=np.float64) / 128 - 1
        img += amp * noise_img
    return r, th, img

def fibrous_iris(seed, size=1200, hue=(32, 90, 85), hue2=(70, 130, 110), cloud=0.0, damage=0.0, pale=0.0):
    """Generate a fibrous iris. hue/hue2 = base RGB-ish tones mixed radially."""
    rng = np.random.default_rng(seed)
    r, th, base = polar_noise(seed, size, [(1, 1)])
    # angular fiber structure: many thin radial streaks with random intensity variation
    n_fibers = 420
    fiber_phase = rng.uniform(0, 2 * np.pi, n_fibers)
    fiber_freq = rng.uniform(0.5, 2.0, n_fibers)
    fiber_amp = rng.uniform(0.2, 1.0, n_fibers) ** 2
    fibers = np.zeros((size, size))
    # bundle fibers into octaves for speed
    for group in range(8):
        idx = range(group * n_fibers // 8, (group + 1) * n_fibers // 8)
        acc = np.zeros((size, size))
        for i in idx:
            acc += fiber_amp[i] * np.sin(th * (60 + 40 * fiber_freq[i]) + fiber_phase[i] + r * 3.5 * fiber_freq[i])
        fibers += acc / len(idx)
    fibers = fibers * 0.5 + 0.5  # 0..1
    # radial streak stretching: fibers fade at pupil edge and outer edge
    pupil_r, iris_r = 0.21, 1.0
    mask = np.clip((r - pupil_r) / 0.06, 0, 1) * np.clip((iris_r - r) / 0.02, 0, 1)
    # collarette ring (zigzag autonomic nerve wreath) at ~0.45r
    coll = np.exp(-((r - 0.45) ** 2) / (2 * 0.04**2)) * (0.6 + 0.4 * np.sin(th * 23 + seed))
    # contraction furrows: radial brightness modulation stronger near collarette
    furrow = 1 + 0.25 * fibers * np.exp(-((r - 0.5) ** 2) / (2 * 0.2**2))
    # base color radial gradient
    t = np.clip((r - pupil_r) / (iris_r - pupil_r), 0, 1)
    img = np.zeros((size, size, 3))
    for c in range(3):
        inner = hue[c] / 255 * (0.6 + 0.4 * fibers)
        outer = hue2[c] / 255 * (0.5 + 0.5 * base / (base.max() + 1e-9) if base.max() != 0 else hue2[c] / 255)
        col = inner * (1 - t[..., None].squeeze() if c == 0 else 1) if False else None
        img[..., c] = (hue[c] * (1 - t) + hue2[c] * t) / 255
    # apply fiber brightness + furrows
    lum = (0.55 + 0.45 * fibers) * furrow
    img *= lum[..., None]
    # collarette brightening
    img += (coll[..., None] * 0.18 * np.array([1.0, 0.95, 0.8]))
    # crypts: many small soft-edged irregular dark pits clustered mid-iris
    crypt_field = np.zeros((size, size))
    for _ in range(90 if damage < 0.5 else 130):
        a0 = rng.uniform(0, 2 * np.pi); width = rng.uniform(0.008, 0.05); r0 = rng.uniform(0.32, 0.75); rl = rng.uniform(0.04, 0.18)
        ang = np.abs((th - a0 + np.pi) % (2 * np.pi) - np.pi)
        wob = 1 + 0.6 * np.sin(r * 40 + a0 * 7)  # irregular edges
        wedge = (ang < width * wob) & (r > r0) & (r < r0 + rl)
        depth = rng.uniform(0.25, 0.6)
        # soft falloff instead of hard edge
        soft = np.clip((rl - (r - r0)) / (rl * 0.4), 0, 1) * np.clip((width * wob - ang) / (width * wob * 0.5 + 1e-9), 0, 1)
        crypt_field = np.maximum(crypt_field, soft * wedge * depth)
    img *= (1 - crypt_field)[..., None]
    # pigment blotches: uneven melanin concentration
    for _ in range(14):
        a0 = rng.uniform(0, 2 * np.pi); r0 = rng.uniform(0.35, 0.85); rad = rng.uniform(0.06, 0.2)
        ang = np.abs((th - a0 + np.pi) % (2 * np.pi) - np.pi)
        blob = np.exp(-((ang / 0.3) ** 2 + ((r - r0) / rad) ** 2))
        tint = rng.uniform(0.75, 1.0)
        img[..., 0] *= 1 - blob * (1 - tint) * 0.5
        img[..., 2] *= 1 - blob * (1 - tint) * 0.3
    # limbal ring (dark outer edge)
    limbal = np.clip((r - 0.82) / 0.18, 0, 1) ** 1.5
    img *= (1 - 0.75 * limbal)[..., None]
    # pupil zone darkening blend
    inner_shadow = np.clip((0.34 - r) / 0.13, 0, 1)
    img *= (1 - 0.55 * inner_shadow)[..., None]
    # cloudiness (REV4): milky haze, strongest central-peripheral arcus
    if cloud > 0:
        haze = cloud * (0.5 + 0.5 * np.exp(-((r - 0.62) ** 2) / (2 * 0.18**2)))
        img = img * (1 - haze[..., None]) + haze[..., None] * np.array([0.82, 0.84, 0.82])
    # pale (hidden eye): wash out + odd cool tone
    if pale > 0:
        img = img * (1 - pale) + pale * np.array([0.75, 0.78, 0.8])
    # damage (crossed eye): darken + bloodshot tint bleeding from one quadrant
    if damage > 0:
        quad = (th > 0.5) & (th < 1.8)
        img[..., 0] += damage * 0.12 * quad
        img[..., 1] *= (1 - damage * 0.25 * quad)
        img[..., 2] *= (1 - damage * 0.3 * quad)
        img *= (1 - damage * 0.25)
    img = np.clip(img * 255, 0, 255).astype(np.uint8)
    im = Image.fromarray(img)
    # circular mask with transparent exterior
    mask_im = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask_im)
    d.ellipse([size * (0.5 - iris_r / 2), size * (0.5 - iris_r / 2), size * (0.5 + iris_r / 2), size * (0.5 + iris_r / 2)], fill=255)
    im.putalpha(mask_im)
    # pupil hole: transparent center so cabochon backing shows dark / or print black
    d2 = ImageDraw.Draw(im)
    pr = size * pupil_r / 2 * 1.15
    d2.ellipse([size / 2 - pr, size / 2 - pr, size / 2 + pr, size / 2 + pr], fill=(2, 2, 3, 255))
    return im

variants = {
    "iris_dominant": dict(seed=11, hue=(52, 102, 96), hue2=(88, 140, 120)),          # blue-grey green, vivid
    "iris_rev4":     dict(seed=23, hue=(80, 95, 92), hue2=(100, 115, 108), cloud=0.55), # clouded older eye
    "iris_crossed":  dict(seed=37, hue=(70, 80, 74), hue2=(95, 105, 95), damage=0.8),   # damaged
    "iris_trapped":  dict(seed=41, hue=(60, 88, 82), hue2=(80, 110, 96)),               # muted
    "iris_hidden":   dict(seed=53, hue=(96, 100, 96), hue2=(120, 126, 118), pale=0.45), # pale strange
}
for name, kw in variants.items():
    im = fibrous_iris(**kw)
    im.save(f"assets/iris/{name}.png")
    print("saved", name)
# contact sheet
sheet = Image.new("RGBA", (1200 * 3, 1200 * 2), (20, 20, 22, 255))
for i, name in enumerate(variants):
    im = Image.open(f"assets/iris/{name}.png")
    sheet.paste(im, ((i % 3) * 1200, (i // 3) * 1200), im)
sheet.resize((1350, 900)).save("assets/iris/contact_sheet.png")
print("contact sheet done")
