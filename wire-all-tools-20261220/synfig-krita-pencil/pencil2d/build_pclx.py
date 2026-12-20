#!/usr/bin/env python3
"""Build cape-jones.pclx: camera 550x750 + 11 bitmap layers (sliced pieces),
12 keyframes each with topLeft offsets (bob/cape sway/arm raise)."""
import os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from build_assets import placements, offsets
HERE = os.path.dirname(os.path.abspath(__file__))
pls = placements()
layers = ['<layer type="5" width="550" height="750" visibility="1" name="Camera Layer">'
          '<camera frame="1" m11="1" m12="0" m21="0" m22="1" dx="0" dy="0"/></layer>']
files = {}
for i, p in enumerate(pls):
    lid = i + 2
    imgs = []
    for f in range(12):
        dx, dy = offsets(f)[p["kind"]]
        src = f"{lid:03d}.{f+1:03d}.png"
        imgs.append(f'<image frame="{f+1}" src="{src}" '
                    f'topLeftX="{int(round(p["x"]+dx-275))}" topLeftY="{int(round(p["y"]+dy-375))}"/>')
        buf = os.path.join(HERE, "_tmp.png"); p["im"].save(buf)
        files[f"data/{src}"] = open(buf, "rb").read()
    layers.append(f'<layer type="1" visibility="1" name="{p["kind"]}-{p["name"]}" id="{lid}">'
                  + "".join(imgs) + "</layer>")
xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE PencilDocument>\n<document>\n'
       '<projectdata><fps value="12"/><currentFrame value="1"/></projectdata>\n<object>\n'
       + "\n".join(layers) + "\n</object>\n</document>\n")
out = os.path.join(HERE, "cape-jones.pclx")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("main.xml", xml)
    for k, v in files.items(): z.writestr(k, v)
os.remove(os.path.join(HERE, "_tmp.png"))
print("wrote", out, os.path.getsize(out), "bytes,", len(files), "frame images")
