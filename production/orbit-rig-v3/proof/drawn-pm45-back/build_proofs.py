#!/usr/bin/env python3
"""Strip + proofs + audit for p-45 back fills y135/y146.25/y157.5 (3/3;
y146.25 retry2 8ffa4f84 after service_overloaded). No sheet/git. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
# rows=yaw, cols=p-60 anchor / p-45 NEW / p-30 anchor; None = missing cell
CELLS = [
 ("y135 p-60", "steep anchor spherical", "assets/cells354-spherical/cells/cell-y135_0_p-60.png"),
 ("y135 p-45", "back-right diagonal, near arm+hand image-left, cape flaring image-right, medium soles, -45 low angle", "assets/cells354-drawn/pm45-back/cell-y135_0_p-45.png"),
 ("y135 p-30", "slight anchor spherical", "assets/cells354-spherical/cells/cell-y135_0_p-30.png"),
 ("y146.25 p-60", "steep anchor drawn", "assets/cells354-drawn/pm60-back/cell-y146_25_p-60.png"),
 ("y146.25 p-45", "back diagonal, near arm+hand image-left, far-arm sliver right, cape wide diagonal hem, medium-large soles, -45 low angle", "assets/cells354-drawn/pm45-back/cell-y146_25_p-45.png"),
 ("y146.25 p-30", "slight anchor drawn", "assets/cells354-drawn/pm30-back/cell-y146_25_p-30.png"),
 ("y157.5 p-60", "steep anchor drawn", "assets/cells354-drawn/pm60-back/cell-y157_5_p-60.png"),
 ("y157.5 p-45", "nearly straight back, near arm image-left, far-arm sliver right, cape wide, medium soles, -45 low angle", "assets/cells354-drawn/pm45-back/cell-y157_5_p-45.png"),
 ("y157.5 p-30", "slight anchor drawn", "assets/cells354-drawn/pm30-back/cell-y157_5_p-30.png"),
]
PROOF = "proof/drawn-pm45-back"
STRIP = "strip-pm45-back-pitch.png"
NOTE = ("Generated ONE AT A TIME, viewed after each: y135 first 1ba38328 too steep "
        "(~p-60 soles/cape) REJECTED archived assets/superseded-do-not-use/drawn-pm45-back-rejects/, "
        "redraw d686500b halfway accepted; y146.25 first attempt service_overloaded, retry2 8ffa4f84 "
        "halfway accepted (soles on larger side); y157.5 9224b17f accepted. "
        "Owner verdict on pitch reads.")
PROCESS = "proof/drawn-pm45-back/process_pm45_back.py"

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

for i in (0, 1, 2):
    new = CELLS[i * 3 + 1][2]
    gate_sidecar(ROOT + new, [CELLS[i * 3][2], CELLS[i * 3 + 2][2]], resamples=1, extra={
        "method": "generated-drawn one at a time, identity-locked same-yaw p-60+p-30 anchors, pitch halfway -45, magenta flood key, scale-lock vs anchor mean h (register only >3%, none registered), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (" + PROCESS + "; raw 1280x1920 resized once to 800x1200); unsharp RGB-only percent60 x3",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, _, f) in enumerate(CELLS):
    x, y = (i % 3) * W, (i // 3) * H
    if f is None:
        d.rectangle([x + 8, y + 36, x + W - 8, y + H - 8], outline=(255, 80, 80), width=3)
        d.text((x + 20, y + H // 2 - 20), "y146.25 p-45 MISSING", fill=(255, 80, 80))
        d.text((x + 20, y + H // 2), "service_overloaded", fill=(255, 80, 80))
        d.text((x + 20, y + H // 2 + 20), "needs re-dispatch", fill=(255, 80, 80))
    else:
        im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
        strip.paste(im, (x + (W - im.width) // 2, y + 36 + (H - 44 - im.height) // 2), im)
    d.text((x + 10, y + 10), label + (" NEW" if i % 3 == 1 and f else ""), fill=(255, 255, 0) if i % 3 == 1 and f else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[2] for c in CELLS if c[2]])

for i in (1, 4, 7):
    f = CELLS[i][2]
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
    "row": "p-45 back (rows=yaw, cols=p-60 anchor / p-45 NEW / p-30 anchor); 3/3",
    "method": "generated-drawn one at a time, identity-locked same-yaw p-60+p-30, magenta flood key, palette-locked (90,30,90), scale-lock register>3% (none), unsharp RGB-only percent60 x3, NO warp/composite/transform/sheet/git",
    "presentation": "separate pitch strip + individual proofs (no sheet/git per parent direction)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size) if c[2] else None,
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest() if c[2] else None} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_dist_p45_vs_pm60": [pair["y135 p-60 vs y135 p-45"], pair["y146.25 p-60 vs y146.25 p-45"], pair["y157.5 p-60 vs y157.5 p-45"]],
    "pitch_dist_p45_vs_pm30": [pair["y135 p-45 vs y135 p-30"], pair["y146.25 p-45 vs y146.25 p-30"], pair["y157.5 p-45 vs y157.5 p-30"]],
    "yaw_neighbor_dist_p45": [pair["y135 p-45 vs y146.25 p-45"], pair["y146.25 p-45 vs y157.5 p-45"]],
    "missing": [],
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm45-back.json", "w"), indent=1)
print(json.dumps({k: audit[k] for k in ("pitch_dist_p45_vs_pm60", "pitch_dist_p45_vs_pm30", "missing")}, indent=1))
print("signed — Muse Cape")
