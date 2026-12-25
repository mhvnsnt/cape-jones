import os, json, importlib.util, copy
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20")
OUT=os.path.expanduser("~/workspace/cape-brotherman-side-torso-clean-dec20")
spec=importlib.util.spec_from_file_location("bc",f"{ROOT}/build_clean.py")
bc=importlib.util.module_from_spec(spec); spec.loader.exec_module(bc)
bc.META=json.load(open(f"{ROOT}/pieces/meta.json"))
# install clean torso
piece=Image.open(f"{OUT}/torso-clean.png").convert("RGBA")
origin=(-19,174)  # updated by install step  # from fix script print; recomputed below from meta update step
meta=json.load(open(f"{OUT}/torso-meta.json")) if os.path.exists(f"{OUT}/torso-meta.json") else None
if meta: origin=tuple(meta["origin"])
m=bc.META["side"]["pieces"]["torso"]
m["origin"]=list(origin); m["size"]=list(piece.size)
m["pivot"]=[m["pivot_canvas"][0]-origin[0],m["pivot_canvas"][1]-origin[1]]
bc._cache[("side","torso")]=piece
def paired(pose):
 p=dict(pose)
 for a in ("upper_arm","forearm","hand"):
  if f"{a}_near" in p: p[f"{a}_far"]=p[f"{a}_near"]
 return p
poses=[("rest",{}),("arm_up",paired(bc.POSES["side_arm_up_no_stubs"])),
 ("clothesline",paired({"upper_arm_near":-90,"forearm_near":0,"_lean":6})),
 ("punch",paired({"upper_arm_near":-92,"forearm_near":-4,"_lean":5}))]
for name,pose in poses:
 im=bc.render("side",pose)
 bg=Image.new("RGBA",(600,1000),(245,245,245,255))
 crop=im.crop((450,150,1050,1150)); bg.alpha_composite(crop)
 bg.convert("RGB").save(f"{OUT}/proof/after-{name}.jpg",quality=92)
print("rendered",m)
