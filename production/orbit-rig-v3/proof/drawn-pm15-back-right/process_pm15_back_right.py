#!/usr/bin/env python3
"""Key + palette-lock + scale-lock p-15 (slight low-angle) back-right drawn cells
y101.25/112.5/123.75. Dec 23.
Same-yaw anchors p0 + p-30 passed each call, generated ONE AT A TIME, viewed
after each: y101.25 429e5db0 just past profile; y112.5 edc31e18 halfway;
y123.75 01379a28 nearly back-right (first take 329846c3 rejected: ahash16 vs p-30 = 0, head too small; redraw larger head). FLAG: p0 anchors are mirrored
(cape image-left) vs p-30 anchors (cape image-right); kept p-30 orientation
(near arm image-left, cape image-right) for negative-pitch continuity.
Magenta flood key, enclosed pockets keyed, despill, measured cowl correction
to (90,30,90), alpha restored, unsharp RGB-only radius2 percent60 x3.
Raw 1280x1920 resized once (LANCZOS) to 800x1200. Scale lock: anchor alpha
bbox h 1108/1106/1110 (p0/p-30 avg per yaw); register only if deviation >3%.
NO warp/composite/transform. — Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y101_25_p-15.png": "raw/media-generation-draw-one-single-full-body-cart-0-429e5db0-6c46-47df-9a08-cae17a93bfde.webp",
    "cell-y112_5_p-15.png": "raw/media-generation-draw-one-single-full-body-cart-0-edc31e18-3c81-4d9b-8c0c-107f0531d813.webp",
    "cell-y123_75_p-15.png": "raw/media-generation-draw-one-single-full-body-cart-0-01379a28-a7ef-4d7f-8273-6099550644fd.webp",
}
ANCHOR_H_BY_CELL = {"cell-y101_25_p-15.png": 1108, "cell-y112_5_p-15.png": 1106, "cell-y123_75_p-15.png": 1110}
TARGET = (90, 30, 90)
ANCHOR_TOP = 53

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

def key_alpha(a):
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
        sizes_e = np.asarray(ndimage.sum(enc, lab_e, range(1, n_e + 1)))
        pocket = np.isin(lab_e, np.where((means > 140) | ((sizes_e > 50) & (means > 120)))[0] + 1)
        pocket_px = int(pocket.sum())
        bg = bg | pocket
    alpha = np.where(bg, 0, 255).astype(float)
    fringe = ndimage.binary_dilation(bg, iterations=1) & ~bg & bg_like
    alpha[fringe] = 0
    return alpha, bg, pocket_px

report = {}
for name, uid in RAW.items():
    raw_path = ROOT + "proof/drawn-pm15-back-right/" + uid
    raw = Image.open(raw_path).convert("RGB")
    # scale-lock measurement at cell size (single resample path preserved below)
    a1 = np.array(raw.resize((800, 1200), Image.LANCZOS)).astype(float)
    alpha1, _, _ = key_alpha(a1)
    ys, xs = np.where(alpha1 > 10)
    h1, top1 = int(ys.max() - ys.min() + 1), int(ys.min())
    cx1 = (xs.min() + xs.max()) / 2.0
    ANCHOR_H = ANCHOR_H_BY_CELL[name]
    dev_pct = abs(h1 - ANCHOR_H) / ANCHOR_H * 100.0
    scale, reg = 1.0, {"measured_h_at_800x1200": h1, "measured_top": top1,
                       "anchor_h": ANCHOR_H, "deviation_pct": round(dev_pct, 2),
                       "registered": False, "rule": "register only if deviation >3%"}
    if dev_pct > 3.0:
        scale = float(ANCHOR_H) / h1
        reg.update({"registered": True, "uniform_scale": round(scale, 4),
                    "target_h": ANCHOR_H, "target_top": 53,
                    "single_resample_from_raw": True})
    if scale == 1.0:
        canvas = raw.resize((800, 1200), Image.LANCZOS)
    else:
        resized = raw.resize((round(800 * scale), round(1200 * scale)), Image.LANCZOS)
        canvas = Image.new("RGB", (800, 1200), (255, 0, 255))
        ox = round(cx1 - cx1 * scale); oy = round(53 - top1 * scale)
        canvas.paste(resized, (ox, oy)); reg["paste_offset"] = [ox, oy]
    a = np.array(canvas).astype(float)
    alpha, bg, pocket_px = key_alpha(a)
    print(name, "h1", h1, "dev%", round(dev_pct, 2), "scale", round(scale, 4),
          "enclosed pocket px keyed:", pocket_px)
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
    path = ROOT + "assets/cells354-drawn/pm15-back-right/" + name
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    m2 = purple_mask(a2)
    lab3, n3 = ndimage.label(m2)
    s3 = ndimage.sum(m2, lab3, range(1, n3 + 1))
    comp2 = np.isin(lab3, np.argsort(-s3)[:2] + 1)
    semi = int(((a2[:, :, 3] > 20) & (a2[:, :, 3] < 235) & m2).sum())
    ys, xs = np.where(a2[:, :, 3] > 10)
    report[name] = {
        "raw_file": uid, "target": TARGET, "before_mode": before_mode,
        "before_mean": before_mean.round(1).tolist(),
        "after_mode": mode_of(a2, comp2),
        "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
        "corrected_px": int(comp.sum()), "semi_transparent_purple_px": semi,
        "enclosed_magenta_pocket_px_keyed": pocket_px,
        "scale_lock": reg,
        "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "alpha_bbox_h": int(ys.max() - ys.min() + 1),
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm15-back-right/palette-correction.json", "w"), indent=1)
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm15-back-right/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm15-back-right/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
