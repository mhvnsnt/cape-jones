#!/usr/bin/env python3
"""Strip + proofs + audit for p-75 front-left to front fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
    ("y315 p-75", "front-left three-quarter label, extreme worm-eye looking up 75deg (anchor; reads near-front, large in frame)", "assets/cells354-spherical/cells/cell-y315_0_p-75.png"),
    ("y326.25 p-75", "front-left toward front, near arm+sole image-LEFT larger, far sole diagonal oval, far eye smaller, emblem right of center, extreme worm-eye looking up 75deg", "assets/cells354-drawn/pm75-front/cell-y326_25_p-75.png"),
    ("y337.5 p-75", "halfway front-left to front, mostly frontal, both soles broad, image-left side slightly larger, emblem just right of center, extreme worm-eye, not shrunk", "assets/cells354-drawn/pm75-front/cell-y337_5_p-75.png"),
    ("y348.75 p-75", "nearly straight front, faint turn only, both soles frontal near-equal, emblem dead center, image-left cape/sole a hair larger, extreme worm-eye", "assets/cells354-drawn/pm75-front/cell-y348_75_p-75.png"),
    ("y0 p-75", "straight front, extreme worm-eye looking up 75deg (anchor)", "assets/cells354-spherical/cells/cell-y0_0_p-75.png"),
]
PROOF = "proof/drawn-pm75-front"
STRIP = "strip-pm75-front-left-to-front.png"
AUDIT = "audit-pm75-front.json"
ROW = "p-75 worm-eye front-left to front"
NOTE = 'Generated one at a time serially, identity-locked to anchors cell-y315_0_p-75 + cell-y0_0_p-75 each call (1280x1920 magenta; edit-first-image y0 phrasing with y315 identity/scale ref for kept takes, pm75-front-right precedent): y326.25 takes 4565d19d+4e485fb3 REJECTED (snapped leaning full 3/4, head pushed right, emblem exaggerated; raw/rejected/), 509ef858 kept (upright, near arm+sole image-LEFT larger, far sole diagonal, h876 +1.27% vs interp h865, no registration); y337.5 take b24d4c37 REJECTED (turn too close to y326.25), 58b43826 kept (mostly frontal, slight image-left-near, h941 +12.02% vs interp h840 -> uniform registration 0.8927 to h840/bottom1060/w681); y348.75 take dfbf93cf REJECTED (read more turned than y337.5), 3edad142 kept (nearly straight front, faint turn, h792 -2.82% vs interp h815, no registration, bottom996). No side flip, all-white eyes no pupils. FLAG y315 anchor itself reads near-front (not 3/4) and large (h890 w758) vs y0 h790 w655, so turn step anchor->y326.25 increases before decreasing to front; fills are true-yaw progression, owner verdict. FLAG widths 759/681/744 non-monotonic (y348.75 cape spread wide vs interp w681). — Muse Cape'
PROCESS = "proof/drawn-pm75-front/process_pm75_front.py (adapted drawn-pm60-front)"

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

for _, _, f in CELLS[1:4]:
    gate_sidecar(ROOT + f, [CELLS[0][2], CELLS[4][2]], resamples=1, extra={
        "method": "generated-drawn one at a time, identity-locked both anchors, magenta flood key incl enclosed pockets (signature mean r>120 g<12), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore, scale lock height within +-3% of interp h865/840/815 adapted p-75 anchors h890->790 w758->655 bottom1125->995, uniform registration only if outside, no upscale >1.02, unsharp RGB 60x3 (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 5, H), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f) in enumerate(CELLS):
    im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
    strip.paste(im, (i * W + (W - im.width) // 2, 36 + (H - 44 - im.height) // 2), im)
    d.text((i * W + 10, 10), label, fill=(255, 255, 0) if 0 < i < 4 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS])

for label, _, f in CELLS[1:4]:
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + PROOF + "/proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f])

hashes = {c[0]: ahash(ROOT + c[2]) for c in CELLS}
pair = {}
for a, b in itertools.combinations(CELLS, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
audit = {
    "row": ROW,
    "method": "generated-drawn one at a time, identity-locked to both anchors, magenta flood key, palette-locked (90,30,90), NO warp/composite/transform",
    "presentation": "separate strip between anchors + individual proofs (no clean sheet/manifest per parent direction this lane)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist": [pair[f"{CELLS[i][0]} vs {CELLS[i+1][0]}"] for i in range(4)],
    "neighbor_identical": sum(1 for i in range(4) if pair[f"{CELLS[i][0]} vs {CELLS[i+1][0]}"] == 0),
    "dist_from_first_anchor": [pair[f"{CELLS[0][0]} vs {c[0]}"] for c in CELLS[1:]],
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
