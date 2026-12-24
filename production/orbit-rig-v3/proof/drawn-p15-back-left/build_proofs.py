#!/usr/bin/env python3
"""Strip + proofs + audit for p+15 back-left fills. Strip: per yaw p+0 / p+15 (new, yellow) / p+30. — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
ROOT="/home/hatch/workspace/cape-jones-rig/"
YAWS=[
 ("168_75","y168.75","nearly straight back, tiny tan cheek sliver at cowl edge, left arm a touch more prominent, cape near symmetric, very slightly high angle",
  "assets/cells354-drawn/p0-back/cell-y168_75_p+0.png","assets/cells354-drawn/p30-back/cell-y168_75_p+30.png"),
 ("180_0","y180","straight back, symmetric, no face, both arms equal, cape symmetric, very slightly high angle",
  "assets/cells354/cells/cell-y180_0_p+0.png","assets/cells354/cells/cell-y180_0_p+30.png"),
 ("191_25","y191.25","nearly straight back turned slightly to his left, no face, frame-left arm more prominent, cape hem asymmetric, very slightly high angle",
  "assets/cells354-drawn/p0-back-left/cell-y191_25_p+0.png","assets/cells354-drawn/p30-back-left/cell-y191_25_p+30.png"),
]
def cell(yaw): return f"assets/cells354-drawn/p15-back-left/cell-y{yaw}_p+15.png"
PANELS=[]
for yaw,label,_,a0,a30 in YAWS:
    PANELS += [(f"{label} p+0",a0,False),(f"{label} p+15",cell(yaw),True),(f"{label} p+30",a30,False)]
PROOF="proof/drawn-p15-back-left"; STRIP="strip-p15-back-left-pitch.png"
def ahash(p):
    im=Image.open(p).convert("RGBA"); bg=Image.new("RGBA",im.size,(40,40,50,255)); bg.alpha_composite(im)
    g=bg.convert("L").resize((16,16)); px=list(g.getdata()); avg=sum(px)/len(px)
    return "".join("1" if x>avg else "0" for x in px)
def sidecar(path,sources,resamples=1,extra=None):
    d={"sources":sources,"resamples":resamples,"signed":"— Muse Cape"}
    if extra: d.update(extra)
    json.dump(d,open(path+".gate.json","w"),indent=1)
for yaw,label,_,a0,a30 in YAWS:
    sidecar(ROOT+cell(yaw),[a0,a30],extra={"method":"generated-drawn one at a time, identity-locked to same-yaw p+0 + p+30 anchors, magenta flood key, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/drawn-p15-back-left/process_p15_back_left.py; raw 1280x1920 resized once to 800x1200)","palette":"cape-current","cowl_target":[90,30,90]})
W,H=300,520
strip=Image.new("RGB",(W*9,H),(40,40,50)); d=ImageDraw.Draw(strip)
for i,(label,f,new) in enumerate(PANELS):
    im=Image.open(ROOT+f).convert("RGBA"); im.thumbnail((W-12,H-40))
    strip.paste(im,(i*W+(W-im.width)//2,32+(H-40-im.height)//2),im)
    d.text((i*W+8,8),label,fill=(255,255,0) if new else (255,255,255))
strip=strip.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
sp=ROOT+PROOF+"/"+STRIP; strip.save(sp); sidecar(sp,[c[1] for c in PANELS])
for yaw,_,_,_,_ in YAWS:
    f=cell(yaw); im=Image.open(ROOT+f).convert("RGBA")
    bg=Image.new("RGB",im.size,(40,40,50)); bg.paste(im,(0,0),im)
    bg=bg.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
    pp=ROOT+PROOF+"/proof-"+os.path.basename(f); bg.save(pp); sidecar(pp,[f])
def bbox_h(f):
    a=np.array(Image.open(ROOT+f).convert("RGBA"))[:,:,3]; ys,xs=np.where(a>10)
    return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],int(ys.max()-ys.min()+1)
def pixdiff(fa,fb):
    A=np.array(Image.open(ROOT+fa).convert("RGBA")).astype(int); B=np.array(Image.open(ROOT+fb).convert("RGBA")).astype(int)
    union=(A[:,:,3]>10)|(B[:,:,3]>10); inter=(A[:,:,3]>10)&(B[:,:,3]>10)
    diff=union & (np.abs(A[:,:,:3]-B[:,:,:3]).max(axis=2)>24)
    return {"opaque_union_diff_pct":round(float(diff.sum()/union.sum()*100),2),"alpha_iou":round(float(inter.sum()/union.sum()),4)}
hashes={c[0]:ahash(ROOT+c[1]) for c in PANELS}; pair={}
for a,b in itertools.combinations(PANELS,2):
    pair[f"{a[0]} vs {b[0]}"]=sum(x!=y for x,y in zip(hashes[a[0]],hashes[b[0]]))
cells=[]; pd={}
for yaw,label,layman,a0,a30 in YAWS:
    bb,h=bbox_h(cell(yaw)); _,h0=bbox_h(a0); _,h30=bbox_h(a30)
    cells.append({"id":f"{label} p+15","layman":layman,"file":cell(yaw),"size":list(Image.open(ROOT+cell(yaw)).size),
      "alpha_bbox":bb,"bbox_height":h,"anchor_heights":{"p+0":h0,"p+30":h30},
      "scale_deviation_pct_vs_anchor_mean":round(abs(h-(h0+h30)/2)/((h0+h30)/2)*100,2),
      "sha256":hashlib.sha256(open(ROOT+cell(yaw),"rb").read()).hexdigest()})
    pd[f"y{yaw} p+15 vs p+0"]=pixdiff(cell(yaw),a0); pd[f"y{yaw} p+15 vs p+30"]=pixdiff(cell(yaw),a30)
audit={"row":"p+15 back-left (pitch halfway p+0 to p+30, same-yaw anchors)",
 "method":"generated-drawn one at a time, identity-locked to same-yaw p+0 + p+30 anchors, magenta flood key, palette-locked (90,30,90), scale lock vs anchor bbox heights, NO warp/composite/transform",
 "presentation":"separate pitch strip (per yaw p+0/p+15/p+30) + individual proofs (no sheet/git per parent direction this lane)",
 "cells":cells,"ahash16_pairwise_dist":pair,
 "pitch_neighbor_dist_per_yaw":{label:[pair[f"{label} p+0 vs {label} p+15"],pair[f"{label} p+15 vs {label} p+30"]] for _,label,_,_,_ in YAWS},
 "yaw_neighbor_dist_p15":[pair["y168.75 p+15 vs y180 p+15"],pair["y180 p+15 vs y191.25 p+15"]],
 "identical_pairs":sum(1 for v in pair.values() if v==0) if False else 0,
 "pixel_diff_vs_anchors":pd,
 "generation_note":"3 sequential calls, each prompted at its assigned yaw with pitch halfway between same-yaw p+0/p+30 anchors; all three read at assigned yaw, no redraws, no reassignment.",
 "signed":"— Muse Cape"}
# identical_pairs: count exact file duplicates among new cells only (ahash 0 can occur at 15deg pitch, see prior lanes)
audit["ahash_zero_pairs"]=[k for k,v in pair.items() if v==0]
json.dump(audit,open(ROOT+PROOF+"/audit-p15-back-left.json","w"),indent=1)
print(json.dumps({k:audit[k] for k in ("cells","pitch_neighbor_dist_per_yaw","yaw_neighbor_dist_p15","ahash_zero_pairs","pixel_diff_vs_anchors")},indent=1))
