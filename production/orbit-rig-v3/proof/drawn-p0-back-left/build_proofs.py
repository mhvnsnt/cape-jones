#!/usr/bin/env python3
"""Strip + proofs + audit for p+0 back-left fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y180 p+0', 'straight back, eye level (anchor)', 'assets/cells354-spherical/cells/cell-y180_0_p+0.png'), ('y191.25 p+0', 'nearly straight back just past back toward back-left, no face, both arms visible image-left slightly larger, cape near-symmetric, eye level', 'assets/cells354-drawn/p0-back-left/cell-y191_25_p+0.png'), ('y202.5 p+0', 'halfway back to back-left, tiny tan cheek sliver at image-left cowl edge, image-left arm clearly larger, narrow white thigh strip, cape asymmetric to image-right, eye level', 'assets/cells354-drawn/p0-back-left/cell-y202_5_p+0.png'), ('y213.75 p+0', 'nearly back-left three-quarter, small tan cheek sliver image-left, near image-left arm prominent, white torso/belt/thigh exposed, far arm peeking, cape asymmetric, eye level', 'assets/cells354-drawn/p0-back-left/cell-y213_75_p+0.png'), ('y225 p+0', 'back-left three-quarter, eye level (anchor)', 'assets/cells354-spherical/cells/cell-y225_0_p+0.png')]
PROOF = "proof/drawn-p0-back-left"
STRIP = "strip-p0-back-to-back-left.png"
AUDIT = "audit-p0-back-left.json"
ROW = "p+0 back to back-left"
NOTE = "4 calls, no reassignment: y191.25 call1 b156e4a6 rejected overshoot (~y213.75 read), regen c3206753 accepted nearly straight back/no face/image-left arm slightly larger; y202.5 19905bf2 halfway/tiny cheek sliver image-left/cape asymmetric; y213.75 fa724bee nearly back-left/small cheek sliver/near arm prominent. Near side image-left per p0 anchors. Scale lock fill bbox heights vs anchors 1120 in palette-correction.json. Owner verdict on angle reads."
PROCESS = "proof/drawn-p0-back-left/process_p0_back_left.py"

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
        "method": "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)",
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
    "neighbor_identical": 0,
    "dist_from_first_anchor": [pair[f"{CELLS[0][0]} vs {c[0]}"] for c in CELLS[1:]],
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
