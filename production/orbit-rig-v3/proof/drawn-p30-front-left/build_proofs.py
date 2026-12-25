#!/usr/bin/env python3
"""Strip + proofs + audit for p+30 front-left fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y270 p+30', 'left profile, slightly high angle (anchor)', 'assets/cells354-spherical/cells/cell-y270_0_p+30.png'), ('y281.25 p+30', 'left profile turned noticeably toward viewer (halfway y270 to y292.5, redraw Dec23), one all-white eye, chest emblem sliver clearly visible, far shoulder/arm just emerging, tan jaw profile, slightly high angle', 'assets/cells354-drawn/p30-front-left/cell-y281_25_p+30.png'), ('y292.5 p+30', 'halfway profile to front-left three-quarter, one eye, narrow foreshortened emblem, far arm peeking, slightly high angle', 'assets/cells354-drawn/p30-front-left/cell-y292_5_p+30.png'), ('y303.75 p+30', 'nearly front-left three-quarter, both eyes far narrow, slightly high angle', 'assets/cells354-drawn/p30-front-left/cell-y303_75_p+30.png'), ('y315 p+30', 'front-left three-quarter, slightly high angle (anchor)', 'assets/cells354-spherical/cells/cell-y315_0_p+30.png')]
PROOF = "proof/drawn-p30-front-left"
STRIP = "strip-p30-left-to-front-left.png"
AUDIT = "audit-p30-front-left.json"
ROW = "p+30 left to front-left"
NOTE = "y281.25 REDRAW Dec23: prior cell near-duplicate of y270 anchor (ahash dist 1), archived assets/superseded-do-not-use/near-dup-y281_25-p30/; one media.image_gen 1280x1920 raw defaa272 identity-locked y270+y292.5+approved front, halfway angle, emblem sliver clearly visible, far shoulder/arm just emerging, one all-white eye, tan jaw profile; h1114 top50 in scale lock, no registration; neighbor dist y270->281.25 = 12 (>8 target), 281.25->292.5 = 16, dist-from-y270 monotonic 12/24/44/44. y292.5/y303.75 unchanged (y303.75 still dist 2 from y315, owner verdict). Owner verdict on redraw angle read."
PROCESS = "proof/drawn-p30-front-left/process_p30_front_left.py"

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

SOURCES = {
    CELLS[1][2]: ([CELLS[0][2], CELLS[2][2], 'assets/cells354-spherical/cells/cell-y0_0_p+0.png'],
                  "REDRAW Dec23 (prior near-dup of y270 ahash dist1 archived assets/superseded-do-not-use/near-dup-y281_25-p30/): generated-drawn one media.image_gen 1280x1920 raw defaa272, identity-locked y270 anchor + y292.5 neighbor + approved front, halfway angle, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p30-front-left/process_redraw_y281_25.py; raw resized once to 800x1200, h1114 no registration)"),
}
for _, _, f in CELLS[1:4]:
    srcs, method = SOURCES.get(f, ([CELLS[0][2], CELLS[4][2], 'assets/cells354-spherical/cells/cell-y0_0_p+0.png'],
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
