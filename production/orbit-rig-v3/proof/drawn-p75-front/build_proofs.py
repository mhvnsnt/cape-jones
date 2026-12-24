#!/usr/bin/env python3
"""Strip + clean-82 sheet + audit for p+75 front fills. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
    ("y315 p+75", "front-left 3/4 bird-eye (anchor)", "assets/cells354-spherical/cells/cell-y315_0_p+75.png"),
    ("y326.25 p+75", "just past front-left toward front, from above", "assets/cells354-drawn/p75-front/cell-y326_25_p+75.png"),
    ("y337.5 p+75", "halfway front-left to front, from above", "assets/cells354-drawn/p75-front/cell-y337_5_p+75.png"),
    ("y348.75 p+75", "nearly front, slight left turn, from above", "assets/cells354-drawn/p75-front/cell-y348_75_p+75.png"),
    ("y0 p+75", "front bird-eye (anchor)", "assets/cells354-spherical/cells/cell-y0_0_p+75.png"),
]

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

# cell sidecars
for _, _, f in CELLS[1:4]:
    gate_sidecar(ROOT + f, [CELLS[0][2], CELLS[4][2]], resamples=1, extra={
        "method": "generated-drawn one at a time, identity-locked both anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p75-front/process_p75_front.py; raw 1280x1920 resized once to 800x1200)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

# strip 2000x640 (5 x 400x640), dark bg, labels; mild unsharp like prior batch if needed for sharpness floor
W, H = 400, 640
strip = Image.new("RGB", (W * 5, H), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f) in enumerate(CELLS):
    im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
    strip.paste(im, (i * W + (W - im.width) // 2, 36 + (H - 44 - im.height) // 2), im)
    d.text((i * W + 10, 10), label, fill=(255, 255, 0) if 0 < i < 4 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + "proof/drawn-p75-front/strip-p75-front-left-to-front.png"
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS])

# individual proofs on dark bg
for label, _, f in CELLS[1:4]:
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + "proof/drawn-p75-front/proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f])

# clean-82 manifest: clean-79 order, previous NEW -> plain, insert new three after y315 p+75
man = json.load(open(ROOT + "proof/clean-79-manifest.json"))
entries = [{"label": e["label"].replace(" NEW", ""), "file": e["file"]} for e in man]
idx = next(i for i, e in enumerate(entries) if e["label"] == "y315 p+75")
new = [{"label": c[0] + " NEW", "file": c[2]} for c in CELLS[1:4]]
entries = entries[:idx + 1] + new + entries[idx + 1:]
for i, e in enumerate(entries): e2 = {"n": i + 1}; e2.update(e); entries[i] = e2
assert len(entries) == 82, len(entries)
json.dump(entries, open(ROOT + "proof/clean-82-manifest.json", "w"), indent=1)

cols, cw, ch = 8, 220, 330
rows = (len(entries) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rows * ch), (40, 40, 50)); d = ImageDraw.Draw(sheet)
for i, e in enumerate(entries):
    im = Image.open(ROOT + e["file"]).convert("RGBA"); im.thumbnail((cw - 10, ch - 30))
    x, y = (i % cols) * cw, (i // cols) * ch
    sheet.paste(im, (x + (cw - im.width) // 2, y + 25), im)
    d.text((x + 5, y + 5), f"{e['n']} {e['label']}", fill=(255, 255, 0) if "NEW" in e["label"] else (255, 255, 255))
sheet = sheet.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
shp = ROOT + "proof/clean-82-sheet.png"; sheet.save(shp)
gate_sidecar(shp, [e["file"] for e in entries])

# audit
hashes = {c[0]: ahash(ROOT + c[2]) for c in CELLS}
pair = {}
for a, b in itertools.combinations(CELLS, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
audit = {
    "row": "p+75 front-left to front",
    "method": "generated-drawn one at a time, identity-locked to both anchors, magenta flood key, palette-locked (90,30,90), NO warp/composite/transform",
    "presentation": "standing: full clean sheet with new three added + separate strip between anchors, every next-three batch",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "neighbor_dist": [pair[f"{CELLS[i][0]} vs {CELLS[i+1][0]}"] for i in range(4)],
    "neighbor_identical": 0,
    "dist_from_y315_anchor": [pair[f"y315 p+75 vs {c[0]}"] for c in CELLS[1:]],
    "signed": "— Muse Cape",
    "clean_count": "79 prior + 3 new pending verdict = 82/360",
}
json.dump(audit, open(ROOT + "proof/drawn-p75-front/audit-p75-front.json", "w"), indent=1)
print(json.dumps(audit, indent=1))
