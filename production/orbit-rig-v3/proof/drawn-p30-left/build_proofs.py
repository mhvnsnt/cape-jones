#!/usr/bin/env python3
"""Strip + proofs + audit for p+30 left fills (no clean sheet per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y225 p+30', 'back-left three-quarter, slightly high angle (anchor; note anchor faces image-right, see doc flag)', 'assets/cells354-spherical/cells/cell-y225_0_p+30.png'), ('y236.25 p+30', 'just past back-left toward left profile, broad cape image-right, near arm image-left, narrow tan cheek sliver, no eye, slightly high angle', 'assets/cells354-drawn/p30-left/cell-y236_25_p+30.png'), ('y247.5 p+30', 'halfway back-left to left profile, cape narrower still broad, tan cheek/jaw band, tiny all-white eye sliver no pupil, slightly high angle', 'assets/cells354-drawn/p30-left/cell-y247_5_p+30.png'), ('y258.75 p+30', 'nearly left profile, clear all-white eye no pupil, tan jaw profile, emblem sliver, cape narrow strip image-right, slightly high angle', 'assets/cells354-drawn/p30-left/cell-y258_75_p+30.png'), ('y270 p+30', 'left profile, slightly high angle (anchor)', 'assets/cells354-spherical/cells/cell-y270_0_p+30.png')]
PROOF = "proof/drawn-p30-left"
STRIP = "strip-p30-back-left-to-left.png"
AUDIT = "audit-p30-left.json"
ROW = "p+30 back-left to left profile"
NOTE = "Generated one at a time identity-locked to both anchors + approved front y0 p+0. y247.5 first generation rejected (overshot to near-profile) and redrawn once with swapped anchor order; redraw used, reject retained in raw/ (1591ed88). Redraw reads slightly back-ward of exact halfway; strip monotonic back-left to profile. FLAG: y225 p+30 anchor itself faces image-right (cape image-left) while y270 faces image-left; new cells follow the y270 facing direction (face image-left, cape image-right) so the turn reads monotonic toward profile. Owner verdict on angle reads."
PROCESS = "proof/drawn-p30-left/process_p30_left.py"
ANCHORS = [CELLS[0][2], CELLS[4][2], 'assets/cells354-spherical/cells/cell-y0_0_p+0.png']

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

pal = json.load(open(ROOT + PROOF + "/palette-correction.json"))
for _, _, f in CELLS[1:4]:
    gate_sidecar(ROOT + f, ANCHORS, resamples=1, extra={
        "method": "generated-drawn one at a time, identity-locked both anchors + approved front, magenta flood key incl enclosed pockets (mean_r>120, mean_g<12, or >50px mean_r>120 deviation), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore; scale-lock registration documented in palette-correction.json if applied, single resample from raw 1280x1920 to 800x1200 (" + PROCESS + ")",
        "palette": "cape-current", "cowl_target": [90, 30, 90],
        "scale_registration": pal[os.path.basename(f)]["scale_registration"],
        "alpha_bbox_h": pal[os.path.basename(f)]["alpha_bbox_h"]})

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
    "method": "generated-drawn one at a time, identity-locked to both anchors + approved front, magenta flood key incl enclosed pockets (mean_r>120, mean_g<12, or >50px mean_r>120 deviation), palette-locked (90,30,90), scale-lock bbox h 1090-1120, NO warp/composite/transform",
    "presentation": "separate strip between anchors + individual proofs (no clean sheet/manifest per parent direction this lane)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist": [pair[f"{CELLS[i][0]} vs {CELLS[i+1][0]}"] for i in range(4)],
    "neighbor_identical": 0,
    "dist_from_first_anchor": [pair[f"{CELLS[0][0]} vs {c[0]}"] for c in CELLS[1:]],
    "palette_correction": pal,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/" + AUDIT, "w"), indent=1)
print(json.dumps({k: audit[k] for k in ("row", "neighbor_dist", "dist_from_first_anchor")}, indent=1))
print("signed — Muse Cape")
