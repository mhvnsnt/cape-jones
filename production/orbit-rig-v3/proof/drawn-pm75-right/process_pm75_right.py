#!/usr/bin/env python3
"""Key + palette-lock p-75 right drawn cells y56.25/67.5/78.75. Dec 23.
Adapted from proof/drawn-pm60-right/process_pm60_right.py.
Raw generations 1280x1920 resized once (LANCZOS) to cell size 800x1200 before key.
Magenta-dominance flood key from borders, enclosed bright-magenta pockets keyed,
despill edge fringe, measured cowl correction to target (90,30,90), alpha restored
255 on cowl/emblem components. Master-layer cells, NOT proof edits.
Palette: PALETTE-LOCK-DEC22.md. Mild unsharp RGB-only percent 60 x3 documented.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y56_25_p-75.png": "f146cc85-8868-44e1-932d-cbb5ae90b879",
    "cell-y67_5_p-75.png": "17e7fe51-6cb3-4d31-90e7-7b02067a8f83",
    "cell-y78_75_p-75.png": "ef88fb78-95f2-48df-b23a-629c617b5b0c",
}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

report = {}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-pm75-right/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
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
        means = ndimage.mean(r, lab_e, range(1, n_e + 1))
        pocket = np.isin(lab_e, np.where(np.asarray(means) > 140)[0] + 1)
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
    # Mode from eroded interior only: despill-capped edge px (60,0,60) otherwise
    # dominate the component mode and mis-shift an already-correct cowl.
    interior = ndimage.binary_erosion(comp, iterations=3)
    if interior.sum() < 200: interior = comp
    before_mode = mode_of(out, interior)
    before_mean = out[:, :, :3][interior].mean(axis=0)
    dil = ndimage.binary_dilation(comp, iterations=2)
    rgb = out[:, :, :3]; rr, gg, bb = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    e2 = dil & ~comp & (out[:, :, 3] > 80) & (rr >= gg) & (bb >= gg) & (rgb.max(axis=2) > 35) & (rgb.max(axis=2) < 210)
    src = np.array(before_mode, float); tgt = np.array(TARGET, float)
    for region, w in ((comp, 1.0), (e2, 0.6)):
        corrected = tgt + (rgb[region] - src) * 0.5
        rgb[region] = rgb[region] * (1 - w) + corrected * w
    out[:, :, :3] = np.clip(rgb, 0, 255)
    out[:, :, 3][comp] = 255
    path = ROOT + "assets/cells354-drawn/pm75-right/" + name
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
        "after_mode": mode_of(a2, ndimage.binary_erosion(comp2, iterations=3) if ndimage.binary_erosion(comp2, iterations=3).sum() >= 200 else comp2),
        "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
        "corrected_px": int(comp.sum()), "semi_transparent_purple_px": semi,
        "enclosed_magenta_pocket_px_keyed": pocket_px,
        "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "anchors_h": {"y45": 908, "y90": 1009}, "registered": False,
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm75-right/palette-correction.json", "w"), indent=1)

# SCALE LOCK: interpolated between anchors y45 (h908 top226 w760) and
# y90 (h1009 top129 w449): targets h933/959/984, tops 202/178/153.
# Band target h +/-35; uniform scale registration to target h/top if
# outside, documented in report (adapted from drawn-pm60-right). — Muse Cape
TARGETS = {"cell-y56_25_p-75.png": (933, 202), "cell-y67_5_p-75.png": (959, 178),
           "cell-y78_75_p-75.png": (984, 153)}
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm75-right/" + name
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").getbbox(); h = bb[3]-bb[1]
    th, ttop = TARGETS[name]
    reg = {"bbox_before": list(bb), "height_before": h, "width_before": bb[2]-bb[0],
           "target_height": th, "target_top": ttop, "band": [th-35, th+35],
           "dev_pct_vs_target": round((h/th-1)*100, 2), "registered": False}
    if not (th-35 <= h <= th+35):
        crop = im.crop(bb); nw = round(crop.width*th/h)
        crop = crop.resize((nw, th), Image.LANCZOS)
        canvas = Image.new("RGBA", (800,1200), (0,0,0,0))
        canvas.alpha_composite(crop, ((800-nw)//2, ttop)); canvas.save(path)
        reg.update({"registered": True, "scale": round(th/h,4)})
    bb2 = Image.open(path).convert("RGBA").getchannel("A").getbbox()
    reg.update({"bbox_after": list(bb2), "height_after": bb2[3]-bb2[1],
                "width_after": bb2[2]-bb2[0], "top_after": bb2[1]})
    report[name]["scale_lock"] = reg; print(name, "SCALE", reg)
json.dump(report, open(ROOT + "proof/drawn-pm75-right/palette-correction.json", "w"), indent=1)
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm75-right/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm75-right/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
