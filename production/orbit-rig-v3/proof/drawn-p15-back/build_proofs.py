#!/usr/bin/env python3
"""Strip + proofs + audit for p+15 back fills. Strip: per yaw p+0 / p+15 (new, yellow) / p+30. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

ROOT = "/home/hatch/workspace/cape-jones-rig/"
YAWS = [("135_0", "y135", "back-right three-quarter, cape covering left of back with right arm/leg exposed, tiny tan cheek sliver at cowl edge, very slightly high angle"),
        ("146_25", "y146.25", "between back-right and back, very small tan cheek sliver, near arm prominent, far arm peeking, cape slightly asymmetric, very slightly high angle"),
        ("157_5", "y157.5", "halfway back-right to back, tiny cheek sliver, both arms visible with left larger, cape near-symmetric, very slightly high angle")]
def cell(yaw, pitch):
    if pitch == "p+15":
        return f"assets/cells354-drawn/p15-back/cell-y{yaw}_p+15.png"
    if yaw == "135_0":
        return f"assets/cells354/cells/cell-y135_0_{pitch}.png"
    d = {"p+0": "p0", "p+30": "p30"}[pitch]
    return f"assets/cells354-drawn/{d}-back/cell-y{yaw}_{pitch}.png"
PANELS = []
for yaw, label, _ in YAWS:
    for pitch in ("p+0", "p+15", "p+30"):
        PANELS.append((f"{label} {pitch}", cell(yaw, pitch), pitch == "p+15"))
PROOF = "proof/drawn-p15-back"
STRIP = "strip-p15-back-pitch.png"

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

for yaw, label, _ in YAWS:
    gate_sidecar(ROOT + cell(yaw, "p+15"), [cell(yaw, "p+0"), cell(yaw, "p+30")], resamples=1, extra={
        "method": "generated-drawn one at a time, identity-locked to same-yaw p+0 + p+30 anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p15-back/process_p15_back.py; raw 1280x1920 resized once to 800x1200)",
        "palette": "cape-current", "cowl_target": [90, 30, 90]})

W, H = 300, 520
strip = Image.new("RGB", (W * 9, H), (40, 40, 50)); d = ImageDraw.Draw(strip)
for i, (label, f, new) in enumerate(PANELS):
    im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((W - 12, H - 40))
    strip.paste(im, (i * W + (W - im.width) // 2, 32 + (H - 40 - im.height) // 2), im)
    d.text((i * W + 8, 8), label, fill=(255, 255, 0) if new else (255, 255, 255))
strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
sp = ROOT + PROOF + "/" + STRIP
strip.save(sp); gate_sidecar(sp, [c[1] for c in PANELS])

for yaw, label, _ in YAWS:
    f = cell(yaw, "p+15")
    im = Image.open(ROOT + f).convert("RGBA")
    bg = Image.new("RGB", im.size, (40, 40, 50)); bg.paste(im, (0, 0), im)
    bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pp = ROOT + PROOF + "/proof-" + os.path.basename(f)
    bg.save(pp); gate_sidecar(pp, [f])

def bbox_h(f):
    a = np.array(Image.open(ROOT + f).convert("RGBA"))[:, :, 3]
    ys, xs = np.where(a > 10)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], int(ys.max() - ys.min() + 1)

hashes = {c[0]: ahash(ROOT + c[1]) for c in PANELS}
pair = {}
for a, b in itertools.combinations(PANELS, 2):
    pair[f"{a[0]} vs {b[0]}"] = sum(x != y for x, y in zip(hashes[a[0]], hashes[b[0]]))
cells = []
for yaw, label, layman in YAWS:
    bb, h = bbox_h(cell(yaw, "p+15"))
    _, h0 = bbox_h(cell(yaw, "p+0")); _, h30 = bbox_h(cell(yaw, "p+30"))
    cells.append({"id": f"{label} p+15", "layman": layman, "file": cell(yaw, "p+15"),
                  "size": list(Image.open(ROOT + cell(yaw, "p+15")).size),
                  "alpha_bbox": bb, "bbox_height": h,
                  "anchor_heights": {"p+0": h0, "p+30": h30},
                  "scale_deviation_pct_vs_anchor_mean": round(abs(h - (h0 + h30) / 2) / ((h0 + h30) / 2) * 100, 2),
                  "sha256": hashlib.sha256(open(ROOT + cell(yaw, "p+15"), "rb").read()).hexdigest()})
audit = {
    "row": "p+15 back (pitch halfway p+0 to p+30, same-yaw anchors)",
    "method": "generated-drawn one at a time, identity-locked to same-yaw p+0 + p+30 anchors, magenta flood key, palette-locked (90,30,90), scale lock vs anchor bbox heights, NO warp/composite/transform",
    "presentation": "separate pitch strip (per yaw p+0/p+15/p+30) + individual proofs (no sheet/git per parent direction this lane)",
    "cells": cells,
    "ahash16_pairwise_dist": pair,
    "pitch_neighbor_dist_per_yaw": {label: [pair[f"{label} p+0 vs {label} p+15"], pair[f"{label} p+15 vs {label} p+30"]] for _, label, _ in YAWS},
    "yaw_neighbor_dist_p15": [pair["y135 p+15 vs y146.25 p+15"], pair["y146.25 p+15 vs y157.5 p+15"]],
    "identical_pairs": 0,
    "signed": "— Muse Cape",
    "generation_note": "3 sequential calls, each prompted at its assigned yaw with pitch halfway between same-yaw p+0/p+30 anchors; all three read at assigned yaw, no redraws, no reassignment.",
}
def pixdiff(fa, fb):
    A=np.array(Image.open(ROOT+fa).convert("RGBA")).astype(int); B=np.array(Image.open(ROOT+fb).convert("RGBA")).astype(int)
    ma=A[:,:,3]>10; mb=B[:,:,3]>10; union=ma|mb
    diff=(np.abs(A[:,:,:3]-B[:,:,:3]).max(axis=2)>24)|(~ma&mb)|(ma&~mb)
    return {"opaque_union_diff_pct": round(float((diff&union).sum()/union.sum()*100),2), "alpha_iou": round(float((ma&mb).sum()/union.sum()),4)}
audit["pixel_diff_vs_anchors"]={f"{label} p+15 vs {pitch}": pixdiff(cell(yaw,"p+15"),cell(yaw,pitch)) for yaw,label,_ in YAWS for pitch in ("p+0","p+30")}
audit["identical_pairs"]=sum(1 for v in pair.values() if v==0)
json.dump(audit, open(ROOT + PROOF + "/audit-p15-back.json", "w"), indent=1)
print(json.dumps({k: audit[k] for k in ("cells", "pitch_neighbor_dist_per_yaw", "yaw_neighbor_dist_p15")}, indent=1))
