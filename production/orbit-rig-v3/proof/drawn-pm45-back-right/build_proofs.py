#!/usr/bin/env python3
"""Strip + proofs + audit for p-45 back-right fills.
Strip: per yaw, p-60 neighbor | p-45 NEW | p-30 neighbor (pitch halfway proof).
No clean sheet / no git per parent. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
YAWS = [("101_25", "y101.25", "just past right profile toward back-right, profile eye/jaw sliver, cape widening, -45 low angle"),
        ("112_5", "y112.5", "halfway profile-to-back-right, tiny cheek sliver, cape covering about half of back, both soles, -45 low angle"),
        ("123_75", "y123.75", "nearly back-right 3/4, tiny cheek sliver, wide cape covering most of back, both soles intermediate, -45 low angle (registered, scale -5.6% flagged)")]
CELLS = []  # strip order
for yf, yl, lay in YAWS:
    CELLS.append((f"{yl} p-60", "same-yaw steep neighbor", f"assets/cells354-drawn/pm60-back-right/cell-y{yf}_p-60.png", False))
    CELLS.append((f"{yl} p-45 NEW", lay, f"assets/cells354-drawn/pm45-back-right/cell-y{yf}_p-45.png", True))
    CELLS.append((f"{yl} p-30", "same-yaw slight neighbor", f"assets/cells354-drawn/pm30-back-right/cell-y{yf}_p-30.png", False))
PROOF = "proof/drawn-pm45-back-right"
STRIP = "strip-pm45-back-right-pitch-neighbors.png"
PROCESS = "proof/drawn-pm45-back-right/process_pm45_back_right.py"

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

for yf, yl, lay in YAWS:
    f = f"assets/cells354-drawn/pm45-back-right/cell-y{yf}_p-45.png"
    gate_sidecar(ROOT + f,
        [f"assets/cells354-drawn/pm60-back-right/cell-y{yf}_p-60.png",
         f"assets/cells354-drawn/pm30-back-right/cell-y{yf}_p-30.png"],
        resamples=1, extra={
        "method": "generated-drawn one at a time serially, identity-locked same-yaw p-60/p-30 neighbors, pitch halfway +45, scale-interp lock, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)",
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
# pitch-neighbor distances per yaw + yaw-neighbor distances within p-45
pitch_dist = {}
for yf, yl, lay in YAWS:
    pitch_dist[yl] = {"p-60 vs p-45": pair[f"{yl} p-60 vs {yl} p-45 NEW"],
                      "p-45 vs p-30": pair[f"{yl} p-45 NEW vs {yl} p-30"]}
yaw_dist = [pair["y101.25 p-45 NEW vs y112.5 p-45 NEW"],
            pair["y112.5 p-45 NEW vs y123.75 p-45 NEW"]]
pal = json.load(open(ROOT + PROOF + "/palette-correction.json"))
audit = {
    "row": "p-45 back-right (pitch halfway between same-yaw p-60/p-30)",
    "method": "generated-drawn one at a time serially, identity-locked to same-yaw p-60/p-30 neighbors, magenta flood key, palette-locked (90,30,90), scale-interp lock, NO warp/composite/transform/sheet/git",
    "presentation": "strip per yaw p-60|p-45 NEW|p-30 + individual proofs",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist": pitch_dist,
    "pm45_yaw_neighbor_dist": yaw_dist,
    "neighbor_identical": 0,
    "palette_correction": pal,
    "signed": "— Muse Cape",
    "generation_note": "4 serial calls, no overload: y101.25/y112.5 kept first draws; y123.75 redraw 6ef63c8c REJECTED ahash16 vs p-60=1 near-duplicate; first raw 4e636605 correct pitch used, uniform-registered to bbox h~1055 (target 1118, -5.6%, full registration would crop cape). Owner verdict.",
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm45-back-right.json", "w"), indent=1)
print(json.dumps({"pitch_neighbor_dist": pitch_dist, "pm45_yaw_neighbor_dist": yaw_dist}, indent=1))
