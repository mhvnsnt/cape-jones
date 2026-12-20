#!/usr/bin/env python3
"""Build cape-jones.sif: 11 import layers (sliced pieces), animated tl/br waypoints.
Canvas 550x750, view-box -275 375 275 -375 (1 unit = 1 px, y up), 12 fps, 1 s loop.
Layer order in file is top-first, so placements reversed.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from build_assets import placements, offsets
HERE = os.path.dirname(os.path.abspath(__file__))

def vec(x, y): return f"<vector><x>{x:.3f}</x><y>{y:.3f}</y></vector>"
def anim(points):  # [(time_s, x, y)]
    w = "".join(f'<waypoint time="{t}s" before="linear" after="linear">{vec(x,y)}</waypoint>' for t,x,y in points)
    return f'<animated type="vector">{w}</animated>'

pls = placements()
times = [0, 0.25, 0.5, 0.75, 1.0]
layers = []
for p in pls:
    if p["kind"] in ("arm_left", "arm_right"):
        fn = f"assets/{p['kind']}.png"
    else:
        fn = f"../../../sliced/{p['name']}"
    tl_pts, br_pts = [], []
    for t in times:
        f = int(round(t * 12)) % 12
        dx, dy = offsets(f)[p["kind"]]
        x, y = p["x"] + dx, p["y"] + dy
        tl_pts.append((t, x - 275, 375 - y))
        br_pts.append((t, x + p["w"] - 275, 375 - (y + p["h"])))
    layers.append(f'''  <layer type="import" active="true" version="0.1" desc="{p['kind']}-{p['name']}">
    <param name="z_depth"><real value="0.0"/></param>
    <param name="amount"><real value="1.0"/></param>
    <param name="blend_method"><integer value="0"/></param>
    <param name="tl">{anim(tl_pts)}</param>
    <param name="br">{anim(br_pts)}</param>
    <param name="c"><integer value="0"/></param>
    <param name="filename"><string>{fn}</string></param>
  </layer>''')
# solid grey background, bottom (first in file)
layers.insert(0, '''  <layer type="solid_color" active="true" version="0.1" desc="bg">
    <param name="z_depth"><real value="0.0"/></param>
    <param name="amount"><real value="1.0"/></param>
    <param name="blend_method"><integer value="0"/></param>
    <param name="color"><color><r>0.5</r><g>0.5</g><b>0.5</b><a>1.0</a></color></param>
    <param name="point1"><vector><x>-275</x><y>375</y></vector></param>
    <param name="point2"><vector><x>275</x><y>-375</y></vector></param>
    <param name="expand"><real value="0.0"/></param>
    <param name="antialias"><bool value="true"/></param>
    <param name="feather"><real value="0.0"/></param>
  </layer>''')
sif = f'''<?xml version="1.0" encoding="UTF-8"?>
<canvas version="1.2" width="550" height="750" xres="2834.645752" yres="2834.645752" view-box="-275 375 275 -375" antialias="1" fps="12" begin-time="0f" end-time="11f" bgcolor="0.5 0.5 0.5 1">
  <name>Cape Jones movement test 20261220</name>
{chr(10).join(layers)}
</canvas>
'''
open(os.path.join(HERE, "cape-jones.sif"), "w").write(sif)
print("wrote cape-jones.sif", len(sif), "bytes, layers", len(layers))
