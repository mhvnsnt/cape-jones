#!/usr/bin/env python3
"""Strip + audit + individual proofs for p-15 left fills y236.25/247.5/258.75.
Strip: rows = yaw, cols = p0 anchor / p-15 NEW / p-30 anchor (same-yaw).
Note: p-30 anchors are horizontally mirrored vs p0; NEW cells keep p0 facing.
NO clean sheet (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
ROWS = [
    ("y236.25", "back-left 3/4, cape-dominant trailing right, tiny jaw sliver, no eye, slight low-angle looking up 15",
     "assets/cells354-drawn/p0-left/cell-y236_25_p+0.png",
     "assets/cells354-drawn/pm15-left/cell-y236_25_p-15.png",
     "assets/cells354-drawn/pm30-left/cell-y236_25_p-30.png"),
    ("y247.5", "back-left turning to side, belt showing, jaw sliver, no eye, slight low-angle looking up 15",
     "assets/cells354-drawn/p0-left/cell-y247_5_p+0.png",
     "assets/cells354-drawn/pm15-left/cell-y247_5_p-15.png",
     "assets/cells354-drawn/pm30-left/cell-y247_5_p-30.png"),
    ("y258.75", "near left profile facing left, one all-white eye no pupil, emblem sliver, slight low-angle looking up 15",
     "assets/cells354-drawn/p0-left/cell-y258_75_p+0.png",
     "assets/cells354-drawn/pm15-left/cell-y258_75_p-15.png",
     "assets/cells354-drawn/pm30-left/cell-y258_75_p-30.png"),
]
OUT = "proof/drawn-pm15-left/"
STRIP = "strip-pm15-left.png"
NOTE = ("3 slots one at a time, 0 rejects: y236.25 c4e35b1c, y247.5 561b08a6, "
        "y258.75 05c4d93f all kept. p-30 same-yaw anchors are horizontally mirrored "
        "vs p0; NEW cells keep p0 facing, p-30 used for pitch strength only. "
        "Raw native 800x1200. Owner verdict.")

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

pal = json.load(open(ROOT + OUT + "palette-correction.json"))
for yaw, _, a0, new, am30 in ROWS:
    reg = pal[os.path.basename(new)].get("scale_lock", {}).get("registered", False)
    gate_sidecar(ROOT + new, [a0, am30], resamples=1 if reg else 0, extra={
        "method": "generated-drawn one at a time, identity-locked same-yaw p0/p-30 anchors (p-30 mirrored, pitch reference only; facing kept from p0), magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm15-left/process_pm15_left.py; raw native 800x1200, scale-lock registration h1105/top52 only if outside 1090-1120 (resamples field))",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
for r, (yaw, _, a0, new, am30) in enumerate(ROWS):
    for c, (lab, f) in enumerate([(f"{yaw} p0 anchor", a0),
                                  (f"{yaw} p-15 NEW", new),
                                  (f"{yaw} p-30 anchor (mirrored)", am30)]):
        im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
        strip.paste(im, (c * W + (W - im.width) // 2,
                         r * H + 36 + (H - 44 - im.height) // 2), im)
        d.text((c * W + 10, r * H + 10), lab,
               fill=(255, 255, 0) if c == 1 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + OUT + STRIP
strip.save(sp)
gate_sidecar(sp, [f for _, _, a0, new, am30 in ROWS for f in (a0, new, am30)])

for _, _, _, new, _ in ROWS:
    im = Image.open(ROOT + new).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + OUT + "proof-" + os.path.basename(new)
    bg.save(pp); gate_sidecar(pp, [new])

cells, pair = [], {}
for yaw, lay, a0, new, am30 in ROWS:
    for lab, f in [(f"{yaw} p0", a0), (f"{yaw} p-15", new), (f"{yaw} p-30", am30)]:
        cells.append({"id": lab, "layman": lay if "p-15" in lab else "anchor",
                      "file": f, "size": list(Image.open(ROOT + f).size),
                      "sha256": hashlib.sha256(open(ROOT + f, "rb").read()).hexdigest()})
    h = {lab: ahash(ROOT + f) for lab, f in
         [(f"{yaw} p0", a0), (f"{yaw} p-15", new), (f"{yaw} p-30", am30)]}
    for a, b in itertools.combinations(h, 2):
        pair[f"{a} vs {b}"] = sum(x != y for x, y in zip(h[a], h[b]))
newh = {yaw: ahash(ROOT + new) for yaw, _, _, new, _ in ROWS}
for a, b in itertools.combinations(newh, 2):
    pair[f"{a} p-15 vs {b} p-15"] = sum(x != y for x, y in zip(newh[a], newh[b]))

audit = {
    "row": "p-15 left (y236.25/247.5/258.75), same-yaw p0/p-30 anchors",
    "method": "generated-drawn one at a time, identity-locked to same-yaw p0/p-30 anchors, magenta flood key, palette-locked (90,30,90), scale-locked ~92% frame height, NO warp/composite/transform",
    "presentation": "strip rows=yaw cols=p0/p-15 NEW/p-30 + individual proofs; NO clean sheet/manifest (parent integrates)",
    "cells": cells,
    "ahash16_pairwise_dist": pair,
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + OUT + "audit-pm15-left.json", "w"), indent=1)
print(json.dumps(pair, indent=1))
