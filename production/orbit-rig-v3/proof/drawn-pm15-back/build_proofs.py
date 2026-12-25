#!/usr/bin/env python3
"""Strip + proofs + audit for p-15 slight-low-angle back fills (no sheet/git). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# rows=yaw, cols=p0 anchor / p-15 NEW / p-30 anchor
CELLS = [
 ("y135 p0", "level anchor spherical (mirrored: near arm image-right)", "assets/cells354-spherical/cells/cell-y135_0_p+0.png"),
 ("y135 p-15", "back-right diagonal, near arm image-left, cape flaring image-right diagonal hem, tiny cheek sliver, slight low angle", "assets/cells354-drawn/pm15-back/cell-y135_0_p-15.png"),
 ("y135 p-30", "low-angle anchor spherical (cape image-right)", "assets/cells354-spherical/cells/cell-y135_0_p-30.png"),
 ("y146.25 p0", "level anchor drawn (mirrored: near arm image-right)", "assets/cells354-drawn/p0-back/cell-y146_25_p+0.png"),
 ("y146.25 p-15", "mostly back, slight diagonal, near arm image-left, cape wide flaring image-right, far-arm sliver right, slight low angle", "assets/cells354-drawn/pm15-back/cell-y146_25_p-15.png"),
 ("y146.25 p-30", "low-angle anchor drawn (cape image-right)", "assets/cells354-drawn/pm30-back/cell-y146_25_p-30.png"),
 ("y157.5 p0", "level anchor drawn (mirrored: near arm image-right)", "assets/cells354-drawn/p0-back/cell-y157_5_p+0.png"),
 ("y157.5 p-15", "nearly straight back, near arm image-left, cape covering back flaring image-right, far-arm sliver right, slight low angle", "assets/cells354-drawn/pm15-back/cell-y157_5_p-15.png"),
 ("y157.5 p-30", "low-angle anchor drawn (cape image-right)", "assets/cells354-drawn/pm30-back/cell-y157_5_p-30.png"),
]
PROOF = "proof/drawn-pm15-back"
STRIP = "strip-pm15-back-pitch.png"
NOTE = ("Generated ONE AT A TIME, viewed after each: y135 48158ea0 back-right diagonal; "
        "y146.25 0b098be0 mostly back; y157.5 12b1696c nearly straight back. No rejects. "
        "FLAG: p0 anchors mirrored (near arm image-right, cape image-left) vs p-30 anchors "
        "(near arm image-left, cape image-right); kept p-30 orientation for negative-pitch "
        "continuity, so p0->p-15 flips side while p-15->p-30 does not. y135 has no drawn "
        "p0/p-30 cells, spherical same-yaw anchors used. Owner verdict.")
PROCESS = "proof/drawn-pm15-back/process_pm15_back.py"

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

for i in range(3):
    new = CELLS[i * 3 + 1][2]
    gate_sidecar(ROOT + new, [CELLS[i * 3][2], CELLS[i * 3 + 2][2]], resamples=1, extra={
        "method": "generated-drawn one at a time, identity-locked same-yaw p0+p-30 anchors, kept p-30 orientation (p0 anchor mirrored, flagged), magenta flood key, scale-lock checked vs anchor h (register only >3%), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200); unsharp RGB-only percent60 x3",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f) in enumerate(CELLS):
    im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
    x, y = (i % 3) * W, (i // 3) * H
    strip.paste(im, (x + (W - im.width) // 2, y + 36 + (H - 44 - im.height) // 2), im)
    d.text((x + 10, y + 10), label + (" NEW" if i % 3 == 1 else ""), fill=(255, 255, 0) if i % 3 == 1 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS])

for i in (1, 4, 7):
    f = CELLS[i][2]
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
    "row": "p-15 slight-low-angle back (rows=yaw, cols=p0 anchor / p-15 NEW / p-30 anchor)",
    "method": "generated-drawn one at a time, identity-locked same-yaw p0+p-30, magenta flood key, palette-locked (90,30,90), scale-lock register>3%, unsharp RGB-only percent60 x3, NO warp/composite/transform",
    "presentation": "separate pitch strip + individual proofs (no sheet/git per parent direction this lane)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_dist_p15_vs_p0": [pair[f"{y} p0 vs {y} p-15"] for y in ("y135", "y146.25", "y157.5")],
    "pitch_dist_p15_vs_pm30": [pair[f"{y} p-15 vs {y} p-30"] for y in ("y135", "y146.25", "y157.5")],
    "yaw_neighbor_dist_p15": [pair["y135 p-15 vs y146.25 p-15"], pair["y146.25 p-15 vs y157.5 p-15"]],
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm15-back.json", "w"), indent=1)
print(json.dumps({k: audit[k] for k in ("pitch_dist_p15_vs_p0", "pitch_dist_p15_vs_pm30", "yaw_neighbor_dist_p15")}, indent=1))
print("signed — Muse Cape")
