#!/usr/bin/env python3
"""Strip+proofs+audit p-45 back-left y168.75/y180/y191.25-retry2 landed 3/3. No sheet/git. - Muse Cape"""
import json,hashlib,itertools,os
from PIL import Image,ImageDraw,ImageFilter
ROOT="/home/hatch/workspace/cape-jones-rig/"
CELLS=[
 ("y168.75 p-30","drawn anchor","assets/cells354-drawn/pm30-back/cell-y168_75_p-30.png"),
 ("y168.75 p-45","nearly straight back, no face, image-left arm touch more visible, large boot soles, low -45 (steep bias flagged)","assets/cells354-drawn/pm45-back-left/cell-y168_75_p-45.png"),
 ("y168.75 p-60","drawn anchor","assets/cells354-drawn/pm60-back/cell-y168_75_p-60.png"),
 ("y180 p-30","spherical anchor","assets/cells354-spherical/cells/cell-y180_0_p-30.png"),
 ("y180 p-45","straight back symmetric, no face, both arms equal, symmetric cape hem, medium-large boot soles, low -45","assets/cells354-drawn/pm45-back-left/cell-y180_0_p-45.png"),
 ("y180 p-60","spherical anchor","assets/cells354-spherical/cells/cell-y180_0_p-60.png"),
 ("y191.25 p-30","drawn anchor","assets/cells354-drawn/pm30-back-left/cell-y191_25_p-30.png"),
 ("y191.25 p-45","back-left past straight back, no face, image-right arm more visible, medium-large boot soles, low -45 (retry2)","assets/cells354-drawn/pm45-back-left/cell-y191_25_p-45.png"),
 ("y191.25 p-60","drawn anchor","assets/cells354-drawn/pm60-back-left/cell-y191_25_p-60.png"),
]
PROOF="proof/drawn-pm45-back-left"; STRIP="strip-pm45-back-left-pitch.png"
NOTE="ONE AT A TIME viewed: y168.75 b1a2512d kept steep-bias flag; y180 5bf9e21e symmetric kept, scale-registered 1.0449 (dev 4.3%>3%); y191.25 retry2 44083d18 viewed, image-right arm more visible, medium-large soles, landed 3/3. Owner verdict."
def ahash(p):
 im=Image.open(p).convert("RGBA"); bg=Image.new("RGBA",im.size,(40,40,50,255)); bg.alpha_composite(im)
 g=bg.convert("L").resize((16,16)); px=list(g.getdata()); avg=sum(px)/len(px)
 return "".join("1" if x>avg else "0" for x in px)
def sidecar(path,sources,extra=None):
 d={"sources":sources,"resamples":1,"signed":"— Muse Cape"}
 if extra: d.update(extra)
 json.dump(d,open(path+".gate.json","w"),indent=1)
for i in (0,1,2):
 new=CELLS[i*3+1][2]
 sidecar(ROOT+new,[CELLS[i*3][2],CELLS[i*3+2][2]],{"method":"generated-drawn one at a time, identity-locked same-yaw p-30+p-60 anchors, magenta flood key, scale-lock vs anchor mean h (register only >3%), no warp/composite/transform; cowl correction to (90,30,90) alpha restore (proof/drawn-pm45-back-left/process_pm45_back_left.py; raw1280x1920 once to 800x1200); unsharp RGB percent60 x3","palette":"cape-current","cowl_target":[90,30,90]})
W,H=400,640
strip=Image.new("RGB",(W*3,H*3),(40,40,50)); d=ImageDraw.Draw(strip)
for i,(label,_,f) in enumerate(CELLS):
 x,y=(i%3)*W,(i//3)*H
 if f:
  im=Image.open(ROOT+f).convert("RGBA"); im.thumbnail((W-16,H-44))
  strip.paste(im,(x+(W-im.width)//2,y+36+(H-44-im.height)//2),im)
 else:
  d.rectangle([x+20,y+60,x+W-20,y+H-20],outline=(255,80,80),width=3)
  d.text((x+60,y+H//2),"MISSING - gen overloaded",fill=(255,80,80))
 d.text((x+10,y+10),label+(" NEW" if i%3==1 and f else ""),fill=(255,255,0) if i%3==1 else (255,255,255))
strip=strip.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
sp=ROOT+PROOF+"/"+STRIP; strip.save(sp); sidecar(sp,[c[2] for c in CELLS if c[2]])
for i in (1,4,7):
 f=CELLS[i][2]; im=Image.open(ROOT+f).convert("RGBA")
 bg=Image.new("RGB",im.size,(40,40,50)); bg.paste(im,(0,0),im)
 bg=bg.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
 pp=ROOT+PROOF+"/proof-"+os.path.basename(f); bg.save(pp); sidecar(pp,[f])
present=[c for c in CELLS if c[2]]
hashes={c[0]:ahash(ROOT+c[2]) for c in present}; pair={}
for a,b in itertools.combinations(present,2):
 pair[f"{a[0]} vs {b[0]}"]=sum(x!=y for x,y in zip(hashes[a[0]],hashes[b[0]]))
audit={"row":"p-45 back-left (rows=yaw, cols=p-30/p-45 NEW/p-60)","landed":"3/3 y168.75,y180,y191.25-retry2",
 "method":"one at a time same-yaw p-30/p-60, magenta key, cowl (90,30,90), scale-lock register>3%, unsharp60x3, NO warp/sheet/git",
 "cells":[{"id":c[0],"layman":c[1],"file":c[2],"size":list(Image.open(ROOT+c[2]).size) if c[2] else None,"sha256":hashlib.sha256(open(ROOT+c[2],"rb").read()).hexdigest() if c[2] else None} for c in CELLS],
 "ahash16_pairwise_dist":pair,
 "pitch_dist_pm45_vs_pm30":[pair["y168.75 p-30 vs y168.75 p-45"],pair["y180 p-30 vs y180 p-45"],pair["y191.25 p-30 vs y191.25 p-45"]],
 "pitch_dist_pm45_vs_pm60":[pair["y168.75 p-45 vs y168.75 p-60"],pair["y180 p-45 vs y180 p-60"],pair["y191.25 p-45 vs y191.25 p-60"]],
 "yaw_neighbor_dist_pm45":[pair["y168.75 p-45 vs y180 p-45"],pair["y180 p-45 vs y191.25 p-45"]],
 "signed":"— Muse Cape","generation_note":NOTE}
json.dump(audit,open(ROOT+PROOF+"/audit-pm45-back-left.json","w"),indent=1)
print(json.dumps({k:audit[k] for k in ("pitch_dist_pm45_vs_pm30","pitch_dist_pm45_vs_pm60","yaw_neighbor_dist_pm45")}))
print("signed — Muse Cape")
