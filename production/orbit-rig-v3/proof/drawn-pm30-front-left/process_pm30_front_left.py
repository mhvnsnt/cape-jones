"""Key + palette-lock p-30 front-left drawn cells y281.25/292.5/303.75 (low angle, camera below looking up 30 deg). Dec 23.
Generation one at a time, both anchors cell-y270_0_p-30 + cell-y315_0_p-30 each call: y281.25 dfd509d2 near-profile facing viewer-right turned toward viewer, one eye, far arm emerging viewer-right, cape viewer-left; y292.5 e4b02ff2 halfway, chest half-open, far-eye sliver, both legs/knee pads; y303.75 fc283c65 nearly front-left 3/4, both eyes far narrow, emblem sliver. 3 calls, 0 rejects; neighbor ahash16 16/12/24/16 all >=5, dist-from-y270 16/26/50/62 monotonic.
Adapted exactly from proof/drawn-p0-front-left/process_p0_front_left.py (incl. documented large enclosed-pocket key deviation).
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
    "cell-y281_25_p-30.png": "dfd509d2-972c-44ef-99e1-12d8045cc3b9",
    "cell-y292_5_p-30.png": "e4b02ff2-36b1-4ba6-bb2d-cb0f4b3a205f",
    "cell-y303_75_p-30.png": "fc283c65-242f-4a50-83fa-684de5970fa0",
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
    raw_path = ROOT + f"proof/drawn-pm30-front-left/raw/media-generation-draw-one-single-full-body-cart-0-{uid}.webp"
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
    path = ROOT + "assets/cells354-drawn/pm30-front-left/" + name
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
        "after_mode": mode_of(a2, comp2),
        "after_mean": a2[:, :, :3][comp2].mean(axis=0).round(1).tolist(),
        "corrected_px": int(comp.sum()), "semi_transparent_purple_px": semi,
        "enclosed_magenta_pocket_px_keyed": pocket_px,
        "alpha_bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
    }
    print(name, report[name])
json.dump(report, open(ROOT + "proof/drawn-pm30-front-left/palette-correction.json", "w"), indent=1)
# SCALE LOCK: alpha bbox height 1090-1120 (anchors h1120 top48); uniform scale
# registration to h1105 top52 if outside, documented in report. — Muse Cape
for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm30-front-left/" + name
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").getbbox(); h = bb[3]-bb[1]
    reg = {"bbox_before": list(bb), "height_before": h, "registered": False}
    if not (1090 <= h <= 1120):
        crop = im.crop(bb); nh = 1105; nw = round(crop.width*nh/h)
        crop = crop.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (800,1200), (0,0,0,0))
        canvas.alpha_composite(crop, ((800-nw)//2, 52)); canvas.save(path)
        reg.update({"registered": True, "target_height": 1105, "target_top": 52, "scale": round(nh/h,4)})
    bb2 = Image.open(path).convert("RGBA").getchannel("A").getbbox()
    reg.update({"bbox_after": list(bb2), "height_after": bb2[3]-bb2[1], "top_after": bb2[1]})
    report[name]["scale_lock"] = reg; print(name, "SCALE", reg)
json.dump(report, open(ROOT + "proof/drawn-pm30-front-left/palette-correction.json", "w"), indent=1)

for name in RAW:
    path = ROOT + "assets/cells354-drawn/pm30-front-left/" + name
    im = Image.open(path).convert("RGBA")
    for _ in range(3):
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        im = Image.merge("RGBA", (*rgb.split(), a))
    im.save(path)
    report[name]["unsharp"] = "RGB-only radius2 percent60 x3"
    report[name]["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
json.dump(report, open(ROOT + "proof/drawn-pm30-front-left/palette-correction.json", "w"), indent=1)
print("signed — Muse Cape")
