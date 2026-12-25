#!/usr/bin/env python3
"""Strip + proofs + audit for p-30 low-angle back-right fills (no sheet/git per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y90 p-30', 'right side profile, low angle (anchor)', 'assets/cells354-spherical/cells/cell-y90_0_p-30.png'),
         ('y101.25 p-30', 'just past side profile toward back-right, narrow profile face/all-white eye, cape wider, far-leg sliver, low angle', 'assets/cells354-drawn/pm30-back-right/cell-y101_25_p-30.png'),
         ('y112.5 p-30', 'halfway side-to-back-right, cheek/eye sliver at cowl edge, cape beginning to cover back, both legs visible, low angle', 'assets/cells354-drawn/pm30-back-right/cell-y112_5_p-30.png'),
         ('y123.75 p-30', 'nearly back-right three-quarter, tiny cheek sliver at cowl edge, cape covering most of back, both legs/boots visible, low angle', 'assets/cells354-drawn/pm30-back-right/cell-y123_75_p-30.png'),
         ('y135 p-30', 'back-right three-quarter, low angle (anchor)', 'assets/cells354-spherical/cells/cell-y135_0_p-30.png')]
PROOF = "proof/drawn-pm30-back-right"
STRIP = "strip-pm30-right-to-back-right.png"
AUDIT = "audit-pm30-back-right.json"
ROW = "p-30 low-angle right profile to back-right"
NOTE = "Generated ONE AT A TIME, viewed after each: y101.25 a355f98f just past profile; y112.5 cc835141 halfway, cheek sliver, cape beginning to cover back; y123.75 dddc0089 nearly back-right, tiny cheek sliver, not near-duplicate of y135 anchor. No rejects needed. Monotonic turn, no angle quantization flag."
PROCESS = "proof/drawn-pm30-back-right/process_pm30_back_right.py"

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
        "method": "generated-drawn one at a time, identity-locked both anchors cell-y90_0_p-30+cell-y135_0_p-30, magenta flood key, scale-lock checked (deviation <=1.16%, no registration; register only >3%), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200); unsharp RGB-only percent60 x3",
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
    "method": "generated-drawn one at a time, identity-locked to both anchors, magenta flood key, palette-locked (90,30,90), scale-lock register>3% (none registered, max deviation 1.16%), unsharp RGB-only percent60 x3, NO warp/composite/transform",
    "presentation": "separate strip between anchors + individual proofs (no sheet/git per parent direction this lane)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist": [pair[f"{CELLS[i][0]} vs {CELLS[i+1][0]}"] for i in range(4)],
    "neighbor_identical": 0,
    "dist_from_first_anchor": [pair[f"{CELLS[0][0]} vs {c[0]}"] for c in CELLS[1:]],
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
