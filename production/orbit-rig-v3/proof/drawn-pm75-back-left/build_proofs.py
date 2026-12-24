#!/usr/bin/env python3
"""Strip + proofs + audit for p-75 back-left fills y191.25/202.5/213.75
(true turn drawn vs near-symmetric y180/y225 anchors; no sheet/git). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y180 p-75', 'straight back, extreme worm-eye (anchor)', 'assets/cells354-spherical/cells/cell-y180_0_p-75.png'),
         ('y191.25 p-75', 'nearly straight back, barely turning back-left, image-right arm sliver wider, right sole slightly larger, left cape point slightly lower, worm-eye', 'assets/cells354-drawn/pm75-back-left/cell-y191_25_p-75.png'),
         ('y202.5 p-75', 'halfway back to back-left, image-right arm prominent, image-left sliver, cape diagonal, left sole narrower, worm-eye', 'assets/cells354-drawn/pm75-back-left/cell-y202_5_p-75.png'),
         ('y213.75 p-75', 'three-quarters toward back-left, image-right arm fully prominent, image-left arm hidden, left sole narrow angled, cape strongly diagonal, worm-eye', 'assets/cells354-drawn/pm75-back-left/cell-y213_75_p-75.png'),
         ('y225 p-75', 'back-left three-quarter, extreme worm-eye (anchor, near-symmetric flaw)', 'assets/cells354-spherical/cells/cell-y225_0_p-75.png')]
PROOF = "proof/drawn-pm75-back-left"
STRIP = "strip-pm75-back-to-back-left.png"
AUDIT = "audit-pm75-back-left.json"
NOTE = "Generated one at a time, 3 calls 3 used 0 rejects 0 overload: y191.25 996297c5 barely turning; y202.5 1217fa85 halfway (cowl cap larger, corrected px 2923 vs 1645/1657); y213.75 15abcbda three-quarters toward back-left (raw bg dark magenta (141,0,113) not #FF00FF, flood-keyed clean). ANCHOR FLAW: y180 vs y225 anchors near-symmetric near-duplicates ahash16 dist 3, y225 reads straight back; fills drawn to TRUE turn (near side image-right per pm60 lane), so last strip step y213.75 -> y225 anchor appears to lose turn. That is the anchor flaw, flagged for owner verdict; a redrawn true-turn y225 would sit beyond y213.75. Owner verdict on angle reads."
PROCESS = "proof/drawn-pm75-back-left/process_pm75_back_left.py"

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
        "method": "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once (measured scale-lock size/offset, see process script) onto 800x1200)",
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
    "row": "p-75 back to back-left (worm-eye)",
    "method": "generated-drawn one at a time, identity-locked to both anchors, magenta flood key, palette-locked (90,30,90), NO warp/composite/transform",
    "presentation": "strip between anchors + individual proofs, no sheet/git per lane direction",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size) if c[2] else None,
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest() if c[2] else None} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist_present": [pair["y180 p-75 vs y191.25 p-75"], pair["y191.25 p-75 vs y202.5 p-75"], pair["y202.5 p-75 vs y213.75 p-75"], pair["y213.75 p-75 vs y225 p-75"]],
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
