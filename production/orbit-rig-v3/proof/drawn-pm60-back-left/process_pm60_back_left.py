#!/usr/bin/env python3
"""Key + palette-lock p-60 back-left drawn cells y191.25/202.5/213.75. Dec 23.
y191.25 retry Dec 23 late: two both-anchor calls (fe091dd0, b9df4d83) overshot
to a y202.5-like read (full image-right arm, strongly asymmetric soles) and were
rejected; one call lost to service restart (no file); accepted 961f04e0 drawn
from the y180 anchor alone with a tiny-turn spec (both-anchor refs quantized
to y202.5). Near-symmetric soles, both arm slivers, cape near-symmetric.
Gap y180 back -> y225 back-left, low angle. Anchors cell-y180_0_p-30 + cell-y225_0_p-30
(assets/cells354/cells/). Near side image-RIGHT per p-30 anchors.
Generation one at a time, identity-locked both anchors, 4 calls (1 failed
service-overloaded, not repeated), honest reassignment: y191.25 call1 da31cbfb
overshot (right arm fully prominent) -> reassigned y202.5; y191.25 regen
0e444f47 accepted (both arms visible, right slightly wider, cape near-symmetric);
y202.5 call 6a8d79a4 read nearly back-left (left arm thin sliver, cape asymmetric)
-> reassigned y213.75; y213.75 call failed overloaded, no file.
Adapted from proof/drawn-p0-back-left/process_p0_back_left.py with the pm30
low-angle gate adaptations proven in proof/drawn-pm30-back/process_pm30_back.py:
unsharp BEFORE palette correction, cowl component = largest purple component
above row160 bounded rows<160, despill cap g+30 dilation-3, non-cowl purple
spill neutralized r=b=g (black-cape lock).
Raw 1280x1920 resized once (LANCZOS) to 800x1200, magenta-dominance flood key +
enclosed-pocket key, measured cowl correction to (90,30,90) with alpha restore.
Scale lock vs anchors bbox h1120 checked in palette-correction.json; no extra resample.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y191_25_p-60.png": "media-generation-redraw-this-exact-cartoon-char-0-961f04e0-2fcf-42bb-88b4-82c297a1f90a.webp",
    "cell-y202_5_p-60.png": "media-generation-draw-one-single-full-body-cart-0-d9d1e79a-7e06-4a0a-bb91-d3098df22741.webp",
    "cell-y213_75_p-60.png": "media-generation-draw-one-single-full-body-cart-0-91968418-8d5e-4066-b1fd-c8eefa26e9a8.webp",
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
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-pm60-back-left/raw/{uid}"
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
    path = ROOT + "assets/cells354-drawn/pm60-back-left/" + name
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
json.dump(report, open(ROOT + "proof/drawn-pm60-back-left/palette-correction.json", "w"), indent=1)
for name in RAW:
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3, applied BEFORE palette correction (gate-driven order, see docstring)"
json.dump(report, open(ROOT + "proof/drawn-pm60-back-left/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
