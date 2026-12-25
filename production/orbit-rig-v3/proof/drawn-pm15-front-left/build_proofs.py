#!/usr/bin/env python3
"""Pitch strip (p0 -> p-15 -> p-30 per yaw) + proofs + audit, p-15 front-left
y270/y281.25/y292.5. No sheet/manifest/git (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# yaw: (p0 neighbor, new p-15 cell, p-30 neighbor, layman)
ROWS = [
    ("y270", "assets/cells354-spherical/cells/cell-y270_0_p+0.png",
     "assets/cells354-drawn/pm15-front-left/cell-y270_0_p-15.png",
     "assets/cells354-spherical/cells/cell-y270_0_p-30.png",
     "exact left profile facing left, halfway low-angle pitch"),
    ("y281.25", "assets/cells354-drawn/p0-front-left/cell-y281_25_p+0.png",
     "assets/cells354-drawn/pm15-front-left/cell-y281_25_p-15.png",
     "assets/cells354-drawn/pm30-front-left/cell-y281_25_p-30.png",
     "nearly left profile, chest/far-fist sliver, halfway low-angle pitch"),
    ("y292.5", "assets/cells354-drawn/p0-front-left/cell-y292_5_p+0.png",
     "assets/cells354-drawn/pm15-front-left/cell-y292_5_p-15.png",
     "assets/cells354-drawn/pm30-front-left/cell-y292_5_p-30.png",
     "front-left, chest/emblem/both fists, halfway low-angle pitch"),
]
PROOFDIR = "drawn-pm15-front-left"
STRIP = "strip-pm15-front-left-pitch.png"
AUDIT = "audit-pm15-front-left.json"
NOTE = ("Generated ONE AT A TIME serially (3 calls, 3 kept, 0 rejects), identity-locked same-yaw p0/p-30 neighbors (y270 spherical anchors; y281.25/y292.5 drawn p0-front-left + pm30-front-left cells; edit-first-image p0 phrasing). FLAG all three p-30 anchors are MIRRORED vs p0 (facing right, cape left); new cells keep p0 left-facing yaw, so p-15-vs-p-30 ahash distances run large and pitch read is vs mirrored anchor; owner verdict / anchor fix owed upstream. Raw native 800x1200, uniform registration single resample to mirror-corrected interp cx. Pending owner verdict.")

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
        "method": "generated-drawn one at a time, identity-locked same-yaw p0/p-30 neighbors, magenta flood key, uniform scale registration to interp height/top/center (single resample, see palette-correction.json), no warp/composite; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm15-front-left/process_pm15_front_left.py; raw native 800x1200)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

# Strip: columns = yaw, rows = pitch p0 (top) / p-15 NEW (mid) / p-30 (bottom)
W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
labels = ["p0", "p-15 NEW", "p-30"]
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
        "p0_vs_p-15": sum(x != y for x, y in zip(ha, hc)),
        "p-15_vs_p-30": sum(x != y for x, y in zip(hc, hb)),
        "p0_vs_p-30": sum(x != y for x, y in zip(ha, hb)),
    }
    cells_audit.append({
        "id": f"{yaw} p-15", "layman": layman, "file": cell,
        "neighbors_above_below": [above, below],
        "size": list(Image.open(ROOT + cell).size),
        "sha256": hashlib.sha256(open(ROOT + cell, "rb").read()).hexdigest()})
yaw_hashes = {r[0]: ahash(ROOT + r[2]) for r in ROWS}
yaw_pair = {f"{a} vs {b}": sum(x != y for x, y in zip(yaw_hashes[a], yaw_hashes[b]))
            for a, b in itertools.combinations(yaw_hashes, 2)}
audit = {
    "row": "p-15 front-left intermediate pitch, y270/y281.25/y292.5",
    "method": "generated-drawn one at a time, identity-locked same-yaw p0/p-30 neighbors, magenta flood key, palette-locked (90,30,90), uniform registration to interp height/top, NO warp/composite",
    "presentation": "pitch strip p0->p-15->p-30 per yaw + individual proofs; sheet/manifest left to parent",
    "cells": cells_audit,
    "ahash16_pitch_neighbor_dist": pitch_dist,
    "ahash16_yaw_pairwise_dist": yaw_pair,
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + "proof/" + PROOFDIR + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
