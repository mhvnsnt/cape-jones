#!/usr/bin/env python3
"""Key + palette-lock p-60 front-left-to-front drawn cells y326.25/337.5/348.75. Dec 23.
Adapted from proof/drawn-pm30-front/process_pm30_front.py (magenta flood key
incl. enclosed pockets signature mean r>120 g<12, palette target (90,30,90),
unsharp RGB 60x3). One at a time, anchors cell-y315_0_p-60 + cell-y0_0_p-60
each call, 1280x1920 magenta, resized once LANCZOS to 800x1200.
Scale-lock ADAPTATION for p-60: anchors differ in height (y315 h1015 top153,
y0 h932 top236) but share width 736 + bottom 1168, so lock is width/bottom
(see below), NOT pm30 height 1090-1120. NO warp/composite/transform.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y326_25_p-60.png": "9bd6475f-c0e1-4254-b998-971b0069bda6",
    "cell-y337_5_p-60.png": "a55f5dd0-4883-4b2c-b679-e8c34859f0f2",
    "cell-y348_75_p-60.png": "312934d9-6a91-4b7c-9ae9-e3f64768ea56",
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
    _g = glob.glob(ROOT + f"proof/drawn-pm60-front/raw/*-{uid}.webp")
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
    before_mode = mode_of(out, comp)
    before_mean = out[:, :, :3][comp].mean(axis=0)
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
    path = ROOT + "assets/cells354-drawn/pm60-front/" + name
    Image.fromarray(out.astype(np.uint8), "RGBA").save(path)
    a2 = np.array(Image.open(path).convert("RGBA")).astype(float)
    m2 = purple_mask(a2)
    comp2 = m2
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
json.dump(report, open(ROOT + "proof/drawn-pm60-front/palette-correction.json", "w"), indent=1)

# SCALE LOCK (p-60 adaptation, documented): anchors y315 (32,153,768,1168)
# h1015 w736 and y0 (32,236,768,1168) h932 w736 share width+bottom, height
# descends toward front. Lock width 720-752 + bottom 1155-1180; uniform-scale
# registration to w736/bottom1168/centered only if outside. Height alone is
# NOT locked (y348.75 h~y0 anchor is correct, not shrink; shrink = width AND
# height both small). No upscale beyond 1.02 (would be quality rot -> reject).
# — Muse Cape
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm60-front/" + name
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").getbbox(); h = bb[3]-bb[1]; w = bb[2]-bb[0]
    reg = {"bbox_before": list(bb), "height_before": h, "width_before": w, "registered": False,
           "lock": "width 720-752, bottom 1155-1180 (anchors w736 bottom1168; heights 1015->932)"}
    if not (720 <= w <= 752 and 1155 <= bb[3] <= 1180):
        scale = 736 / w
        assert scale <= 1.02, f"{name} would need upscale {scale:.3f} - reject/regenerate, do not upscale"
        crop = im.crop(bb); nw = 736; nh = round(h * scale)
        crop = crop.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (800,1200), (0,0,0,0))
        canvas.alpha_composite(crop, ((800-nw)//2, 1168-nh)); canvas.save(path)
        reg.update({"registered": True, "target_width": 736, "target_bottom": 1168, "scale": round(scale,4)})
    bb2 = Image.open(path).convert("RGBA").getchannel("A").getbbox()
    reg.update({"bbox_after": list(bb2), "height_after": bb2[3]-bb2[1], "width_after": bb2[2]-bb2[0], "top_after": bb2[1], "bottom_after": bb2[3]})
    report[name]["scale_lock"] = reg; print(name, "SCALE", reg)
json.dump(report, open(ROOT + "proof/drawn-pm60-front/palette-correction.json", "w"), indent=1)
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm60-front/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm60-front/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
