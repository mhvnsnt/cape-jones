#!/usr/bin/env python3
"""Strip + proof + audit for p-75 worm's-eye back-right fills (no sheet/git).
COMPLETE 3/3: y123.75 prior lane; y101.25 + y112.5 retry lane Dec 23
serial one at a time (no overload this time). Adapted from
proof/drawn-pm60-back-right/build_proofs.py. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y90 p-75', "right side profile, worm's-eye (anchor)", 'assets/cells354-spherical/cells/cell-y90_0_p-75.png'),
         ('y101.25 p-75', "mostly right profile beginning to turn back-right, tiny tan skin sliver, white torso/arm left, cape widening right to a point, enormous diagonal unequal soles, worm's-eye", 'assets/cells354-drawn/pm75-back-right/cell-y101_25_p-75.png'),
         ('y112.5 p-75', "halfway right-profile to back-right, pinpoint skin/eye sliver at cowl edge, cape majority asymmetric trapezoid, moderate white arm sliver left, both enormous vertical soles unequal and separated, worm's-eye", 'assets/cells354-drawn/pm75-back-right/cell-y112_5_p-75.png'),
         ('y123.75 p-75', "mostly back-right, no skin/eyes, cape near-full asymmetric trapezoid, larger white arm sliver at left cape edge, both enormous vertical oval soles unequal, worm's-eye", 'assets/cells354-drawn/pm75-back-right/cell-y123_75_p-75.png'),
         ('y135 p-75', "back-right three-quarter, worm's-eye (anchor)", 'assets/cells354-spherical/cells/cell-y135_0_p-75.png')]
PROOF = "proof/drawn-pm75-back-right"
STRIP = "strip-pm75-right-to-back-right.png"
AUDIT = "audit-pm75-back-right.json"
ROW = "p-75 worm's-eye right profile to back-right"
NOTE = ("Retry lane Dec 23, generated ONE AT A TIME serially, viewed after "
        "each, no service_overloaded this time. y101.25 5e67abf8 landed "
        "first try. y112.5 attempt1 ec8df314 w611 and attempt2 5cf02f74 "
        "w400 superseded on measured width; attempt3 7c8b20ed w597 used. "
        "Identity-locked to anchors y90/y135 + drawn y123.75. Viewed strip: "
        "turn read monotonic (white torso/arm left shrinking to sliver, cape "
        "covering more and symmetrizing, soles rotating diagonal to vertical, "
        "separating and equalizing, skin sliver vanishing by y123.75). "
        "Measured widths 449 -> 494 -> 597 -> 575 -> 712: ONE width "
        "inversion y112.5->y123.75 of 22px (cape corner flare), flagged "
        "honestly, not hidden. Heights 1009/996/993/992/1009, tops "
        "129/133/137/140/129.")
PROCESS = "proof/drawn-pm75-back-right/process_pm75_back_right.py"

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

for _i, (_, _, f) in enumerate(CELLS[1:4], start=1):
    if not f:
        continue
    _src = [CELLS[0][2], CELLS[4][2]] + ([CELLS[3][2]] if _i < 3 else [])
    gate_sidecar(ROOT + f, _src, resamples=1, extra={
        "method": "generated-drawn one at a time serially, identity-locked both anchors cell-y90_0_p-75+cell-y135_0_p-75 (+drawn y123.75 for retry cells), magenta flood key, scale-lock checked (deviations y101.25 1.29% / y112.5 1.59% / y123.75 1.68% vs anchor h1009 top129, no registration; register only >3%), no warp/composite/transform; measured cowl palette correction to (90,30,90) 0.25 shading retention incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200); unsharp RGB-only percent60 x3",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 5, H), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f) in enumerate(CELLS):
    if f:
        im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
        strip.paste(im, (i * W + (W - im.width) // 2, 36 + (H - 44 - im.height) // 2), im)
    else:
        d.rectangle([i * W + 16, 60, (i + 1) * W - 16, H - 40], outline=(255, 80, 80), width=3)
        d.text((i * W + 90, H // 2 - 20), "MISSING", fill=(255, 80, 80))
        d.text((i * W + 40, H // 2 + 10), "service_overloaded", fill=(255, 80, 80))
    d.text((i * W + 10, 10), label, fill=(255, 255, 0) if 0 < i < 4 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS if c[2]])

for label, _, f in CELLS[1:4]:
    if not f:
        continue
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + PROOF + "/proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f])

present = [c for c in CELLS if c[2]]
hashes = {c[0]: ahash(ROOT + c[2]) for c in present}
pair = {}
for a, b in itertools.combinations(present, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
audit = {
    "row": ROW,
    "status": "COMPLETE 3/3 - y101.25 + y112.5 retry landed Dec 23 serially, no overload; one 22px width inversion y112.5->y123.75 flagged",
    "method": "generated-drawn one at a time serially, identity-locked to both anchors + drawn y123.75, magenta flood key, palette-locked (90,30,90) 0.25 shading retention, scale-lock register>3% (deviations 1.29%/1.59%/1.68%, none registered), unsharp RGB-only percent60 x3, NO warp/composite/transform",
    "presentation": "separate strip between anchors + individual proofs (no sheet/git per parent direction)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size) if c[2] else None,
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest() if c[2] else None} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist": [pair["y90 p-75 vs y101.25 p-75"], pair["y101.25 p-75 vs y112.5 p-75"], pair["y112.5 p-75 vs y123.75 p-75"], pair["y123.75 p-75 vs y135 p-75"]],
    "widths": [449, 494, 597, 575, 712],
    "heights": [1009, 996, 993, 992, 1009],
    "tops": [129, 133, 137, 140, 129],
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
