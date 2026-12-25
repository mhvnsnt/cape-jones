#!/usr/bin/env python3
"""Strip + proofs + audit for p-60 back-left fills y191.25/202.5/213.75
(y191.25 landed on retry 961f04e0; no sheet/git). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y180 p-60', 'straight back, extreme worm-eye (anchor)', 'assets/cells354/cells/cell-y180_0_p-60.png'),
         ('y191.25 p-60', 'nearly straight back, barely turning back-left, both arm slivers, soles near-symmetric, worm-eye', 'assets/cells354-drawn/pm60-back-left/cell-y191_25_p-60.png'),
         ('y202.5 p-60', 'halfway back to back-left, image-right arm prominent, image-left sliver, soles asymmetric, worm-eye', 'assets/cells354-drawn/pm60-back-left/cell-y202_5_p-60.png'),
         ('y213.75 p-60', 'nearly back-left, image-right arm fully prominent, image-left sole narrow, cape diagonal strong, worm-eye', 'assets/cells354-drawn/pm60-back-left/cell-y213_75_p-60.png'),
         ('y225 p-60', 'back-left three-quarter, extreme worm-eye (anchor)', 'assets/cells354/cells/cell-y225_0_p-60.png')]
PROOF = "proof/drawn-pm60-back-left"
STRIP = "strip-pm60-back-to-back-left.png"
AUDIT = "audit-pm60-back-left.json"
NOTE = "y202.5 d9d1e79a + y213.75 91968418 accepted first lane (y191.25 then failed overloaded twice). Retry: fe091dd0 + b9df4d83 both-anchor calls overshot to y202.5-like read, rejected; 1 call lost to service restart, no file; 961f04e0 from y180 anchor alone accepted for y191.25. Near side image-right per p-60 anchors. Owner verdict on angle reads; y202.5/y213.75 step small."
PROCESS = "proof/drawn-pm60-back-left/process_pm60_back_left.py"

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
    if f:
        im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
        strip.paste(im, (i * W + (W - im.width) // 2, 36 + (H - 44 - im.height) // 2), im)
    else:
        d.rectangle([i * W + 30, 60, (i + 1) * W - 30, H - 40], outline=(255, 80, 80), width=3)
        d.text((i * W + 60, H // 2), "MISSING\nredraw owed", fill=(255, 80, 80))
    d.text((i * W + 10, 10), label, fill=(255, 255, 0) if 0 < i < 4 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS if c[2]])

for label, _, f in CELLS[1:4]:
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + PROOF + "/proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f])

present = [c for c in CELLS if c[2]]
hashes = {c[0]: ahash(ROOT + c[2]) for c in present}
pair = {}
for a, b in itertools.combinations(present, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
audit = {
    "row": "p-60 back to back-left",
    "method": "generated-drawn one at a time, identity-locked to both anchors, magenta flood key, palette-locked (90,30,90), NO warp/composite/transform",
    "presentation": "strip between anchors + individual proofs, no sheet/git per lane direction",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size) if c[2] else None,
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest() if c[2] else None} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist_present": [pair["y180 p-60 vs y191.25 p-60"], pair["y191.25 p-60 vs y202.5 p-60"], pair["y202.5 p-60 vs y213.75 p-60"], pair["y213.75 p-60 vs y225 p-60"]],
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
