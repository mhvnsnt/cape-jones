#!/usr/bin/env python3
"""Strip + proofs + audit for p+30 front fills (no clean sheet/manifest per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [('y315 p+30', 'front-left three-quarter, slightly high angle (anchor)', 'assets/cells354-spherical/cells/cell-y315_0_p+30.png'), ('y326.25 p+30', 'front-left three-quarter toward front, far eye sliver, emblem slightly left of center, large/near arm image-RIGHT matching y315 anchor, slightly high angle - side-flip redraw', 'assets/cells354-drawn/p30-front/cell-y326_25_p+30.png'), ('y337.5 p+30', 'halfway 3/4-to-front, both eyes wide, emblem near center, large arm image-right matching y315 anchor side', 'assets/cells354-drawn/p30-front/cell-y337_5_p+30.png'), ('y348.75 p+30', 'nearly straight front, only very slight turn, both eyes symmetric wide solid white, emblem almost dead center, arms almost equal, head straight, slightly high angle - quantized redraw take1 5a5f99df', 'assets/cells354-drawn/p30-front/cell-y348_75_p+30.png'), ('y0 p+30', 'straight front, slightly high angle (anchor)', 'assets/cells354-spherical/cells/cell-y0_0_p+30.png')]
PROOF = "proof/drawn-p30-front"
STRIP = "strip-p30-front-left-to-front.png"
AUDIT = "audit-p30-front.json"
ROW = "p+30 front-left to front"
NOTE = "Quantized redraw Dec23: prior y348.75 (2db63ef9) ahash16 dist 0 from y337.5 (repeat, too turned) archived assets/superseded-do-not-use/quantized-y348_75-p30/. Two takes one at a time identity-locked y337.5 cell + y0 p+30 anchor + y0 p+0 front, 1280x1920: take1 5a5f99df nearly straight front (dist 32 from y337.5, dist 1 from y0), take2 da8b22ae too turned (dist 1 from y337.5, dist 32 from y0, rejected). Neither reached dist>=10 from both neighbors; take1 installed as closest to the described nearly-front angle. HONEST FLAG: still quantized, now to the y0 front anchor (dist 1) instead of y337.5; progression jumps at 337.5->348.75 and barely moves 348.75->y0. Owner verdict owed. — Muse Cape"
PROCESS = "proof/drawn-p30-front/process_redraw_y348_75.py"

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

# y348.75 quantized redraw only; y326.25/y337.5 sidecars untouched.
f = CELLS[3][2]
gate_sidecar(ROOT + f, [CELLS[2][2], CELLS[4][2], 'assets/cells354-spherical/cells/cell-y0_0_p+0.png'], resamples=1, extra={
    "method": "generated-drawn one at a time (2 takes), identity-locked y337.5 cell + y0 p+30 anchor + y0 p+0 front, nearly straight front slight turn, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200); take1 5a5f99df installed, take2 da8b22ae rejected too-turned; ahash dist 32 from y337.5 / 1 from y0, still quantized to front anchor",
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
    "neighbor_identical": sum(1 for i in range(4) if pair[f"{CELLS[i][0]} vs {CELLS[i+1][0]}"] == 0),
    "dist_from_first_anchor": [pair[f"{CELLS[0][0]} vs {c[0]}"] for c in CELLS[1:]],
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/" + AUDIT, "w"), indent=1)
print(json.dumps(audit, indent=1))
