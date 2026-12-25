#!/usr/bin/env python3
"""Redraw y281.25 p+30 (near-duplicate of y270, ahash dist 1) — Dec 23.
ONE media.image_gen 1280x1920, identity-locked to y270 anchor +
y292.5 neighbor + approved front cell-y0_0_p+0.png. Raw defaa272:
left profile turned noticeably toward viewer (halfway y270->y292.5),
chest emblem sliver clearly visible, far shoulder/arm just emerging,
one all-white eye, tan jaw profile. Old cell archived to
assets/superseded-do-not-use/near-dup-y281_25-p30/ before overwrite.
Same magenta flood key / palette (90,30,90) / scale lock h1090-1120 /
unsharp as process_p30_front_left.py; other cells untouched.
NO warp/composite/transform. — Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
NAME = "cell-y281_25_p+30.png"
UID = "defaa272-93b2-49da-82f6-6ed139e84f18"
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

raw_path = ROOT + f"proof/drawn-p30-front-left/raw/media-generation-draw-one-single-full-body-cart-0-{UID}.webp"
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
    means_g = np.asarray(ndimage.mean(g, lab_e, range(1, n_e + 1)))
    sizes_e = np.asarray(ndimage.sum(enc, lab_e, range(1, n_e + 1)))
    pocket = np.isin(lab_e, np.where(((means > 140) | ((sizes_e > 50) & (means > 120))) & (means_g < 12))[0] + 1)
    pocket_px = int(pocket.sum())
    print(NAME, "enclosed magenta pocket px keyed:", pocket_px)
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
path = ROOT + "assets/cells354-drawn/p30-front-left/" + NAME
Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
m2 = purple_mask(a2)
lab3, n3 = ndimage.label(m2)
s3 = ndimage.sum(m2, lab3, range(1, n3 + 1))
comp2 = np.isin(lab3, np.argsort(-s3)[:2] + 1)
semi = int(((a2[:, :, 3] > 20) & (a2[:, :, 3] < 235) & m2).sum())
ys, xs = np.where(a2[:, :, 3] > 10)
entry = {
    "target": TARGET, "before_mode": before_mode,
    "before_mean": before_mean.round(1).tolist(),
    "after_mode": mode_of(a2, comp2),
    "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
    "corrected_px": int(comp.sum()), "semi_transparent_purple_px": semi,
    "enclosed_magenta_pocket_px_keyed": pocket_px,
    "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
    "redraw": "y281.25 near-dup of y270 (ahash dist 1) redrawn Dec23, raw defaa272, "
              "identity-locked y270+y292.5+front; old archived assets/superseded-do-not-use/near-dup-y281_25-p30/",
    "signed": "— Muse Cape",
}
print(NAME, entry)

# SCALE LOCK h1090-1120; register to h1105 top52 only if outside.
im = Image.open(path).convert("RGBA")
bb = im.getchannel("A").getbbox(); h = bb[3] - bb[1]
reg = {"bbox_before": list(bb), "height_before": h, "registered": False}
if not (1090 <= h <= 1120):
    crop = im.crop(bb); nh = 1105; nw = round(crop.width * nh / h)
    crop = crop.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (800, 1200), (0, 0, 0, 0))
    canvas.alpha_composite(crop, ((800 - nw) // 2, 52)); canvas.save(path)
    reg.update({"registered": True, "target_height": 1105, "target_top": 52, "scale": round(nh / h, 4)})
bb2 = Image.open(path).convert("RGBA").getchannel("A").getbbox()
reg.update({"bbox_after": list(bb2), "height_after": bb2[3] - bb2[1], "top_after": bb2[1]})
entry["scale_lock"] = reg; print(NAME, "SCALE", reg)

im = Image.open(path).convert("RGBA")
for _ in range(3):
    r_, g_, b_, a_ = im.split()
    rgb_im = Image.merge("RGB", (r_, g_, b_)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    im = Image.merge("RGBA", (*rgb_im.split(), a_))
im.save(path)
entry["unsharp"] = "RGB-only radius2 percent60 x3"
entry["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()

pal_path = ROOT + "proof/drawn-p30-front-left/palette-correction.json"
report = json.load(open(pal_path))
report[NAME] = entry
json.dump(report, open(pal_path, "w"), indent=1)
print("signed — Muse Cape")
