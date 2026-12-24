#!/usr/bin/env python3
"""Key + palette-lock p+60 right drawn cells y56.25/67.5/78.75. Dec 23.
Raw generations 1280x1920 resized once (LANCZOS) to cell size 800x1200 before key.
Magenta-dominance flood key from borders (cowl purple is darker/not
border-connected, so interior alpha is NOT eaten), despill edge fringe,
measured cowl correction to anchor target (90,30,90) — prior batches used target (90,30,90); note y0 anchor mode (107,33,122), target kept (90,30,90) declared — alpha restored 255 on cowl/emblem components.
Master-layer cells, NOT proof edits. Palette: PALETTE-LOCK-DEC22.md.
— Muse Cape"""
import json, collections, hashlib, os
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# Generation order disclosed: call1 prompted y56.25 read y56.25 (far-eye sliver); call2 prompted y67.5 overshot near-profile -> assigned y78.75 by read angle; call3 prompted y67.5 wide-chest halfway -> y67.5. Max 3 calls, no redraw. Call3 bg darker magenta (143,1,122), still keyed by same thresholds.
RAW = {
    "cell-y56_25_p+60.png": "b5147521-aa7a-4a7d-91ec-d65b9c8a7533",
    "cell-y67_5_p+60.png": "0bf6d536-6101-41ae-bdca-ff41b76ba8fa",
    "cell-y78_75_p+60.png": "2d5009b4-c1b5-402b-ae43-2c0cfa4dfba9",
}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

report = {}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-p60-right/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
    a = np.array(Image.open(raw_path).convert("RGB").resize((800, 1200), Image.LANCZOS)).astype(float)  # one resample: raw 1280x1920 -> 800x1200
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    # magenta background: strong r&b, near-zero g, brighter than cowl
    bg_like = (g < 90) & (r > g + 80) & (b > g + 60) & (r > 110)
    lab, n = ndimage.label(bg_like)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    # enclosed bright-magenta pockets (e.g. between fist and cape, not
    # border-connected): key bg_like components whose mean r>140 — cowl
    # purple r<=~110 is never bg_like (r>110 required), so cowl is safe
    enc = bg_like & ~bg
    lab_e, n_e = ndimage.label(enc)
    if n_e:
        means = ndimage.mean(r, lab_e, range(1, n_e + 1))
        pocket = np.isin(lab_e, np.where(np.asarray(means) > 140)[0] + 1)
        print(name, "enclosed magenta pocket px keyed:", int(pocket.sum()))
        bg = bg | pocket
    alpha = np.where(bg, 0, 255).astype(float)
    # feather: 1px semi edge where bg-like but not flood bg (fringe)
    fringe = ndimage.binary_dilation(bg, iterations=1) & ~bg & bg_like
    alpha[fringe] = 0
    out = np.dstack([a, alpha])
    # despill magenta fringe on remaining edge pixels: pull r,b toward g+40 cap
    edge = ndimage.binary_dilation(bg, iterations=2) & (alpha > 0)
    for c in (0, 2):
        cap = out[:, :, 1] + 60
        sel = edge & (out[:, :, c] > cap) & (out[:, :, 1] < 90)
        out[:, :, c][sel] = cap[sel]
    # cowl palette correction (top-2 purple components)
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
    path = ROOT + "assets/cells354-drawn/p60-right/" + name
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    m2 = purple_mask(a2)
    lab3, n3 = ndimage.label(m2)
    s3 = ndimage.sum(m2, lab3, range(1, n3 + 1))
    comp2 = np.isin(lab3, np.argsort(-s3)[:2] + 1)
    semi = int(((a2[:, :, 3] > 20) & (a2[:, :, 3] < 235) & m2).sum())
    ys, xs = np.where(a2[:, :, 3] > 10)
    report[name] = {
        "target": TARGET, "before_mode": before_mode,
        "before_mean": before_mean.round(1).tolist(),
        "after_mode": mode_of(a2, comp2),
        "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
        "corrected_px": int(comp.sum()), "semi_transparent_purple_px": semi,
        "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-p60-right/palette-correction.json", "w"), indent=1)
# mild unsharp finishing RGB-only percent 60 (back views, large flat cape;
# sharpness floor), same as prior batches — documented, alpha untouched
from PIL import ImageFilter
for name in RAW:
    path = ROOT + "assets/cells354-drawn/p60-right/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-p60-right/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
