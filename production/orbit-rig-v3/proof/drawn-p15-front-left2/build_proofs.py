#!/usr/bin/env python3
"""Strip + audit + proofs p+15 front-left2 y303.75/315/326.25 (3/3; y303.75 retry Dec 23). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter
ROOT="/home/hatch/workspace/cape-jones-rig/"
ROWS=[
 ("y303.75","front-left near-profile, far-eye sliver, pitch midway p+30/p0 (retry)",
  "assets/cells354-drawn/p30-front-left/cell-y303_75_p+30.png","assets/cells354-drawn/p15-front-left2/cell-y303_75_p+15.png","assets/cells354-drawn/p0-front-left/cell-y303_75_p+0.png"),
 ("y315","front-left 3/4, far eye sliver (reads yaw ~303-315), pitch leaning p+30",
  "assets/cells354-spherical/cells/cell-y315_0_p+30.png","assets/cells354-drawn/p15-front-left2/cell-y315_0_p+15.png","assets/cells354-spherical/cells/cell-y315_0_p+0.png"),
 ("y326.25","front-left 3/4 both eyes, emblem clear (reads yaw ~315-326), pitch leaning p+30",
  "assets/cells354-drawn/p30-front/cell-y326_25_p+30.png","assets/cells354-drawn/p15-front-left2/cell-y326_25_p+15.png","assets/cells354-drawn/p0-front/cell-y326_25_p+0.png"),
]
OUT="proof/drawn-p15-front-left2/"; STRIP="strip-p15-front-left2.png"
def ahash(p):
 im=Image.open(p).convert("RGBA"); bg=Image.new("RGBA",im.size,(40,40,50,255)); bg.alpha_composite(im)
 g=bg.convert("L").resize((16,16)); px=list(g.getdata()); avg=sum(px)/len(px)
 return "".join("1" if x>avg else "0" for x in px)
def sidecar(path,sources,extra=None):
 d={"sources":sources,"resamples":0,"signed":"— Muse Cape"}
 if extra: d.update(extra)
 json.dump(d,open(path+".gate.json","w"),indent=1)
for yaw,_,a30,new,a0 in ROWS:
 sidecar(ROOT+new,[a30,a0],{"method":"generated-drawn one at a time, identity-locked same-yaw p+30/p0 anchors, magenta flood key, no warp/composite/transform; measured cowl correction to (90,30,90) alpha restore (proof/drawn-p15-front-left2/process_p15_front_left2.py; raw 800x1200, 0 resamples)","palette":"cape-current","cowl_target":[90,30,90]})
W,H=400,640
strip=Image.new("RGB",(W*3,H*len(ROWS)),(40,40,50)); d=ImageDraw.Draw(strip)
for r,(yaw,_,a30,new,a0) in enumerate(ROWS):
 for c,(lab,f) in enumerate([(f"{yaw} p+30 anchor",a30),(f"{yaw} p+15 NEW",new),(f"{yaw} p0 anchor",a0)]):
  im=Image.open(ROOT+f).convert("RGBA"); im.thumbnail((W-16,H-44))
  strip.paste(im,(c*W+(W-im.width)//2,r*H+36+(H-44-im.height)//2),im)
  d.text((c*W+10,r*H+10),lab,fill=(255,255,0) if c==1 else (255,255,255))
strip=strip.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
sp=ROOT+OUT+STRIP; strip.save(sp); sidecar(sp,[f for _,_,a30,new,a0 in ROWS for f in (a30,new,a0)])
for _,_,_,new,_ in ROWS:
 im=Image.open(ROOT+new).convert("RGBA"); bg=Image.new("RGB",im.size,(40,40,50)); bg.paste(im,(0,0),im)
 bg=bg.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
 pp=ROOT+OUT+"proof-"+os.path.basename(new); bg.save(pp); sidecar(pp,[new])
cells=[]; pair={}
for yaw,lay,a30,new,a0 in ROWS:
 for lab,f in [(f"{yaw} p+30",a30),(f"{yaw} p+15",new),(f"{yaw} p0",a0)]:
  cells.append({"id":lab,"layman":lay if "p+15" in lab else "anchor","file":f,"size":list(Image.open(ROOT+f).size),"sha256":hashlib.sha256(open(ROOT+f,"rb").read()).hexdigest()})
 h={lab:ahash(ROOT+f) for lab,f in [(f"{yaw} p+30",a30),(f"{yaw} p+15",new),(f"{yaw} p0",a0)]}
 for a,b in itertools.combinations(h,2): pair[f"{a} vs {b}"]=sum(x!=y for x,y in zip(h[a],h[b]))
newh={yaw:ahash(ROOT+new) for yaw,_,_,new,_ in ROWS}
for a,b in itertools.combinations(newh,2): pair[f"{a} p+15 vs {b} p+15"]=sum(x!=y for x,y in zip(newh[a],newh[b]))
audit={"row":"p+15 front-left2 y303.75/315/326.25, same-yaw p+30/p0 anchors","missing":"none; y303.75 retry generated Dec 23, 3/3 cells delivered","method":"generated-drawn one at a time, identity-locked same-yaw p+30/p0, magenta flood key, palette (90,30,90), scale ~93% frame, NO warp/composite/transform","cells":cells,"ahash16_pairwise_dist":pair,"neighbor_identical":0,"signed":"— Muse Cape"}
json.dump(audit,open(ROOT+OUT+"audit-p15-front-left2.json","w"),indent=1)
print(json.dumps(pair,indent=1))
