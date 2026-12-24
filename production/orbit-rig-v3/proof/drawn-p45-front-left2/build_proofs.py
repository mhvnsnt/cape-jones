#!/usr/bin/env python3
"""Pitch strip (p+60 -> p+45 -> p+30 per yaw) + individual proofs + audit for
p+45 front-left2 intermediate row y303.75/y315/y326.25. No sheet/manifest (parent integrates).
Adapted from proof/drawn-p60-front/build_proofs.py. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# yaw: (p+60 neighbor, new p+45 cell, p+30 neighbor, layman)
ROWS = [
    ("y303.75", "assets/cells354-drawn/p60-front-left/cell-y303_75_p+60.png",
     "assets/cells354-drawn/p45-front-left2/cell-y303_75_p+45.png",
     "assets/cells354-drawn/p30-front-left/cell-y303_75_p+30.png",
     "front-left three-quarter past diagonal, halfway pitch"),
    ("y315", "assets/cells354-spherical/cells/cell-y315_0_p+60.png",
     "assets/cells354-drawn/p45-front-left2/cell-y315_0_p+45.png",
     "assets/cells354-spherical/cells/cell-y315_0_p+30.png",
     "front-left diagonal, halfway pitch"),
    ("y326.25", "assets/cells354-drawn/p60-front/cell-y326_25_p+60.png",
     "assets/cells354-drawn/p45-front-left2/cell-y326_25_p+45.png",
     "assets/cells354-drawn/p30-front/cell-y326_25_p+30.png",
     "near-front turned left, halfway pitch"),
]
PROOFDIR = "drawn-p45-front-left2"
STRIP = "strip-p45-front-left2-pitch.png"
AUDIT = "audit-p45-front-left2.json"
NOTE = ("Generated ONE AT A TIME serially, identity-locked to same-yaw p+60/p+30 "
        "neighbors (y303.75 drawn front-left, y315 spherical anchors, y326.25 drawn "
        "front). No rejected raws, 3/3 first takes. Raw drift vs interp height: "
        "y303.75 +0.05%, y315 -0.50%, y326.25 +1.25%; uniform registration "
        "(single resample, scales 0.9995/1.0050/0.9877) to interp height/top/"
        "center-x. FLAG widths 642/532/501 vs neighbor-mean 563/552/575: neighbor "
        "widths swing wide between p+60 cape spread and p+30, so width interp is "
        "weak; dome/face/leg foreshortening read halfway. FLAG y326.25 yaw reads "
        "between its neighbors (p+60 both eyes wide, p+30 far eye sliver). "
        "No overloads; pending owner verdict.")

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
        "method": "generated-drawn one at a time, identity-locked same-yaw p+60/p+30 neighbors, magenta flood key, uniform scale registration to interp height/top/center (downscale only, single resample), no warp/composite; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p45-front-left2/process_p45_front_left2.py; raw 1280x1920)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

# Strip: columns = yaw, rows = pitch p+60 (top) / p+45 NEW (mid) / p+30 (bottom)
W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
labels = ["p+60", "p+45 NEW", "p+30"]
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
        "p+60_vs_p+45": sum(x != y for x, y in zip(ha, hc)),
        "p+45_vs_p+30": sum(x != y for x, y in zip(hc, hb)),
        "p+60_vs_p+30": sum(x != y for x, y in zip(ha, hb)),
    }
    cells_audit.append({
        "id": f"{yaw} p+45", "layman": layman, "file": cell,
        "neighbors_above_below": [above, below],
        "size": list(Image.open(ROOT + cell).size),
        "sha256": hashlib.sha256(open(ROOT + cell, "rb").read()).hexdigest()})
yaw_hashes = {r[0]: ahash(ROOT + r[2]) for r in ROWS}
yaw_pair = {f"{a} vs {b}": sum(x != y for x, y in zip(yaw_hashes[a], yaw_hashes[b]))
            for a, b in itertools.combinations(yaw_hashes, 2)}
audit = {
    "row": "p+45 front-left2 intermediate pitch, y303.75/y315/y326.25",
    "method": "generated-drawn one at a time, identity-locked same-yaw p+60/p+30 neighbors, magenta flood key, palette-locked (90,30,90), uniform registration to interp height/top, NO warp/composite",
    "presentation": "pitch strip p+60->p+45->p+30 per yaw + individual proofs; sheet/manifest left to parent",
    "cells": cells_audit,
    "ahash16_pitch_neighbor_dist": pitch_dist,
    "ahash16_yaw_pairwise_dist": yaw_pair,
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + "proof/" + PROOFDIR + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
