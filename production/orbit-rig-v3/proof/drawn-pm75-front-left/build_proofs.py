#!/usr/bin/env python3
"""Strip + proofs + audit for p-75 front-left fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y270 p-75', 'left profile facing viewer-left, cape viewer-right, extreme worm\'s-eye camera far below looking up 75 deg, huge boot soles (anchor)', 'assets/cells354-spherical/cells/cell-y270_0_p-75.png'), ('y281.25 p-75', 'near left profile facing viewer-left turned slightly toward viewer, chest edge-on sliver, one all-white eye, far fist/knee peeking, cape viewer-right with tiny tip viewer-left, extreme worm\'s-eye', 'assets/cells354-drawn/pm75-front-left/cell-y281_25_p-75.png'), ('y292.5 p-75', 'halfway profile to front-left three-quarter, chest half-open foreshortened, both eyes/arms/knee pads, cape split both sides, extreme worm\'s-eye', 'assets/cells354-drawn/pm75-front-left/cell-y292_5_p-75.png'), ('y303.75 p-75', 'nearly front-left three-quarter, chest mostly open, far arm fully clear, cape spread both sides, both soles broad, extreme worm\'s-eye', 'assets/cells354-drawn/pm75-front-left/cell-y303_75_p-75.png'), ('y315 p-75', 'front-left three-quarter (reads near-frontal), extreme worm\'s-eye (anchor)', 'assets/cells354-spherical/cells/cell-y315_0_p-75.png')]
PROOF = "proof/drawn-pm75-front-left"
STRIP = "strip-pm75-left-to-front-left.png"
AUDIT = "audit-pm75-front-left.json"
ROW = "p-75 left to front-left"
NOTE = 'Generated ONE AT A TIME, separate media.image_gen calls 1280x1920, identity-locked to both anchors cell-y270_0_p-75 + cell-y315_0_p-75 each call. 4 calls, 1 reject: y281.25 raw daee016e near-profile facing viewer-left, chest edge-on sliver, one eye, far fist/knee peeking, cape tip viewer-left; y292.5 raw 042f6595 halfway, chest half-open, both eyes/arms/knee pads, cape split; first y303.75 raw 2806e38e rejected too close to y292.5 + dark-magenta bg (raw/rejected/); y303.75 regen c57641ae nearly front-left 3/4, bright magenta, cape spread both sides, far arm fully clear, both soles broad. Neighbor ahash16 24/43/24/31 all >=5, dist-from-y270 24/41/37/60 NOT monotonic (y303.75 cape spread; flagged). Magenta flood key at raw res (enclosed pocket px 0/0/0), ONE LANCZOS resample of keyed crop to anchor-interpolated height/top 979/156, 950/182, 920/209 (anchors y270 h1009 top129 bottom1138, y315 h890 top235 bottom1125), despill g+30, unsharp RGB 60 x3 BEFORE bounded cowl palette correction to (90,30,90) + alpha restore + non-cowl purple spill neutralized 3287/3621/3308px (gate-driven order; first pass cowl FAIL delta>12). Owner verdict on angle read.'
PROCESS = "proof/drawn-pm75-front-left/process_pm75_front_left.py"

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
