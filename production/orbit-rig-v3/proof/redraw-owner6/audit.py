#!/usr/bin/env python3
"""Owner-rejected Dec24 redraw audit + neighbor strips: ahash16 dist to yaw/pitch
neighbors + owner-rejected old, vertical ratios monotonic between pitch neighbors,
width progression between yaw neighbors, palette/alpha. Strips: yaw- | NEW | yaw+
| p+30 | p0 per cell. — Muse Cape"""
import json, hashlib
import numpy as np
from PIL import Image, ImageDraw
ROOT = "/home/hatch/workspace/cape-jones-rig/"
CELLS = [
 dict(label="y315 p+15", n=158, new="assets/cells354-drawn/redraw-owner6/cell-y315_0_p+15-redraw-owner6.png",
      old="assets/superseded-do-not-use/owner-rejected-dec24/cell-y315_0_p+15-owner-rejected.png",
      yaw_lo=("y303.75 p+15", "assets/cells354-drawn/p15-front-left2/cell-y303_75_p+15.png"),
      yaw_hi=("y326.25 p+15", "assets/cells354-drawn/p15-front-left2/cell-y326_25_p+15.png"),
      p30=("y315 p+30", "assets/cells354-spherical/cells/cell-y315_0_p+30.png"),
      p0=("y315 p+0", "assets/cells354-spherical/cells/cell-y315_0_p+0.png"),
      strip="proof/redraw-owner6/strip-y315_p+15.png"),
 dict(label="y67.5 p+15", n=136, new="assets/cells354-drawn/redraw-owner6/cell-y67_5_p+15-redraw-owner6.png",
      old="assets/superseded-do-not-use/owner-rejected-dec24/cell-y67_5_p+15-owner-rejected.png",
      yaw_lo=("y56.25 p+15", "assets/cells354-drawn/redraw11/cell-y56_25_p+15.png"),
      yaw_hi=("y78.75 p+15 NEW", "assets/cells354-drawn/redraw-owner6/cell-y78_75_p+15-redraw-owner6.png"),
      p30=("y67.5 p+30", "assets/cells354-drawn/p30-right/cell-y67_5_p+30.png"),
      p0=("y67.5 p+0", "assets/cells354-drawn/p0-right/cell-y67_5_p+0.png"),
      strip="proof/redraw-owner6/strip-y67_5_p+15.png"),
 dict(label="y78.75 p+15", n=137, new="assets/cells354-drawn/redraw-owner6/cell-y78_75_p+15-redraw-owner6.png",
      old="assets/superseded-do-not-use/owner-rejected-dec24/cell-y78_75_p+15-owner-rejected.png",
      yaw_lo=("y67.5 p+15 NEW", "assets/cells354-drawn/redraw-owner6/cell-y67_5_p+15-redraw-owner6.png"),
      yaw_hi=("y90 p+15", "assets/cells354-drawn/p15-right/cell-y90_0_p+15.png"),
      p30=("y78.75 p+30", "assets/cells354-drawn/p30-right/cell-y78_75_p+30.png"),
      p0=("y78.75 p+0", "assets/cells354-drawn/p0-right/cell-y78_75_p+0.png"),
      strip="proof/redraw-owner6/strip-y78_75_p+15.png"),
]
def ahash(p):
    im = Image.open(ROOT + p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (40, 40, 50, 255)); bg.alpha_composite(im)
    g = bg.convert("L").resize((16, 16)); px = list(g.getdata()); avg = sum(px) / len(px)
    return "".join("1" if x > avg else "0" for x in px)
def dist(a, b): return sum(x != y for x, y in zip(a, b))
def ratios(p):
    a = np.array(Image.open(ROOT + p).convert('RGBA')).astype(int)
    ys, xs = np.where(a[:, :, 3] > 10); top, bottom = int(ys.min()), int(ys.max()); h = bottom - top + 1
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    purple = (a[:, :, 3] > 80) & (r > g + 8) & (b > g + 8) & (r < 210) & (b < 210) & (a[:, :, :3].max(axis=2) > 35)
    counts = purple.sum(axis=1); last = top; gap = 0
    for y in range(top, top + int(.35 * h)):
        if counts[y] > 15: last = y; gap = 0
        else:
            gap += 1
            if gap > 10: break
    def width_at(f):
        y = int(top + f * h); xx = np.where(a[y, :, 3] > 10)[0]
        return round(float((xx.max() - xx.min() + 1) / h), 4) if len(xx) else 0
    semi = int(((a[:, :, 3] > 20) & (a[:, :, 3] < 235)).sum())
    return {"bbox": [int(xs.min()), top, int(xs.max()), bottom], "h": h, "w": int(xs.max() - xs.min() + 1),
      "head_ratio": round((last - top + 1) / h, 4), "centroid_ratio": round(float((ys.mean() - top) / h), 4),
      "width10_ratio": width_at(.10), "width50_ratio": width_at(.50), "width90_ratio": width_at(.90),
      "semi_transparent_px": semi}
out = {"batch": "redraw-owner6 (owner-rejected Dec24, p+15 y315/y67.5/y78.75)",
       "signed": "— Muse Cape", "manifest_edited": False, "pushed": False, "cells": {}}
proc = json.load(open(ROOT + "proof/redraw-owner6/process.json"))
for c in CELLS:
    hn, ho = ahash(c["new"]), ahash(c["old"])
    refs = {k: c[k] for k in ("yaw_lo", "yaw_hi", "p30", "p0")}
    rn, ro = ratios(c["new"]), ratios(c["old"])
    rr = {k: ratios(v[1]) for k, v in refs.items()}
    mono = {}
    for k in ("head_ratio", "centroid_ratio", "width90_ratio", "width10_ratio"):
        a, b_, cc = rr["p0"][k], rn[k], rr["p30"][k]
        mono[k] = bool(min(a, cc) - 0.005 <= b_ <= max(a, cc) + 0.005)
    # strip: yaw- | NEW | yaw+ | p+30 | p0, native cells scaled once for proof only
    items = [(refs["yaw_lo"][0], refs["yaw_lo"][1]), ("NEW " + c["label"], c["new"]),
             (refs["yaw_hi"][0], refs["yaw_hi"][1]), (refs["p30"][0], refs["p30"][1]),
             (refs["p0"][0], refs["p0"][1])]
    W, H = 400, 640
    canvas = Image.new("RGB", (W * 5, H), (40, 40, 50)); d = ImageDraw.Draw(canvas)
    for i, (lab, f) in enumerate(items):
        im = Image.open(ROOT + f).convert("RGBA"); im.thumbnail((380, 600))
        canvas.paste(im, (i * W + (W - im.width) // 2, 34), im)
        d.text((i * W + 10, 8), lab, fill=(255, 255, 0) if i == 1 else (255, 255, 255))
        if i == 1: d.rectangle([i * W + 2, 2, (i + 1) * W - 3, H - 3], outline=(255, 255, 0), width=3)
    canvas.save(ROOT + c["strip"])
    json.dump({"sources": [f for _, f in items], "resamples": 0, "signed": "— Muse Cape",
               "method": "neighbor strip proof only (yaw- | NEW | yaw+ | p+30 | p0), never an input"},
              open(ROOT + c["strip"] + ".gate.json", "w"), indent=1)
    out["cells"][c["label"]] = {
      "manifest_n": c["n"], "file": c["new"], "strip": c["strip"],
      "old_archived": c["old"],
      "neighbors": {k: {"label": v[0], "file": v[1]} for k, v in refs.items()},
      "ahash16_dist": {**{"to_" + refs[k][0]: dist(hn, ahash(refs[k][1])) for k in refs},
                       "to_old_owner_rejected": dist(hn, ho),
                       "old_to_p+30": dist(ho, ahash(refs["p30"][1])),
                       "old_to_p0": dist(ho, ahash(refs["p0"][1])),
                       "p0_to_p+30": dist(ahash(refs["p0"][1]), ahash(refs["p30"][1]))},
      "ratios": {"new": rn, **{refs[k][0]: rr[k] for k in refs}, "old": ro},
      "monotonic_between_pitch_neighbors": mono,
      "width_between_yaw_neighbors": bool(min(rr["yaw_lo"]["w"], rr["yaw_hi"]["w"]) - 15 <= rn["w"] <= max(rr["yaw_lo"]["w"], rr["yaw_hi"]["w"]) + 15),
      "process": proc[c["label"]],
      "sha256": hashlib.sha256(open(ROOT + c["new"], "rb").read()).hexdigest(),
      "old_sha256": hashlib.sha256(open(ROOT + c["old"], "rb").read()).hexdigest()}
    print(c["label"], out["cells"][c["label"]]["ahash16_dist"],
          "head p0/new/p30", rr["p0"]["head_ratio"], rn["head_ratio"], rr["p30"]["head_ratio"],
          "cent", rr["p0"]["centroid_ratio"], rn["centroid_ratio"], rr["p30"]["centroid_ratio"],
          "w yaw-/new/yaw+", rr["yaw_lo"]["w"], rn["w"], rr["yaw_hi"]["w"], "mono", mono)
json.dump(out, open(ROOT + "proof/redraw-owner6/audit.json", "w"), indent=1)
print("signed — Muse Cape")
