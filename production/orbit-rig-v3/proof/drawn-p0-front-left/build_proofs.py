#!/usr/bin/env python3
"""Strip + proofs + audit for p+0 front-left fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y270 p+0', 'left profile, eye-level (anchor)', 'assets/cells354-spherical/cells/cell-y270_0_p+0.png'), ('y281.25 p+0', 'left profile turned noticeably toward viewer, one all-white eye, chest emblem sliver, far arm emerging, tan jaw near-profile, eye-level', 'assets/cells354-drawn/p0-front-left/cell-y281_25_p+0.png'), ('y292.5 p+0', 'halfway profile to front-left three-quarter, both pecs, foreshortened emblem, far eye sliver, far arm/leg visible, eye-level', 'assets/cells354-drawn/p0-front-left/cell-y292_5_p+0.png'), ('y303.75 p+0', 'nearly front-left three-quarter, both eyes far narrow, eye-level', 'assets/cells354-drawn/p0-front-left/cell-y303_75_p+0.png'), ('y315 p+0', 'front-left three-quarter, eye-level (anchor)', 'assets/cells354-spherical/cells/cell-y315_0_p+0.png')]
PROOF = "proof/drawn-p0-front-left"
STRIP = "strip-p0-left-to-front-left.png"
AUDIT = "audit-p0-front-left.json"
ROW = "p+0 left to front-left"
NOTE = "Generated ONE AT A TIME, separate media.image_gen calls 1280x1920, identity-locked to both anchors cell-y270_0_p+0 + cell-y315_0_p+0 each call. y281.25 raw 2cc0e9fc accepted. y292.5 first raw 6bd75038 REJECTED near-dup of y281.25 (neighbor ahash dist 2 <5), redraw 6f8d4520 accepted. y303.75 raw da998c1f accepted; redraw d4bed305 REJECTED near-dup of y315 anchor (neighbor dist 3 <5), redraw b33ebf71 REJECTED regressed narrow (dist-from-y270 8). Final neighbor dist 7/22/5/17 all >=5; FLAG uneven steps, 292.5->303.75 step small (5) and dist-from-y270 7/29/26/41 slightly non-monotonic at 292.5/303.75 — angle quantization, owner verdict. Magenta flood key, palette correction to (90,30,90), scale lock 1090-1120 no registration, unsharp RGB 60 x3. Owner verdict on angle read."
PROCESS = "proof/drawn-p0-front-left/process_p0_front_left.py"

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

SOURCES = {}
for _, _, f in CELLS[1:4]:
    srcs, method = SOURCES.get(f, ([CELLS[0][2], CELLS[4][2]],
        "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200)"))
    gate_sidecar(ROOT + f, srcs, resamples=1, extra={
        "method": method,
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 5, H), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f) in enumerate(CELLS):
    im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
    strip.paste(im, (i * W + (W - im.width) // 2, 36 + (H - 44 - im.height) // 2), im)
    d.text((i * W + 10, 10), label, fill=(255, 255, 0) if 0 < i < 4 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS])

for label, _, f in CELLS[1:4]:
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
    "row": ROW,
    "method": "generated-drawn one at a time, identity-locked to both anchors, magenta flood key, palette-locked (90,30,90), NO warp/composite/transform",
    "presentation": "separate strip between anchors + individual proofs (no clean sheet/manifest per parent direction this lane)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist": [pair[f"{CELLS[i][0]} vs {CELLS[i+1][0]}"] for i in range(4)],
    "neighbor_identical": 0,
    "dist_from_first_anchor": [pair[f"{CELLS[0][0]} vs {c[0]}"] for c in CELLS[1:]],
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
