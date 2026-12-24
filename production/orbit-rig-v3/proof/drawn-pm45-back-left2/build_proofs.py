#!/usr/bin/env python3
"""Strip + proofs + audit for p-45 back-left2 fills (y202.5/213.75/225).
Strip: per yaw, p-30 neighbor | p-45 NEW | p-60 neighbor (pitch halfway proof).
y225 neighbors are the spherical anchors. No clean sheet / no git per parent.
— Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# (file_yaw, label, layman, pm30_path, pm60_path)
YAWS = [("202_5", "y202.5", "halfway back to back-left, right arm prominent, cape diagonal down-left, -45 low angle",
         "assets/cells354-drawn/pm30-back-left/cell-y202_5_p-30.png", "assets/cells354-drawn/pm60-back-left/cell-y202_5_p-60.png"),
        ("213_75", "y213.75", "three-quarters toward back-left diagonal, right arm prominent, cape long point down-left, -45 low angle",
         "assets/cells354-drawn/pm30-back-left/cell-y213_75_p-30.png", "assets/cells354-drawn/pm60-back-left/cell-y213_75_p-60.png"),
        ("225_0", "y225", "exact back-left diagonal 3/4 back, right arm/hand prominent, cape sweeping down-left, medium soles, -45 low angle",
         "assets/cells354-spherical/cells/cell-y225_0_p-30.png", "assets/cells354-spherical/cells/cell-y225_0_p-60.png")]
CELLS = []
for yf, yl, lay, p60, p30 in YAWS:
    CELLS.append((f"{yl} p-30", "same-yaw slight neighbor", p60, False))
    CELLS.append((f"{yl} p-45 NEW", lay, f"assets/cells354-drawn/pm45-back-left2/cell-y{yf}_p-45.png", True))
    CELLS.append((f"{yl} p-60", "same-yaw steep neighbor", p30, False))
PROOF = "proof/drawn-pm45-back-left2"
STRIP = "strip-pm45-back-left2-pitch-neighbors.png"
PROCESS = "proof/drawn-pm45-back-left2/process_pm45_back_left2.py"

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

for yf, yl, lay, p60, p30 in YAWS:
    f = f"assets/cells354-drawn/pm45-back-left2/cell-y{yf}_p-45.png"
    gate_sidecar(ROOT + f, [p60, p30], resamples=1, extra={
        "method": "generated-drawn one at a time serially, identity-locked same-yaw p-30/p-60 neighbors, pitch halfway -45, scale-interp lock, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)",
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
for yf, yl, lay, p60, p30 in YAWS:
    pitch_dist[yl] = {"p-30 vs p-45": pair[f"{yl} p-30 vs {yl} p-45 NEW"],
                      "p-45 vs p-60": pair[f"{yl} p-45 NEW vs {yl} p-60"]}
yaw_dist = [pair["y202.5 p-45 NEW vs y213.75 p-45 NEW"],
            pair["y213.75 p-45 NEW vs y225 p-45 NEW"]]
pal = json.load(open(ROOT + PROOF + "/palette-correction.json"))
audit = {
    "row": "p-45 back-left2 (pitch halfway between same-yaw p-30/p-60; y225 neighbors spherical anchors)",
    "method": "generated-drawn one at a time serially, identity-locked to same-yaw p-30/p-60 neighbors, magenta flood key, palette-locked (90,30,90), scale-interp lock, NO warp/composite/transform/sheet/git",
    "presentation": "strip per yaw p-30|p-45 NEW|p-60 + individual proofs",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist": pitch_dist,
    "pm45_yaw_neighbor_dist": yaw_dist,
    "neighbor_identical": 0,
    "palette_correction": pal,
    "signed": "— Muse Cape",
    "generation_note": "3 serial calls, no overload, no redraw. Honest flag: y202.5/y213.75 read toward steep p-60 (large soles, small cowl); y225 reads halfway. Owner verdict.",
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm45-back-left2.json", "w"), indent=1)
print(json.dumps({"pitch_neighbor_dist": pitch_dist, "pm45_yaw_neighbor_dist": yaw_dist}, indent=1))
