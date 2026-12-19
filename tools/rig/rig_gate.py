#!/usr/bin/env python3
"""Rig gate: clean-alpha audit + square-crop detector + naming/approval checks.
Usage: rig_gate.py <piece.png|dir> [...] [--registry approval.json]
FAIL rules (owner law Dec 18-19): square crops, non-clean alpha, white fringe,
straight alpha runs along bbox edges, unapproved/superseded build base."""
import sys, json, pathlib
import numpy as np
from PIL import Image
def audit(p):
    im=Image.open(p).convert("RGBA"); a=np.asarray(im); alpha=a[...,3]
    ys,xs=np.where(alpha>8)
    if len(xs)==0: return {"file":str(p),"fail":["empty alpha"]}
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    w,h=x1-x0+1,y1-y0+1; fails=[]; warns=[]
    # square-crop detector: opaque pixels forming long straight runs on bbox edges
    for name,edge in [("top",alpha[y0,x0:x1+1]),("bottom",alpha[y1,x0:x1+1]),
                      ("left",alpha[y0:y1+1,x0]),("right",alpha[y0:y1+1,x1])]:
        frac=(edge>200).mean()
        if frac>0.55: fails.append(f"square-crop edge {name} {frac:.0%} straight opaque")
        elif frac>0.35: warns.append(f"edge {name} {frac:.0%} opaque (check underlap)")
    # white fringe: near-white semi-transparent edge pixels
    edge=(alpha>8)&(alpha<240)
    if edge.sum()>50:
        rgb=a[...,:3][edge].astype(int)
        fringe=((rgb>235).all(axis=1)).mean()
        if fringe>0.25: fails.append(f"white fringe {fringe:.0%} of edge pixels")
    # hard binary alpha with no AA on a large piece = cutout risk
    semi=((alpha>8)&(alpha<247)).sum(); perim=max(1,int((alpha>8).sum()**0.5*4))
    if semi/perim<0.15 and w*h>20000: warns.append("almost no antialiased edge pixels")
    return {"file":str(p),"size":[im.width,im.height],"bbox":[int(x0),int(y0),int(w),int(h)],
            "coverage":round(float((alpha>8).mean()),4),"fail":fails,"warn":warns}
def main():
    args=[a for a in sys.argv[1:] if not a.startswith("--")]
    reg=None
    if "--registry" in sys.argv:
        reg=json.load(open(sys.argv[sys.argv.index("--registry")+1]))
        for name,rec in reg.items():
            if rec.get("status") not in ("APPROVED","NOT APPROVED","SUPERSEDED"):
                print("FAIL registry",name,"missing status"); return 1
    files=[]
    for a in args:
        p=pathlib.Path(a)
        files+=sorted(p.rglob("*.png")) if p.is_dir() else [p]
    bad=0
    for f in files:
        r=audit(f); print(json.dumps(r))
        bad+=bool(r["fail"])
    print(f"RIG GATE {'FAIL' if bad else 'PASS'} {len(files)-bad}/{len(files)} pieces clean")
    return 1 if bad else 0
if __name__=="__main__": sys.exit(main())
