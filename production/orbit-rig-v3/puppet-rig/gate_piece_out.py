#!/usr/bin/env python3
"""Gate: recomposite diff, blocklist, counts, banks. — Muse Cape (piece-out lane)"""
import json, hashlib, os, sys
import numpy as np
from PIL import Image
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rig=json.load(open(os.path.join(B,"puppet-rig/rig.json")))
block=json.load(open(os.path.join(B,"assets/UNUSED-BLOCKLIST.json")))
blocked=set(block.get("hashes",[]) if isinstance(block,dict) else block)
fails=[]; files=0
for k in rig["keys"]:
    if k["source_sha256"] in blocked: fails.append(k["label"]+" blocklisted")
    src=np.array(Image.open(os.path.join(B,k["source"])).convert("RGBA"))
    recon=np.zeros_like(src)
    for name,p in k["pieces"].items():
        if not p: continue
        files+=1; fp=os.path.join(B,p["file"])
        if not os.path.exists(fp): fails.append(p["file"]+" missing"); continue
        im=np.array(Image.open(fp).convert("RGBA"))
        ox,oy=p["offset"]; sub=recon[oy:oy+im.shape[0],ox:ox+im.shape[1]]
        m=im[...,3]>0; sub[m]=im[m]
    diff=int((((recon!=src).any(axis=2))&(src[...,3]>0)).sum())
    if diff: fails.append(f"{k['label']} recomposite diff {diff}")
# SQUARE-CROP BAN (owner, forever): proof presentation must show clean
# alpha shapes, never square crops / square crop windows / opaque panels.
# Detect a large solid-color axis-aligned rectangle (panel/window) that is
# not the full canvas: a frequent exact color whose bbox fill >0.50 and
# area >2% of canvas, with bbox smaller than canvas.
def square_window_panels(path):
    im=Image.open(path).convert("RGBA"); a=np.array(im)
    h,w=a.shape[:2]; panels=[]
    rgb=a[...,:3].reshape(-1,3); alpha=a[...,3].reshape(-1)
    opaque=rgb[alpha>200]
    if len(opaque)==0: return panels
    colors,counts=np.unique(opaque,axis=0,return_counts=True)
    for c,n in zip(colors[counts>0.02*h*w],counts[counts>0.02*h*w]):
        m=np.all(a[...,:3]==c,axis=2)&(a[...,3]>200)
        ys,xs=np.where(m)
        bw,bh=xs.max()-xs.min()+1,ys.max()-ys.min()+1
        if bw>=0.98*w and bh>=0.98*h: continue  # full-canvas bg, not a window
        if n/(bw*bh)>0.50 and bw>80 and bh>80:
            panels.append({"color":c.tolist(),"bbox":[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
                           "fill":round(float(n/(bw*bh)),3)})
    return panels
presentation={}
for rel in ["proof/piece-out/piece-out-clean-alpha-sheet.png"]:
    p=os.path.join(B,rel)
    if os.path.exists(p):
        panels=square_window_panels(p); presentation[rel]=panels
        if panels: fails.append(f"{rel} square-crop window/panel {panels}")
print("presentation square-window panels:",json.dumps(presentation))
bank=json.load(open(os.path.join(B,"assets/banks/bank.json")))
counts={"keys":len(rig["keys"]),"piece_files":files,
 "eyes_bank":len(bank["eyes"]),"mouths_bank":len(bank["mouths"]),"brows_bank":len(bank["brows"]),
 "blocklisted_sources":sum(k["source_sha256"] in blocked for k in rig["keys"]),
 "fails":len(fails)}
print(json.dumps(counts,indent=1)); print("\n".join(fails[:20]))
print("GATE PASS" if not fails and counts["keys"]==360 else "GATE FAIL")
sys.exit(0 if not fails else 1)
