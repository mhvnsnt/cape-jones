#!/usr/bin/env python3
"""Strip + proofs + audit for p-15 slight-low-angle back-right fills (no sheet/git). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/hatch/workspace/cape-jones-rig/"
YAWS = [("101_25", "y101.25", "just past side profile toward back-right, narrow profile face/all-white eye, cape wider image-right, far-leg sliver, slight low angle"),
        ("112_5", "y112.5", "halfway side-to-back-right, cheek/eye sliver at cowl edge, cape beginning to cover back, both legs visible, slight low angle"),
        ("123_75", "y123.75", "nearly back-right three-quarter, tiny cheek sliver, cape covering most of back, both legs/boots visible, slight low angle")]
CELLS = []  # (label, layman, file) pitch columns per yaw row
for yf, yl, lay in YAWS:
    CELLS.append((f"{yl} p0", "level anchor (mirrored: cape image-left)", f"assets/cells354-drawn/p0-back-right/cell-y{yf}_p+0.png"))
    CELLS.append((f"{yl} p-15", lay, f"assets/cells354-drawn/pm15-back-right/cell-y{yf}_p-15.png"))
    CELLS.append((f"{yl} p-30", "low-angle anchor (cape image-right)", f"assets/cells354-drawn/pm30-back-right/cell-y{yf}_p-30.png"))
PROOF = "proof/drawn-pm15-back-right"
STRIP = "strip-pm15-back-right-pitch.png"
NOTE = ("Generated ONE AT A TIME, viewed after each: y101.25 429e5db0 just past profile; "
        "y112.5 edc31e18 halfway, cape beginning to cover back; y123.75 01379a28 nearly back-right (first take 329846c3 rejected ahash16 vs p-30=0, redrawn larger head), "
        "tiny cheek sliver. No rejects. FLAG: p0 anchors mirrored (cape image-left) vs p-30 anchors "
        "(cape image-right, matching p-60/p-75 rows); kept p-30 orientation for negative-pitch "
        "continuity, so p0->p-15 column flips side while p-15->p-30 does not. Owner verdict.")
PROCESS = "proof/drawn-pm15-back-right/process_pm15_back_right.py"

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

for i, (yf, yl, lay) in enumerate(YAWS):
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
    "row": "p-15 slight-low-angle back-right (rows=yaw, cols=p0 anchor / p-15 NEW / p-30 anchor)",
    "method": "generated-drawn one at a time, identity-locked same-yaw p0+p-30, magenta flood key, palette-locked (90,30,90), scale-lock register>3%, unsharp RGB-only percent60 x3, NO warp/composite/transform",
    "presentation": "separate pitch strip + individual proofs (no sheet/git per parent direction this lane)",
    "cells": [{"id": c[0], "layman": c[1], "file": c[2],
               "size": list(Image.open(ROOT + c[2]).size),
               "sha256": hashlib.sha256(open(ROOT + c[2], "rb").read()).hexdigest()} for c in CELLS],
    "ahash16_pairwise_dist": pair,
    "pitch_dist_p15_vs_p0": [pair[f"{yl} p0 vs {yl} p-15"] for _, yl, _ in YAWS],
    "pitch_dist_p15_vs_pm30": [pair[f"{yl} p-15 vs {yl} p-30"] for _, yl, _ in YAWS],
    "yaw_neighbor_dist_p15": [pair["y101.25 p-15 vs y112.5 p-15"], pair["y112.5 p-15 vs y123.75 p-15"]],
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + PROOF + "/audit-pm15-back-right.json", "w"), indent=1)
print(json.dumps({k: audit[k] for k in ("pitch_dist_p15_vs_p0", "pitch_dist_p15_vs_pm30", "yaw_neighbor_dist_p15")}, indent=1))
print("signed — Muse Cape")
