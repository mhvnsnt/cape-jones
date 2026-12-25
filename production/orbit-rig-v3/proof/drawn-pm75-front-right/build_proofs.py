#!/usr/bin/env python3
"""Strip + audit + individual proofs for p-75 front-right (worm's-eye) fills y11.25/22.5/33.75 (y11.25 retry landed Dec 23). NO clean sheet (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
    ("y0 p-75", "front, extreme worm's-eye camera below looking up 75 (anchor)", "assets/cells354-spherical/cells/cell-y0_0_p-75.png"),
    ("y11.25 p-75", "barely turned from front, both eyes nearly equal, both soles broad ovals, viewer-right sole slightly nearer/larger, worm's-eye", "assets/cells354-drawn/pm75-front-right/cell-y11_25_p-75.png"),
    ("y22.5 p-75", "eighth-turn halfway front to front-right, far sole broad oval slight diagonal, both eyes visible, worm's-eye", "assets/cells354-drawn/pm75-front-right/cell-y22_5_p-75.png"),
    ("y33.75 p-75", "nearly front-right 3/4, far sole diagonal toward side profile, far eye sliver, worm's-eye", "assets/cells354-drawn/pm75-front-right/cell-y33_75_p-75.png"),
    ("y45 p-75", "front-right 3/4, extreme worm's-eye (anchor)", "assets/cells354-spherical/cells/cell-y45_0_p-75.png"),
]
OUT = "proof/drawn-pm75-front-right/"
STRIP = "strip-pm75-front-to-front-right.png"
AUDIT = "audit-pm75-front-right.json"
ROW = "p-75 worm's-eye (camera below looking up 75) front to front-right"
NOTE = "y11.25 retry Dec 23: 1st call edit y0 toward y22.5 overshot (far sole more diagonal than drawn y22.5, h870 equal to y22.5; rejected, archived assets/superseded-do-not-use/pm75-front-right-rejected/), 2nd call edit drawn y22.5 back halfway toward y0 with y45 identity ref assigned y11.25 h819/top199/w687 vs interp h820/top210/w681 (-0.1% h, within 3%, no scale registration, single resize from raw). y22.5: 3 draw calls snapped to y45 pose and/or off-scale (h927 +9.2%, h766 -9.8%, h781 -8.0% vs interp h849; rejected, archived), 4th edit-first-image (y0 anchor, y45 identity ref) assigned y22.5 h870/top182 (+2.5% vs interp h849/top216, within 3%, no scale registration). y33.75: edit drawn y22.5 toward y45 with y0+y45 identity refs, h859/top187 (-2.3% vs interp h879/top221, within 3%, no registration). Anchors y0 h790/top205/bottom994, y45 h908/top226/bottom1133. FLAG: drawn heights non-monotonic at y22.5/y33.75 (870 then 859 vs interp 849 then 879) and their tops ~34px above interp; y11.25 height/top on interp. Near side viewer-right throughout, no side-flip. Owner verdict."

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
SOURCES = {"y11.25 p-75": [CELLS[0][2], CELLS[4][2], CELLS[2][2]], "y33.75 p-75": [CELLS[0][2], CELLS[4][2], CELLS[2][2]]}
for label, _, f in present[1:-1]:
    gate_sidecar(ROOT + f, SOURCES.get(label, [CELLS[0][2], CELLS[4][2]]), resamples=1, extra={
        "method": {
            "y11.25 p-75": "generated-drawn one at a time, edit drawn y22.5 back halfway toward y0 anchor, identity anchors y0+y45, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm75-front-right/process_pm75_front_right.py; raw 1280x1920 single resize to 800x1200, measured h819/top199 vs interp target h820/top210 within 3%, no scale registration; 1st retry call overshot and was rejected/archived)",
            "y22.5 p-75": "generated-drawn one at a time, edit-first-image y0 anchor with y45 identity ref, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm75-front-right/process_pm75_front_right.py; raw 1280x1920 single resize to 800x1200, measured h870 vs interp target h849 within 3%, no scale registration)",
            "y33.75 p-75": "generated-drawn one at a time, edit drawn y22.5 toward y45, identity anchors y0+y45, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-pm75-front-right/process_pm75_front_right.py; raw 1280x1920 single resize to 800x1200, measured h859 vs interp target h879 within 3%, no scale registration)",
        }[label],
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
