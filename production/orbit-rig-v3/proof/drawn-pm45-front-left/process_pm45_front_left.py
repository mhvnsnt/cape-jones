#!/usr/bin/env python3
"""Key + palette-lock + scale-register p-45 front-left drawn cells y270/y281.25/y292.5. Dec 23.
Each generated ONE AT A TIME serially, identity-locked same-yaw p-30/p-60 anchors
(y270 spherical cells; y281.25/y292.5 drawn pm30/pm60-front-left cells; anchors face
image-right, cape image-left, new cells match). Magenta flood key, enclosed pockets,
despill, cowl to (90,30,90), alpha restore, unsharp RGB 60x3, uniform scale
registration single resample to interp height/top/center-x of same-yaw p-30/p-60 bbox:
y270 h1120/top48/cx399.75 (1120/48/399.5 + 1120/48/400),
y281.25 h1104.5/top63/cx378 (1115/52/355.5 + 1094/74/400.5),
y292.5 h1091/top75.5/cx383 (1114/51/367 + 1068/100/399). First y292.5 take rejected steep near-duplicate of p-60 (ahash 8), archived raw/rejected/; redraw kept.
1 reject (y292.5 first take, steep). No warp/composite/non-uniform/sheet/git. \u2014 Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# name: (raw uid, target_h, target_top, target_center_x)
CELLS = {
    "cell-y270_0_p-45.png":  ("1aecf287-405f-44b5-abdb-2d1123615b10", 1120, 48, 399.75),
    "cell-y281_25_p-45.png": ("f2855a94-efb6-47a8-8fb0-278fba32bd04", 1104.5, 63, 378.0),
    "cell-y292_5_p-45.png":  ("2b065019-65c0-4a4a-ba23-ea71a1db03e7", 1091, 75.5, 383.0)  # redraw kept; first take 727b750b steep near-duplicate of p-60 (ahash8) rejected to raw/rejected/,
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
    import glob as _g; raw_path = _g.glob(ROOT + f"proof/drawn-pm45-front-left/raw/*-0-{uid}.webp")[0]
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
    path = ROOT + "assets/cells354-drawn/pm45-front-left/" + name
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
json.dump(report, open(ROOT + "proof/drawn-pm45-front-left/palette-correction.json", "w"), indent=1)
for name in CELLS:
    path = ROOT + "assets/cells354-drawn/pm45-front-left/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm45-front-left/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
