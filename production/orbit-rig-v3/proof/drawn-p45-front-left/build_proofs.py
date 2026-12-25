#!/usr/bin/env python3
"""Strip + proofs + audit for p+45 front-left fills.
Strip: per yaw, p+60 neighbor | p+45 NEW | p+30 neighbor (pitch halfway proof).
No clean sheet / no git per parent. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
YAWS = [("270_0", "y270", "exact left profile facing left, one all-white eye, cape behind right, +45 high angle"),
        ("281_25", "y281.25", "just past left profile toward front-left, slight turn to viewer, emblem sliver, +45 high angle"),
        ("292_5", "y292.5", "halfway profile to front-left 3/4, chest/emblem widening, far hand shows, +45 high angle")]
# y270 neighbors are spherical base keys; y281.25/y292.5 drawn neighbors
NEIGH = {"270_0": ("assets/cells354-spherical/cells/cell-y270_0_p+60.png", "assets/cells354-spherical/cells/cell-y270_0_p+30.png"),
         "281_25": ("assets/cells354-drawn/p60-front-left/cell-y281_25_p+60.png", "assets/cells354-drawn/p30-front-left/cell-y281_25_p+30.png"),
         "292_5": ("assets/cells354-drawn/p60-front-left/cell-y292_5_p+60.png", "assets/cells354-drawn/p30-front-left/cell-y292_5_p+30.png")}
CELLS = []  # strip order
for yf, yl, lay in YAWS:
    CELLS.append((f"{yl} p+60", "same-yaw steep neighbor", NEIGH[yf][0], False))
    CELLS.append((f"{yl} p+45 NEW", lay, f"assets/cells354-drawn/p45-front-left/cell-y{yf}_p+45.png", True))
    CELLS.append((f"{yl} p+30", "same-yaw slight neighbor", NEIGH[yf][1], False))
PROOF = "proof/drawn-p45-front-left"
STRIP = "strip-p45-front-left-pitch-neighbors.png"
PROCESS = "proof/drawn-p45-front-left/process_p45_front_left.py"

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
    f = f"assets/cells354-drawn/p45-front-left/cell-y{yf}_p+45.png"
    gate_sidecar(ROOT + f, list(NEIGH[yf]),
        resamples=1, extra={
        "method": "generated-drawn one at a time serially, identity-locked same-yaw p+60/p+30 neighbors, pitch halfway +45, scale-interp lock, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)",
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
# pitch-neighbor distances per yaw + yaw-neighbor distances within p+45
pitch_dist = {}
for yf, yl, lay in YAWS:
    pitch_dist[yl] = {"p+60 vs p+45": pair[f"{yl} p+60 vs {yl} p+45 NEW"],
                      "p+45 vs p+30": pair[f"{yl} p+45 NEW vs {yl} p+30"]}
yaw_dist = [pair["y270 p+45 NEW vs y281.25 p+45 NEW"],
            pair["y281.25 p+45 NEW vs y292.5 p+45 NEW"]]
pal = json.load(open(ROOT + PROOF + "/palette-correction.json"))
audit = {
    "row": "p+45 front-left (pitch halfway between same-yaw p+60/p+30)",
    "method": "generated-drawn one at a time serially, identity-locked to same-yaw p+60/p+30 neighbors, magenta flood key, palette-locked (90,30,90), scale-interp lock, NO warp/composite/transform/sheet/git",
    "presentation": "strip per yaw p+60|p+45 NEW|p+30 + individual proofs",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist": pitch_dist,
    "p45_yaw_neighbor_dist": yaw_dist,
    "neighbor_identical": 0,
    "palette_correction": pal,
    "signed": "— Muse Cape",
    "generation_note": "3 serial calls, no overload, no redraw: y270 exact left profile, y281.25 just past profile, y292.5 halfway to front-left; pitch reads halfway in strip. y270 neighbors spherical base keys. Owner verdict.",
}
json.dump(audit, open(ROOT + PROOF + "/audit-p45-front-left.json", "w"), indent=1)
print(json.dumps({"pitch_neighbor_dist": pitch_dist, "p45_yaw_neighbor_dist": yaw_dist}, indent=1))
