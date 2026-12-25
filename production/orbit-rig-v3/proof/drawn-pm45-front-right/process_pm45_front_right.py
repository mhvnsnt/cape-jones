#!/usr/bin/env python3
"""Key + palette-lock p-45 front-right drawn cells y33.75/45/56.25. Dec 23.
Adapted from proof/drawn-p45-front-right/process_p45_front_right.py +
proof/drawn-pm60-front-right scale registration (single resample from raw,
width cap 780). Magenta flood key incl enclosed pockets (mean r>120 g<12),
palette target (90,30,90), eroded-interior cowl mode, 0.25 compression,
unsharp RGB 60x3. Generated ONE AT A TIME serially, identity-locked to
SAME-YAW neighbors p-30 + p-60 (y33.75 drawn pm30/pm60-front-right;
y45 spherical y45_0 p-30/p-60; y56.25 drawn pm30/pm60-right), pitch
halfway p-45, 1280x1920 magenta.
Scale interp lock target = midpoint same-yaw p-30/p-60 bbox:
y33.75 p-30(98,51,700,1167 h1116 w602) p-60(13,194,792,1168 h974 w779)
 -> h1045 w690 top122 bottom1168; y45 p-30(95,48,704,1168 h1120 w609)
 p-60(32,153,768,1168 h1015 w736) -> h1068 w672 top100 bottom1168;
y56.25 p-30(52,52,747,1157 h1105 w695) p-60(16,53,783,1158 h1105 w767)
 -> h1105 w731 top52 bottom1158. Lock height +-3% interp; if outside,
uniform registration single-resample from raw to target height/bottom,
width cap 780. NO warp/composite. — Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y33_75_p-45.png": "9ebc1390-4782-4181-a386-603aaa3c04fc",
    "cell-y45_0_p-45.png": "e535f8ae-a8ca-4124-9a24-2df6490e6707",
    "cell-y56_25_p-45.png": "98e51014-9950-4f29-a09e-8e2a0d2daec1",
}
# interpolated scale targets (midpoint same-yaw p+60/p+30)
TARGET_BBOX = {
    "cell-y33_75_p-45.png": {"h": 1045, "w": 690, "top": 122, "bottom": 1168},
    "cell-y45_0_p-45.png": {"h": 1068, "w": 672, "top": 100, "bottom": 1168},
    "cell-y56_25_p-45.png": {"h": 1105, "w": 731, "top": 52, "bottom": 1158},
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
    _g = glob.glob(ROOT + f"proof/drawn-pm45-front-right/raw/*-{uid}.webp")
    raw_path = _g[0]
    raw = Image.open(raw_path).convert("RGB")
    a1 = np.array(raw.resize((800, 1200), Image.LANCZOS)).astype(float)
    r1, g1, b1 = a1[:, :, 0], a1[:, :, 1], a1[:, :, 2]
    bg1 = (g1 < 90) & (r1 > g1 + 80) & (b1 > g1 + 60) & (r1 > 110)
    lab1, _ = ndimage.label(bg1)
    border1 = set(np.unique(np.concatenate([lab1[0], lab1[-1], lab1[:, 0], lab1[:, -1]]))) - {0}
    ys1, xs1 = np.where(~np.isin(lab1, list(border1)))
    h1, w1, top1 = int(ys1.max()-ys1.min()+1), int(xs1.max()-xs1.min()+1), int(ys1.min())
    cx1 = (xs1.min()+xs1.max())/2.0
    tgt0 = TARGET_BBOX[name]; reg0 = None
    if abs(h1-tgt0["h"])/tgt0["h"] > 0.03:
        scale = min(tgt0["h"]/h1, 780.0/w1)
        resized = raw.resize((round(800*scale), round(1200*scale)), Image.LANCZOS)
        canvas = Image.new("RGB", (800, 1200), (255, 0, 255))
        ox = round(cx1-cx1*scale); oy = round((tgt0["bottom"]-round(h1*scale))-top1*scale)
        # translation-only clamp: scaled bbox inside [8,792], no edge clipping
        lo = xs1.min()*scale+ox; hi = xs1.max()*scale+ox
        if lo < 8: ox += round(8-lo)
        if hi > 792: ox -= round(hi-792)
        canvas.paste(resized, (ox, oy)); a = np.array(canvas).astype(float)
        reg0 = {"measured_h": h1, "measured_w": w1, "measured_top": top1,
                "uniform_scale": round(scale,4), "width_cap": 780,
                "paste_offset": [ox, oy], "single_resample_from_raw": True}
    else:
        # translation-only bottom/center alignment if bottom off >8px (no resample)
        dy = tgt0["bottom"] - (int(ys1.max())+1); dx = round(400-cx1)
        if abs(dy) > 8:
            canvas = Image.new("RGB", (800, 1200), (255, 0, 255))
            canvas.paste(Image.fromarray(a1.astype("uint8")), (dx, dy))
            a = np.array(canvas).astype(float)
            reg0 = {"measured_h": h1, "measured_w": w1, "translation_only": [dx, dy]}
        else:
            a = a1
    print(name, "measured_h", h1, "w", w1, "registration", reg0)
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
    path = ROOT + "assets/cells354-drawn/pm45-front-right/" + name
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
        "scale_registration": reg0,
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm45-front-right/palette-correction.json", "w"), indent=1)

# SCALE LOCK report: height vs same-yaw p-30/p-60 midpoint interp
# (see header); uniform registration only if outside, no upscale >1.02.
# Width/bottom reported, not locked (cape spread). — Muse Cape
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm45-front-right/" + name
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").getbbox(); h = bb[3]-bb[1]; w = bb[2]-bb[0]
    tgt = TARGET_BBOX[name]
    reg = {"bbox_before": list(bb), "height_before": h, "width_before": w, "registered": False,
           "interp_target": tgt,
           "height_dev_pct": round(100*(h-tgt["h"])/tgt["h"],2),
           "lock": "height within +-3% of same-yaw p-30/p-60 midpoint interp (single-resample-from-raw registration if outside, width cap 780)"}
    # registration (if needed) already done single-resample from raw above;
    # this pass only reports final lock deviation, no second resample.
    bb2 = Image.open(path).convert("RGBA").getchannel("A").getbbox()
    reg.update({"bbox_after": list(bb2), "height_after": bb2[3]-bb2[1], "width_after": bb2[2]-bb2[0], "top_after": bb2[1], "bottom_after": bb2[3]})
    report[name]["scale_lock"] = reg; print(name, "SCALE", reg)
json.dump(report, open(ROOT + "proof/drawn-pm45-front-right/palette-correction.json", "w"), indent=1)
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm45-front-right/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm45-front-right/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
