#!/usr/bin/env python3
"""Key + palette-lock + scale-register p-15 front-left2 drawn cells y303.75/y315/y326.25. Dec 23.
Intermediate pitch row: each cell generated ONE AT A TIME serially
identity-locked to same-yaw p0 + p-30 neighbors (y303.75 drawn p0/pm30-front-left;
y315 spherical anchors; y326.25 drawn p0/pm30-front). p-30 anchors side-flipped
vs p0 (near viewer-left vs viewer-right); new cells keep p0 turn, p-30 pitch only. Magenta flood
key, enclosed pockets, despill, cowl correction to (90,30,90), alpha restore,
unsharp RGB 60x3, uniform scale registration single resample to interp
height/top/center-x. No warp/composite/non-uniform.
Interp (mean same-yaw p0/p-30 bbox): y303.75 h1113/top52/cx396.3 (1107/54/400 + 1119/50/392.5),
y315 h1120/top48/cx399.3 (1120/48/399.5 + 1120/48/399),
y326.25 h1119/top51/cx389 (1120/49/399.5 + 1117/53/378.5).
Rejected raw/rejected/: y326.25 0c98c07d yaw overshoot near-duplicate of y315.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# name: (raw uid, target_h, target_top, target_center_x)
CELLS = {
    "cell-y303_75_p-15.png": ("8ce72dda-16af-421d-8ad6-a13a132e4739", 1113, 52, 396.3),
    "cell-y315_0_p-15.png":  ("d26ab10b-3137-4402-bdbf-31edf5cb7fa0", 1120, 48, 399.3),
    "cell-y326_25_p-15.png": ("a61b6283-30a4-4eb1-a7d8-a1b2b5f59591", 1119, 51, 389.0),
}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

report = {}
for name, (uid, th, ttop, tcx) in CELLS.items():
    raw_path = ROOT + f"proof/drawn-pm15-front-left2/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
    raw = Image.open(raw_path).convert("RGB")
    na = np.array(raw).astype(int)
    r, g, b = na[:, :, 0], na[:, :, 1], na[:, :, 2]
    bgm = (g < 90) & (r > g + 80) & (b > g + 60) & (r > 110)
    ys, xs = np.where(~bgm)
    raw_h800 = (ys.max() - ys.min() + 1) * 1200 / raw.height
    s = th / raw_h800
    W, H = round(800 * s), round(1200 * s)
    scaled = raw.resize((W, H), Image.LANCZOS)  # the single resample
    k = W / raw.width
    ox = round(tcx - (xs.min() + xs.max()) / 2 * k)
    oy = round(ttop - ys.min() * k)
    canvas = Image.new("RGB", (800, 1200), (255, 0, 255))
    canvas.paste(scaled, (ox, oy))
    a = np.array(canvas).astype(float)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    bg_like = (g < 90) & (r > g + 80) & (b > g + 60) & (r > 110)
    lab, n = ndimage.label(bg_like)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    enc = bg_like & ~bg
    lab_e, n_e = ndimage.label(enc)
    pocket_px = 0
    if n_e:
        mean_r = ndimage.mean(r, lab_e, range(1, n_e + 1))
        mean_g = ndimage.mean(g, lab_e, range(1, n_e + 1))
        pocket = np.isin(lab_e, np.where((np.asarray(mean_r) > 120) & (np.asarray(mean_g) < 12))[0] + 1)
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
    path = ROOT + "assets/cells354-drawn/pm15-front-left2/" + name
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    m2 = purple_mask(a2)
    lab3, n3 = ndimage.label(m2)
    s3 = ndimage.sum(m2, lab3, range(1, n3 + 1))
    comp2 = np.isin(lab3, np.argsort(-s3)[:2] + 1)
    semi = int(((a2[:, :, 3] > 20) & (a2[:, :, 3] < 235) & m2).sum())
    ys2, xs2 = np.where(a2[:, :, 3] > 10)
    report[name] = {
        "raw_uid": uid, "target": TARGET,
        "interp_target_h": th, "interp_target_top": ttop, "interp_target_center_x": tcx,
        "raw_h_at_800": round(float(raw_h800), 1),
        "raw_drift_pct": round(float((raw_h800 / th - 1) * 100), 2),
        "registration_scale": round(float(s), 4), "paste_offset": [ox, oy],
        "before_mode": before_mode,
        "before_mean": before_mean.round(1).tolist(),
        "after_mode": mode_of(a2, comp2),
        "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
        "corrected_px": int(comp.sum()), "semi_transparent_purple_px": semi,
        "enclosed_magenta_pocket_px_keyed": pocket_px,
        "alpha_bbox": [int(xs2.min()), int(ys2.min()), int(xs2.max()), int(ys2.max())],
        "alpha_h": int(ys2.max() - ys2.min() + 1), "alpha_w": int(xs2.max() - xs2.min() + 1),
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm15-front-left2/palette-correction.json", "w"), indent=1)
for name in CELLS:
    path = ROOT + "assets/cells354-drawn/pm15-front-left2/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm15-front-left2/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
