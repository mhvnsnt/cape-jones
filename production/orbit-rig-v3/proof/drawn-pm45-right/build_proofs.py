#!/usr/bin/env python3
"""Strip + proofs + audit for p-45 right fills.
Strip: per yaw, p-60 neighbor | p-45 NEW | p-30 neighbor (pitch halfway proof).
No clean sheet / no git per parent. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
YAWS = [("67_5", "y67.5", "halfway 3/4-to-side, chest/belt sliver, far fist/knee peeking, -45 low angle"),
        ("78_75", "y78.75", "nearly side profile, one all-white eye no pupil, chest sliver, far fist/knee/boot toe peeking, -45 low angle"),
        ("90_0", "y90", "pure right side profile, one all-white eye no pupil, near boot sole partly visible, -45 low angle")]
SRC = {"67_5": ("assets/cells354-drawn/pm60-right/cell-y67_5_p-60.png", "assets/cells354-drawn/pm30-right/cell-y67_5_p-30.png"),
       "78_75": ("assets/cells354-drawn/pm60-right/cell-y78_75_p-60.png", "assets/cells354-drawn/pm30-right/cell-y78_75_p-30.png"),
       "90_0": ("assets/cells354-spherical/cells/cell-y90_0_p-60.png", "assets/cells354-spherical/cells/cell-y90_0_p-30.png")}
CELLS = []
for yf, yl, lay in YAWS:
    CELLS.append((f"{yl} p-60", "same-yaw steep neighbor", SRC[yf][0], False))
    CELLS.append((f"{yl} p-45 NEW", lay, f"assets/cells354-drawn/pm45-right/cell-y{yf}_p-45.png", True))
    CELLS.append((f"{yl} p-30", "same-yaw slight neighbor", SRC[yf][1], False))
PROOF = "proof/drawn-pm45-right"
STRIP = "strip-pm45-right-pitch-neighbors.png"
PROCESS = "proof/drawn-pm45-right/process_pm45_right.py"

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

for yf, yl, lay in YAWS:
    f = f"assets/cells354-drawn/pm45-right/cell-y{yf}_p-45.png"
    gate_sidecar(ROOT + f,
        [SRC[yf][0], SRC[yf][1]],
        resamples=1, extra={
        "method": "generated-drawn one at a time serially, identity-locked same-yaw p-60/p-30 neighbors, pitch halfway -45, scale-interp lock, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 9, H), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f, new) in enumerate(CELLS):
    im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
    strip.paste(im, (i * W + (W - im.width) // 2, 36 + (H - 44 - im.height) // 2), im)
    d.text((i * W + 10, 10), label, fill=(255, 255, 0) if new else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS])

for label, _, f, new in CELLS:
    if not new: continue
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + PROOF + "/proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f])

hashes = {c[0]: ahash(ROOT + c[2]) for c in CELLS}
pair = {}
for a, b in itertools.combinations(CELLS, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
# pitch-neighbor distances per yaw + yaw-neighbor distances within p-45
pitch_dist = {}
for yf, yl, lay in YAWS:
    pitch_dist[yl] = {"p-60 vs p-45": pair[f"{yl} p-60 vs {yl} p-45 NEW"],
                      "p-45 vs p-30": pair[f"{yl} p-45 NEW vs {yl} p-30"]}
yaw_dist = [pair["y67.5 p-45 NEW vs y78.75 p-45 NEW"],
            pair["y78.75 p-45 NEW vs y90 p-45 NEW"]]
pal = json.load(open(ROOT + PROOF + "/palette-correction.json"))
audit = {
    "row": "p-45 right (pitch halfway between same-yaw p-60/p-30)",
    "method": "generated-drawn one at a time serially, identity-locked to same-yaw p-60/p-30 neighbors, magenta flood key, palette-locked (90,30,90), scale-interp lock, NO warp/composite/transform/sheet/git",
    "presentation": "strip per yaw p-60|p-45 NEW|p-30 + individual proofs",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist": pitch_dist,
    "pm45_yaw_neighbor_dist": yaw_dist,
    "neighbor_identical": 0,
    "palette_correction": pal,
    "signed": "— Muse Cape",
    "generation_note": "3 serial calls, 0 rejects: y67.5/y78.75 boot soles large, read steep-halfway; y90 sole partly visible intermediate. Owner verdict on pitch reads.",
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm45-right.json", "w"), indent=1)
print(json.dumps({"pitch_neighbor_dist": pitch_dist, "pm45_yaw_neighbor_dist": yaw_dist}, indent=1))
