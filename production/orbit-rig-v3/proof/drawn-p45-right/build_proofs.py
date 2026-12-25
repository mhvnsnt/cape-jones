#!/usr/bin/env python3
"""Strip + audit + individual proofs for p+45 right pitch-halfway fills.
Rows = yaw, columns = p+60 neighbor / NEW p+45 / p+30 neighbor.
NO clean sheet (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

ROOT = "/home/hatch/workspace/cape-jones-rig/"
ROWS = [
    ("y67.5", "halfway 3/4-to-side, one all-white eye, emblem sliver, pitch halfway down 45",
     "assets/cells354-drawn/p60-right/cell-y67_5_p+60.png",
     "assets/cells354-drawn/p45-right/cell-y67_5_p+45.png",
     "assets/cells354-drawn/p30-right/cell-y67_5_p+30.png"),
    ("y78.75", "nearly side profile, slight front chest/emblem sliver, pitch halfway down 45",
     "assets/cells354-drawn/p60-right/cell-y78_75_p+60.png",
     "assets/cells354-drawn/p45-right/cell-y78_75_p+45.png",
     "assets/cells354-drawn/p30-right/cell-y78_75_p+30.png"),
    ("y90", "pure right side profile, pitch halfway down 45",
     "assets/cells354-spherical/cells/cell-y90_0_p+60.png",
     "assets/cells354-drawn/p45-right/cell-y90_0_p+45.png",
     "assets/cells354-spherical/cells/cell-y90_0_p+30.png"),
]
OUT = "proof/drawn-p45-right/"
STRIP = "strip-p45-right-pitch-halfway.png"
NOTE = ("3 slots drawn ONE AT A TIME serially + 1 reject redraw: y67.5 call1 "
        "(raw 21b11c89) read too steep/wide, closer to p+60, REJECTED unused; "
        "redraw read pitch halfway, yaw a touch narrow (~70-75), kept as y67.5 "
        "with flag. y78.75 read near-profile halfway pitch, small cowl-top point "
        "flag. y90 read pure profile, pitch slightly shallow of halfway flag. "
        "Owner verdict on angle reads.")

def ahash(p):
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (40, 40, 50, 255)); bg.alpha_composite(im)
    g = bg.convert("L").resize((16, 16))
    px = list(g.getdata()); avg = sum(px) / len(px)
    return "".join("1" if x > avg else "0" for x in px)

def bbox_h(p):
    a = np.array(Image.open(p).convert("RGBA"))[:, :, 3]
    ys, xs = np.where(a > 10)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], int(ys.max()-ys.min()+1), int(xs.max()-xs.min()+1)

def gate_sidecar(path, sources, resamples=1, extra=None):
    d = {"sources": sources, "resamples": resamples, "signed": "— Muse Cape"}
    if extra: d.update(extra)
    json.dump(d, open(path + ".gate.json", "w"), indent=1)

for yaw, _, p60, new, p30 in ROWS:
    gate_sidecar(ROOT + new, [p60, p30], resamples=1, extra={
        "method": "generated-drawn one at a time, identity-locked same-yaw p+60/p+30 neighbors, pitch halfway p+45, scale interp lock, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p45-right/process_p45_right.py; raw 1280x1920 resized once to 800x1200)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 400, 640
strip = Image.new("RGB", (W * 3, H * 3), (40, 40, 50)); d = ImageDraw.Draw(strip)
labels = []
for r, (yaw, _, p60, new, p30) in enumerate(ROWS):
    for c, (pitch, f) in enumerate([("p+60", p60), ("p+45 NEW", new), ("p+30", p30)]):
        label = f"{yaw} {pitch}"; labels.append((label, f))
        im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 16, H - 44))
        strip.paste(im, (c * W + (W - im.width) // 2, r * H + 36 + (H - 44 - im.height) // 2), im)
        d.text((c * W + 10, r * H + 10), label, fill=(255, 255, 0) if c == 1 else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + OUT + STRIP
strip.save(sp); gate_sidecar(sp, [f for _, f in labels])

for yaw, _, p60, new, p30 in ROWS:
    im = Image.open(ROOT + new).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + OUT + "proof-" + os.path.basename(new)
    bg.save(pp); gate_sidecar(pp, [new])

hashes = {label: ahash(ROOT + f) for label, f in labels}
pair = {}
for (la, _), (lb, _) in itertools.combinations(labels, 2):
    pair[f"{la} vs {lb}"] = sum(x != y for x, y in zip(hashes[la], hashes[lb]))

scale = {}
for yaw, _, p60, new, p30 in ROWS:
    _, h60, w60 = bbox_h(ROOT + p60); bb, hn, wn = bbox_h(ROOT + new); _, h30, w30 = bbox_h(ROOT + p30)
    scale[yaw] = {"h_p60": h60, "h_new_p45": hn, "h_p30": h30,
                  "h_interp_target": (h60 + h30) / 2, "h_delta_vs_interp": hn - (h60 + h30) / 2,
                  "w_p60": w60, "w_new_p45": wn, "w_p30": w30, "alpha_bbox_new": bb}

audit = {
    "row": "p+45 right (y67.5/y78.75/y90), pitch halfway between same-yaw p+60/p+30",
    "method": "generated-drawn one at a time serially, identity-locked same-yaw p+60/p+30 neighbors, magenta flood key, palette-locked (90,30,90), all-white eye, scale interp lock, NO warp/composite/transform",
    "presentation": "pitch strip (rows yaw, cols p+60/NEW p+45/p+30) + individual proofs; NO clean sheet/manifest (parent integrates)",
    "cells": [{"id": f"{yaw} p+45", "layman": lay, "file": new,
               "neighbors": [p60, p30],
               "size": list(Image.open(ROOT + new).size),
               "sha256": hashlib.sha256(open(ROOT + new, "rb").read()).hexdigest()}
              for yaw, lay, p60, new, p30 in ROWS],
    "scale_interp": scale,
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist": {yaw: [pair[f"{yaw} p+60 vs {yaw} p+45 NEW"], pair[f"{yaw} p+45 NEW vs {yaw} p+30"]]
                            for yaw, *_ in ROWS},
    "yaw_neighbor_dist_p45": [pair["y67.5 p+45 NEW vs y78.75 p+45 NEW"],
                              pair["y78.75 p+45 NEW vs y90 p+45 NEW"]],
    "neighbor_identical": 0,
    "signed": "— Muse Cape",
    "generation_note": NOTE,
}
json.dump(audit, open(ROOT + OUT + "audit-p45-right.json", "w"), indent=1)
print(json.dumps(audit, indent=1))
