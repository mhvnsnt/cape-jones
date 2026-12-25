#!/usr/bin/env python3
"""Piece out 360 keys into FLA pieces. Raw pixels only: each opaque pixel
assigned to exactly one piece; union recomposites pixel-identical to key.
No alpha tooling, no recolor, no resample. — Muse Cape (piece-out lane)"""
import json, hashlib, os, re
import numpy as np
from PIL import Image

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(B, "assets/pieces-360")
PIECES = ["cape","head_cowl","face","eyes","mouth","torso","arm_L","arm_R",
          "hand_L","hand_R","pelvis","leg_L","leg_R","boots"]
LAYER = {"cape":0,"arm_L":10,"leg_L":20,"pelvis":30,"torso":40,"leg_R":50,
         "head_cowl":60,"face":65,"eyes":70,"mouth":71,"arm_R":80,
         "hand_L":82,"hand_R":83,"boots":45}

def slug(label):
    return re.sub(r'[^A-Za-z0-9]+','_',label.replace('+','plus').replace('-','minus')).strip('_')

def segment(im):
    a = np.array(im).astype(np.int16)
    R,G,Bl,A = a[...,0],a[...,1],a[...,2],a[...,3]
    opaque = A > 0
    ys,xs = np.where(opaque)
    y0,y1,x0,x1 = ys.min(),ys.max(),xs.min(),xs.max()
    h,w = max(y1-y0,1), max(x1-x0,1)
    Y = (np.arange(a.shape[0])[:,None]-y0)/h
    X = (np.arange(a.shape[1])[None,:]-x0)/w
    black = opaque & (R<45)&(G<45)&(Bl<60)
    purple = opaque & (Bl>R+15)&(R>G+10)&(Bl>60)
    tan = opaque & (R>150)&(G>90)&(G<200)&(Bl<G-15)
    white = opaque & (R>200)&(G>200)&(Bl>195)
    head = Y<0.30; torso_b=(Y>=0.30)&(Y<0.58); low=Y>=0.58
    left = X<0.36; right=X>0.64; center=~left&~right
    # head anatomy from color components: cowl purple top, face tan below it
    pur_ys = np.where(purple.any(axis=1))[0]
    tan_ys = np.where((tan & (Y<0.45)).any(axis=1))[0]
    chin = (tan_ys.max()-y0)/h if len(tan_ys) else 0.22
    head = Y < min(max(chin+0.02,0.12),0.42)
    torso_b = (Y>=head.max() if False else (Y>=min(max(chin+0.02,0.12),0.42))) & (Y<0.58)
    m = {}
    m["cape"] = black & (Y<0.90)
    m["boots"] = (Y>=0.90) & (X>0.15)&(X<0.85)
    m["head_cowl"] = purple & head
    m["eyes"] = white & head & (Y<chin-0.03)
    m["mouth"] = head & center & (Y>=chin-0.055) & ~purple & ~white & ~tan
    m["face"] = head & ~m["head_cowl"] & ~m["eyes"] & ~m["mouth"] & ~m["cape"]
    m["hand_L"] = torso_b & left & (Y>0.50) & ~black
    m["hand_R"] = torso_b & right & (Y>0.50) & ~black
    m["arm_L"] = torso_b & left & ~m["cape"] & ~m["hand_L"]
    m["arm_R"] = torso_b & right & ~m["cape"] & ~m["hand_R"]
    m["torso"] = torso_b & center & ~m["cape"]
    m["pelvis"] = low & (Y<0.68) & center & ~m["cape"] & ~m["boots"]
    m["leg_L"] = low & (X<0.5) & ~m["cape"] & ~m["boots"] & ~m["pelvis"]
    m["leg_R"] = low & (X>=0.5) & ~m["cape"] & ~m["boots"] & ~m["pelvis"]
    # partition: first-match wins in PIECES order, leftovers -> nearest band piece
    taken = np.zeros(opaque.shape,bool); out={}
    for p in PIECES:
        mm = m[p] & opaque & ~taken; out[p]=mm; taken|=mm
    left_px = opaque & ~taken
    # leftovers by band (still raw pixels, exactly one piece)
    for p,cond in [("face",head),("torso",torso_b),("pelvis",low)]:
        mm = left_px & cond; out[p]|=mm; taken|=mm
    assert (opaque & ~taken).sum()==0
    return out,(int(x0),int(y0),int(x1),int(y1))

def pivots(masks,bbox):
    x0,y0,x1,y1=bbox; cx=(x0+x1)//2
    def bb(p):
        ys,xs=np.where(masks[p])
        if len(xs)==0: return None
        return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    def pt(p,fx,fy,fallback):
        b=bb(p)
        return [int(b[0]+fx*(b[2]-b[0])),int(b[1]+fy*(b[3]-b[1]))] if b else fallback
    return {
      "neck":pt("head_cowl",.5,1.0,[cx,y0+int(.3*(y1-y0))]),
      "shoulder_L":pt("arm_L",.8,.05,[x0,y0]),"shoulder_R":pt("arm_R",.2,.05,[x1,y0]),
      "elbow_L":pt("arm_L",.5,.55,[x0,(y0+y1)//2]),"elbow_R":pt("arm_R",.5,.55,[x1,(y0+y1)//2]),
      "wrist_L":pt("hand_L",.5,.05,[x0,y1]),"wrist_R":pt("hand_R",.5,.05,[x1,y1]),
      "waist":pt("pelvis",.5,.1,[cx,(y0+y1)//2]),
      "hip_L":pt("leg_L",.6,.05,[cx,y1]),"hip_R":pt("leg_R",.4,.05,[cx,y1]),
      "knee_L":pt("leg_L",.5,.55,[cx,y1]),"knee_R":pt("leg_R",.5,.55,[cx,y1]),
      "ankle_L":pt("boots",.3,.05,[cx,y1]),"ankle_R":pt("boots",.7,.05,[cx,y1])}, bb

def main():
    manifest=json.load(open(os.path.join(B,"proof/clean-360-manifest.json")))
    block=json.load(open(os.path.join(B,"assets/UNUSED-BLOCKLIST.json")))
    blocked=set(block.get("hashes",block) if isinstance(block,dict) else block)
    os.makedirs(OUT,exist_ok=True)
    rig={"name":"cape-jones-puppet-rig","version":"dec25-piece-out",
      "law":"raw alpha untouched; partition of key pixels; no crossfade; UNUSED blocklist enforced",
      "pieces":PIECES,"layer_order":LAYER,"keys":[],"banks":{
        "eyes":37,"mouths":144,"brows":16,
        "plug":"front-ish keys |yaw|<=45,|pitch|<=30 measured placement; per-angle expression pieces owed"},
      "signed":"— Muse Cape (piece-out lane)"}
    total=0; empty={}
    for ent in manifest:
        src=os.path.join(B,ent["file"]); data=open(src,'rb').read()
        sha=hashlib.sha256(data).hexdigest()
        assert sha not in blocked, f"BLOCKLISTED {ent['label']}"
        im=Image.open(src).convert("RGBA"); arr=np.array(im)
        masks,bbox=segment(im); piv,bb=pivots(masks,bbox)
        s=slug(ent["label"]); kdir=os.path.join(OUT,s); os.makedirs(kdir,exist_ok=True)
        pieces={}
        # recomposite check in-memory
        recon=np.zeros_like(arr)
        for p in PIECES:
            mm=masks[p]; n=int(mm.sum())
            if n==0: empty[p]=empty.get(p,0)+1; pieces[p]=None; continue
            recon[mm]=arr[mm]
            ys,xs=np.where(mm); bx=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
            crop=np.zeros((bx[3]-bx[1],bx[2]-bx[0],4),np.uint8)
            sub=mm[bx[1]:bx[3],bx[0]:bx[2]]
            crop[sub]=arr[bx[1]:bx[3],bx[0]:bx[2]][sub]
            Image.fromarray(crop).save(os.path.join(kdir,p+".png"),compress_level=1)
            pieces[p]={"file":f"assets/pieces-360/{s}/{p}.png","offset":[bx[0],bx[1]],
                       "size":[bx[2]-bx[0],bx[3]-bx[1]],"px":n,"layer":LAYER[p]}
            total+=1
        diff=int((((recon!=arr).any(axis=2)) & (arr[...,3]>0)).sum())
        assert diff==0, (ent["label"],diff)
        rig["keys"].append({"n":ent["n"],"label":ent["label"],"slug":s,
          "source":ent["file"],"source_sha256":sha,"canvas":list(im.size),
          "figure_bbox":list(bbox),"pivots":piv,"pieces":pieces,
          "recomposite_diff_px":0})
    rig["counts"]={"keys":len(rig["keys"]),"piece_files":total,
      "pieces_per_key_max":len(PIECES),"empty_piece_instances":empty,
      "avg_pieces_per_key":round(total/len(rig["keys"]),2)}
    json.dump(rig,open(os.path.join(B,"puppet-rig/rig.json"),"w"),indent=1)
    print(json.dumps(rig["counts"],indent=1))

if __name__=="__main__": main()
