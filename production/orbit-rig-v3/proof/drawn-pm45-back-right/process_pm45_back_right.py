#!/usr/bin/env python3
"""Key + palette-lock p-45 back-right drawn cells y101.25/112.5/123.75. Dec 23.
Generated ONE AT A TIME serially, identity-locked to same-yaw p-60/p-30 neighbors,
pitch halfway (-45). Adapted from proof/drawn-pm30-back-right/process_pm30_back_right.py.
Raw 1280x1920 resized once (LANCZOS) to 800x1200 before key. Magenta flood key,
enclosed pockets keyed, despill, measured cowl correction to (90,30,90), alpha
restored 255 on cowl/emblem. Scale-interp targets (alpha bbox h, mean of same-yaw
p-60/p-30 neighbors): y101.25 (1107+1116)/2=1112, y112.5 (1108+1140)/2=1124,
y123.75 (1106+1129)/2=1118 (neighbor alpha bbox h measured Dec23). y123.75 redraw 6ef63c8c REJECTED ahash16 vs p-60 =1 near-duplicate/quantization despite h1129 scale; first raw 4e636605 (correct -45 pitch, h964) used with uniform registration single-resample from raw to bbox h~1055/width~781 centered (full target h1118 would crop cape width 828>800), scale deviation flagged owner verdict. Mild unsharp RGB-only percent60 x3.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y101_25_p-45.png": "c8f5ee80-48ba-4a88-97e5-79bf389dcc34",
    "cell-y112_5_p-45.png": "179e0349-aea6-429f-a30a-239b85f3d3eb",
    "cell-y123_75_p-45.png": "4e636605-f2c8-4a8b-9b1a-be0bd1fcb015",
}
SCALE_TARGET_H = {"cell-y101_25_p-45.png": 1112, "cell-y112_5_p-45.png": 1124, "cell-y123_75_p-45.png": 1118}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

report = {}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-pm45-back-right/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
    raw_im = Image.open(raw_path).convert("RGB")
    if name == "cell-y123_75_p-45.png":
        # uniform registration, single resample from raw: scale 0.684, bbox centered x400 top76
        resized = raw_im.resize((round(1280*0.684), round(1920*0.684)), Image.LANCZOS)
        canvas = Image.new("RGB", (800, 1200), (255, 0, 255))
        canvas.paste(resized, (-60, -79))
        a = np.array(canvas).astype(float)
        print(name, "registered uniform scale 0.684 from raw, paste (-60,-79), target bbox h~1055")
    else:
        a = np.array(raw_im.resize((800, 1200), Image.LANCZOS)).astype(float)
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
        # pm30 deviation documented: dark-magenta bg pocket (549px, mean_r 136.9)
        # fell under the pm60 >140 threshold and showed in strip; also key large
        # enclosed pockets >50px with mean_r>120 (cowl/emblem components are
        # not bg_like at this size). — Muse Cape
        pocket = np.isin(lab_e, np.where((means > 140) | ((sizes_e > 50) & (means > 120)))[0] + 1)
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
    path = ROOT + "assets/cells354-drawn/pm45-back-right/" + name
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
        "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "bbox_h": int(ys.max()-ys.min()), "scale_interp_target_h": SCALE_TARGET_H[name],
        "scale_delta_pct": round(100*((ys.max()-ys.min())-SCALE_TARGET_H[name])/SCALE_TARGET_H[name],1),
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm45-back-right/palette-correction.json", "w"), indent=1)
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm45-back-right/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm45-back-right/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
