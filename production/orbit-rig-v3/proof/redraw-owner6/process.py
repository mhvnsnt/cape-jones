#!/usr/bin/env python3
"""Owner-rejected Dec24 redraw (y315/y67.5/y78.75 p+15): magenta flood key incl
enclosed pockets, cowl palette correction to (90,30,90) + alpha restore, uniform
scale registration to pitch-neighbor interp height in the SINGLE resample from raw,
unsharp RGB 60x3. No warp/composite/transform. Generated one at a time,
identity-locked to yaw neighbors + pitch p+30/p0 anchors. — Muse Cape"""
import json, collections, hashlib, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ROOT = "/home/hatch/workspace/cape-jones-rig/"
TARGET = (90, 30, 90)
CELLS = [
 dict(label="y315 p+15", out="assets/cells354-drawn/redraw-owner6/cell-y315_0_p+15-redraw-owner6.png",
      raw="assets/cells354-drawn/redraw-owner6/raw/media-generation-draw-one-single-full-body-cart-0-5b13735e-8d9d-4077-84ad-5233ebed6808.webp",
      rejected_raw="assets/cells354-drawn/redraw-owner6/raw/media-generation-draw-one-single-full-body-cart-0-d2d087ee-0e69-4288-9f40-b135703be361.webp",
      sources=["assets/cells354-drawn/p15-front-left2/cell-y303_75_p+15.png",
               "assets/cells354-drawn/p15-front-left2/cell-y326_25_p+15.png",
               "assets/cells354-spherical/cells/cell-y315_0_p+30.png",
               "assets/cells354-spherical/cells/cell-y315_0_p+0.png"],
      interp={"h": 1120, "top": 48, "bottom": 1168, "basis": "p+30 h1120/top48, p0 h1120/top48"}),
 dict(label="y67.5 p+15", out="assets/cells354-drawn/redraw-owner6/cell-y67_5_p+15-redraw-owner6.png",
      raw="assets/cells354-drawn/redraw-owner6/raw/media-generation-draw-one-single-full-body-cart-0-0ef5b6a2-4bed-4f8b-9d01-891877cae2a6.webp",
      sources=["assets/cells354-drawn/redraw11/cell-y56_25_p+15.png",
               "assets/cells354-drawn/p15-right/cell-y78_75_p+15.png",
               "assets/cells354-drawn/p30-right/cell-y67_5_p+30.png",
               "assets/cells354-drawn/p0-right/cell-y67_5_p+0.png"],
      interp={"h": 1108, "top": 54, "bottom": 1162, "basis": "p+30 h1100/top57, p0 h1116/top51 midpoint"}),
 dict(label="y78.75 p+15", out="assets/cells354-drawn/redraw-owner6/cell-y78_75_p+15-redraw-owner6.png",
      raw="assets/cells354-drawn/redraw-owner6/raw/media-generation-draw-one-single-full-body-cart-0-7e8f020a-ba6c-4195-ab2f-38ff241bf1da.webp",
      rejected_raw="assets/cells354-drawn/redraw-owner6/raw/media-generation-draw-one-single-full-body-cart-0-2b43629c-f7c7-48b9-8097-3b1335da15ee.webp",
      sources=["assets/cells354-drawn/redraw-owner6/cell-y67_5_p+15-redraw-owner6.png",
               "assets/cells354-drawn/p15-right/cell-y90_0_p+15.png",
               "assets/cells354-drawn/p30-right/cell-y78_75_p+30.png",
               "assets/cells354-drawn/p0-right/cell-y78_75_p+0.png"],
      interp={"h": 1111, "top": 49, "bottom": 1160, "basis": "p+30 h1111/top46, p0 h1111/top51 midpoint"}),
]
def purple_mask(a):
    rgb = a[:, :, :3]; r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    return (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (rgb.max(axis=2) > 35)
def mode_of(a, mask):
    px = a[:, :, :3][mask]
    return collections.Counter(map(tuple, px.astype(int).tolist())).most_common(1)[0][0]
report = {}
for c in CELLS:
    a = np.array(Image.open(ROOT + c["raw"]).convert("RGB")).astype(float)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    bg_like = (g < 90) & (r > g + 80) & (b > g + 60) & (r > 110)
    lab, n = ndimage.label(bg_like)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    enc = bg_like & ~bg; lab_e, n_e = ndimage.label(enc); pocket_px = 0
    if n_e:
        means = np.asarray(ndimage.mean(r, lab_e, range(1, n_e + 1)))
        gmeans = np.asarray(ndimage.mean(g, lab_e, range(1, n_e + 1)))
        sizes = np.asarray(ndimage.sum(enc, lab_e, range(1, n_e + 1)))
        pocket = np.isin(lab_e, np.where((means > 140) | ((sizes > 50) & (means > 120)) | ((means > 120) & (gmeans < 12)))[0] + 1)
        pocket_px = int(pocket.sum()); bg = bg | pocket
    alpha = np.where(bg, 0, 255).astype(float)
    fringe = ndimage.binary_dilation(bg, iterations=1) & ~bg & bg_like; alpha[fringe] = 0
    out = np.dstack([a, alpha])
    edge = ndimage.binary_dilation(bg, iterations=2) & (alpha > 0)
    for ch in (0, 2):
        cap = out[:, :, 1] + 60; sel = edge & (out[:, :, ch] > cap) & (out[:, :, 1] < 90); out[:, :, ch][sel] = cap[sel]
    mask = purple_mask(out); interior = ndimage.binary_erosion(mask, iterations=3)
    if interior.sum() < 200: interior = mask
    before = mode_of(out, interior)
    dil = ndimage.binary_dilation(mask, iterations=2); rgb = out[:, :, :3]
    rr, gg, bb = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    e2 = dil & ~mask & (out[:, :, 3] > 80) & (rr >= gg) & (bb >= gg) & (rgb.max(axis=2) > 35) & (rgb.max(axis=2) < 210)
    src = np.array(before, float); tgt = np.array(TARGET, float)
    for region, w in ((mask, 1.0), (e2, 0.6)):
        corrected = tgt + (rgb[region] - src) * 0.25
        rgb[region] = rgb[region] * (1 - w) + corrected * w
    out[:, :, :3] = np.clip(rgb, 0, 255); out[:, :, 3][mask] = 255; out[out[:, :, 3] == 0, :3] = 0
    im = Image.fromarray(out.astype(np.uint8), "RGBA")
    bb0 = im.getchannel("A").getbbox(); raw_h = bb0[3] - bb0[1]; raw_w = bb0[2] - bb0[0]
    scale = c["interp"]["h"] / raw_h; nw = round(raw_w * scale)
    crop = im.crop(bb0).resize((nw, c["interp"]["h"]), Image.LANCZOS)  # the one resample
    canvas = Image.new("RGBA", (800, 1200), (0, 0, 0, 0))
    canvas.alpha_composite(crop, ((800 - nw) // 2, c["interp"]["bottom"] - c["interp"]["h"]))
    for _ in range(3):
        rr_, gg_, bb_, aa_ = canvas.split()
        rgb2 = Image.merge("RGB", (rr_, gg_, bb_)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        canvas = Image.merge("RGBA", (*rgb2.split(), aa_))
    canvas.save(ROOT + c["out"])
    a2 = np.array(canvas).astype(float); m2 = purple_mask(a2)
    inter2 = ndimage.binary_erosion(m2, iterations=3)
    bb = canvas.getchannel("A").getbbox()
    semi = int(((a2[:, :, 3] > 20) & (a2[:, :, 3] < 235) & m2).sum())
    report[c["label"]] = {"file": c["out"], "raw": c["raw"], "sources": c["sources"],
      "cowl_target": list(TARGET), "cowl_before_mode": before,
      "cowl_after_mode": mode_of(a2, inter2 if inter2.sum() >= 200 else m2),
      "semi_transparent_purple_px": semi, "enclosed_magenta_pocket_px_keyed": pocket_px,
      "raw_bbox": list(bb0), "scale": round(scale, 4), "interp": c["interp"],
      "bbox_after": list(bb), "height_after": bb[3] - bb[1], "width_after": bb[2] - bb[0],
      "sha256": hashlib.sha256(open(ROOT + c["out"], "rb").read()).hexdigest()}
    side = {"sources": c["sources"], "resamples": 1, "signed": "— Muse Cape",
      "method": f"generated-drawn one at a time serially (owner-rejected Dec24 redraw), identity-locked yaw neighbors + pitch p+30/p0 anchors {c['sources']}, pitch halfway {c['label']}, magenta flood key incl enclosed pockets, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore, uniform scale registration to anchor-interp height {c['interp']['h']} in single resample from raw 800x1200, unsharp RGB 60x3 (proof/redraw-owner6/process.py)",
      "palette": "cape-current", "cowl_target": list(TARGET)}
    json.dump(side, open(ROOT + c["out"] + ".gate.json", "w"), indent=1)
    print(c["label"], json.dumps(report[c["label"]]))
json.dump(report, open(ROOT + "proof/redraw-owner6/process.json", "w"), indent=1)
print("signed — Muse Cape")
