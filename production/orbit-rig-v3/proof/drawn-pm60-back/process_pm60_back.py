#!/usr/bin/env python3
"""Key + palette-lock p-60 back drawn cells y146.25/157.5/168.75. Dec 23.
Generation one at a time, identity-locked to cell-y135_0_p-60 + cell-y180_0_p-60:
y146.25 ae07e94a accepted; y157.5 1dadf978 accepted (purple shoulder blobs
spill-neutralized below); y168.75 first call 13c37d73 REJECTED on view (read as
y135 anchor: wide viewer-left arm, diagonal hem) and kept in raw/ unused;
y168.75 regen 6b24da66 (straight-back anchor as base, slight turn) accepted
near-back. 3 raws used, 1 reject.
Adapted from proof/drawn-pm30-back/process_pm30_back.py (itself from p0-back).
Raw generations 1280x1920 resized once (LANCZOS) to cell size 800x1200 before key.
Magenta-dominance flood key from borders, enclosed bright-magenta pockets keyed,
despill edge fringe, measured cowl correction to target (90,30,90), alpha restored
255 on cowl/emblem components. Master-layer cells, NOT proof edits.
Palette: PALETTE-LOCK-DEC22.md. Mild unsharp RGB-only percent 60 x3 documented.
Adaptations vs p0-back, gate-driven Dec 23: (1) unsharp BEFORE palette correction
and mode measured after (post-correction unsharp drifted small low-angle cowl mode
to (105,41,104), gate FAIL tol12); (2) correction component = cowl component only, selected as largest purple
component touching top 150px, bounded to rows<160 (p-60 anchor cowl purple is
rows 49-116; inherited pm30 bound kept) (back view, no emblem; top-2/largest pulled in
magenta cape-edge fringe / plum cape lining, visible purple lining in strip
v1-v2, and gate mode counts ALL purple-ish px so dark-plum cape shading
(52,41,51) outvoted cowl); (3) stronger edge despill cap g+30 over
dilation-3 band; (4) non-cowl purple-ish px outside dilated cowl neutralized
r=b=g (black-cape palette lock, kills magenta spill/lining tint, luminance
kept). Rerun from raw each time.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y146_25_p-60.png": "ae07e94a-fa72-4112-bd30-4fa4bf35a722",
    "cell-y157_5_p-60.png": "1dadf978-9e7a-4356-bbcf-8ecdc12e21cc",
    "cell-y168_75_p-60.png": "6b24da66-1363-4095-908c-9a2ec08def6d",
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
    cand = [i for i in range(n) if tops[i] < 150]
    # pick by size within rows<160 (y157 plum lining comp is largest overall
    # but only 208px above row160; cowl is largest there)
    bounded = ndimage.sum(mask[:160], lab[:160], range(1, n + 1))
    pick = max(cand, key=lambda i: bounded[i]) if cand else int(np.argmax(sizes))
    comp = np.isin(lab, pick + 1)
    comp[160:, :] = False
    return comp

report = {}
# Scale-lock adaptation (pm60): first pass at plain 800x1200 gave alpha-bbox
# heights 1091/1106/1038 vs anchors 1120/1112 (lock band 1090-1120; y168.75
# off-scale). Measured per-cell single-resample normalization: raw resized
# ONCE to (w,h) and pasted at offset on 800x1200 magenta canvas (paste/crop
# is not a resample), targeting bbox h~1116, top~52, center x=400.
SCALE = {
    "cell-y146_25_p-60.png": (818, 1227, -9, -7),
    "cell-y157_5_p-60.png": (807, 1211, -4, 0),
    "cell-y168_75_p-60.png": (857, 1286, -8, -31),
}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-pm60-back/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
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
    path = ROOT + "assets/cells354-drawn/pm60-back/" + name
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
json.dump(report, open(ROOT + "proof/drawn-pm60-back/palette-correction.json", "w"), indent=1)
for name in RAW:
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3, applied BEFORE palette correction (gate-driven order, see docstring)"
json.dump(report, open(ROOT + "proof/drawn-pm60-back/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
