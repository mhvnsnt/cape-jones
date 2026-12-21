#!/usr/bin/env python3
"""Spherical FLA piece extractor: all 40 cells x every character.
Method (Gumball/Foster's/Smiling Friends drawing-substitution, measured):
whole-figure cell per (yaw,pitch) -> DWPose 133pt landmarks computed ->
anatomical shaped segmentation by distance-to-bone-segment inside silhouette
(never rectangle bands, never square crops, never procedural shapes) ->
separate clean-alpha FLA pieces, tight crop + pad, border alpha 0,
underlap dilation hidden under neighbouring piece, permanent anatomical
pivot per piece, z-order arms-front law, exact reassembly gate (core masks
partition the silhouette, diff must be 0). Pose/landmark failure = cell
marked OWED, never faked."""
import json, os, sys, glob, math
import numpy as np
from PIL import Image
import cv2
from rtmlib import Wholebody

ROOT=os.path.expanduser("~/workspace/cape-spherical-fla-dec20")
NAMES=["nose","eye_L","eye_R","ear_L","ear_R","shoulder_L","shoulder_R","elbow_L","elbow_R",
 "wrist_L","wrist_R","hip_L","hip_R","knee_L","knee_R","ankle_L","ankle_R",
 "foot_bigtoe_L","foot_smalltoe_L","heel_L","foot_bigtoe_R","foot_smalltoe_R","heel_R"]
det=Wholebody(to_openpose=False,mode="balanced",backend="onnxruntime",device="cpu")

def seg_dist(shape,p,q):
    H,W=shape; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    px,py=p; qx,qy=q; dx,dy=qx-px,qy-py; L2=dx*dx+dy*dy+1e-6
    t=np.clip(((xx-px)*dx+(yy-py)*dy)/L2,0,1)
    return np.hypot(xx-(px+t*dx),yy-(py+t*dy))

def landmarks(a):
    white=np.full(a.shape[:2]+(3,),255,np.uint8); al=a[...,3:4].astype(float)/255
    comp=(a[...,:3]*al+white*(1-al)).astype(np.uint8)
    k,s=det(comp[...,::-1].copy())
    if not len(k): return None
    return {n:(np.array(k[0][i],float),float(s[0][i])) for i,n in enumerate(NAMES)}

def parts_def(lm):
    g=lambda n:lm[n][0]
    neck=(g("shoulder_L")+g("shoulder_R"))/2; hips=(g("hip_L")+g("hip_R"))/2
    head_top=g("nose")+(g("nose")-neck)*1.35
    P=[]
    def add(name,p,q,w,pivot,z): P.append((name,p,q,w,pivot,z))
    add("head",neck,head_top,0.80,neck,60)
    add("torso",neck,hips,0.82,hips,40)
    add("pelvis",g("hip_L"),g("hip_R"),0.85,hips,35)
    for side,near in (("L",False),("R",True)):
        # near/far by yaw handled in z manifest; default R near in side-right etc.
        zb=64 if side=="R" else 16
        add(f"upper_arm_{side}",g(f"shoulder_{side}"),g(f"elbow_{side}"),1.0,g(f"shoulder_{side}"),zb)
        add(f"forearm_{side}",g(f"elbow_{side}"),g(f"wrist_{side}"),1.0,g(f"elbow_{side}"),zb+1)
        hd=g(f"wrist_{side}")+(g(f"wrist_{side}")-g(f"elbow_{side}"))*0.5
        add(f"hand_{side}",g(f"wrist_{side}"),hd,0.92,g(f"wrist_{side}"),zb+2)
        add(f"thigh_{side}",g(f"hip_{side}"),g(f"knee_{side}"),1.0,g(f"hip_{side}"),30)
        add(f"shin_{side}",g(f"knee_{side}"),g(f"ankle_{side}"),1.0,g(f"knee_{side}"),29)
        add(f"foot_{side}",g(f"ankle_{side}"),g(f"foot_bigtoe_{side}"),0.92,g(f"ankle_{side}"),28)
    return P

def extract(cell_path,outdir,cell_name):
    im=Image.open(cell_path).convert("RGBA"); a=np.array(im); alpha=a[...,3]>0
    lm=landmarks(a)
    if lm is None: return {"cell":cell_name,"status":"OWED pose not found"}
    bad=[n for n,(p,s) in lm.items() if s<0.25 and n in
         ("shoulder_L","shoulder_R","elbow_L","elbow_R","wrist_L","wrist_R","hip_L","hip_R","knee_L","knee_R","ankle_L","ankle_R")]
    P=parts_def(lm)
    small=(alpha.shape[0]//2,alpha.shape[1]//2)
    dists=np.stack([seg_dist(small,p/2,q/2)*w for _,p,q,w,_,_ in P])
    owner=np.kron(np.argmin(dists,axis=0),np.ones((2,2),int))[:alpha.shape[0],:alpha.shape[1]]
    if owner.shape!=alpha.shape:  # odd cell dims: kron half-res is 1px short, edge-pad
        owner=np.pad(owner,((0,alpha.shape[0]-owner.shape[0]),(0,alpha.shape[1]-owner.shape[1])),mode="edge")
    os.makedirs(outdir,exist_ok=True)
    pieces=[]; recon=np.zeros_like(a)
    for i,(name,p,q,w,pivot,z) in enumerate(P):
        core=alpha&(owner==i)
        if core.sum()<40:
            pieces.append({"part":name,"status":"OWED tiny/occluded","core_px":int(core.sum())}); continue
        recon[core]=a[core]
        dil=cv2.dilate(core.astype(np.uint8),np.ones((13,13),np.uint8))>0
        mask=alpha&dil
        ys,xs=np.where(mask); pad=12
        x0=max(0,xs.min()-pad); y0=max(0,ys.min()-pad); x1=min(a.shape[1],xs.max()+pad+1); y1=min(a.shape[0],ys.max()+pad+1)
        piece=np.zeros((y1-y0,x1-x0,4),np.uint8); sub=a[y0:y1,x0:x1]; m=mask[y0:y1,x0:x1]
        piece[m]=sub[m]
        fn=f"{cell_name}__{name}.png"
        Image.fromarray(piece).quantize(colors=255,method=Image.FASTOCTREE).save(os.path.join(outdir,fn),optimize=True)
        border=int(max(piece[0,:,3].max(),piece[-1,:,3].max(),piece[:,0,3].max(),piece[:,-1,3].max()))
        pieces.append({"part":name,"file":fn,"offset":[int(x0),int(y0)],"size":[int(x1-x0),int(y1-y0)],
          "pivot_cell":[round(float(pivot[0]),1),round(float(pivot[1]),1)],
          "pivot_piece":[round(float(pivot[0]-x0),1),round(float(pivot[1]-y0),1)],
          "z":z,"core_px":int(core.sum()),"piece_px":int(mask.sum()),"border_alpha_max":border})
    diff=int((np.abs(recon.astype(int)-a.astype(int)).max(2)>0).sum())
    return {"cell":cell_name,"status":"OK" if diff==0 else "FAIL reassembly",
            "reassembly_diff_px":diff,"low_visibility_landmarks":bad,"pieces":pieces,
            "landmarks":{n:{"xy":[round(float(p[0]),1),round(float(p[1]),1)],"vis":round(s,3)} for n,(p,s) in lm.items()}}
if __name__=="__main__":
    r=extract(sys.argv[1],sys.argv[2],sys.argv[3]); print(json.dumps(r,indent=1)[:3000])

YAWS=["front","3q-front-right","side-right","3q-back-right","back","3q-back-left","side-left","3q-front-left"]
LAY=["front","front-right corner","right side","back-right corner","back","back-left corner","left side","front-left corner"]
ROWS=[(60,"top-down"),(30,"high"),(0,"level"),(-30,"low"),(-60,"bottom-up")]
def cell_id(fn):
    import re
    pitch=None
    m=re.search(r'pitch([+-]\d+)',fn) or re.search(r'pitch([+-]?\d+)',fn)
    if m: pitch=int(m.group(1))
    if pitch is None:
        m=re.search(r'\bp(60|30|0)-',fn);  pitch=int(m.group(1)) if m else None
    if pitch is None:
        m=re.search(r'\bm(30|60)-',fn); pitch=-int(m.group(1)) if m else None
    _hits=[(len(y),i) for i,y in enumerate(YAWS) if y in fn]
    yaw=max(_hits)[1] if _hits else None  # longest match: 3q-front-right must not collapse to front
    if pitch is None or yaw is None: return None
    row=next(i for i,(p,_) in enumerate(ROWS) if p==pitch)
    nn=row*8+yaw+1
    return nn,f"cell{nn:02d}-{ROWS[row][1]}-{LAY[yaw].replace(' ','-')}",pitch,YAWS[yaw]

def run_char(char,celldir):
    out=os.path.join(ROOT,char); os.makedirs(out+"/pieces",exist_ok=True); os.makedirs(out+"/proof",exist_ok=True)
    files=sorted(glob.glob(celldir+"/*.png")); results=[]
    for f in files:
        cid=cell_id(os.path.basename(f))
        if not cid: continue
        nn,name,pitch,yaw=cid
        r=extract(f,out+"/pieces",name); r.update({"nn":nn,"pitch":pitch,"yaw":yaw,"source":os.path.basename(f)})
        results.append(r); print(char,name,r["status"],r.get("reassembly_diff_px"),flush=True)
    results.sort(key=lambda r:r["nn"])
    json.dump({"character":char,"cells_present":len(results),"cells_expected":40,
      "parts_per_cell":15,"method":"DWPose landmarks + bone-distance anatomical shaped segmentation, clean alpha border0, underlap, pivots, z-order, exact reassembly gate",
      "cells":results},open(out+"/fla-registry.json","w"),indent=1)
    # proof: exploded level-front + 40-cell piece-count chart data
    return results
