#!/usr/bin/env python3
"""Pitch strip (p0 -> p-15 -> p-30 per yaw) + proofs + audit, p-15 front-left2
y303.75/y315/y326.25. No sheet/manifest/git (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# yaw: (p0 neighbor, new p-15 cell, p-30 neighbor, layman)
ROWS = [
    ("y303.75", "assets/cells354-drawn/p0-front-left/cell-y303_75_p+0.png",
     "assets/cells354-drawn/pm15-front-left2/cell-y303_75_p-15.png",
     "assets/cells354-drawn/pm30-front-left/cell-y303_75_p-30.png",
     "near-profile front-left, halfway low-angle pitch"),
    ("y315", "assets/cells354-spherical/cells/cell-y315_0_p+0.png",
     "assets/cells354-drawn/pm15-front-left2/cell-y315_0_p-15.png",
     "assets/cells354-spherical/cells/cell-y315_0_p-30.png",
     "45deg front-left three-quarter, halfway pitch"),
    ("y326.25", "assets/cells354-drawn/p0-front/cell-y326_25_p+0.png",
     "assets/cells354-drawn/pm15-front-left2/cell-y326_25_p-15.png",
     "assets/cells354-drawn/pm30-front/cell-y326_25_p-30.png",
     "34deg front-left, halfway pitch"),
]
PROOFDIR = "drawn-pm15-front-left2"
STRIP = "strip-pm15-front-left2-pitch.png"
AUDIT = "audit-pm15-front-left2.json"
NOTE = ("Generated ONE AT A TIME serially (4 calls, 3 kept + 1 rejected in raw/rejected/), identity-locked same-yaw p0/p-30 neighbors (y303.75 drawn front-left, y315 spherical, y326.25 drawn front; edit-first-image p0 phrasing). Rejected: y326.25 0c98c07d yaw overshoot near-duplicate of y315. FLAG all p-30 anchors side-flipped vs p0 (near viewer-left vs viewer-right); new cells keep p0 turn direction, p-30 used for pitch only, owner verdict / anchor fix owed upstream. FLAG y315 yaw a step past 45 (far eye sliver); pitch leans low on y303.75/y315. Widths over interp (cape spread), heights locked exact. No overloads; 3/3 landed, pending owner verdict.")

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
        "method": "generated-drawn one at a time, identity-locked same-yaw p0/p-30 neighbors, magenta flood key, uniform scale registration to interp height/top/center (single resample, see palette-correction.json), no warp/composite; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm15-front-left2/process_pm15_front_left2.py; raw 1280x1920)",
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
    "row": "p-15 front-left2 intermediate pitch, y303.75/y315/y326.25",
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
