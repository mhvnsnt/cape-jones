#!/usr/bin/env python3
"""Strips + proofs + audit for p-15 front-right cells y33.75/45/56.25.
Pitch halfway between same-yaw p0/p-30 neighbors. No sheet/git.
— Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# (yaw label, layman, p0 neighbor, NEW p-15, p-30 neighbor)
ROWS = [
    ("y33.75", "nearly front-right 3/4, pitch halfway p0/p-30",
     "assets/cells354-drawn/p0-front-right/cell-y33_75_p+0.png",
     "assets/cells354-drawn/pm15-front-right/cell-y33_75_p-15.png",
     "assets/cells354-drawn/pm30-front-right/cell-y33_75_p-30.png"),
    ("y45", "front-right 3/4, pitch halfway p0/p-30",
     "assets/cells354-spherical/cells/cell-y45_0_p+0.png",
     "assets/cells354-drawn/pm15-front-right/cell-y45_0_p-15.png",
     "assets/cells354-spherical/cells/cell-y45_0_p-30.png"),
    ("y56.25", "past 3/4 toward side, pitch halfway p0/p-30",
     "assets/cells354-drawn/p0-right/cell-y56_25_p+0.png",
     "assets/cells354-drawn/pm15-front-right/cell-y56_25_p-15.png",
     "assets/cells354-drawn/pm30-right/cell-y56_25_p-30.png"),
]
PROOF = "proof/drawn-pm15-front-right"
NOTE = ("Generated ONE AT A TIME serially (4 calls, no overloads), "
        "identity-locked to same-yaw p0 + p-30 neighbors, pitch prompted halfway p-15 "
        "(camera below looking up 15 deg), 1280x1920 magenta. Raw uids "
        "879fc055 (y33.75 redraw kept; first take 39847a86 REJECTED near-arm side-flip "
        "vs y45/y56.25, raw/rejected/) / a45889c7 (y45) / c36c3c20 (y56.25). "
        "Orientation locked near-arm viewer-right matching p-30 row (p0 anchors are "
        "near-arm viewer-left, so pitch strip flips at p0 boundary - anchor convention, flagged). "
        "Scale interp lock height +-3% of same-yaw p0/p-30 midpoint: dev -0.09/-0.89/-0.09%, "
        "no registration. Widths 604/602/694 vs interp 521/524/553 (cape spread matches "
        "p-30 widths 602/609/695, reported not locked). "
        "FLAG pitch quantization toward p-30: ahash16 p-15 vs p-30 dist 0/0/1 "
        "(y33.75/y45 identical ahash16, pixels differ), vs p0 49/53/60 (inflated by "
        "anchor side-flip); yaw dist y33.75->y45 = 1, y45->y56.25 = 19. "
        "Do not count as clean unique pitch steps until redrawn/verdicted. "
        "All-white eyes, no pupils. No warp/composite/transform, no sheet, no git. — Muse Cape")
PROCESS = "proof/drawn-pm15-front-right/process_pm15_front_right.py (adapted drawn-p15-front-right)"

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

for yaw, _, p0, new, pm30 in ROWS:
    gate_sidecar(ROOT + new, [p0, pm30], resamples=1, extra={
        "method": "generated-drawn one at a time serially, identity-locked same-yaw p0/p-30 neighbors, pitch halfway p-15, magenta flood key incl enclosed pockets (signature mean r>120 g<12), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore, scale interp lock height within +-3% of same-yaw p0/p-30 midpoint, no registration needed, unsharp RGB 60x3 (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

# pitch strip: 3 rows (yaw) x 3 cols (p0 | p-15 NEW | p-30), true scale
W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
for r, (yaw, _, p0, new, pm30) in enumerate(ROWS):
    for c, (pitch, f) in enumerate([("p0", p0), ("p-15 NEW", new), ("p-30", pm30)]):
        im = Image.open(ROOT + f).convert("RGBA")
        im = im.resize((W - 16, int((W - 16) * 1.5)), Image.LANCZOS)
        strip.paste(im, (c * W + 8, r * H + 36), im)
        d.text((c * W + 10, r * H + 10), f"{yaw} {pitch}",
               fill=(255, 255, 0) if c == 1 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/strip-pm15-front-right-pitch-columns.png"
strip.save(sp); gate_sidecar(sp, [f for row in ROWS for f in row[2:]])

# yaw strip: the three new p-15 cells in yaw order
strip2 = Image.new("RGB", (W * 3, H), (40, 40, 50)); d = ImageDraw.Draw(strip2)
for i, (yaw, _, _, new, _) in enumerate(ROWS):
    im = Image.open(ROOT + new).convert("RGBA")
    im = im.resize((W - 16, int((W - 16) * 1.5)), Image.LANCZOS)
    strip2.paste(im, (i * W + 8, 36), im)
    d.text((i * W + 10, 10), f"{yaw} p-15 NEW", fill=(255, 255, 0))
strip2 = strip2.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp2 = ROOT + PROOF + "/strip-pm15-front-right-yaw.png"
strip2.save(sp2); gate_sidecar(sp2, [row[3] for row in ROWS])

for yaw, _, _, new, _ in ROWS:
    im = Image.open(ROOT + new).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + PROOF + "/proof-" + os.path.basename(new)
    bg.save(pp); gate_sidecar(pp, [new])

cells = []
for yaw, lay, p0, new, pm30 in ROWS:
    for pitch, f in [("p0", p0), ("p-15", new), ("p-30", pm30)]:
        cells.append((f"{yaw} {pitch}", lay if pitch == "p-15" else "same-yaw neighbor", f))
hashes = {c[0]: ahash(ROOT + c[2]) for c in cells}
pair = {}
for a, b in itertools.combinations(cells, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
audit = {
    "row": "p-15 front-right y33.75/45/56.25, pitch halfway between same-yaw p0/p-30",
    "method": "generated-drawn one at a time serially, identity-locked same-yaw p0/p-30 neighbors, magenta flood key, palette-locked (90,30,90), scale interp lock, NO warp/composite/transform",
    "presentation": "pitch-column strip (3 yaw x p0/p-15/p-30) + yaw strip of new three + individual proofs; no clean sheet, no git per parent",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in cells],
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist": {yaw: [pair[f"{yaw} p0 vs {yaw} p-15"], pair[f"{yaw} p-15 vs {yaw} p-30"]] for yaw, *_ in ROWS},
    "yaw_neighbor_dist_new": [pair["y33.75 p-15 vs y45 p-15"], pair["y45 p-15 vs y56.25 p-15"]],
    "neighbor_identical": sum(1 for v in pair.values() if v == 0),
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm15-front-right.json", "w"), indent=1)
print(json.dumps({k: audit[k] for k in ("pitch_neighbor_dist", "yaw_neighbor_dist_new", "neighbor_identical")}, indent=1))
print("signed — Muse Cape")
