#!/usr/bin/env python3
"""Measured cowl palette correction, p+75 drawn cells. Dec 22.
Anchors: y0 mode (107,33,122), y45 mode ~(88,29,88). Targets are linear
interpolation by yaw. Correction applies ONLY to the two largest purple
components (cowl + chest emblem), affine around the cell's dominant mode
with 0.5 deviation compression (shading preserved, flat lands on target),
feathered 2px into purple-ish edge pixels. Master-layer cell edit, NOT a
proof edit. Drift originals archived assets/superseded-do-not-use/
palette-drift-p75/. Palette-locked regeneration was tried first and
rejected: mode (72,11,132) vs target (102,32,113), white bg.
— Muse Cape"""
import json, collections
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = {
    "cell-y11_25_p+75.png": (102, 32, 113),
    "cell-y22_5_p+75.png": (98, 31, 105),
    "cell-y33_75_p+75.png": (93, 30, 97),
}

def purple_mask(a):
    # alpha>80 not >200: magenta keyer ate cowl alpha (interior ~165-177,
    # anchors 255) because purple contains magenta — semi-transparent cowl
    # over dark bg read as dark plum. Root cause of visible drift.
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

report = {}
for name, target in CELLS.items():
    path = ROOT + "assets/cells354-drawn/p75-front-right/" + name
    a = np.array(Image.open(path).convert("RGBA")).astype(float)
    mask = purple_mask(a)
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    top2 = np.argsort(-sizes)[:2] + 1
    comp = np.isin(lab, top2)
    before_mode = mode_of(a, comp)
    before_mean = a[:, :, :3][comp].mean(axis=0)
    # feather: dilate comp 2px, intersect purple-ish opaque pixels
    dil = ndimage.binary_dilation(comp, iterations=2)
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    edge = dil & ~comp & (a[:, :, 3] > 80) & (r >= g) & (b >= g) & (rgb.max(axis=2) > 35) & (rgb.max(axis=2) < 210)
    src = np.array(before_mode, float); tgt = np.array(target, float)
    for region, w in ((comp, 1.0), (edge, 0.6)):
        corrected = tgt + (rgb[region] - src) * 0.5
        rgb[region] = rgb[region] * (1 - w) + corrected * w
    a[:, :, :3] = np.clip(rgb, 0, 255)
    # restore interior alpha eaten by magenta keyer (anchors are 255)
    a[:, :, 3][comp] = 255
    Image.fromarray(a.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    comp2 = purple_mask(a2)
    lab2, n2 = ndimage.label(comp2)
    sizes2 = ndimage.sum(comp2, lab2, range(1, n2 + 1))
    comp2 = np.isin(lab2, np.argsort(-sizes2)[:2] + 1)
    report[name] = {
        "target": target,
        "before_mode": before_mode, "before_mean": before_mean.round(1).tolist(),
        "after_mode": mode_of(a2, comp2),
        "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
        "corrected_px": int(comp.sum()), "feather_px": int(edge.sum()),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-p75/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
