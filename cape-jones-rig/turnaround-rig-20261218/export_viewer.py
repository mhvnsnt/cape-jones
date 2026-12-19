#!/usr/bin/env python3
"""Export the turnaround rig to viewer/ : one body drawing per angle, one
head drawing per angle with its eye-white masks, and rig.json. viewer/
index.html is the clickable controller (body turn, head turn, eye scroller,
blink, eyes white/pupils), the same controls as turnaround_rig.render().

Usage: python3 export_viewer.py
"""
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage

import turnaround_rig as T

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "viewer")


def main():
    import glob
    for f in glob.glob(os.path.join(OUT, "*.png")) + glob.glob(os.path.join(OUT, "*", "*.png")):
        os.remove(f)
    for name in ("A", "B"):
        T.use_set(name)
        export_set(os.path.join(OUT, name))
    T.use_set("A")


MOUTHS = ["closed", "halfsmile", "A", "E", "O", "TH"]


def _cran(im):
    return round(T._cranium_x(im), 2)


def export_set(OUT):
    os.makedirs(OUT, exist_ok=True)
    rig = {"set": T.RIG_SET, "canvas": [T.CW, T.CH], "axis": T.AXIS, "feet": T.FEET, "head_h": T.HH,
           "slots": T.SLOTS, "bodies": {}, "heads": {}}
    for s in T.SLOTS:
        v = T.view(s)
        bb = v["body"].getchannel("A").getbbox()
        crop = v["body"].crop(bb)
        fn = "body_%03d.png" % s
        crop.save(os.path.join(OUT, fn), optimize=True)
        rig["bodies"][str(s)] = {"file": fn, "x": bb[0], "y": bb[1],
                                 "head": [round(v["head"][0], 2), round(v["head"][1], 2)]}
    for name, (path, faces) in T.HEADS.items():
        im = T.load(path)
        fit = T.HEAD_FIT.get(name) if name not in T.HEADS_A else None
        if fit:   # neckless head: export it at rig size with its neck carried down
            hh = T.HH * T.head_scale(name)
            im = T._fit_head(im.resize((round(im.width * hh / im.height), round(hh)), Image.LANCZOS), fit, hh)
        fn = "head_%s.png" % name
        im.save(os.path.join(OUT, fn), optimize=True)
        eyes = []
        for i, e in enumerate(T.eye_set(name)):
            mf = "eye_%s_%d.png" % (name, i)
            lf = "lid_%s_%d.png" % (name, i)
            for fn_, mask in ((mf, e["mask"]),
                              (lf, ndimage.binary_dilation(e["mask"], iterations=1))):
                m = np.zeros(im.size[::-1] + (4,), np.uint8)
                m[mask] = (255, 255, 255, 255)
                Image.fromarray(m).save(os.path.join(OUT, fn_), optimize=True)
            eyes.append({"mask": mf, "lid": lf, "cx": round(float(e["cx"]), 2), "cy": round(float(e["cy"]), 2),
                         "w": int(e["x1"] - e["x0"] + 1), "h": int(e["y1"] - e["y0"] + 1),
                         "y0": int(e["y0"]), "y1": int(e["y1"]), "cowl": list(e["cowl"])})
        rig["heads"][name] = {"file": fn, "w": im.width, "h": im.height, "faces": faces, "eyes": eyes,
                              "scale": round(T.head_scale(name), 4), "cran": _cran(im)}
        if fit:
            rig["heads"][name]["fit"] = fit
        # round 4: the drawn mouth set on every head that shows a mouth
        # (front, 3/4, profile): one drawing per shape, eyes left to the viewer
        if name in ("F", "Q", "S") and (name == "F" or T.mouth_spot(name)):
            rig["heads"][name]["mouths"] = {}
            for m in MOUTHS:
                mf = "mouth_%s_%s.png" % (name, m)
                T.dress_head(name, eyes="white", mouth=m).save(os.path.join(OUT, mf), optimize=True)
                rig["heads"][name]["mouths"][m] = mf
        if name in T.HEADS_A and T.HEADS_A[name][0] != path:
            # set B's own drawing keeps round 1's head turn: skull on set A's skull
            ia = T.load(T.HEADS_A[name][0])
            rig["heads"][name]["align"] = {"w": ia.width, "h": ia.height, "cran": _cran(ia),
                                           "faces": T.HEADS_A[name][1]}
    with open(os.path.join(OUT, "rig.json"), "w") as f:
        json.dump(rig, f, indent=1)
    print("exported", OUT)


if __name__ == "__main__":
    main()
