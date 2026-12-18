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
    os.makedirs(OUT, exist_ok=True)
    rig = {"canvas": [T.CW, T.CH], "axis": T.AXIS, "feet": T.FEET, "head_h": T.HH,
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
        rig["heads"][name] = {"file": fn, "w": im.width, "h": im.height, "faces": faces, "eyes": eyes}
    with open(os.path.join(OUT, "rig.json"), "w") as f:
        json.dump(rig, f, indent=1)
    print("exported", OUT)


if __name__ == "__main__":
    main()
