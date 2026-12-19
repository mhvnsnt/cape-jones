#!/usr/bin/env python3
"""Lane C backend proof: god rays + occlusion/contact shadow + light wrap
on the EXISTING dojo-purple-lot frame (no redraw, no new art).
Screen-space techniques mirroring the registry:
 - god rays: radial zoom-blur of bright-source mask (GPU-Gems style),
   occluded by the character silhouette mask (shafts break around Jones)
 - occlusion: SSAO-style cavity darkening (blur(lum)-lum) + contact shadow
 - light wrap: dilated silhouette edge band tinted amber/purple (wrap/rim)
Sources detected from the frame itself: amber braziers L/R + back glow.
"""
import numpy as np
from PIL import Image, ImageFilter
import os, subprocess, sys

SRC = os.path.expanduser("~/workspace/cape-waves-dec19/laneA/dojo-purple-lot-frame.png")
OUT = os.path.dirname(os.path.abspath(__file__))
img = Image.open(SRC).convert("RGB")
W, H = img.size
a = np.asarray(img).astype(np.float32) / 255.0
lum = a @ np.array([0.299, 0.587, 0.114], np.float32)

def blur(x, r):
    im = Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255.0

def blur3(x, r):
    return np.stack([blur(x[..., i], r) for i in range(3)], -1)

# --- character silhouette mask (white suit + black cape, central region) ---
mx = a.max(-1); mn = a.min(-1); sat = mx - mn
suit = (mx > 0.42) & (sat < 0.22)
cape = (mx < 0.10)
yy, xx = np.mgrid[0:H, 0:W]
region = (xx > 470) & (xx < 830) & (yy > 120) & (yy < 640)
mask = ((suit | cape) & region).astype(np.float32)
mask = blur(mask, 3)
mask = (mask > 0.35).astype(np.float32)
# close holes: dilate-ish via blur+threshold twice
for _ in range(2):
    mask = (blur(mask, 6) > 0.28).astype(np.float32)
mask_soft = blur(mask, 2.5)
print(f"mask coverage {mask.mean():.3f}")

# --- light sources from frame: amber braziers ---
amber = np.clip((a[..., 0] - a[..., 2]) * 2.2, 0, 1) * np.clip(lum * 2.4, 0, 1)
amber[:80, :] = 0; amber[330:, :] = 0  # braziers live in back band
sources = [(150, 205), (905, 200)]  # measured brazier positions in frame
bright = np.clip(blur(amber, 6)*2.2,0,1)

def radial_rays(src, steps=42, decay=0.965, density=0.92):
    """Zoom-blur bright mask toward source point (screen-space god rays)."""
    sx, sy = src
    acc = np.zeros((H, W), np.float32)
    weight = 1.0
    coords_y, coords_x = yy.astype(np.float32), xx.astype(np.float32)
    for i in range(steps):
        t = 1.0 - density * (i / steps)
        xs = sx + (coords_x - sx) * t
        ys = sy + (coords_y - sy) * t
        xi = np.clip(xs.astype(int), 0, W - 1); yi = np.clip(ys.astype(int), 0, H - 1)
        acc += bright[yi, xi] * weight
        weight *= decay
    return acc / steps

rays = radial_rays(sources[0]) + radial_rays(sources[1])
rays = np.clip(rays * 6.0, 0, 1)

def cone(src, dst, halfw):
    sx,sy=src; dx,dy=dst
    vx,vy=dx-sx,dy-sy; L=np.hypot(vx,vy); vx/=L; vy/=L
    px,py=xx-sx,yy-sy
    along=(px*vx+py*vy)/L
    perp=np.abs(px*(-vy)+py*vx)
    width=18+halfw*np.clip(along,0,1)
    c=np.clip(1-perp/width,0,1)**2*np.clip(along,0,1)*np.clip(1.25-along,0,1)
    return c.astype(np.float32)
cones=cone(sources[0],(560,560),150)+cone(sources[1],(730,560),150)
rays=np.clip(rays+cones*0.95,0,1)
# OCCLUSION of shafts by character: rays die behind/around silhouette
occ = blur(mask, 7)
rays_occ = rays * (1.0 - 0.92 * occ)
# keep rays in upper/back air, fade on floor foreground
fade = np.clip(1.15 - yy / H * 1.05, 0.12, 1.0).astype(np.float32)
rays_occ *= fade

# --- contact shadow + cavity AO ---
cx, cy = 645, 598
dist = ((xx - cx) / 190.0) ** 2 + ((yy - cy) / 42.0) ** 2
contact = np.exp(-dist * 2.2).astype(np.float32)
contact_core = np.exp(-(((xx - cx) / 105.0) ** 2 + ((yy - (cy - 4)) / 24.0) ** 2) * 2.0)
cavity = np.clip(blur(lum, 9) - lum, 0, 1)  # SSAO-style concavity proxy
ao = 1.0 - 0.55 * np.clip(cavity * 3.0, 0, 0.6) * (1 - mask_soft)

# --- light wrap: edge band outside + just inside silhouette ---
dilated = blur(mask, 9)
band_out = np.clip(dilated - mask_soft, 0, 1)
band_in = np.clip(mask_soft - blur(mask, 5), 0, 1) * mask_soft
# wrap colour: amber from braziers blending to purple rim by height
wrap_col = np.zeros((H, W, 3), np.float32)
t = (yy / H)[..., None]
wrap_col[:] = np.array([1.0, 0.62, 0.28]) * (1 - t) + np.array([0.55, 0.30, 1.0]) * t

BLOOM=blur3(np.clip(a - 0.45, 0, 1) * amber[..., None], 10)
def compose(flicker=1.0):
    out = a.copy()
    out *= ao[..., None]                                   # occlusion/AO
    out *= (1 - 0.50 * contact - 0.38 * contact_core)[..., None]  # contact shadow
    ray_col = np.array([1.0, 0.66, 0.32], np.float32)
    out += (rays_occ * 0.85 * flicker)[..., None] * ray_col[None, None, :]  # god rays (additive)
    out += band_out[..., None] * wrap_col * 0.45 * flicker  # light wrap outside
    out += band_in[..., None] * wrap_col * 0.35             # wrap bleeding inside edge
    # gentle bloom on braziers only
    out += BLOOM * 0.7 * flicker
    return np.clip(out, 0, 1)

proof = compose()
Image.fromarray((proof * 255).astype(np.uint8)).save(f"{OUT}/backend-proof-still.png")
# side-by-side before/after, labelled by position only (no text burned over art)
sbs = np.concatenate([a, proof], axis=1)
Image.fromarray((sbs * 255).astype(np.uint8)).save(f"{OUT}/backend-proof-before-after.png")
# diagnostic: mask + rays (gate evidence, not beauty)
diag = np.stack([mask_soft, np.clip(rays_occ * 2, 0, 1), contact], -1)
Image.fromarray((np.clip(diag, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/backend-proof-diagnostic-mask-rays-contact.png")

# short mp4: brazier flicker drives rays/wrap/bloom (existing frame, no redraw)
os.makedirs(f"{OUT}/frames", exist_ok=True)
rng = np.random.default_rng(19)
for i in range(72):
    f = 1.0 + 0.10 * np.sin(i * 0.55) + 0.05 * np.sin(i * 1.7 + 1.3)
    fr = compose(flicker=float(f))
    Image.fromarray((fr * 255).astype(np.uint8)).save(f"{OUT}/frames/f{i:04d}.png")
subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i", f"{OUT}/frames/f%04d.png",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                f"{OUT}/backend-proof.mp4"], check=True, capture_output=True)
print("done", W, H)
