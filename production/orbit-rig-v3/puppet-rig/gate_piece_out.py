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
bank=json.load(open(os.path.join(B,"assets/banks/bank.json")))
counts={"keys":len(rig["keys"]),"piece_files":files,
 "eyes_bank":len(bank["eyes"]),"mouths_bank":len(bank["mouths"]),"brows_bank":len(bank["brows"]),
 "blocklisted_sources":sum(k["source_sha256"] in blocked for k in rig["keys"]),
 "fails":len(fails)}
print(json.dumps(counts,indent=1)); print("\n".join(fails[:20]))
print("GATE PASS" if not fails and counts["keys"]==360 else "GATE FAIL")
sys.exit(0 if not fails else 1)
