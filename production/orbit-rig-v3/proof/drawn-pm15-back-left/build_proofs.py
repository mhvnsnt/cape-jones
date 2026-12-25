#!/usr/bin/env python3
"""Strip + proofs + audit for p-15 slight-low-angle back-left fills (no sheet/git). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
ROWS = [
 ("168_75", "y168.75", "nearly straight back, tiny tan cheek sliver at right cowl edge, cape moderately flared, arms partly visible, medium legs, slight low angle",
  "assets/cells354-drawn/p0-back/cell-y168_75_p+0.png",
  "assets/cells354-drawn/pm30-back/cell-y168_75_p-30.png"),
 ("180_0", "y180", "exact straight back, symmetric, no face, cape moderately flared, arms partly visible equally, medium legs, slight low angle",
  "assets/cells354/cells/cell-y180_0_p+0.png",
  "assets/cells354/cells/cell-y180_0_p-30.png"),
 ("191_25", "y191.25", "past straight back toward back-left, no face, frame-right arm prominent, cape moderately flared asymmetric, medium legs, slight low angle",
  "assets/cells354-drawn/p0-back-left/cell-y191_25_p+0.png",
  "assets/cells354-drawn/pm30-back-left/cell-y191_25_p-30.png"),
]
CELLS = []
for yf, yl, lay, p0, pm30 in ROWS:
    CELLS.append((f"{yl} p0", "eye-level anchor", p0))
    CELLS.append((f"{yl} p-15", lay, f"assets/cells354-drawn/pm15-back-left/cell-y{yf}_p-15.png"))
    CELLS.append((f"{yl} p-30", "low-angle anchor", pm30))
PROOF = "proof/drawn-pm15-back-left"
STRIP = "strip-pm15-back-left-pitch.png"
NOTE = ("Generated ONE AT A TIME, viewed after each, no rejects: y168.75 1f9f3789 nearly straight back, "
        "tiny cheek sliver right; y180 798cc739 exact symmetric straight back; y191.25 0980b4f3 past straight "
        "back, frame-right arm prominent following p-30 orientation. y180 anchors are cells354 base p0/p-30 "
        "(no drawn y180 p0/p-30, same as p+15 back-left lane). Owner verdict.")
PROCESS = "proof/drawn-pm15-back-left/process_pm15_back_left.py"

def ahash(p):
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (40, 40, 50, 255)); bg.alpha_composite(im)
    g = bg.convert("L").resize((16, 16))
    px = list(g.getdata()); avg = sum(px) / len(px)
    return "".join("1" if x > avg else "0" for x in px)

def gate_sidecar(path, sources, resamples=0, extra=None):
    d = {"sources": sources, "resamples": resamples, "signed": "— Muse Cape"}
    if extra: d.update(extra)
    json.dump(d, open(path + ".gate.json", "w"), indent=1)

pal = json.load(open(ROOT + PROOF + "/palette-correction.json"))
for i, (yf, yl, lay, p0, pm30) in enumerate(ROWS):
    new = CELLS[i * 3 + 1][2]
    reg = pal[os.path.basename(new)]["scale_lock"]
    gate_sidecar(ROOT + new, [p0, pm30], resamples=reg.get("resamples", 1 if reg["registered"] else 0), extra={
        "method": "generated-drawn one at a time, identity-locked same-yaw p0+p-30 anchors, magenta flood key, scale-lock checked vs anchor h mean (register only >3%), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw native 800x1200); unsharp RGB-only percent60 x3",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f) in enumerate(CELLS):
    im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
    x, y = (i % 3) * W, (i // 3) * H
    strip.paste(im, (x + (W - im.width) // 2, y + 36 + (H - 44 - im.height) // 2), im)
    d.text((x + 10, y + 10), label + (" NEW" if i % 3 == 1 else ""), fill=(255, 255, 0) if i % 3 == 1 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS], resamples=1)

for i in (1, 4, 7):
    f = CELLS[i][2]
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + PROOF + "/proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f], resamples=0)

hashes = {c[0]: ahash(ROOT + c[2]) for c in CELLS}
pair = {}
for a, b in itertools.combinations(CELLS, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
audit = {
    "row": "p-15 slight-low-angle back-left (rows=yaw, cols=p0 anchor / p-15 NEW / p-30 anchor)",
    "method": "generated-drawn one at a time, identity-locked same-yaw p0+p-30, magenta flood key, palette-locked (90,30,90), scale-lock register>3%, unsharp RGB-only percent60 x3, NO warp/composite/transform",
    "presentation": "separate pitch strip + individual proofs (no sheet/git per parent direction this lane)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_dist_p15_vs_p0": [pair[f"{yl} p0 vs {yl} p-15"] for _, yl, *_ in ROWS],
    "pitch_dist_p15_vs_pm30": [pair[f"{yl} p-15 vs {yl} p-30"] for _, yl, *_ in ROWS],
    "yaw_neighbor_dist_p15": [pair["y168.75 p-15 vs y180 p-15"], pair["y180 p-15 vs y191.25 p-15"]],
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm15-back-left.json", "w"), indent=1)
print(json.dumps({k: audit[k] for k in ("pitch_dist_p15_vs_p0", "pitch_dist_p15_vs_pm30", "yaw_neighbor_dist_p15")}, indent=1))
print("signed — Muse Cape")
