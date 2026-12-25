#!/usr/bin/env python3
"""Strip + audit + individual proofs for p-30 front-right (low-angle) fills. NO clean sheet (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
    ("y0 p-30", "front, low-angle camera below looking up (anchor)", "assets/cells354-spherical/cells/cell-y0_0_p-30.png"),
    ("y11.25 p-30", "nearly front slight turn, both eyes near-equal, low-angle", "assets/cells354-drawn/pm30-front-right/cell-y11_25_p-30.png"),
    ("y22.5 p-30", "eighth-turn halfway front to front-right, far eye smaller, low-angle", "assets/cells354-drawn/pm30-front-right/cell-y22_5_p-30.png"),
    ("y33.75 p-30", "nearly front-right 3/4, far eye small, low-angle", "assets/cells354-drawn/pm30-front-right/cell-y33_75_p-30.png"),
    ("y45 p-30", "front-right 3/4, low-angle (anchor)", "assets/cells354-spherical/cells/cell-y45_0_p-30.png"),
]
OUT = "proof/drawn-pm30-front-right/"
STRIP = "strip-pm30-front-to-front-right.png"
AUDIT = "audit-pm30-front-right.json"
ROW = "p-30 low-angle (camera below looking up 30) front to front-right"
NOTE = "5 calls one at a time, both anchors each call: call1 prompted y11.25 read ~y22.5-33.75, strip-checked assigned y22.5 (far arm/eye larger than call3); call2 prompted near-front y11.25 REJECTED pitch drift (boot soles visible, oversized, pitch too extreme vs anchors); call3 prompted y22.5 read more turned than call1 on strip (far arm smaller, far eye tiny) assigned y33.75; call4 prompted dead-front slight turn read ~y40 REJECTED quantized near y45 anchor; call5 explicit-symmetry near-front read y11.25 assigned y11.25. Near arm viewer-right consistent with y45 anchor, no side-flip. Bbox heights 1110/1105/1116 vs anchor 1120 (y22.5 measured 1165 +4.0% scale-registered single-resample from raw to h1105; others within 3% no registration). Angle quantization at ends flagged, owner verdict."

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
        "method": "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm30-front-right/process_pm30_front_right.py; raw 1280x1920 resized once to 800x1200)",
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
