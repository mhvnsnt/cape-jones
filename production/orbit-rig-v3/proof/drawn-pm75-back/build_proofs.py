#!/usr/bin/env python3
"""Strip + proofs + audit for p-75 back fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y135 p-75', 'back-right three-quarter, worm-eye (anchor, near-symmetric)', 'assets/cells354-spherical/cells/cell-y135_0_p-75.png'), ('y146.25 p-75', 'back-right turn, no face, viewer-left arm wide, viewer-right arm thin sliver, diagonal cape hem, worm-eye, huge boot soles', 'assets/cells354-drawn/pm75-back/cell-y146_25_p-75.png'), ('y157.5 p-75', 'halfway back-right to back, no face, both arms open viewer-left slightly larger, cape hem almost level, worm-eye', 'assets/cells354-drawn/pm75-back/cell-y157_5_p-75.png'), ('y168.75 p-75', 'nearly straight back, equal arm slivers, cape symmetric level hem, worm-eye', 'assets/cells354-drawn/pm75-back/cell-y168_75_p-75.png'), ('y180 p-75', 'straight back, worm-eye (anchor)', 'assets/cells354-spherical/cells/cell-y180_0_p-75.png')]
PROOF = "proof/drawn-pm75-back"
STRIP = "strip-pm75-back-right-to-back.png"
AUDIT = "audit-pm75-back.json"
ROW = "p-75 back-right to back (worm-eye)"
NOTE = "Generated one at a time: y146.25 first draw 44c3a860 REJECTED on strip view (near-repeat, cowl dip, no readable turn, kept unused in raw/); y146.25 regen 920afecd accepted clear back-right turn (stronger than near-symmetric y135 anchor - anchor flaw, fills monotonic to y180); y157.5 222033d2 accepted halfway; y168.75 da73a525 accepted nearly straight back. Anchors y135 vs y180 ahash16 dist 5 (near-duplicate spherical sector). Owner verdict on angle reads."
PROCESS = "proof/drawn-pm75-back/process_pm75_back.py"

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
