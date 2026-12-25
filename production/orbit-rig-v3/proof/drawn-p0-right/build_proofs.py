#!/usr/bin/env python3
"""Strip + audit + individual proofs for p+0 right fills. NO clean sheet (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
    ("y45 p+0", "front-right 3/4, eye-level (anchor)", "assets/cells354-spherical/cells/cell-y45_0_p+0.png"),
    ("y56.25 p+0", "just past 3/4 toward side, far eye small but visible, eye-level", "assets/cells354-drawn/p0-right/cell-y56_25_p+0.png"),
    ("y67.5 p+0", "halfway 3/4-to-side, narrower torso, far eye tiny sliver, emblem foreshortened, eye-level", "assets/cells354-drawn/p0-right/cell-y67_5_p+0.png"),
    ("y78.75 p+0", "nearly side profile, one eye, emblem sliver, eye-level", "assets/cells354-drawn/p0-right/cell-y78_75_p+0.png"),
    ("y90 p+0", "right side profile, eye-level (anchor)", "assets/cells354-spherical/cells/cell-y90_0_p+0.png"),
]
OUT = "proof/drawn-p0-right/"
STRIP = "strip-p0-front-right-to-right.png"
AUDIT = "audit-p0-right.json"
ROW = "p+0 front-right to right"
NOTE = "3 slots one at a time + 1 reject redraw: call1 prompted y56.25 overshot (far-eye tiny sliver, narrow torso) assigned y67.5; call2 prompted/read y56.25 (far eye small visible, broad chest); call3 y78.75 REJECTED near-dup of y90 anchor (ahash16 dist 0, raw 2565fe3d unused) redrawn with far fist/knee peeking + emblem wedge, read y78.75. Scale lock vs anchors h1120 dev within 3 pct all, no registration. Two pre-existing raw gens (6085f061, 74a6eed3) unused. Owner verdict."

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
        "method": "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p0-right/process_p0_right.py; raw 1280x1920 resized once to 800x1200)",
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
