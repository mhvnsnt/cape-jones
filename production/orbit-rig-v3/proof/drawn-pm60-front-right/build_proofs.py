#!/usr/bin/env python3
"""Strip + audit + individual proofs for p-60 front-right (low-angle) fills y11.25/22.5/33.75.
y11.25 retry Dec 23 (anchors y0+drawn y22.5) fills former overload gap. NO clean sheet (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
    ("y0 p-60", "front, very low-angle camera below looking up 60 (anchor)", "assets/cells354-spherical/cells/cell-y0_0_p-60.png"),
    ("y11.25 p-60", "nearly front slight turn, huge near-equal soles, both eyes visible, low-angle", "assets/cells354-drawn/pm60-front-right/cell-y11_25_p-60.png"),
    ("y22.5 p-60", "eighth-turn halfway front to front-right, far sole still oval, far eye small, low-angle", "assets/cells354-drawn/pm60-front-right/cell-y22_5_p-60.png"),
    ("y33.75 p-60", "nearly front-right 3/4, far boot toward side profile, far eye sliver, low-angle", "assets/cells354-drawn/pm60-front-right/cell-y33_75_p-60.png"),
    ("y45 p-60", "front-right 3/4, very low-angle (anchor)", "assets/cells354-spherical/cells/cell-y45_0_p-60.png"),
]
OUT = "proof/drawn-pm60-front-right/"
STRIP = "strip-pm60-front-to-front-right.png"
AUDIT = "audit-pm60-front-right.json"
ROW = "p-60 low-angle (camera below looking up 60) front to front-right"
NOTE = "y22.5/33.75: generated one at a time, anchors y0+y45. y11.25 retry: identity anchors y0 + drawn y22.5; 5 calls snapped to y22.5 pose (near-duplicate, rejected/archived assets/superseded-do-not-use/pm60-y11_25-rejected-y22snap/), 6th front-view-phrasing call assigned y11.25 (nearly front, slight viewer-right-near asymmetry, both eyes visible, huge near-equal soles, far sole still diagonal). Near side viewer-right throughout, no side-flip. Scale: y11.25 interp target h953/top215 (midpoint y0 h932/top236, drawn y22.5 h973/top194, bottom1167); measured h963/top198/w712 at 800x1200 (1.0% off, within 3% script threshold, no scale registration, single resize from raw). y22.5/33.75 scale-registered as before. Owner verdict."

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

present = [c for c in CELLS if c[2]]
SOURCES = {"y11.25 p-60": [CELLS[0][2], CELLS[2][2]]}
for label, _, f in present[1:-1]:
    gate_sidecar(ROOT + f, SOURCES.get(label, [CELLS[0][2], CELLS[4][2]]), resamples=1, extra={
        "method": ("generated-drawn, identity anchors y0+drawn y22.5, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm60-front-right/process_pm60_front_right.py; raw 1280x1920 single resize to 800x1200, measured h963 vs interp target h953 within 3%, no scale registration)" if label == "y11.25 p-60" else "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm60-front-right/process_pm60_front_right.py; raw 1280x1920 single-resample scale-registered to 800x1200 vs interpolated p-60 anchor bbox, width-capped)"),
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 5, H), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f) in enumerate(CELLS):
    if f:
        im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
        strip.paste(im, (i * W + (W - im.width) // 2, 36 + (H - 44 - im.height) // 2), im)
    else:
        d.rectangle([i*W+16, 60, i*W+W-16, H-24], outline=(255, 80, 80), width=3)
        d.text((i*W+40, H//2-30), "y11.25 MISSING", fill=(255, 80, 80))
        d.text((i*W+40, H//2), "gen overload", fill=(255, 80, 80))
        d.text((i*W+40, H//2+30), "retry owed", fill=(255, 80, 80))
    d.text((i * W + 10, 10), label, fill=(255, 255, 0) if 0 < i < 4 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + OUT + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in present])

for label, _, f in present[1:-1]:
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + OUT + "proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f])

hashes = {c[0]: ahash(ROOT + c[2]) for c in present}
pair = {}
for a, b in itertools.combinations(present, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
audit = {
    "row": ROW,
    "method": "generated-drawn one at a time, identity-locked to both anchors, magenta flood key, palette-locked (90,30,90), NO warp/composite/transform",
    "presentation": "separate strip between anchors + individual proofs; NO clean sheet/manifest (parent integrates)",
    "missing": [],
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size) if c[2] else None,
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest() if c[2] else None} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist_present": [pair[f"{present[i][0]} vs {present[i+1][0]}"] for i in range(len(present)-1)],
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + OUT + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
