#!/usr/bin/env python3
"""Strip + proofs + audit for p+15 back-left2 fills (y202.5/213.75/225).
Strip: per yaw, p+30 neighbor | p+15 NEW | p0 neighbor (pitch halfway proof).
y225 neighbors are the spherical anchors. p+30 neighbors mirrored vs p0; NEW follows p0. No clean sheet / no git per parent.
— Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# (file_yaw, label, layman, p30_path, p0_path)
YAWS = [("202_5", "y202.5", "halfway back to back-left, tiny cheek sliver left, left arm prominent, cape to right, +15 slight high angle",
         "assets/cells354-drawn/p30-back-left/cell-y202_5_p+30.png", "assets/cells354-drawn/p0-back-left/cell-y202_5_p+0.png"),
        ("213_75", "y213.75", "three-quarters toward back-left diagonal, small cheek sliver left, left arm/leg prominent, cape diagonal right, +15 slight high angle",
         "assets/cells354-drawn/p30-back-left/cell-y213_75_p+30.png", "assets/cells354-drawn/p0-back-left/cell-y213_75_p+0.png"),
        ("225_0", "y225", "exact back-left diagonal 3/4 back, cheek/profile sliver left, left arm prominent, cape sweeping right, +15 slight high angle",
         "assets/cells354-spherical/cells/cell-y225_0_p+30.png", "assets/cells354-spherical/cells/cell-y225_0_p+0.png")]
CELLS = []
for yf, yl, lay, p30, p0 in YAWS:
    CELLS.append((f"{yl} p+30", "same-yaw steep neighbor (mirrored)", p30, False))
    CELLS.append((f"{yl} p+15 NEW", lay, f"assets/cells354-drawn/p15-back-left2/cell-y{yf}_p+15.png", True))
    CELLS.append((f"{yl} p0", "same-yaw eye-level neighbor", p0, False))
PROOF = "proof/drawn-p15-back-left2"
STRIP = "strip-p15-back-left2-pitch-neighbors.png"
PROCESS = "proof/drawn-p15-back-left2/process_p15_back_left2.py"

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
    f = f"assets/cells354-drawn/p15-back-left2/cell-y{yf}_p+15.png"
    gate_sidecar(ROOT + f, [p30, p0], resamples=0, extra={
        "method": "generated-drawn one at a time serially, identity-locked same-yaw p+30/p0 neighbors, pitch halfway +15, NEW follows p0 yaw orientation (p+30 mirrored), scale-interp lock, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw native 800x1200, 0 resamples)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 9, H), (40, 40, 50)); d = ImageDraw.Draw(strip)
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
    pitch_dist[yl] = {"p+30 vs p+15": pair[f"{yl} p+30 vs {yl} p+15 NEW"],
                      "p+15 vs p0": pair[f"{yl} p+15 NEW vs {yl} p0"]}
yaw_dist = [pair["y202.5 p+15 NEW vs y213.75 p+15 NEW"],
            pair["y213.75 p+15 NEW vs y225 p+15 NEW"]]
pal = json.load(open(ROOT + PROOF + "/palette-correction.json"))
audit = {
    "row": "p+15 back-left2 (pitch halfway between same-yaw p+30/p0; y225 neighbors spherical anchors)",
    "method": "generated-drawn one at a time serially, identity-locked to same-yaw p+30/p0 neighbors, magenta flood key, palette-locked (90,30,90), scale-interp lock, NO warp/composite/transform/sheet/git",
    "presentation": "strip per yaw p+30|p+15 NEW|p0 + individual proofs",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist": pitch_dist,
    "p15_yaw_neighbor_dist": yaw_dist,
    "neighbor_identical": 0,
    "palette_correction": pal,
    "signed": "— Muse Cape",
    "generation_note": "3 serial calls, no overload, no redraw. Honest flag: p+30 neighbors are mirrored vs p0 (prominent arm/cape/cheek sides swapped); NEW cells follow p0 yaw orientation (matching p+45 back-left2), so p+30 vs p+15 ahash distances run large. Owner verdict.",
}
json.dump(audit, open(ROOT + PROOF + "/audit-p15-back-left2.json", "w"), indent=1)
print(json.dumps({"pitch_neighbor_dist": pitch_dist, "p15_yaw_neighbor_dist": yaw_dist}, indent=1))
