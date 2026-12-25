#!/usr/bin/env python3
"""Key + palette-lock p-75 front-right (worm's-eye, camera below looking up 75) drawn cells y11.25/22.5/33.75. Dec 23.
y11.25 retry Dec 23: 1st call edit y0 toward y22.5 overshot (far sole more diagonal than y22.5, h870 = y22.5 scale; rejected, archived assets/superseded-do-not-use/pm75-front-right-rejected/), 2nd call edit drawn y22.5 back halfway toward y0 (y45 identity ref) assigned y11.25, measured h819/top199/w687 vs interp h820/top210. y22.5: 3 draw calls snapped to y45 pose / off-scale (rejected, archived assets/superseded-do-not-use/pm75-front-right-rejected/), 4th edit-first-image (y0) phrasing assigned y22.5. y33.75: edit drawn y22.5 toward y45, anchors y0+y45 identity refs. Adapted from proof/drawn-pm60-front-right/process_pm60_front_right.py.
Raw generations 1280x1920 resized once (LANCZOS) to cell size 800x1200 before key.
Magenta-dominance flood key from borders, enclosed bright-magenta pockets keyed,
despill edge fringe, measured cowl correction to target (90,30,90), alpha restored
255 on cowl/emblem components. Master-layer cells, NOT proof edits.
Palette: PALETTE-LOCK-DEC22.md. Mild unsharp RGB-only percent 60 x3 documented.
— Muse Cape"""
import json, collections, hashlib, sys, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y11_25_p-75.png": "media-generation-edit-the-first-image-only-keep-0-0acfc775-e502-4a07-b75d-54d010c188a3.webp",
    "cell-y22_5_p-75.png": "media-generation-edit-the-first-image-only-keep-0-b891c016-1771-4e1e-b3c3-30068c9840fc.webp",
    "cell-y33_75_p-75.png": "media-generation-edit-the-first-image-only-keep-0-0193dea0-09bb-4f3b-b888-42bd8541e760.webp",
}
# Anchors p-75: y0 bbox h790 top205 bottom994 w655; y45 h908 top226 bottom1133 w760.
# Interpolated targets (h, top, bottom): y11.25 (820,210,1029), y22.5 (849,216,1064), y33.75 (879,221,1099); width cap 780.
# Reject/redraw if measured h drift >3% (done in lane: y11.25 -0.1%, y22.5 +2.5%, y33.75 -2.3%, no registration).
TARGETS = {"cell-y11_25_p-75.png": (820, 210, 1029), "cell-y22_5_p-75.png": (849, 216, 1064), "cell-y33_75_p-75.png": (879, 221, 1099)}
# Optional CLI filter: process only named cells (preserves other cells/report entries byte-identical).
ONLY = sys.argv[1:] or None
if ONLY: RAW = {k: v for k, v in RAW.items() if k in ONLY}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

_rp = ROOT + "proof/drawn-pm75-front-right/palette-correction.json"
report = json.load(open(_rp)) if ONLY and os.path.exists(_rp) else {}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-pm75-front-right/raw/{uid}"
    raw = Image.open(raw_path).convert("RGB")
    # SCALE LOCK vs p-75 anchors (y0 h790/top205/bottom994, y45 h908/top226/bottom1133):
    # interpolated target h/top per cell, register if >3% off as SINGLE resample from raw,
    # scale capped so bbox width <=780 (no sole clipping).
    a1 = np.array(raw.resize((800, 1200), Image.LANCZOS)).astype(float)
    r1, g1, b1 = a1[:, :, 0], a1[:, :, 1], a1[:, :, 2]
    bg1 = (g1 < 90) & (r1 > g1 + 80) & (b1 > g1 + 60) & (r1 > 110)
    lab1, _ = ndimage.label(bg1)
    border1 = set(np.unique(np.concatenate([lab1[0], lab1[-1], lab1[:, 0], lab1[:, -1]]))) - {0}
    ys1, xs1 = np.where(~np.isin(lab1, list(border1)))
    h1, top1 = int(ys1.max() - ys1.min() + 1), int(ys1.min())
    cx1 = (xs1.min() + xs1.max()) / 2.0
    reg = None
    target_h, target_top, target_bottom = TARGETS[name]
    w1 = int(xs1.max() - xs1.min() + 1)
    if abs(h1 - target_h) / target_h > 0.03:
        scale = min(target_h / h1, 780.0 / w1)
        resized = raw.resize((round(800 * scale), round(1200 * scale)), Image.LANCZOS)
        canvas = Image.new("RGB", (800, 1200), (255, 0, 255))
        ox, oy = round(cx1 - cx1 * scale), round((target_bottom - round(h1 * scale) + 1) - top1 * scale)
        canvas.paste(resized, (ox, oy))
        reg = {"measured_h_at_800x1200": h1, "measured_top": top1, "uniform_scale": round(scale, 4),
               "target_h": target_h, "target_top": target_top, "measured_w": w1, "width_cap": 780, "paste_offset": [ox, oy], "single_resample_from_raw": True}
        a = np.array(canvas).astype(float)
    else:
        a = a1
    print(name, "measured_h", h1, "scale_registration", reg)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    bg_like = (g < 90) & (r > g + 80) & (b > g + 60) & (r > 110)
    lab, n = ndimage.label(bg_like)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    enc = bg_like & ~bg
    lab_e, n_e = ndimage.label(enc)
    pocket_px = 0
    if n_e:
        means = ndimage.mean(r, lab_e, range(1, n_e + 1))
        pocket = np.isin(lab_e, np.where(np.asarray(means) > 140)[0] + 1)
        pocket_px = int(pocket.sum())
        print(name, "enclosed magenta pocket px keyed:", pocket_px)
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
    path = ROOT + "assets/cells354-drawn/pm75-front-right/" + name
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
        "enclosed_magenta_pocket_px_keyed": pocket_px, "scale_registration": reg,
        "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "bbox_h": int(ys.max()-ys.min()+1), "anchor_bbox_h": {"y0": 790, "y45": 908}, "interp_target_h": TARGETS[name][0],
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm75-front-right/palette-correction.json", "w"), indent=1)
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm75-front-right/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm75-front-right/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
