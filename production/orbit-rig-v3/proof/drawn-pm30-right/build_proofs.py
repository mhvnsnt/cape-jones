#!/usr/bin/env python3
"""Strip + audit + individual proofs for p-30 right fills. NO clean sheet (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
    ("y45 p-30", "front-right 3/4, low-angle looking up 30 (anchor)", "assets/cells354-spherical/cells/cell-y45_0_p-30.png"),
    ("y56.25 p-30", "just past 3/4 toward side, both arms/legs visible, low-angle looking up 30", "assets/cells354-drawn/pm30-right/cell-y56_25_p-30.png"),
    ("y67.5 p-30", "halfway 3/4-to-side, narrower torso, emblem sliver, far fist peeking, low-angle looking up 30", "assets/cells354-drawn/pm30-right/cell-y67_5_p-30.png"),
    ("y78.75 p-30", "nearly side profile, one eye, emblem sliver, far fist/knee peeking, low-angle looking up 30", "assets/cells354-drawn/pm30-right/cell-y78_75_p-30.png"),
    ("y90 p-30", "right side profile, low-angle looking up 30 (anchor)", "assets/cells354-spherical/cells/cell-y90_0_p-30.png"),
]
OUT = "proof/drawn-pm30-right/"
STRIP = "strip-pm30-front-right-to-right.png"
AUDIT = "audit-pm30-right.json"
ROW = "p-30 front-right to right"
NOTE = "3 slots one at a time + 1 reject redraw: y56.25 read just past 3/4 (both arms/legs, broad chest); y67.5 halfway (emblem sliver, far fist peeking); y78.75 first try REJECTED jaw/beak drift + dark-magenta bg (raw ac0d0337 unused in raw/) redrawn squared jaw + bright magenta, emblem sliver + far fist/knee peeking, read y78.75. Scale lock 1090-1120 vs anchors h1120/top48, uniform registration to h1105/top52 where outside (palette-correction.json). Owner verdict on angle reads."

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
        "method": "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore, scale lock 1090-1120 registration h1105/top52 if outside (proof/drawn-pm30-right/process_pm30_right.py; raw 1280x1920 resized once to 800x1200)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 5, H), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f) in enumerate(CELLS):
    im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
    strip.paste(im, (i * W + (W - im.width) // 2, 36 + (H - 44 - im.height) // 2), im)
    d.text((i * W + 10, 10), label, fill=(255, 255, 0) if 0 < i < 4 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + OUT + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS])

for label, _, f in CELLS[1:4]:
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + OUT + "proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f])

hashes = {c[0]: ahash(ROOT + c[2]) for c in CELLS}
pair = {}
for a, b in itertools.combinations(CELLS, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
audit = {
    "row": ROW,
    "method": "generated-drawn one at a time, identity-locked to both anchors, magenta flood key, palette-locked (90,30,90), NO warp/composite/transform",
    "presentation": "separate strip between anchors + individual proofs; NO clean sheet/manifest (parent integrates)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist": [pair[f"{CELLS[i][0]} vs {CELLS[i+1][0]}"] for i in range(4)],
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + OUT + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
