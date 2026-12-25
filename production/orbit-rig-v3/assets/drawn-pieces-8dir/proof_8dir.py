#!/usr/bin/env python3
"""Verdict sheets (individual), occluded-completion verification, in-between rig spots.
— Muse Cape (complete rig lane A)"""
import json, os, math
import numpy as np
from PIL import Image, ImageDraw
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT=os.path.join(ROOT,"assets/drawn-pieces-8dir"); PROOF=os.path.join(ROOT,"proof/drawn-pieces-8dir")
REF={"front":"cape-jones-front","3qR":"cape-jones-3q-front-right","sideR":"cape-jones-side-right",
 "3qBR":"cape-jones-3q-back-right","back":"cape-jones-back","3qBL":"cape-jones-3q-back-left",
 "sideL":"cape-jones-side-left","3qFL":"cape-jones-3q-front-left"}
DIRS=["front","3qR","sideR","3qBR","back","3qBL","sideL","3qFL"]

def sheet(d):
    if d=="front":
        files=[(f[:-4],os.path.join(ROOT,"assets/pieces-front",f)) for f in sorted(os.listdir(os.path.join(ROOT,"assets/pieces-front"))) if f.endswith(".png")]
        asm=os.path.join(PROOF,"assembled-front-existing-rig.png")
    else:
        files=[(f[:-4],os.path.join(OUT,d,f)) for f in sorted(os.listdir(os.path.join(OUT,d))) if f.endswith(".png")]
        asm=os.path.join(PROOF,f"assembled-{d}.png")
    cols=5; rows=math.ceil(len(files)/cols); cw,ch=300,340
    s=Image.new("RGB",(cols*cw+620,rows*ch+50),(45,40,80)); dr=ImageDraw.Draw(s)
    dr.text((10,12),f"{d} drawn pieces (clean alpha) + assembled vs reference",fill=(255,255,0))
    for i,(name,p) in enumerate(files):
        im=Image.open(p).convert("RGBA"); im.thumbnail((cw-16,ch-36))
        x,y=(i%cols)*cw+8,(i//cols)*ch+44; s.paste(im,(x,y),im); dr.text((x,y-16),name,fill=(255,255,255))
    ref=Image.open(os.path.join(ROOT,"assets/directions",REF[d]+".png")).convert("RGBA"); ref.thumbnail((300,rows*ch))
    a=Image.open(asm).convert("RGBA"); a.thumbnail((300,rows*ch))
    s.paste(ref,(cols*cw+8,44),ref); s.paste(a,(cols*cw+316,44),a)
    dr.text((cols*cw+8,28),"reference",fill=(255,255,0)); dr.text((cols*cw+316,28),"assembled",fill=(255,255,0))
    s.save(os.path.join(PROOF,f"verdict-{d}.jpg"),quality=90)

for d in DIRS: sheet(d)

# occluded completion: rotate limb pieces on top pivot; no straight partition edge,
# alpha must not touch piece bbox sides along a long straight run
occ={}
for d in DIRS[1:]:
    occ[d]={}
    for name in ["arm_near","arm_far","leg_near","leg_far","cape","torso","pelvis"]:
        p=os.path.join(OUT,d,name+".png")
        if not os.path.exists(p): occ[d][name]="missing"; continue
        im=Image.open(p).convert("RGBA"); a=np.asarray(im)[...,3]>128
        edge=max(a[0].mean(),a[-1].mean(),a[:,0].mean(),a[:,-1].mean())
        occ[d][name]={"size":list(im.size),"fill":round(float(a.mean()),3),
                      "max_bbox_edge_alpha_frac":round(float(edge),3),
                      "complete_shape_no_partition_edge":bool(edge<0.85)}
    # rotation proof strip arm_near -35/0/+35 on shoulder pivot (top-center)
    p=os.path.join(OUT,d,"arm_near.png")
    if os.path.exists(p):
        im=Image.open(p).convert("RGBA"); im.thumbnail((220,520))
        strip=Image.new("RGB",(720,560),(45,40,80)); dr=ImageDraw.Draw(strip)
        for i,ang in enumerate([-35,0,35]):
            r=im.rotate(ang,expand=True,center=(im.width//2,20),resample=Image.BICUBIC)
            strip.paste(r,(i*240+10,30),r); dr.text((i*240+10,8),f"{d} arm_near {ang}deg pivot-top",fill=(255,255,0))
        strip.save(os.path.join(PROOF,f"occlusion-{d}.jpg"),quality=90)
json.dump(occ,open(os.path.join(PROOF,"occluded-completion.json"),"w"),indent=1)

# in-between rig spots: 22.5deg spots between adjacent 45deg rigs.
# Placement interpolated (pose/skew spot), drawn pieces owed; NO image blending/crossfade.
asm=json.load(open(os.path.join(PROOF,"assembly-8dir.json")))
spots=[]
for i in range(8):
    a,b=DIRS[i],DIRS[(i+1)%8]
    pa=asm.get(a,{}).get("place",{}); pb=asm.get(b,{}).get("place",{})
    shared=sorted(set(pa)&set(pb))
    spots.append({"yaw_deg":i*45+22.5,"between":[a,b],
      "interpolated_placement":{k:[round((pa[k][j]+pb[k][j])/2,4) for j in range(3)] for k in shared},
      "drawn_pieces":"owed (use nearest rig + skew until drawn; 360 keys/in-betweens are angle reference)",
      "crossfade":"banned, not used"})
json.dump(spots,open(os.path.join(PROOF,"inbetween-rig-spots.json"),"w"),indent=1)
print("verdict sheets",DIRS); print("occlusion dirs",list(occ)); print("inbetween spots",len(spots))
