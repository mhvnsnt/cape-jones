#!/usr/bin/env python3
"""Key + palette-lock p-75 front-left drawn cells y281.25/292.5/303.75 (extreme
worm's-eye, camera far below looking up 75 deg). Dec 23.
Generation one at a time, both anchors cell-y270_0_p-75 + cell-y315_0_p-75 each
call, 4 calls 1 reject: y281.25 raw daee016e near left profile facing
viewer-left, chest edge-on sliver, one all-white eye, far fist/knee peeking,
cape viewer-right + tiny tip viewer-left; y292.5 raw 042f6595 halfway, chest
half-open, both eyes/arms/knee pads, cape split both sides; first y303.75 raw
2806e38e REJECTED too close to y292.5 silhouette + dark-magenta bg (archived
raw/rejected/); y303.75 regen c57641ae nearly front-left 3/4, bright magenta,
cape spread both sides, far arm fully clear, both soles broad.
Adapted from proof/drawn-pm60-front-left/process_pm60_front_left.py (magenta
flood key incl. enclosed-pocket mean_g<12 guard, anchor-interpolated scale)
+ proof/drawn-pm75-back/process_pm75_back.py palette order. GATE-DRIVEN ORDER
(first pass FAIL: cowl modes (108,47,108)/(110,47,109)/(104,45,113) delta
>12 — tiny p-75 cowl outvoted by magenta fringe purple, unsharp after palette
shifted mode): key at raw 1280x1920, ONE LANCZOS resample of keyed crop to
anchor-interpolated height/top (979/156, 950/182, 920/209; anchors y270
h1009 top129 bottom1138, y315 h890 top235 bottom1125), x-center preserved,
THEN despill cap g+30 dilation-3, unsharp RGB 60 x3, measured cowl correction
to (90,30,90) with cowl component bounded to top rows, alpha restore, and
non-cowl purple spill neutralized r=b=g. No warp/composite/transform of the
drawing itself; uniform scale registration only.
Palette: PALETTE-LOCK-DEC22.md. Master-layer cells, NOT proof edits.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y281_25_p-75.png": "daee016e-88b7-4622-a917-3ad4b3f78287",
    "cell-y292_5_p-75.png": "042f6595-78a2-4e37-9fec-1e194a7d0050",
    "cell-y303_75_p-75.png": "c57641ae-af5a-4c91-933d-60093ab96f2f",
}
TARGET_H = {"cell-y281_25_p-75.png": 979, "cell-y292_5_p-75.png": 950, "cell-y303_75_p-75.png": 920}
TARGET_TOP = {"cell-y281_25_p-75.png": 156, "cell-y292_5_p-75.png": 182, "cell-y303_75_p-75.png": 209}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

def cowl_comp(mask, top):
    # p-75 cowl dome sits at figure top; bound search to top+90 rows so the
    # magenta fringe ring around the whole figure cannot win. — Muse Cape
    bound = top + 90
    lab, n = ndimage.label(mask)
    tops = [sl[0].start for sl in ndimage.find_objects(lab)]
    cand = [i for i in range(n) if tops[i] < top + 40]
    bounded = ndimage.sum(mask[:bound], lab[:bound], range(1, n + 1))
    pick = max(cand, key=lambda i: bounded[i]) if cand else int(np.argmax(bounded))
    comp = np.isin(lab, pick + 1)
    comp[bound:, :] = False
    return comp

report = {}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-pm75-front-left/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
    a = np.array(Image.open(raw_path).convert("RGB")).astype(float)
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
        means_g = np.asarray(ndimage.mean(g, lab_e, range(1, n_e + 1)))
        sizes_e = np.asarray(ndimage.sum(enc, lab_e, range(1, n_e + 1)))
        pocket = np.isin(lab_e, np.where(((means > 140) | ((sizes_e > 50) & (means > 120))) & (means_g < 12))[0] + 1)
        pocket_px = int(pocket.sum())
        print(name, "enclosed magenta pocket px keyed:", pocket_px)
        bg = bg | pocket
    alpha = np.where(bg, 0, 255).astype(float)
    fringe = ndimage.binary_dilation(bg, iterations=1) & ~bg & bg_like
    alpha[fringe] = 0
    keyed = Image.fromarray(np.dstack([a, alpha]).astype(np.uint8), "RGBA")
    # SCALE LOCK: one resample of keyed crop to interpolated height/top.
    bb = keyed.getchannel("A").getbbox(); h = bb[3] - bb[1]
    th, ttop = TARGET_H[name], TARGET_TOP[name]
    crop = keyed.crop(bb); nw = round(crop.width * th / h)
    crop = crop.resize((nw, th), Image.LANCZOS)
    cx_final = (bb[0] + bb[2]) / 2 * 800 / 1280
    x0 = round(cx_final - nw / 2)
    canvas = Image.new("RGBA", (800, 1200), (0, 0, 0, 0))
    canvas.alpha_composite(crop, (x0, ttop))
    out = np.array(canvas).astype(float)
    # Despill edge cap g+30, dilation 3 (pm75-back order).
    bg2 = out[:, :, 3] < 10
    edge = ndimage.binary_dilation(bg2, iterations=3) & (out[:, :, 3] > 0)
    for c in (0, 2):
        cap = out[:, :, 1] + 30
        sel = edge & (out[:, :, c] > cap) & (out[:, :, 1] < 90)
        out[:, :, c][sel] = cap[sel]
    # Unsharp BEFORE palette correction.
    im = Image.fromarray(out.astype(np.uint8), "RGBA")
    for _ in range(3):
        rr, gg, bb2, aa = im.split()
        rgb_im = Image.merge("RGB", (rr, gg, bb2)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb_im.split(), aa))
    out = np.array(im).astype(float)
    mask = purple_mask(out)
    comp = cowl_comp(mask, ttop)
    before_mode = mode_of(out, comp)
    before_mean = out[:, :, :3][comp].mean(axis=0)
    dil = ndimage.binary_dilation(comp, iterations=2)
    rgb = out[:, :, :3]; rr, gg, bb2 = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    e2 = dil & ~comp & (out[:, :, 3] > 80) & (rr >= gg) & (bb2 >= gg) & (rgb.max(axis=2) > 35) & (rgb.max(axis=2) < 210)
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
    path = ROOT + "assets/cells354-drawn/pm75-front-left/" + name
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    m2 = purple_mask(a2)
    comp2 = cowl_comp(m2, ttop)
    semi = int(((a2[:, :, 3] > 20) & (a2[:, :, 3] < 235) & m2).sum())
    ys, xs = np.where(a2[:, :, 3] > 10)
    report[name] = {
        "target": TARGET, "before_mode": before_mode,
        "before_mean": before_mean.round(1).tolist(),
        "after_mode": mode_of(a2, comp2),
        "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
        "corrected_px": int(comp.sum()),
        "spill_neutralized_px": int(spill.sum()),
        "semi_transparent_purple_px": semi,
        "enclosed_magenta_pocket_px_keyed": pocket_px,
        "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "scale_lock": {"bbox_raw": list(bb), "height_raw": h, "registered": True,
                       "target_height": th, "target_top": ttop,
                       "scale_vs_raw": round(th / h, 4), "resamples": 1,
                       "bbox_after": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                       "height_after": int(ys.max() - ys.min()), "top_after": int(ys.min())},
        "unsharp": "RGB-only radius2 percent60 x3, BEFORE palette correction (gate-driven order)",
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm75-front-left/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
