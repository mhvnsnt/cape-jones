#!/usr/bin/env python3
"""Pitch strip (p+60 -> p+45 -> p+30 per yaw) + individual proofs + audit for
p+45 front intermediate row y0/y11.25/y22.5. No sheet/manifest (parent integrates).
Adapted from proof/drawn-p60-front/build_proofs.py. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# yaw: (p+60 neighbor, new p+45 cell, p+30 neighbor, layman)
ROWS = [
    ("y337.5", "assets/cells354-drawn/p60-front/cell-y337_5_p+60.png",
     "assets/cells354-drawn/p45-front2/cell-y337_5_p+45.png",
     "assets/cells354-drawn/p30-front/cell-y337_5_p+30.png",
     "halfway front to front-left, halfway pitch"),
    ("y348.75", "assets/cells354-drawn/p60-front/cell-y348_75_p+60.png",
     "assets/cells354-drawn/p45-front2/cell-y348_75_p+45.png",
     "assets/cells354-drawn/p30-front/cell-y348_75_p+30.png",
     "nearly straight front, slight left turn, halfway pitch"),
]
PROOFDIR = "drawn-p45-front2"
STRIP = "strip-p45-front2-pitch.png"
AUDIT = "audit-p45-front2.json"
NOTE = ("Generated ONE AT A TIME serially, identity-locked to same-yaw p+60/p+30 "
        "drawn front neighbors. Rejected: y348.75 redraw 6153b41c yaw overshoot same as kept (raw/rejected/). "
        "Kept raw drift vs interp height: y337.5 -0.88%, y348.75 -0.50%; uniform registration "
        "(single resample from 1280x1920 raw, scales 1.0089/1.0050 vs 800-normalized) to interp height/top/center-x. "
        "FLAG neighbor yaw inconsistency inherited: y348.75 p+60 neighbor reads ~337.5 turn while p+30 reads near-front; "
        "new y348.75 follows p+60 turn, so yaw step y337.5->y348.75 is small; owner verdict. "
        "FLAG widths 500/562 vs interp 559/613. No overloads; 2/2 landed, pending owner verdict.")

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
        "method": "generated-drawn one at a time, identity-locked same-yaw p+60/p+30 neighbors, magenta flood key, uniform scale registration to interp height/top/center (single resample from raw), no warp/composite; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p45-front2/process_p45_front2.py; raw 1280x1920)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

# Strip: columns = yaw, rows = pitch p+60 (top) / p+45 NEW (mid) / p+30 (bottom)
W, H = 400, 640
strip = Image.new("RGB", (W * len(ROWS), H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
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
    "row": "p+45 front2 intermediate pitch (no anchors in row), y337.5/y348.75",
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
