#!/usr/bin/env python3
"""Strip + proofs + audit for p0 eye-level back-right fills (no sheet/git per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y90 p+0', 'right side profile, eye-level (anchor)', 'assets/cells354-spherical/cells/cell-y90_0_p+0.png'),
         ('y101.25 p+0', 'just past side profile toward back-right, narrow profile face/all-white eye, cape wider on left, eye-level', 'assets/cells354-drawn/p0-back-right/cell-y101_25_p+0.png'),
         ('y112.5 p+0', 'halfway side-to-back-right but profile-leaning, cheek/eye sliver at cowl edge, cape wider not yet covering back, far arm sliver, eye-level', 'assets/cells354-drawn/p0-back-right/cell-y112_5_p+0.png'),
         ('y123.75 p+0', 'nearly back-right three-quarter, tiny cheek/eye sliver at cowl edge, cape covering most of back, both legs visible, eye-level', 'assets/cells354-drawn/p0-back-right/cell-y123_75_p+0.png'),
         ('y135 p+0', 'back-right three-quarter, eye-level (anchor)', 'assets/cells354-spherical/cells/cell-y135_0_p+0.png')]
PROOF = "proof/drawn-p0-back-right"
STRIP = "strip-p0-right-to-back-right.png"
AUDIT = "audit-p0-back-right.json"
ROW = "p+0 eye-level right profile to back-right"
NOTE = "3 sequential generations in raw/ assigned by read angle: call1 99a9182b read y101.25; call3 1cbbe338 read intermediate profile-leaning, assigned y112.5. y123.75 call2 69771ad4 REJECTED near-duplicate of y135 anchor (ahash16 dist 2); redraw a ab82e289 REJECTED undershot ~y112-118; redraw b 3a9835c8 (swapped anchor order) read y123.75, used. Rejects retained in raw/ + raw-redraw12375/. Owner verdict on angle reads; y101.25/y112.5 stay profile-leaning so y112.5->y123.75 is the large step (angle quantization, same pattern as p30-back-right)."
PROCESS = "proof/drawn-p0-back-right/process_p0_back_right.py"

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
        "method": "generated-drawn one at a time, identity-locked both anchors cell-y90_0_p+0+cell-y135_0_p+0, magenta flood key, scale-lock checked (deviation <=1.52%, no registration; register only >3%), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200); unsharp RGB-only percent60 x3",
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
    "method": "generated-drawn one at a time, identity-locked to both anchors, magenta flood key, palette-locked (90,30,90), scale-lock register>3% (none registered, max deviation 1.52%), unsharp RGB-only percent60 x3, NO warp/composite/transform",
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
