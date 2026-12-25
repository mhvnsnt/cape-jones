#!/usr/bin/env python3
"""Redraw y348.75 p+30 only (quantized repeat of y337.5, ahash dist 0).
Usage: process_redraw_y348_75.py <raw_uid> <out_path>
Magenta flood key + enclosed pockets + despill + measured cowl correction
to (90,30,90) + alpha restore + scale lock h1090-1120 + RGB unsharp x3.
Same pipeline as process_p30_front.py. Raw 1280x1920 resized once to 800x1200.
— Muse Cape"""
import sys, glob, json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
uid, out_path = sys.argv[1], sys.argv[2]
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

raw_path = glob.glob(ROOT + f"proof/drawn-p30-front/raw/*-{uid}.webp")[0]
a = np.array(Image.open(raw_path).convert("RGB").resize((800, 1200), Image.LANCZOS)).astype(float)
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
bg_like = (g < 90) & (r > g + 80) & (b > g + 60) & (r > 110)
lab, n = ndimage.label(bg_like)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border))
enc = bg_like & ~bg
lab_e, n_e = ndimage.label(enc)
pocket_px = 0
if n_e:
    means = np.asarray(ndimage.mean(r, lab_e, range(1, n_e + 1)))
    gmeans = np.asarray(ndimage.mean(g, lab_e, range(1, n_e + 1)))
    sizes_e = np.asarray(ndimage.sum(enc, lab_e, range(1, n_e + 1)))
    pocket = np.isin(lab_e, np.where((means > 140) | ((sizes_e > 50) & (means > 120)) | ((means > 120) & (gmeans < 12)))[0] + 1)
    pocket_px = int(pocket.sum())
    bg = bg | pocket
alpha = np.where(bg, 0, 255).astype(float)
fringe = ndimage.binary_dilation(bg, iterations=1) & ~bg & bg_like
alpha[fringe] = 0
out = np.dstack([a, alpha])
edge = ndimage.binary_dilation(bg, iterations=2) & (alpha > 0)
for c in (0, 2):
    cap = out[:, :, 1] + 60
    sel = edge & (out[:, :, c] > cap) & (out[:, :, 1] < 90)
    out[:, :, c][sel] = cap[sel]
mask = purple_mask(out)
lab2, n2 = ndimage.label(mask)
sizes = ndimage.sum(mask, lab2, range(1, n2 + 1))
comp = np.isin(lab2, np.argsort(-sizes)[:2] + 1)
before_mode = mode_of(out, comp)
before_mean = out[:, :, :3][comp].mean(axis=0)
dil = ndimage.binary_dilation(comp, iterations=2)
rgb = out[:, :, :3]; rr, gg, bb = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
e2 = dil & ~comp & (out[:, :, 3] > 80) & (rr >= gg) & (bb >= gg) & (rgb.max(axis=2) > 35) & (rgb.max(axis=2) < 210)
src = np.array(before_mode, float); tgt = np.array(TARGET, float)
for region, w in ((comp, 1.0), (e2, 0.6)):
    corrected = tgt + (rgb[region] - src) * 0.5
    rgb[region] = rgb[region] * (1 - w) + corrected * w
out[:, :, :3] = np.clip(rgb, 0, 255)
out[:, :, 3][comp] = 255
Image.fromarray(out.astype(np.uint8), "RGBA").save(out_path)

# scale lock h1090-1120, register to h1105 top52 if outside
im = Image.open(out_path).convert("RGBA")
bb = im.getchannel("A").getbbox(); h = bb[3] - bb[1]
reg = {"bbox_before": list(bb), "height_before": h, "registered": False}
if not (1090 <= h <= 1120):
    crop = im.crop(bb); nh = 1105; nw = round(crop.width * nh / h)
    crop = crop.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (800, 1200), (0, 0, 0, 0))
    canvas.alpha_composite(crop, ((800 - nw) // 2, 52)); canvas.save(out_path)
    reg.update({"registered": True, "target_height": 1105, "target_top": 52, "scale": round(nh / h, 4)})
bb2 = Image.open(out_path).convert("RGBA").getchannel("A").getbbox()
reg.update({"bbox_after": list(bb2), "height_after": bb2[3] - bb2[1], "top_after": bb2[1]})

im = Image.open(out_path).convert("RGBA")
for _ in range(3):
    r_, g_, b_, a_ = im.split()
    rgb_ = Image.merge("RGB", (r_, g_, b_)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    im = Image.merge("RGBA", (*rgb_.split(), a_))
im.save(out_path)

a2 = np.array(Image.open(out_path).convert("RGBA")).astype(float)
m2 = purple_mask(a2)
lab3, n3 = ndimage.label(m2)
s3 = ndimage.sum(m2, lab3, range(1, n3 + 1))
comp2 = np.isin(lab3, np.argsort(-s3)[:2] + 1)
semi = int(((a2[:, :, 3] > 20) & (a2[:, :, 3] < 235) & m2).sum())
ys, xs = np.where(a2[:, :, 3] > 10)
report = {
    "raw_uid": uid, "target": TARGET, "before_mode": before_mode,
    "before_mean": before_mean.round(1).tolist(),
    "after_mode": mode_of(a2, comp2),
    "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
    "corrected_px": int(comp.sum()), "semi_transparent_purple_px": semi,
    "enclosed_magenta_pocket_px_keyed": pocket_px,
    "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
    "scale_lock": reg, "unsharp": "RGB-only radius2 percent60 x3",
    "sha256": hashlib.sha256(open(out_path, "rb").read()).hexdigest(),
}
print(json.dumps(report, indent=1))
print("signed — Muse Cape")
