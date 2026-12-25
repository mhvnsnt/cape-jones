#!/usr/bin/env python3
"""Strip + proofs + audit for p-60 front-left fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y270 p-60', 'left profile facing viewer-right, cape viewer-left, extreme low angle camera far below looking up 60 deg, huge boot sole (anchor)', 'assets/cells354-spherical/cells/cell-y270_0_p-60.png'), ('y281.25 p-60', 'near left profile facing viewer-right turned slightly toward viewer, chest edge-on sliver, one all-white eye, far knee/boot toe peeking, cape viewer-left, extreme low angle', 'assets/cells354-drawn/pm60-front-left/cell-y281_25_p-60.png'), ('y292.5 p-60', 'halfway profile to front-left three-quarter, chest half-open foreshortened, both legs/knee pads, far arm visible, extreme low angle', 'assets/cells354-drawn/pm60-front-left/cell-y292_5_p-60.png'), ('y303.75 p-60', 'nearly front-left three-quarter, both eyes far narrow, emblem sliver, extreme low angle', 'assets/cells354-drawn/pm60-front-left/cell-y303_75_p-60.png'), ('y315 p-60', 'front-left three-quarter, extreme low angle (anchor)', 'assets/cells354-spherical/cells/cell-y315_0_p-60.png')]
PROOF = "proof/drawn-pm60-front-left"
STRIP = "strip-pm60-left-to-front-left.png"
AUDIT = "audit-pm60-front-left.json"
ROW = "p-60 left to front-left"
NOTE = 'Generated ONE AT A TIME, separate media.image_gen calls 1280x1920, identity-locked to both anchors cell-y270_0_p-60 + cell-y315_0_p-60 each call. 4 calls, 1 reject: first y281.25 raw 677bb9b5 rejected too turned (chest half-open, both knee pads, read ~y292.5; raw/rejected/); y281.25 raw 36ab1809 near-profile, chest edge-on sliver, one eye, far knee/boot toe peeking (line softer than anchors, flagged); y292.5 raw becc85d6 halfway, chest half-open, both legs/knee pads, far arm visible; y303.75 raw 5eade8ca nearly front-left 3/4, both eyes far narrow, emblem sliver. Neighbor ahash16 7/60/13/18 all >=5 (no neighbor near-duplicate by ahash16), dist-from-y270 7/65/64/68 NOT monotonic (y292.5 silhouette already near y315 width; flagged for owner verdict). Magenta flood key at raw res (enclosed pocket px keyed 0/0/0), palette correction to (90,30,90), alpha restore, ONE LANCZOS resample of keyed crop to anchor-interpolated height/top 1094/74, 1068/100, 1041/127 (anchors y270 h1120 top48, y315 h1015 top153, both bottom1168), unsharp RGB 60 x3. Owner verdict on angle read.'
PROCESS = "proof/drawn-pm60-front-left/process_pm60_front_left.py"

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
        "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 keyed at raw res, one LANCZOS resample of keyed crop to anchor-interpolated height/top)"))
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
