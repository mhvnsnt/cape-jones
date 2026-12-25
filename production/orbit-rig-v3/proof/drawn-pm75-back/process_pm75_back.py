#!/usr/bin/env python3
"""Key + palette-lock p-75 back drawn cells y146.25/157.5/168.75. Dec 23.
Generation ONE AT A TIME, identity-locked to assets/cells354-spherical/cells/
cell-y135_0_p-75.png + cell-y180_0_p-75.png (worm's-eye): y146.25 first draw 44c3a860 REJECTED on strip view (near-symmetric near-repeat of anchors, cowl cap much smaller, no readable turn - strip not monotonic) kept unused in raw/; y146.25 regen 920afecd accepted (clear back-right turn: viewer-left arm wide, viewer-right thin sliver, diagonal cape hem viewer-right tip lower, left sole larger; turn stronger than the near-symmetric y135 anchor itself - anchor flaw flagged, fills monotonic decreasing turn to y180);
y157.5 222033d2 accepted halfway, both arms open, cowl anchor-size;
y168.75 da73a525 accepted nearly straight back, symmetric, level hem.
4 calls, 3 used, 1 reject. NOTE anchors y135 vs y180 ahash16 dist only 5
(near-duplicate spherical sector; y225 anchor likewise) - fills interpolate
subtly, owner verdict on angle reads.
Adapted from proof/drawn-pm60-back/process_pm60_back.py: magenta-dominance
flood key + enclosed-pocket key, despill cap g+30 dilation-3, unsharp RGB-only
radius2/percent60 x3 BEFORE palette correction, measured cowl correction to
(90,30,90) with alpha restore, non-cowl purple spill neutralized r=b=g.
p-75 adaptations: cowl component bounded rows<220 / tops<190 (anchor cowl top
y129-137, cape top ~175; pm60 bound was rows<160); scale-lock target anchor
bbox h1001-1009/top129-137/w696-712 -> h~1005, top~133, center x=400 via
measured per-cell single-resample normalization (raw resized ONCE to (w,h),
pasted at offset on 800x1200 magenta canvas; paste/crop is not a resample).
Plain 800x1200 first pass would give h995/994/991, tops 142/139/142.
No warp/composite/transform of drawn figure. Palette PALETTE-LOCK-DEC22.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y146_25_p-75.png": "920afecd-74ba-4f9e-a93c-3def288da611",
    "cell-y157_5_p-75.png": "222033d2-3313-492b-9b08-c598302b4547",
    "cell-y168_75_p-75.png": "da73a525-dc85-4d9a-9a9e-1c21a8162f19",
}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

def cowl_comp(mask):
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    tops = [sl[0].start for sl in ndimage.find_objects(lab)]
    cand = [i for i in range(n) if tops[i] < 190]
    # pick by size within rows<220 (p-75 cowl dome rows ~133-185)
    bounded = ndimage.sum(mask[:220], lab[:220], range(1, n + 1))
    pick = max(cand, key=lambda i: bounded[i]) if cand else int(np.argmax(sizes))
    comp = np.isin(lab, pick + 1)
    comp[220:, :] = False
    return comp

report = {}
# Scale-lock (pm75): see docstring. Target bbox h~1005 top~133 cx400.
SCALE = {
    "cell-y146_25_p-75.png": (808, 1212, -16, -10),
    "cell-y157_5_p-75.png": (809, 1214, -5, -7),
    "cell-y168_75_p-75.png": (811, 1217, -6, -11),
}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-pm75-back/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
    _w, _h, _ox, _oy = SCALE[name]
    _canvas = Image.new("RGB", (800, 1200), (255, 0, 255))
    _canvas.paste(Image.open(raw_path).convert("RGB").resize((_w, _h), Image.LANCZOS), (_ox, _oy))
    a = np.array(_canvas).astype(float)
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
    comp = cowl_comp(mask)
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
    path = ROOT + "assets/cells354-drawn/pm75-back/" + name
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    m2 = purple_mask(a2)
    comp2 = cowl_comp(m2)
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
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm75-back/palette-correction.json", "w"), indent=1)
for name in RAW:
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3, applied BEFORE palette correction (gate-driven order, see docstring)"
json.dump(report, open(ROOT + "proof/drawn-pm75-back/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
