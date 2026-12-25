#!/usr/bin/env python3
"""Strip + proofs + audit for p-30 front-left to front fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
    ("y315 p-30", "front-left three-quarter, low angle looking up 30deg (anchor)", "assets/cells354-spherical/cells/cell-y315_0_p-30.png"),
    ("y326.25 p-30", "front-left three-quarter toward front, far eye tiny sliver, emblem right of center, large/near arm image-LEFT matching y315 p-30 anchor, low angle", "assets/cells354-drawn/pm30-front/cell-y326_25_p-30.png"),
    ("y337.5 p-30", "halfway 3/4-to-front, both eyes visible far smaller, emblem right of center closer to center, large arm image-LEFT matching y315 anchor side, low angle, not shrunk", "assets/cells354-drawn/pm30-front/cell-y337_5_p-30.png"),
    ("y348.75 p-30", "nearly straight front, only very slight turn, both eyes wide solid white, emblem almost dead center, arms almost equal large arm image-LEFT slightly, low angle", "assets/cells354-drawn/pm30-front/cell-y348_75_p-30.png"),
    ("y0 p-30", "straight front, low angle looking up 30deg (anchor)", "assets/cells354-spherical/cells/cell-y0_0_p-30.png"),
]
PROOF = "proof/drawn-pm30-front"
STRIP = "strip-pm30-front-left-to-front.png"
AUDIT = "audit-pm30-front.json"
ROW = "p-30 front-left to front"
NOTE = "Generated one at a time, identity-locked to anchors cell-y315_0_p-30 + cell-y0_0_p-30 each call (1280x1920 magenta): y326.25 9cadddfe kept, y337.5 9778952a kept (not shrunk, large arm image-LEFT), y348.75 first take eb360458 REJECTED (read ~y337.5, near-duplicate/too turned), retake 1a33d7e9 kept (nearly front, arms almost equal large arm image-LEFT slightly; FLAG eyes rounder than anchors). No side flip. — Muse Cape"
PROCESS = "proof/drawn-pm30-front/process_pm30_front.py (adapted drawn-p0-front)"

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
        "method": "generated-drawn one at a time, identity-locked both anchors, magenta flood key incl enclosed pockets (signature mean r>120 g<12), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore, scale lock 1090-1120, unsharp RGB 60x3 (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)",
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
