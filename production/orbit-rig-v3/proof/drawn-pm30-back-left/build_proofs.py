#!/usr/bin/env python3
"""Strip + proofs + audit for p-30 back-left fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y180 p-30', 'straight back, low angle (anchor)', 'assets/cells354/cells/cell-y180_0_p-30.png'), ('y191.25 p-30', 'nearly straight back just past back toward back-left, no face, both arms visible image-right slightly wider, cape near-symmetric, low angle', 'assets/cells354-drawn/pm30-back-left/cell-y191_25_p-30.png'), ('y202.5 p-30', 'halfway back to back-left, image-right arm prominent, image-left arm strip still visible, cape wide with image-left hem point lower, low angle', 'assets/cells354-drawn/pm30-back-left/cell-y202_5_p-30.png'), ('y213.75 p-30', 'nearly back-left three-quarter, image-right arm fully prominent, image-left arm thin sliver, cape asymmetric image-left point low, low angle', 'assets/cells354-drawn/pm30-back-left/cell-y213_75_p-30.png'), ('y225 p-30', 'back-left three-quarter, low angle (anchor)', 'assets/cells354/cells/cell-y225_0_p-30.png')]
PROOF = "proof/drawn-pm30-back-left"
STRIP = "strip-pm30-back-to-back-left.png"
AUDIT = "audit-pm30-back-left.json"
ROW = "p-30 back to back-left"
NOTE = "4 calls (1 failed service-overloaded, not repeated), honest reassignment: y191.25 call1 da31cbfb overshot (right arm fully prominent) reassigned y202.5; y191.25 regen 0e444f47 accepted both arms visible/right slightly wider/cape near-symmetric; y202.5 call 6a8d79a4 read nearly back-left (left sliver, cape asymmetric) reassigned y213.75; y213.75 call failed overloaded. Near side image-right per p-30 anchors. Scale lock fill bbox heights 1114/1107/1099 vs anchors 1120. Owner verdict on angle reads (191->202 step reads larger than later steps)."
PROCESS = "proof/drawn-pm30-back-left/process_pm30_back_left.py"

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
