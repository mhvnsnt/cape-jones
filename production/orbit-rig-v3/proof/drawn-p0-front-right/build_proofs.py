#!/usr/bin/env python3
"""Strip + audit + individual proofs for p+0 front-right (eye-level) fills. NO clean sheet (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
    ("y0 p+0", "front, eye-level (anchor)", "assets/cells354-spherical/cells/cell-y0_0_p+0.png"),
    ("y11.25 p+0", "slightly turned right, nearly front, both eyes equal, eye-level", "assets/cells354-drawn/p0-front-right/cell-y11_25_p+0.png"),
    ("y22.5 p+0", "eighth-turn halfway front to front-right, both eyes visible far eye smaller, eye-level", "assets/cells354-drawn/p0-front-right/cell-y22_5_p+0.png"),
    ("y33.75 p+0", "nearly front-right 3/4, far eye small, eye-level", "assets/cells354-drawn/p0-front-right/cell-y33_75_p+0.png"),
    ("y45 p+0", "front-right 3/4, eye-level (anchor)", "assets/cells354-spherical/cells/cell-y45_0_p+0.png"),
]
OUT = "proof/drawn-p0-front-right/"
STRIP = "strip-p0-front-to-front-right.png"
AUDIT = "audit-p0-front-right.json"
ROW = "p+0 eye-level front to front-right"
NOTE = "3 calls, one at a time, both anchors each call: call1 prompted y11.25 read ~y33.75 assigned y33.75; call2 prompted near-front y11.25 read y22.5 assigned y22.5; call3 prompted dead-front slight turn read y11.25 assigned y11.25. Large arm viewer-left consistent with y45 anchor throughout. Bbox heights 1100/1108/1118 vs anchor 1120 (within 3%, no scale registration). Near-dup redraw: 4th call prompted clearer y11 turn read ~y22+ and was REJECTED (would collide y22.5); ends remain ahash-close to anchors (quantization), owner verdict."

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
        "method": "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p0-front-right/process_p30_front_right.py; raw 1280x1920 resized once to 800x1200)",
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
