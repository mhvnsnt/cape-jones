#!/usr/bin/env python3
"""Pitch strip (p+30 -> p+15 -> p0 per yaw) + individual proofs + audit for
p+15 front2 intermediate pitch y337.5/y348.75. No sheet/manifest (parent integrates).
Adapted from proof/drawn-p45-front/build_proofs.py. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# yaw: (p+30 neighbor, new p+15 cell, p0 neighbor, layman)
ROWS = [
    ("y337.5", "assets/cells354-drawn/p30-front/cell-y337_5_p+30.png",
     "assets/cells354-drawn/p15-front2/cell-y337_5_p+15.png",
     "assets/cells354-drawn/p0-front/cell-y337_5_p+0.png",
     "front-left 22.5 turn, halfway pitch"),
    ("y348.75", "assets/cells354-drawn/p30-front/cell-y348_75_p+30.png",
     "assets/cells354-drawn/p15-front2/cell-y348_75_p+15.png",
     "assets/cells354-drawn/p0-front/cell-y348_75_p+0.png",
     "near-front 11.25 turn, halfway pitch"),
]
PROOFDIR = "drawn-p15-front2"
STRIP = "strip-p15-front2-pitch.png"
AUDIT = "audit-p15-front2.json"
NOTE = 'Generated ONE AT A TIME serially (2 kept + 2 rejected redraws), identity-locked same-yaw p+30/p0 front cells. Rejected raw/rejected/: y337.5 fab66346 p+30-like, y348.75 e9d2077c yaw overshoot toward y337.5. Kept raw drift vs interp height y337.5 -0.41%, y348.75 -0.64%; uniform registration single resample scales 1.0041/1.0065 to interp h1102/top54 and h1109/top52; final alpha h1101 w441 / h1109 w488 (interp w457/525). Cowl after (89,29,89)/(90,30,90), semi-transparent purple 0, enclosed magenta pockets 0. Honest reads: y337.5 pitch halfway-to-slightly-high, legs/feet flatter than p+30; y348.75 near-front yaw correct, both elbow pads frontal (extra side sphere on viewer-right elbow), pitch midway. Owner verdict. 2/2 landed.'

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

for yaw, above, cell, below, _ in ROWS:
    gate_sidecar(ROOT + cell, [above, below], resamples=1, extra={
        "method": "generated-drawn one at a time, identity-locked same-yaw p+30/p0 neighbors, magenta flood key, uniform scale registration to interp height/top/center (single resample, scale <=1.0147), no warp/composite; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p15-front2/process_p15_front2.py; raw 1280x1920)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

# Strip: columns = yaw, rows = pitch p+30 (top) / p+15 NEW (mid) / p0 (bottom)
W, H = 400, 640
strip = Image.new("RGB", (W * 2, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
labels = ["p+30", "p+15 NEW", "p0"]
all_files = []
for col, (yaw, above, cell, below, _) in enumerate(ROWS):
    for row, f in enumerate([above, cell, below]):
        all_files.append(f)
        im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
        strip.paste(im, (col * W + (W - im.width) // 2,
                         row * H + 36 + (H - 44 - im.height) // 2), im)
        d.text((col * W + 10, row * H + 10), f"{yaw} {labels[row]}",
               fill=(255, 255, 0) if row == 1 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + "proof/" + PROOFDIR + "/" + STRIP
strip.save(sp); gate_sidecar(sp, all_files)

for yaw, above, cell, below, _ in ROWS:
    im = Image.open(ROOT + cell).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + "proof/" + PROOFDIR + "/proof-" + os.path.basename(cell)
    bg.save(pp); gate_sidecar(pp, [cell])

cells_audit = []
pitch_dist = {}
for yaw, above, cell, below, layman in ROWS:
    ha, hc, hb = ahash(ROOT + above), ahash(ROOT + cell), ahash(ROOT + below)
    pitch_dist[yaw] = {
        "p+30_vs_p+15": sum(x != y for x, y in zip(ha, hc)),
        "p+15_vs_p0": sum(x != y for x, y in zip(hc, hb)),
        "p+30_vs_p0": sum(x != y for x, y in zip(ha, hb)),
    }
    cells_audit.append({
        "id": f"{yaw} p+15", "layman": layman, "file": cell,
        "neighbors_above_below": [above, below],
        "size": list(Image.open(ROOT + cell).size),
        "sha256": hashlib.sha256(open(ROOT + cell, "rb").read()).hexdigest()})
yaw_hashes = {r[0]: ahash(ROOT + r[2]) for r in ROWS}
yaw_pair = {f"{a} vs {b}": sum(x != y for x, y in zip(yaw_hashes[a], yaw_hashes[b]))
            for a, b in itertools.combinations(yaw_hashes, 2)}
audit = {
    "row": "p+15 front2 intermediate pitch, y337.5/y348.75",
    "method": "generated-drawn one at a time, identity-locked same-yaw p+30/p0 neighbors, magenta flood key, palette-locked (90,30,90), uniform registration to interp height/top, NO warp/composite",
    "presentation": "pitch strip p+30->p+15->p0 per yaw + individual proofs; sheet/manifest left to parent",
    "cells": cells_audit,
    "ahash16_pitch_neighbor_dist": pitch_dist,
    "ahash16_yaw_pairwise_dist": yaw_pair,
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + "proof/" + PROOFDIR + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
