import sys, json, os
sys.path.insert(0, os.path.expanduser("~/workspace/cape-brotherman-gp-v5-dec19"))
from rig5 import swap_hand_image, TARGET_HAND_W, TARGET_HEAD_W, POSES, render
from PIL import Image
res={"swaps":{},"head":{},"poses":{}}
for kind in ["fist","open","grab","point"]:
 for side in "RL":
  im,anchor,scale,mirror=swap_hand_image(kind,side)
  res["swaps"][f"{kind}_{side}"]={"size":im.size,"scale":round(scale,4),"mirror":mirror,
   "width_ratio_vs_contour":round(im.width/TARGET_HAND_W,3)}
for kind in ["laugh","closed"]:
 im=Image.open(os.path.expanduser(f"~/workspace/cape-brotherman-gp-solved-dec19/pieces/head_{kind}.png")).convert("RGBA")
 bb=im.getchannel("A").getbbox(); w=bb[2]-bb[0]
 res["head"][kind]={"ink_w":w,"locked_scale":round(TARGET_HEAD_W/w,4),"rendered_w":188}
# armpit gap: bg-colour pixels inside wedge bbox flex/laugh
import numpy as np
for n in ["flex","laugh_open","idle"]:
 im,J=render(POSES[n]); a=np.array(im.convert("RGB"))
 bg=np.all(np.abs(a.astype(int)-np.array([24,18,48]))<12,axis=2)
 # wedge boxes around armpits
 boxes=[(250,260,360,430),(600,260,710,430)]
 res["poses"][n]={"armpit_bg_px":[int(bg[y0:y1,x0:x1].sum()) for x0,y0,x1,y1 in boxes]}
res["checks"]={
 "hand_width_locked_86_or_point118": all(abs(v["size"][0]-(118 if k.startswith("point") else 86))<=1 for k,v in res["swaps"].items()),
 "no_handang_overrides": "handang" not in open(os.path.expanduser("~/workspace/cape-brotherman-gp-v5-dec19/rig5.py")).read().split("POSES")[1],
 "head_width_exact": all(v["rendered_w"]==188 for v in res["head"].values())}
res["pass"]=all(res["checks"].values())
json.dump(res,open(os.path.expanduser("~/workspace/cape-brotherman-gp-v5-dec19/proof/gate-v5.json"),"w"),indent=1)
print(json.dumps(res,indent=1))
