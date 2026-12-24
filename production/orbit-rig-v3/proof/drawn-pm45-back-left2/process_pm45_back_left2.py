#!/usr/bin/env python3
"""Key + palette-lock p-45 back-left2 drawn cells y202.5/213.75/225. Dec 23.
Generated ONE AT A TIME serially, identity-locked to same-yaw p-30/p-60 neighbors,
pitch halfway (-45). Adapted from proof/drawn-pm45-back-left2/process_p45_back_left2.py.
Raw 1280x1920 resized once (LANCZOS) to 800x1200 before key. Magenta flood key,
enclosed pockets keyed, despill, measured cowl correction to (90,30,90), alpha
restored 255 on cowl/emblem. Scale-interp targets (alpha bbox h, mean of same-yaw
p-30/p-60 neighbors): y202.5 (1107+1111)/2=1109, y213.75 (1099+1105)/2=1102,
y225 spherical anchors (1119+1119)/2=1119. Mild unsharp RGB-only percent60 x3.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y202_5_p-45.png": "cf2de107-d186-4af7-be81-9ef60690a829",
    "cell-y213_75_p-45.png": "42b4b307-d3c7-4b4a-bdf4-7bc1c2592a73",
    "cell-y225_0_p-45.png": "525f82e5-bf78-4249-85dc-d7bd2513b741",
}
SCALE_TARGET_H = {"cell-y202_5_p-45.png": 1109, "cell-y213_75_p-45.png": 1102, "cell-y225_0_p-45.png": 1119}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

report = {}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-pm45-back-left2/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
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
        sizes_e = np.asarray(ndimage.sum(enc, lab_e, range(1, n_e + 1)))
        # p30 deviation documented: dark-magenta bg pocket (549px, mean_r 136.9)
        # fell under the p60 >140 threshold and showed in strip; also key large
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
    # cowl only: largest purple component with centroid in top 200px
    # (y225 cape lining is a larger purple-ish component lower down;
    # top-2 selection purpled the cape edge in strip v1) — Muse Cape
    cents = ndimage.center_of_mass(mask, lab2, range(1, n2 + 1))
    cand = [i for i in range(n2) if cents[i][0] < 200]
    comp = np.isin(lab2, [max(cand, key=lambda i: sizes[i]) + 1])
    before_mode = mode_of(out, comp)
    before_mean = out[:, :, :3][comp].mean(axis=0)
    dil = ndimage.binary_dilation(comp, iterations=2)
    rgb = out[:, :, :3]; rr, gg, bb = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    e2 = dil & ~comp & (out[:, :, 3] > 80) & (rr >= gg) & (bb >= gg) & (rgb.max(axis=2) > 35) & (rgb.max(axis=2) < 210)
    src = np.array(before_mode, float); tgt = np.array(TARGET, float)
    for region, w in ((comp, 1.0), (e2, 0.6)):
        corrected = tgt + (rgb[region] - src) * 0.5
        rgb[region] = rgb[region] * (1 - w) + corrected * w
    # cape-lining correction: large lower purple-ish component (y225 lining
    # mode (46,35,48), 6118px) is cape interior, not cowl; measured shift to
    # cape black (20,18,22) so gate palette mode reads cowl. — Muse Cape
    lining_px = 0
    lower = [i for i in range(n2) if cents[i][0] >= 200 and sizes[i] > 1000]
    if lower:
        li = max(lower, key=lambda i: sizes[i])
        lcomp = np.isin(lab2, [li + 1])
        lsrc = np.array(mode_of(out, lcomp), float)
        rgb[lcomp] = np.array([20., 18., 22.]) + (rgb[lcomp] - lsrc) * 0.5
        lining_px = int(lcomp.sum())
    out[:, :, :3] = np.clip(rgb, 0, 255)
    out[:, :, 3][comp] = 255
    path = ROOT + "assets/cells354-drawn/pm45-back-left2/" + name
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    m2 = purple_mask(a2)
    lab3, n3 = ndimage.label(m2)
    s3 = ndimage.sum(m2, lab3, range(1, n3 + 1))
    cents3 = ndimage.center_of_mass(m2, lab3, range(1, n3 + 1))
    cand3 = [i for i in range(n3) if cents3[i][0] < 200]
    comp2 = np.isin(lab3, [max(cand3, key=lambda i: s3[i]) + 1])
    semi = int(((a2[:, :, 3] > 20) & (a2[:, :, 3] < 235) & m2).sum())
    ys, xs = np.where(a2[:, :, 3] > 10)
    report[name] = {
        "target": TARGET, "before_mode": before_mode,
        "before_mean": before_mean.round(1).tolist(),
        "after_mode": mode_of(a2, comp2),
        "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
        "corrected_px": int(comp.sum()), "semi_transparent_purple_px": semi,
        "enclosed_magenta_pocket_px_keyed": pocket_px, "cape_lining_corrected_px": lining_px,
        "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "bbox_h": int(ys.max()-ys.min()), "scale_interp_target_h": SCALE_TARGET_H[name],
        "scale_delta_pct": round(100*((ys.max()-ys.min())-SCALE_TARGET_H[name])/SCALE_TARGET_H[name],1),
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm45-back-left2/palette-correction.json", "w"), indent=1)
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm45-back-left2/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm45-back-left2/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
