#!/usr/bin/env python3
"""Strip + proofs + audit for p-15 back-left2 fills (y202.5/213.75/225).
Strip: per yaw, p0 neighbor | p-15 NEW | p-30 neighbor (pitch halfway proof).
p-30 neighbors mirrored vs p0; NEW follows p0. y225 retry Dec 23, anchors
spherical cell-y225_0_p+0/p-30, kept first take 29cf9c9e. No sheet/git.
— Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# (file_yaw, label, layman, p30_path, p0_path)
YAWS = [("202_5", "y202.5", "halfway back to back-left, tiny cheek sliver left, left arm prominent, cape to right, -15 slight low angle",
         "assets/cells354-drawn/pm30-back-left/cell-y202_5_p-30.png", "assets/cells354-drawn/p0-back-left/cell-y202_5_p+0.png"),
        ("213_75", "y213.75", "three-quarters toward back-left diagonal, small cheek sliver left, left arm/leg prominent, cape diagonal right, -15 slight low angle",
         "assets/cells354-drawn/pm30-back-left/cell-y213_75_p-30.png", "assets/cells354-drawn/p0-back-left/cell-y213_75_p+0.png"),
        ("225_0", "y225", "back-left diagonal, small cheek sliver left, left arm/leg prominent, cape diagonal right, -15 slight low angle",
         "assets/cells354-spherical/cells/cell-y225_0_p-30.png", "assets/cells354-spherical/cells/cell-y225_0_p+0.png")]
CELLS = []
for yf, yl, lay, p30, p0 in YAWS:
    CELLS.append((f"{yl} p0", "same-yaw eye-level neighbor", p0, False))
    CELLS.append((f"{yl} p-15 NEW", lay, f"assets/cells354-drawn/pm15-back-left2/cell-y{yf}_p-15.png", True))
    CELLS.append((f"{yl} p-30", "same-yaw steep low neighbor (mirrored)", p30, False))
PROOF = "proof/drawn-pm15-back-left2"
STRIP = "strip-pm15-back-left2-pitch-neighbors.png"
PROCESS = "proof/drawn-pm15-back-left2/process_pm15_back_left2.py"

def ahash(p):
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (40, 40, 50, 255)); bg.alpha_composite(im)
    g = bg.convert("L").resize((16, 16))
    px = list(g.getdata()); avg = sum(px) / len(px)
    return "".join("1" if x > avg else "0" for x in px)

def gate_sidecar(path, sources, resamples=1, extra=None):
    d = {"sources": sources, "resamples": resamples, "signed": "— Muse Cape"}
    if extra: d.update(extra)
    json.dump(d, open(path + ".gate.json", "w"), indent=1)

for yf, yl, lay, p30, p0 in YAWS:
    f = f"assets/cells354-drawn/pm15-back-left2/cell-y{yf}_p-15.png"
    gate_sidecar(ROOT + f, [p30, p0], resamples=0, extra={
        "method": "generated-drawn one at a time serially, identity-locked same-yaw p0/p-30 neighbors, pitch halfway -15 slight low angle, NEW follows p0 yaw orientation (p-30 mirrored), scale-interp lock, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw native 800x1200, 0 resamples)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * len(CELLS), H), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f, new) in enumerate(CELLS):
    im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
    strip.paste(im, (i * W + (W - im.width) // 2, 36 + (H - 44 - im.height) // 2), im)
    d.text((i * W + 10, 10), label, fill=(255, 255, 0) if new else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS])

for label, _, f, new in CELLS:
    if not new: continue
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + PROOF + "/proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f])

hashes = {c[0]: ahash(ROOT + c[2]) for c in CELLS}
pair = {}
for a, b in itertools.combinations(CELLS, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
pitch_dist = {}
for yf, yl, lay, p30, p0 in YAWS:
    pitch_dist[yl] = {"p0 vs p-15": pair[f"{yl} p0 vs {yl} p-15 NEW"],
                      "p-15 vs p-30": pair[f"{yl} p-15 NEW vs {yl} p-30"]}
yaw_dist = [pair["y202.5 p-15 NEW vs y213.75 p-15 NEW"], pair["y213.75 p-15 NEW vs y225 p-15 NEW"]]
pal = json.load(open(ROOT + PROOF + "/palette-correction.json"))
audit = {
    "row": "p-15 back-left2 (pitch halfway between same-yaw p0/p-30; y202.5/213.75/225 complete 3/3)",
    "method": "generated-drawn one at a time serially, identity-locked to same-yaw p0/p-30 neighbors (y225 spherical anchors), magenta flood key, palette-locked (90,30,90), scale-interp lock, NO warp/composite/transform/sheet/git",
    "presentation": "strip per yaw p0|p-15 NEW|p-30 + individual proofs (3 of 3 yaws)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist": pitch_dist,
    "pm15_yaw_neighbor_dist": yaw_dist,
    "neighbor_identical": 0,
    "palette_correction": pal,
    "signed": "— Muse Cape",
    "generation_note": "y202.5/y213.75: 2 serial kept calls + 1 reject redraw (y213.75 first take p0-like, raw/rejected/). y225 retry Dec 23 alone: anchors spherical cell-y225_0_p+0/p-30, p-30 passed first for pitch, p0 orientation followed, kept first take 29cf9c9e. Honest flag: p-30 neighbors are mirrored vs p0 (prominent arm/cape/cheek sides swapped); NEW cells follow p0 yaw orientation, so p-15 vs p-30 ahash distances run large. Owner verdict.",
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm15-back-left2.json", "w"), indent=1)
print(json.dumps({"pitch_neighbor_dist": pitch_dist, "pm15_yaw_neighbor_dist": yaw_dist}, indent=1))
