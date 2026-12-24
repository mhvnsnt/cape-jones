#!/usr/bin/env python3
"""Strips + proofs + audit for p-45 front-right cells y33.75/45/56.25.
Pitch halfway between same-yaw p-30/p-60 neighbors. No sheet/git.
— Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# (yaw label, layman, p60 neighbor, NEW p45, p30 neighbor)
ROWS = [
    ("y33.75", "nearly front-right 3/4, pitch halfway p-30/p-60",
     "assets/cells354-drawn/pm60-front-right/cell-y33_75_p-60.png",
     "assets/cells354-drawn/pm45-front-right/cell-y33_75_p-45.png",
     "assets/cells354-drawn/pm30-front-right/cell-y33_75_p-30.png"),
    ("y45", "front-right 3/4, pitch halfway p-30/p-60",
     "assets/cells354-spherical/cells/cell-y45_0_p-60.png",
     "assets/cells354-drawn/pm45-front-right/cell-y45_0_p-45.png",
     "assets/cells354-spherical/cells/cell-y45_0_p-30.png"),
    ("y56.25", "past 3/4 toward side, pitch halfway p-30/p-60",
     "assets/cells354-drawn/pm60-right/cell-y56_25_p-60.png",
     "assets/cells354-drawn/pm45-front-right/cell-y56_25_p-45.png",
     "assets/cells354-drawn/pm30-right/cell-y56_25_p-30.png"),
]
PROOF = "proof/drawn-pm45-front-right"
NOTE = ("Generated ONE AT A TIME serially (6 calls, no overloads; REJECTED y33.75 6e7f49d8 pitch snapped p-60, y45 2ebe6115 steep/cream, y56.25 7d80249c ahash-identical to p-60 - all archived raw/rejected/), "
        "identity-locked to same-yaw p-30/p-60 neighbors (redraws y45/y56.25 from p-30 anchor steepened to p-45), "
        "pitch exactly halfway p-45, 1280x1920 magenta. Raw uids "
        "9ebc1390 (y33.75) / e535f8ae (y45) / 98e51014 (y56.25). "
        "Scale interp lock height +-3% same-yaw midpoint: dev -1.24/0.00/+0.09%; "
        "y33.75/y56.25 single-resample-from-raw registration 1.0955/1.0564 width cap 780, y45 translation-only bottom align. Widths 780/672/715 vs interp 690/672/731 (y33.75 cape spread at width cap - owner verdict). All-white eyes, no pupils. "
        "No warp/composite/transform, no sheet, no git. — Muse Cape")
PROCESS = "proof/drawn-pm45-front-right/process_pm45_front_right.py (adapted drawn-p45-front-right + drawn-pm60-front-right registration)"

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

for yaw, _, p60, new, p30 in ROWS:
    gate_sidecar(ROOT + new, [p60, p30], resamples=1, extra={
        "method": "generated-drawn one at a time serially, identity-locked same-yaw p-30/p-60 neighbors, pitch halfway p-45, magenta flood key incl enclosed pockets (signature mean r>120 g<12), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore, scale interp lock height within +-3% of same-yaw p-30/p-60 midpoint, single-resample-from-raw registration y33.75/y56.25 width cap 780, y45 translation-only, unsharp RGB 60x3 (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

# pitch strip: 3 rows (yaw) x 3 cols (p-60 | p-45 NEW | p-30), true scale
W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
for r, (yaw, _, p60, new, p30) in enumerate(ROWS):
    for c, (pitch, f) in enumerate([("p-60", p60), ("p-45 NEW", new), ("p-30", p30)]):
        im = Image.open(ROOT + f).convert("RGBA")
        # true-scale: same thumbnail box for every cell (800x1200 -> 384x576)
        im = im.resize((W - 16, int((W - 16) * 1.5)), Image.LANCZOS)
        strip.paste(im, (c * W + 8, r * H + 36), im)
        d.text((c * W + 10, r * H + 10), f"{yaw} {pitch}",
               fill=(255, 255, 0) if c == 1 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/strip-pm45-front-right-pitch-columns.png"
strip.save(sp); gate_sidecar(sp, [f for row in ROWS for f in row[2:]])

# yaw strip: the three new p-45 cells in yaw order
strip2 = Image.new("RGB", (W * 3, H), (40, 40, 50)); d = ImageDraw.Draw(strip2)
for i, (yaw, _, _, new, _) in enumerate(ROWS):
    im = Image.open(ROOT + new).convert("RGBA")
    im = im.resize((W - 16, int((W - 16) * 1.5)), Image.LANCZOS)
    strip2.paste(im, (i * W + 8, 36), im)
    d.text((i * W + 10, 10), f"{yaw} p-45 NEW", fill=(255, 255, 0))
strip2 = strip2.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp2 = ROOT + PROOF + "/strip-pm45-front-right-yaw.png"
strip2.save(sp2); gate_sidecar(sp2, [row[3] for row in ROWS])

for yaw, _, _, new, _ in ROWS:
    im = Image.open(ROOT + new).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + PROOF + "/proof-" + os.path.basename(new)
    bg.save(pp); gate_sidecar(pp, [new])

cells = []
for yaw, lay, p60, new, p30 in ROWS:
    for pitch, f in [("p-60", p60), ("p-45", new), ("p-30", p30)]:
        cells.append((f"{yaw} {pitch}", lay if pitch == "p-45" else "same-yaw neighbor", f))
hashes = {c[0]: ahash(ROOT + c[2]) for c in cells}
pair = {}
for a, b in itertools.combinations(cells, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
audit = {
    "row": "p-45 front-right y33.75/45/56.25, pitch halfway between same-yaw p-30/p-60",
    "method": "generated-drawn one at a time serially, identity-locked same-yaw p-30/p-60 neighbors, magenta flood key, palette-locked (90,30,90), scale interp lock, NO warp/composite/transform",
    "presentation": "pitch-column strip (3 yaw x p-60/p-45/p-30) + yaw strip of new three + individual proofs; no clean sheet, no git per parent",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in cells],
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist": {yaw: [pair[f"{yaw} p-60 vs {yaw} p-45"], pair[f"{yaw} p-45 vs {yaw} p-30"]] for yaw, *_ in ROWS},
    "yaw_neighbor_dist_new": [pair["y33.75 p-45 vs y45 p-45"], pair["y45 p-45 vs y56.25 p-45"]],
    "neighbor_identical": sum(1 for v in pair.values() if v == 0),
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm45-front-right.json", "w"), indent=1)
print(json.dumps({k: audit[k] for k in ("pitch_neighbor_dist", "yaw_neighbor_dist_new", "neighbor_identical")}, indent=1))
print("signed — Muse Cape")
