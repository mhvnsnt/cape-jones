#!/usr/bin/env python3
"""Key + palette-lock p-75 front-left-to-front drawn cells y326.25/337.5/348.75. Dec 23.
Adapted from proof/drawn-pm60-front/process_pm60_front.py (magenta flood key
incl. enclosed pockets signature mean r>120 g<12, palette target (90,30,90),
unsharp RGB 60x3). One at a time, anchors cell-y315_0_p-75 + cell-y0_0_p-75
each call, 1280x1920 magenta, resized once LANCZOS to 800x1200.
Scale-lock ADAPTATION for p-75: anchors vary in every dimension
(y315 bbox 21,235,779,1125 h890 w758; y0 72,205,727,995 h790 w655), so
lock is interpolated height (targets h865/840/815, bottoms 1093/1060/1028,
widths 732/707/681) within +-3%, uniform registration to target
height/bottom/center only if outside, no upscale >1.02. NO warp/composite.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y326_25_p-75.png": "509ef858-e621-4190-ab51-d9d4ec19f7e5",
    "cell-y337_5_p-75.png": "58b43826-b1dd-4f78-8087-637669de7587",
    "cell-y348_75_p-75.png": "3edad142-b60c-42de-afe4-fb97532660ce",
}
# interpolated scale targets (t=.25/.5/.75 between y315 and y0 anchors)
TARGET_BBOX = {
    "cell-y326_25_p-75.png": {"h": 865, "w": 732, "top": 228, "bottom": 1093},
    "cell-y337_5_p-75.png": {"h": 840, "w": 707, "top": 220, "bottom": 1060},
    "cell-y348_75_p-75.png": {"h": 815, "w": 681, "top": 213, "bottom": 1028},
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
    import glob
    _g = glob.glob(ROOT + f"proof/drawn-pm75-front/raw/*-{uid}.webp")
    raw_path = _g[0]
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
        gmeans = np.asarray(ndimage.mean(g, lab_e, range(1, n_e + 1)))
        sizes_e = np.asarray(ndimage.sum(enc, lab_e, range(1, n_e + 1)))
        # p30 deviation documented: dark-magenta bg pocket (549px, mean_r 136.9)
        # fell under the p60 >140 threshold and showed in strip; also key large
        # enclosed pockets >50px with mean_r>120 (cowl/emblem components are
        # not bg_like at this size). — Muse Cape
        pocket = np.isin(lab_e, np.where((means > 140) | ((sizes_e > 50) & (means > 120)) | ((means > 120) & (gmeans < 12)))[0] + 1)  # + signature mean r>120 g<12 per task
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
    # deviation from p0-front top-2 comp: y326.25 cowl split >2 comps, uncorrected
    # comp became mode (109,38,108) gate FAIL; correct ALL purple comps (cowl+emblem
    # same target) — Muse Cape
    comp = mask
    # Mode from eroded interior only (pm75-right precedent): despill-capped
    # edge px (66,6,66) otherwise dominate mode and mis-shift cowl;
    # first gate run FAILed y348.75 delta [9,5,13] for exactly this.
    interior = ndimage.binary_erosion(comp, iterations=3)
    if interior.sum() < 200: interior = comp
    before_mode = mode_of(out, interior)
    before_mean = out[:, :, :3][interior].mean(axis=0)
    dil = ndimage.binary_dilation(comp, iterations=2)
    rgb = out[:, :, :3]; rr, gg, bb = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    e2 = dil & ~comp & (out[:, :, 3] > 80) & (rr >= gg) & (bb >= gg) & (rgb.max(axis=2) > 35) & (rgb.max(axis=2) < 210)
    src = np.array(before_mode, float); tgt = np.array(TARGET, float)
    # deviation: compression 0.25 not p0 0.5 — y326.25 src mode dark (69,25,88),
    # 0.5 left bright cowl cluster mode (109,38,108) delta19 gate FAIL;
    # 0.25 maps src->target and bright cluster within tol, shading retained
    for region, w in ((comp, 1.0), (e2, 0.6)):
        corrected = tgt + (rgb[region] - src) * 0.25
        rgb[region] = rgb[region] * (1 - w) + corrected * w
    out[:, :, :3] = np.clip(rgb, 0, 255)
    out[:, :, 3][comp] = 255
    # zero transparent RGB (was magenta) so scale/unsharp cannot bleed
    # magenta/green fringe into opaque edge px — Muse Cape
    out[out[:, :, 3] == 0, :3] = 0
    path = ROOT + "assets/cells354-drawn/pm75-front/" + name
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    m2 = purple_mask(a2)
    comp2 = m2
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
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm75-front/palette-correction.json", "w"), indent=1)

# SCALE LOCK (p-75 adaptation, documented): anchors y315 (21,235,779,1125)
# h890 w758 and y0 (72,205,727,995) h790 w655 vary in all dimensions, so
# targets are linear interpolations at t=.25/.5/.75: h865/840/815,
# w732/707/681, bottom 1093/1060/1028. Lock = height within +-3% of interp
# (pm75-front-right precedent); uniform-scale registration to target
# height/bottom/centered only if outside. No upscale beyond 1.02 (quality
# rot -> reject/regenerate). Width/bottom reported, not locked, since drawn
# cape spread varies. — Muse Cape
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm75-front/" + name
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").getbbox(); h = bb[3]-bb[1]; w = bb[2]-bb[0]
    tgt = TARGET_BBOX[name]
    reg = {"bbox_before": list(bb), "height_before": h, "width_before": w, "registered": False,
           "interp_target": tgt,
           "height_dev_pct": round(100*(h-tgt["h"])/tgt["h"],2),
           "lock": "height within +-3% of interp h865/840/815 (anchors h890->790 w758->655 bottom1125->995)"}
    if abs(h - tgt["h"]) > 0.03 * tgt["h"]:
        scale = tgt["h"] / h
        assert scale <= 1.02, f"{name} would need upscale {scale:.3f} - reject/regenerate, do not upscale"
        crop = im.crop(bb); nw = round(w * scale); nh = tgt["h"]
        crop = crop.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (800,1200), (0,0,0,0))
        canvas.alpha_composite(crop, ((800-nw)//2, tgt["bottom"]-nh)); canvas.save(path)
        reg.update({"registered": True, "target_height": tgt["h"], "target_bottom": tgt["bottom"], "scale": round(scale,4)})
    bb2 = Image.open(path).convert("RGBA").getchannel("A").getbbox()
    reg.update({"bbox_after": list(bb2), "height_after": bb2[3]-bb2[1], "width_after": bb2[2]-bb2[0], "top_after": bb2[1], "bottom_after": bb2[3]})
    report[name]["scale_lock"] = reg; print(name, "SCALE", reg)
json.dump(report, open(ROOT + "proof/drawn-pm75-front/palette-correction.json", "w"), indent=1)
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm75-front/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm75-front/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
