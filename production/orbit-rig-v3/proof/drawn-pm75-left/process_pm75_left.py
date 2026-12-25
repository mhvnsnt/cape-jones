"""Key + palette-lock + scale-lock p-75 left drawn cells y236.25/247.5/258.75. Dec 23.
Generated ONE AT A TIME (separate sequential calls, 1280x1920), identity-locked both anchors cell-y225_0_p-75 + cell-y270_0_p-75 each call; y258.75 anchor order swapped (profile first). NO warp/composite/transform. All three read at assigned angle on view, no rejects. y225 anchor reads near-symmetric straight-back (flagged in pm75-back lane); fills drawn to true turn toward y270 left profile facing image-left, cape image-right (mirror of p-60 left).
Adapted from proof/drawn-pm60-left/process_pm60_left.py: magenta flood key incl enclosed pockets (mean_r>120, mean_g<12, or >50px mean_r>120, or >=20px mean_r>140), purple-component selection ymin<200 size>=500, p-75 adaptations from drawn-pm75-back (gate-driven): despill cap g+30 dilation-3, unsharp RGB-only percent60 x3 BEFORE palette correction (unsharp after shifted cowl mode to (106,43,117), gate FAIL), cowl component bounded rows<220/tops<190, measured cowl correction to (90,30,90), alpha restore, non-cowl purple spill neutralized r=b=g.
SCALE LOCK: alpha bbox height vs anchors h1008/h1009 top129; register only if deviation >3%, uniform scale registration to h1008 top129 as SINGLE resample from 1280x1920 raw (declared per cell).
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y236_25_p-75.png": "proof/drawn-pm75-left/raw/media-generation-draw-one-single-full-body-cart-0-a1cda715-286c-4c45-bf47-ea7d56f295d5.webp",
    "cell-y247_5_p-75.png": "proof/drawn-pm75-left/raw/media-generation-draw-one-single-full-body-cart-0-e00797d5-e5ad-4ddc-91ae-25cd4a2cadf5.webp",
    "cell-y258_75_p-75.png": "proof/drawn-pm75-left/raw/media-generation-draw-one-single-full-body-cart-0-7b60957e-8033-4747-b669-191cfc64254f.webp",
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


def select_cowl(mask):
    # p-75 bound (drawn-pm75-back): cowl dome rows ~128-200; unbounded
    # component grabs despill fringe band along whole silhouette.
    lab, n = ndimage.label(mask)
    if n == 0:
        return mask
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    tops = [sl[0].start for sl in ndimage.find_objects(lab)]
    cand = [i for i in range(n) if tops[i] < 190]
    bounded = ndimage.sum(mask[:220], lab[:220], range(1, n + 1))
    pick = max(cand, key=lambda i: bounded[i]) if cand else int(np.argmax(sizes))
    comp = np.isin(lab, pick + 1)
    comp[220:, :] = False
    return comp

import os
_pal_path = ROOT + "proof/drawn-pm75-left/palette-correction.json"
report = {}
for name, uid in RAW.items():
    raw_path = ROOT + uid
    raw = Image.open(raw_path).convert("RGB")
    # pass 1 (measurement only): resize to cell, key, measure bbox height
    a1 = np.array(raw.resize((800, 1200), Image.LANCZOS)).astype(float)
    alpha1, _, _ = key_alpha(a1)
    ys, xs = np.where(alpha1 > 10)
    h1, top1 = int(ys.max() - ys.min() + 1), int(ys.min())
    cx1 = (xs.min() + xs.max()) / 2.0
    scale = 1.0
    reg = None
    if abs(h1 - 1008) / 1008.0 > 0.03:
        scale = 1008.0 / h1
        reg = {"measured_h_at_800x1200": h1, "measured_top": top1,
               "uniform_scale": round(scale, 4), "target_h": 1008, "target_top": 129,
               "single_resample_from_raw": True}
    # final: single resample from raw at registration scale, placed on magenta canvas
    if scale == 1.0:
        canvas = raw.resize((800, 1200), Image.LANCZOS)
    else:
        resized = raw.resize((round(800 * scale), round(1200 * scale)), Image.LANCZOS)
        canvas = Image.new("RGB", (800, 1200), (255, 0, 255))
        ox = round(cx1 - cx1 * scale)
        oy = round(129 - top1 * scale)
        canvas.paste(resized, (ox, oy))
        reg["paste_offset"] = [ox, oy]
    a = np.array(canvas).astype(float)
    alpha, bg, pocket_px = key_alpha(a)
    print(name, "h1", h1, "scale", round(scale, 4), "enclosed pocket px keyed:", pocket_px)
    out = np.dstack([a, alpha])
    edge = ndimage.binary_dilation(bg, iterations=3) & (alpha > 0)
    for c in (0, 2):
        cap = out[:, :, 1] + 30
        sel = edge & (out[:, :, c] > cap) & (out[:, :, 1] < 90)
        out[:, :, c][sel] = cap[sel]
    _im = Image.fromarray(out.astype(np.uint8), "RGBA")
    for _ in range(3):
        _r, _g, _b, _a = _im.split()
        _rgb = Image.merge("RGB", (_r, _g, _b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        _im = Image.merge("RGBA", (*_rgb.split(), _a))
    out = np.array(_im).astype(float)
    mask = purple_mask(out)
    comp = select_cowl(mask)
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
    spill = purple_mask(out) & ~ndimage.binary_dilation(comp, iterations=2)
    out[:, :, 0][spill] = out[:, :, 1][spill]
    out[:, :, 2][spill] = out[:, :, 1][spill]
    print(name, "non-cowl purple spill px neutralized:", int(spill.sum()))
    path = ROOT + "assets/cells354-drawn/pm75-left/" + name
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    m2 = purple_mask(a2)
    comp2 = select_cowl(m2)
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
json.dump(report, open(ROOT + "proof/drawn-pm75-left/palette-correction.json", "w"), indent=1)
for name in RAW:
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3, applied BEFORE palette correction (gate-driven order, see docstring)"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm75-left/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
