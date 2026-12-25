#!/usr/bin/env python3
"""Key + palette-lock + scale-register p+45 front-left2 drawn cells
y303.75/y315/y326.25. Dec 23. Each cell generated ONE AT A TIME serially
identity-locked to same-yaw p+60 (above) + p+30 (below) neighbors:
y303.75 drawn p60/p30-front-left, y315 spherical anchors, y326.25 drawn
p60/p30-front cells.
Adapted from proof/drawn-p60-front/process_p60_front.py (magenta flood key,
enclosed pockets, despill, measured cowl correction to (90,30,90), alpha
restore, unsharp RGB 60x3) + uniform scale registration (pm75-front precedent):
raw 1280x1920 resampled ONCE (LANCZOS) at scale target_h/raw_h and placed so
bbox top = interpolated top, bbox center-x = interpolated center. No warp,
no composite, no non-uniform transform. Scales 0.9995/1.0050/0.9877.
Interp targets = mean of same-yaw p+60/p+30 bbox height/top/center-x.
No rejected raws; 3/3 first takes kept.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# name: (raw uid, target_h, target_top, target_center_x)
CELLS = {
    "cell-y303_75_p+45.png": ("2604cda8-fc41-4bc9-a75b-58c0a6b220b9", 1102, 53, 417.8),
    "cell-y315_0_p+45.png":  ("a8500bee-ca91-4989-82ec-5b2ef09e1e77", 1120, 48, 399.5),
    "cell-y326_25_p+45.png": ("18b0fd51-afc6-418a-9de4-4926f33850ec", 1092, 59, 401.8),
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
    raw_path = ROOT + f"proof/drawn-p45-front-left2/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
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
    # strong magenta-like opaque px (r>150,g<60) are never costume (cowl
    # 90,30,90): key them too -- bright-magenta rim fringe + the y315
    # enclosed arm/torso pocket (174px) the pocket-mean test missed.
    strong = (g < 60) & (r > 150) & (r > g + 100) & (b > g + 80)
    print(name, "strong magenta px keyed:", int((strong & ~bg).sum()))
    bg = bg | strong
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
    path = ROOT + "assets/cells354-drawn/p45-front-left2/" + name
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
json.dump(report, open(ROOT + "proof/drawn-p45-front-left2/palette-correction.json", "w"), indent=1)
for name in CELLS:
    path = ROOT + "assets/cells354-drawn/p45-front-left2/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-p45-front-left2/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
