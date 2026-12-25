#!/usr/bin/env python3
"""Key + palette-lock + scale-lock p+30 left drawn cells y236.25/247.5/258.75. Dec 23.
Generated ONE AT A TIME, identity-locked both anchors (y225/y270 p+30) + approved
front y0 p+0 each call. y247.5 first generation (1591ed88) REJECTED: overshot to
near-profile; redrawn once (71ea0e41, swapped anchor order), redraw used, reject
retained in raw/. NO warp/composite/transform of the drawing.
Adapted from proof/drawn-p30-back-left/process_p30_back_left.py.
Magenta flood key from borders + enclosed pockets with signature mean_r>120 and
mean_g<12, plus documented p30-back-left deviation: large enclosed pockets
>50px with mean_r>120 also keyed (fringe dilution pushed mean_g to 22-25 on the
52px pockets here, leaving visible magenta remnants under signature alone;
also enclosed pockets >=20px with mean_r>140 keyed for a 20px fist/leg pocket
mean_g 46.6 that left 4 bright-magenta px; cowl-highlight enclosed comps
measured <=13px, preserved), despill edge fringe, measured cowl correction to (90,30,90), alpha
restore 255 on cowl/emblem components, mild unsharp RGB-only percent60 x3.
SCALE LOCK: alpha bbox height must be 1090-1120 (anchors h1120 top48). If outside,
uniform scale registration to h1105 top52, implemented as a SINGLE resample from
the 1280x1920 raw (raw resized once at the registration scale, placed on magenta
canvas, then keyed) so resamples=1 stays honest; documented per cell.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y236_25_p+30.png": "bf3ac5fa-304c-4945-8019-cb45fe055c7e",
    "cell-y247_5_p+30.png": "71ea0e41-1d4c-4e2f-afe2-0e2e4cd8af1d",
    "cell-y258_75_p+30.png": "bb416949-d24a-4ed0-ba49-dc7e3e37ff9e",
}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

def key_alpha(a):
    """a: float RGB array. Returns alpha, pocket_px."""
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    bg_like = (g < 90) & (r > g + 80) & (b > g + 60) & (r > 110)
    lab, n = ndimage.label(bg_like)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    enc = bg_like & ~bg
    lab_e, n_e = ndimage.label(enc)
    pocket_px = 0
    if n_e:
        means_r = np.asarray(ndimage.mean(r, lab_e, range(1, n_e + 1)))
        means_g = np.asarray(ndimage.mean(g, lab_e, range(1, n_e + 1)))
        sizes_e = np.asarray(ndimage.sum(enc, lab_e, range(1, n_e + 1)))
        pocket = np.isin(lab_e, np.where(((means_r > 120) & (means_g < 12)) | ((sizes_e > 50) & (means_r > 120)) | ((sizes_e >= 20) & (means_r > 140)))[0] + 1)
        pocket_px = int(pocket.sum())
        bg = bg | pocket
    alpha = np.where(bg, 0, 255).astype(float)
    fringe = ndimage.binary_dilation(bg, iterations=1) & ~bg & bg_like
    alpha[fringe] = 0
    return alpha, bg, pocket_px

report = {}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-p30-left/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
    raw = Image.open(raw_path).convert("RGB")
    # pass 1 (measurement only): resize to cell, key, measure bbox height
    a1 = np.array(raw.resize((800, 1200), Image.LANCZOS)).astype(float)
    alpha1, _, _ = key_alpha(a1)
    ys, xs = np.where(alpha1 > 10)
    h1, top1 = int(ys.max() - ys.min() + 1), int(ys.min())
    cx1 = (xs.min() + xs.max()) / 2.0
    scale = 1.0
    reg = None
    if not (1090 <= h1 <= 1120):
        scale = 1105.0 / h1
        reg = {"measured_h_at_800x1200": h1, "measured_top": top1,
               "uniform_scale": round(scale, 4), "target_h": 1105, "target_top": 52,
               "single_resample_from_raw": True}
    # final: single resample from raw at registration scale, placed on magenta canvas
    if scale == 1.0:
        canvas = raw.resize((800, 1200), Image.LANCZOS)
    else:
        resized = raw.resize((round(800 * scale), round(1200 * scale)), Image.LANCZOS)
        canvas = Image.new("RGB", (800, 1200), (255, 0, 255))
        ox = round(cx1 - cx1 * scale)
        oy = round(52 - top1 * scale)
        canvas.paste(resized, (ox, oy))
        reg["paste_offset"] = [ox, oy]
    a = np.array(canvas).astype(float)
    alpha, bg, pocket_px = key_alpha(a)
    print(name, "h1", h1, "scale", round(scale, 4), "enclosed pocket px keyed:", pocket_px)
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
    path = ROOT + "assets/cells354-drawn/p30-left/" + name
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
        "enclosed_magenta_pocket_px_keyed": pocket_px,
        "enclosed_pocket_signature": "mean_r>120 and mean_g<12, or size>50px and mean_r>120 (p30-back-left deviation), or size>=20px and mean_r>140",
        "scale_registration": reg,
        "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "alpha_bbox_h": int(ys.max() - ys.min() + 1),
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-p30-left/palette-correction.json", "w"), indent=1)
for name in RAW:
    path = ROOT + "assets/cells354-drawn/p30-left/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-p30-left/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
