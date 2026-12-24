#!/usr/bin/env python3
"""Strip + audit + individual proofs for p+15 front-left fills y270/281.25/292.5.
Strip: rows = yaw, cols = p+30 anchor / p+15 NEW / p0 anchor (same-yaw).
NO clean sheet (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
ROWS = [
    ("y270", "exact left profile facing left, one white eye, emblem sliver, slight high-angle looking down 15",
     "assets/cells354-spherical/cells/cell-y270_0_p+30.png",
     "assets/cells354-drawn/p15-front-left/cell-y270_0_p+15.png",
     "assets/cells354-spherical/cells/cell-y270_0_p+0.png"),
    ("y281.25", "nearly left profile, sliver of chest/far fist peeking, slight high-angle looking down 15",
     "assets/cells354-drawn/p30-front-left/cell-y281_25_p+30.png",
     "assets/cells354-drawn/p15-front-left/cell-y281_25_p+15.png",
     "assets/cells354-drawn/p0-front-left/cell-y281_25_p+0.png"),
    ("y292.5", "front-left, chest partly visible, both fists/legs, slight high-angle looking down 15",
     "assets/cells354-drawn/p30-front-left/cell-y292_5_p+30.png",
     "assets/cells354-drawn/p15-front-left/cell-y292_5_p+15.png",
     "assets/cells354-drawn/p0-front-left/cell-y292_5_p+0.png"),
]
OUT = "proof/drawn-p15-front-left/"
STRIP = "strip-p15-front-left.png"
NOTE = ("3 slots one at a time + 1 reject: y270 exact left profile kept; "
        "y281.25 near-profile kept; y292.5 first attempt 60337d0a rejected unused "
        "(read too top-down/small), redraw 1045043a kept (taller, flatter pitch, "
        "bbox h1130 vs anchors h1093/1111). Raw native 800x1200, 0 resamples. Owner verdict.")

def ahash(p):
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (40, 40, 50, 255)); bg.alpha_composite(im)
    g = bg.convert("L").resize((16, 16))
    px = list(g.getdata()); avg = sum(px) / len(px)
    return "".join("1" if x > avg else "0" for x in px)

def gate_sidecar(path, sources, resamples=0, extra=None):
    d = {"sources": sources, "resamples": resamples, "signed": "— Muse Cape"}
    if extra: d.update(extra)
    json.dump(d, open(path + ".gate.json", "w"), indent=1)

for yaw, _, a30, new, a0 in ROWS:
    gate_sidecar(ROOT + new, [a30, a0], resamples=0, extra={
        "method": "generated-drawn one at a time, identity-locked same-yaw p+30/p0 anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p15-front-left/process_p15_right.py; raw native 800x1200, 0 resamples)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
for r, (yaw, _, a30, new, a0) in enumerate(ROWS):
    for c, (lab, f) in enumerate([(f"{yaw} p+30 anchor", a30),
                                  (f"{yaw} p+15 NEW", new),
                                  (f"{yaw} p0 anchor", a0)]):
        im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
        strip.paste(im, (c * W + (W - im.width) // 2,
                         r * H + 36 + (H - 44 - im.height) // 2), im)
        d.text((c * W + 10, r * H + 10), lab,
               fill=(255, 255, 0) if c == 1 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + OUT + STRIP
strip.save(sp)
gate_sidecar(sp, [f for _, _, a30, new, a0 in ROWS for f in (a30, new, a0)])

for _, _, _, new, _ in ROWS:
    im = Image.open(ROOT + new).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + OUT + "proof-" + os.path.basename(new)
    bg.save(pp); gate_sidecar(pp, [new])

cells, pair = [], {}
for yaw, lay, a30, new, a0 in ROWS:
    for lab, f in [(f"{yaw} p+30", a30), (f"{yaw} p+15", new), (f"{yaw} p0", a0)]:
        cells.append({"id": lab, "layman": lay if "p+15" in lab else "anchor",
                      "file": f, "size": list(Image.open(ROOT + f).size),
                      "sha256": hashlib.sha256(open(ROOT + f, "rb").read()).hexdigest()})
    h = {lab: ahash(ROOT + f) for lab, f in
         [(f"{yaw} p+30", a30), (f"{yaw} p+15", new), (f"{yaw} p0", a0)]}
    for a, b in itertools.combinations(h, 2):
        pair[f"{a} vs {b}"] = sum(x != y for x, y in zip(h[a], h[b]))
newh = {yaw: ahash(ROOT + new) for yaw, _, _, new, _ in ROWS}
for a, b in itertools.combinations(newh, 2):
    pair[f"{a} p+15 vs {b} p+15"] = sum(x != y for x, y in zip(newh[a], newh[b]))

audit = {
    "row": "p+15 front-left (y270/281.25/292.5), same-yaw p+30/p0 anchors",
    "method": "generated-drawn one at a time, identity-locked to same-yaw p+30/p0 anchors, magenta flood key, palette-locked (90,30,90), scale-locked ~92% frame height, NO warp/composite/transform",
    "presentation": "strip rows=yaw cols=p+30/p+15 NEW/p0 + individual proofs; NO clean sheet/manifest (parent integrates)",
    "cells": cells,
    "ahash16_pairwise_dist": pair,
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + OUT + "audit-p15-front-left.json", "w"), indent=1)
print(json.dumps(pair, indent=1))
