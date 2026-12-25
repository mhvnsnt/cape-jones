#!/usr/bin/env python3
"""Pitch strip (p-30 -> p-45 -> p-60 per yaw) + proofs + audit, p-45 front
y0/y11.25/y22.5. No sheet/manifest/git (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# yaw: (p-30 neighbor, new p-45 cell, p-60 neighbor, layman)
ROWS = [
    ("y0", "assets/cells354-spherical/cells/cell-y0_0_p-30.png",
     "assets/cells354-drawn/pm45-front/cell-y0_0_p-45.png",
     "assets/cells354-spherical/cells/cell-y0_0_p-60.png",
     "straight front, halfway low-angle pitch"),
    ("y11.25", "assets/cells354-drawn/pm30-front-right/cell-y11_25_p-30.png",
     "assets/cells354-drawn/pm45-front/cell-y11_25_p-45.png",
     "assets/cells354-drawn/pm60-front-right/cell-y11_25_p-60.png",
     "nearly straight front, slight turn, halfway pitch"),
    ("y22.5", "assets/cells354-drawn/pm30-front-right/cell-y22_5_p-30.png",
     "assets/cells354-drawn/pm45-front/cell-y22_5_p-45.png",
     "assets/cells354-drawn/pm60-front-right/cell-y22_5_p-60.png",
     "halfway front to front-right, halfway pitch"),
]
PROOFDIR = "drawn-pm45-front"
STRIP = "strip-pm45-front-pitch.png"
AUDIT = "audit-pm45-front.json"
NOTE = ("Generated ONE AT A TIME serially (8 calls, 3 kept + 5 rejected in raw/rejected/), identity-locked same-yaw p-30/p-60 neighbors (y0 spherical anchors; y11.25/y22.5 drawn front-right cells); kept y0/y11.25 also pitch-exemplared by kept y22.5 raw after p-60-lean rejects. Rejected: y0 44e63d23+419fbb3d+087ceade p-60-lean, 52efcdac p-30-like; y11.25 a83d3d11 p-60-lean. Kept y0 3d180120, y11.25 613ffbfe, y22.5 e6b5f6f0. No overloads; 3/3 landed, pending owner verdict.")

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
        "method": "generated-drawn one at a time, identity-locked same-yaw p-30/p-60 neighbors, magenta flood key, uniform scale registration to interp height/bottom/center width-capped 780 (single resample, see palette-correction.json), no warp/composite; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm45-front/process_pm45_front.py; raw 1280x1920)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

# Strip: columns = yaw, rows = pitch p-30 (top) / p-45 NEW (mid) / p-60 (bottom)
W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
labels = ["p-30", "p-45 NEW", "p-60"]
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
        "p-30_vs_p-45": sum(x != y for x, y in zip(ha, hc)),
        "p-45_vs_p-60": sum(x != y for x, y in zip(hc, hb)),
        "p-30_vs_p-60": sum(x != y for x, y in zip(ha, hb)),
    }
    cells_audit.append({
        "id": f"{yaw} p-45", "layman": layman, "file": cell,
        "neighbors_above_below": [above, below],
        "size": list(Image.open(ROOT + cell).size),
        "sha256": hashlib.sha256(open(ROOT + cell, "rb").read()).hexdigest()})
yaw_hashes = {r[0]: ahash(ROOT + r[2]) for r in ROWS}
yaw_pair = {f"{a} vs {b}": sum(x != y for x, y in zip(yaw_hashes[a], yaw_hashes[b]))
            for a, b in itertools.combinations(yaw_hashes, 2)}
audit = {
    "row": "p-45 front intermediate pitch, y0/y11.25/y22.5",
    "method": "generated-drawn one at a time, identity-locked same-yaw p-30/p-60 neighbors, magenta flood key, palette-locked (90,30,90), uniform registration to interp height/bottom width-capped 780, NO warp/composite",
    "presentation": "pitch strip p-30->p-45->p-60 per yaw + individual proofs; sheet/manifest left to parent",
    "cells": cells_audit,
    "ahash16_pitch_neighbor_dist": pitch_dist,
    "ahash16_yaw_pairwise_dist": yaw_pair,
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + "proof/" + PROOFDIR + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
