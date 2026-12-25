"""Key + palette-lock p-60 front-left drawn cells y281.25/292.5/303.75 (extreme low angle, camera far below looking up 60 deg). Dec 23.
Generation one at a time, both anchors cell-y270_0_p-60 + cell-y315_0_p-60 each call, 4 calls 1 reject: first y281.25 raw 677bb9b5 REJECTED too turned (chest half-open, both knee pads, read ~y292.5; archived raw/rejected/); y281.25 raw 36ab1809 near-profile facing viewer-right, chest edge-on sliver, one eye, far knee/boot toe peeking, cape viewer-left (line softer than anchors, flagged); y292.5 raw becc85d6 halfway, chest half-open, both legs/knee pads, far arm visible; y303.75 raw 5eade8ca nearly front-left 3/4, both eyes far narrow, emblem sliver.
Adapted from proof/drawn-pm30-front-left/process_pm30_front_left.py (magenta flood key incl. enclosed-pocket mean_g<12 guard, palette correction to cowl (90,30,90), alpha restore, unsharp RGB 60 x3). DEVIATION documented: p-60 anchors differ in bbox height (y270 h1120 top48, y315 h1015 top153, both bottom1168) vs pm30 flat lock, so key/palette run at raw 1280x1920 and each cell gets ONE LANCZOS resample of the keyed crop to its anchor-interpolated target height/top (1094/74, 1068/100, 1041/127), x-center preserved from raw. No warp/composite/transform of the drawing itself; uniform scale registration only.
Palette: PALETTE-LOCK-DEC22.md. Master-layer cells, NOT proof edits.
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = "/home/hatch/workspace/cape-jones-rig/"
RAW = {
    "cell-y281_25_p-60.png": "36ab1809-677d-4c04-bd96-80085c32ab38",
    "cell-y292_5_p-60.png": "becc85d6-8760-4656-a2f2-8e3235eb7f88",
    "cell-y303_75_p-60.png": "5eade8ca-169d-45c8-aaaf-5ef8f466f261",
}
# Anchor-interpolated scale targets: y270 p-60 bbox h1120 top48 bottom1168,
# y315 p-60 bbox h1015 top153 bottom1168 (anchors differ, unlike pm30).
# Linear interpolation by yaw fraction 1/4, 1/2, 3/4. — Muse Cape
TARGET_H = {"cell-y281_25_p-60.png": 1094, "cell-y292_5_p-60.png": 1068, "cell-y303_75_p-60.png": 1041}
TARGET_TOP = {"cell-y281_25_p-60.png": 74, "cell-y292_5_p-60.png": 100, "cell-y303_75_p-60.png": 127}
TARGET = (90, 30, 90)

def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)

def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.tolist())).most_common(1)[0][0]

report = {}
KEYED = {}
for name, uid in RAW.items():
    raw_path = ROOT + f"proof/drawn-pm60-front-left/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
    a = np.array(Image.open(raw_path).convert("RGB")).astype(float)  # raw 1280x1920; single resample later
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
        # p30 deviation documented: dark-magenta bg pocket (549px, mean_r 136.9)
        # fell under the p60 >140 threshold and showed in strip; also key large
        # enclosed pockets >50px with mean_r>120 (cowl/emblem components are
        # not bg_like at this size). — Muse Cape
        # signature per task: enclosed pocket mean_r>120 and mean_g<12 (cowl/emblem g~30, safe)
        pocket = np.isin(lab_e, np.where(((means > 140) | ((sizes_e > 50) & (means > 120))) & (means_g < 12))[0] + 1)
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
    path = ROOT + "assets/cells354-drawn/pm60-front-left/" + name
    KEYED[name] = Image.fromarray(out.astype(np.uint8), "RGBA")
    a2 = out.astype(float)
    m2 = purple_mask(a2)
    lab3, n3 = ndimage.label(m2)
    s3 = ndimage.sum(m2, lab3, range(1, n3 + 1))
    comp2 = np.isin(lab3, np.argsort(-s3)[:2] + 1)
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
        "sha256": "pending-scale-registration",
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm60-front-left/palette-correction.json", "w"), indent=1)
# SCALE LOCK (adapted): anchor-interpolated target height/top, ONE resample
# from keyed raw crop, x-center preserved (raw center x 800/1280). — Muse Cape
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm60-front-left/" + name
    im = KEYED[name]
    bb = im.getchannel("A").getbbox(); h = bb[3]-bb[1]
    th, ttop = TARGET_H[name], TARGET_TOP[name]
    crop = im.crop(bb); nw = round(crop.width*th/h)
    crop = crop.resize((nw, th), Image.LANCZOS)  # the single resample
    cx_final = (bb[0]+bb[2])/2 * 800/1280
    x0 = round(cx_final - nw/2)
    canvas = Image.new("RGBA", (800,1200), (0,0,0,0))
    canvas.alpha_composite(crop, (x0, ttop)); canvas.save(path)
    bb2 = canvas.getchannel("A").getbbox()
    reg = {"bbox_raw": list(bb), "height_raw": h, "registered": True,
           "target_height": th, "target_top": ttop, "scale_vs_raw": round(th/h,4),
           "resamples": 1, "bbox_after": list(bb2),
           "height_after": bb2[3]-bb2[1], "top_after": bb2[1]}
    report[name]["scale_lock"] = reg; print(name, "SCALE", reg)
json.dump(report, open(ROOT + "proof/drawn-pm60-front-left/palette-correction.json", "w"), indent=1)

for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm60-front-left/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm60-front-left/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
