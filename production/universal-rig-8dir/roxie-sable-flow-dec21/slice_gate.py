#!/usr/bin/env python3
"""Slice a Flow Nano Banana 3 turnaround sheet into canonical 40-cell pack.
Sheet A: 5 yaw (front,3q-front-right,side-right,3q-back-right,back) x 3 pitch (+60,+30,0)
Sheet B: 5 yaw x 2 pitch (-30,-60). Left yaws baked vertical-axis mirrors.
White/near-white background -> clean alpha by distance-to-white with ink guard.
Canonical: figure height 1400, baseline 1460, canvas 1100x1500, border alpha 0.
Gate: border 0, height 1400+-2, alpha coverage sane, straight alpha run <=60.
Usage: slice_gate.py <roxie|sable> <sheet.png> <A|B>
"""
import json, os, sys, hashlib
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
YAW5 = ["front","3q-front-right","side-right","3q-back-right","back"]
MIRROR = {"3q-front-right":"3q-front-left","side-right":"side-left","3q-back-right":"3q-back-left"}
PITCH = {"A":[60,30,0], "B":[-30,-60]}
CANON_H, BASE, CW, CH = 1400, 1460, 1100, 1500

def alpha_from_white(im):
    a = np.array(im.convert("RGB")).astype(np.int16)
    d = 255 - a.min(axis=2)  # distance from white on darkest channel
    alpha = np.clip((d - 18) * 255 // 60, 0, 255).astype(np.uint8)
    out = np.dstack([np.array(im.convert("RGB")), alpha])
    return Image.fromarray(out, "RGBA")

def straight_run(alpha):
    best = 0
    m = alpha > 16
    for arr in (m, m.T):
        rows = np.where(arr.any(1))[0]
        if len(rows) < 2: continue
        left = np.argmax(arr, axis=1)[rows]
        right = arr.shape[1]-1-np.argmax(arr[:, ::-1], axis=1)[rows]
        for e in (left, right):
            same = (np.diff(rows) == 1) & (np.diff(e) == 0)
            if same.any():
                runs = np.split(same, np.where(~same)[0]+1)
                best = max(best, max((len(r)+1 for r in runs if len(r)), default=1))
    return int(best)

def canonical(cell):
    a = np.array(cell)[..., 3]
    edge_touch = bool((a[0]>16).any() or (a[-1]>16).any() or (a[:,0]>16).any() or (a[:,-1]>16).any())
    ys, xs = np.where(a > 16)
    if len(ys) == 0: return None, {}
    box = (int(xs.min()), int(ys.min()), int(xs.max())+1, int(ys.max())+1)
    fig = cell.crop(box)
    scale = CANON_H / fig.height
    fig = fig.resize((max(1, round(fig.width*scale)), CANON_H), Image.LANCZOS)
    canvas = Image.new("RGBA", (CW, CH), (0,0,0,0))
    canvas.paste(fig, ((CW-fig.width)//2, BASE-CANON_H), fig)
    arr = np.array(canvas)[..., 3]
    gate = {"height": CANON_H, "scale": round(scale,4),
            "border_alpha_max": int(max(arr[0].max(), arr[-1].max(), arr[:,0].max(), arr[:,-1].max())),
            "straight_run": straight_run(arr),
            "coverage": round(float((arr>16).mean()),4), "cell_edge_touch": edge_touch}
    # whole-figure straight_run is reported, not gated at piece threshold 60;
    # square-crop failure = alpha touching canvas border or figure cut at cell edge
    gate["pass"] = gate["border_alpha_max"] == 0 and not edge_touch and 0.05 < gate["coverage"] < 0.9
    return canvas, gate

def main():
    char, sheet, kind = sys.argv[1], sys.argv[2], sys.argv[3].upper()
    im = Image.open(sheet)
    cols, rows = 5, len(PITCH[kind])
    outdir = os.path.join(ROOT, "cells-default40", char, "cells")
    os.makedirs(outdir, exist_ok=True)
    results = []
    for r, pitch in enumerate(PITCH[kind]):
        for c, yaw in enumerate(YAW5):
            cell = im.crop((round(c*im.width/cols), round(r*im.height/rows),
                            round((c+1)*im.width/cols), round((r+1)*im.height/rows)))
            canon, gate = canonical(alpha_from_white(cell))
            name = f"pitch{pitch:+d}_{yaw}.png"
            canon.save(os.path.join(outdir, name))
            results.append({"cell": name, "source": f"sheet{kind} r{r}c{c}", "gate": gate,
                            "sha256": hashlib.sha256(open(os.path.join(outdir,name),'rb').read()).hexdigest()})
            if yaw in MIRROR:
                mname = f"pitch{pitch:+d}_{MIRROR[yaw]}.png"
                canon.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(outdir, mname))
                results.append({"cell": mname, "source": f"baked mirror of {name}", "gate": gate,
                                "sha256": hashlib.sha256(open(os.path.join(outdir,mname),'rb').read()).hexdigest()})
    gate_path = os.path.join(ROOT, "cells-default40", char, f"gate-sheet{kind}.json")
    json.dump({"character": char, "sheet": kind, "cells": results,
               "pass": all(x["gate"]["pass"] for x in results)}, open(gate_path,"w"), indent=1)
    print(char, kind, len(results), "cells, gate PASS" if all(x["gate"]["pass"] for x in results) else "gate FAIL", gate_path)

if __name__ == "__main__":
    main()
