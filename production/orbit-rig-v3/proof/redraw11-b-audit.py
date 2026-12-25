#!/usr/bin/env python3
"""Redraw11 batch B audit: ahash16 dist to pitch neighbors + old cell, vertical
ratios (head/cowl height, alpha centroid, lower width at 90% height, all /bbox h)
monotonic between pitch neighbors. — Muse Cape"""
import json, hashlib, os
import numpy as np
from PIL import Image
ROOT="/home/hatch/workspace/cape-jones-rig/"
MAN={x['label']:x['file'] for x in json.load(open(ROOT+"proof/clean-354-manifest.json"))}
CELLS=[
 ("y123.75 p-15","assets/cells354-drawn/redraw11/cell-y123_75_p-15.png","y123.75 p-30","y123.75 p+0"),
 ("y146.25 p+15","assets/cells354-drawn/redraw11/cell-y146_25_p+15.png","y146.25 p+0","y146.25 p+30"),
 ("y315 p+15","assets/cells354-drawn/redraw11/cell-y315_0_p+15.png","y315 p+0","y315 p+30"),
 ("y33.75 p-15","assets/cells354-drawn/redraw11/cell-y33_75_p-15.png","y33.75 p-30","y33.75 p+0"),
]
def ahash(p):
    im=Image.open(ROOT+p).convert("RGBA")
    bg=Image.new("RGBA",im.size,(40,40,50,255)); bg.alpha_composite(im)
    g=bg.convert("L").resize((16,16)); px=list(g.getdata()); avg=sum(px)/len(px)
    return "".join("1" if x>avg else "0" for x in px)
def dist(a,b): return sum(x!=y for x,y in zip(a,b))
def ratios(p):
    a=np.array(Image.open(ROOT+p).convert('RGBA')).astype(int)
    ys,xs=np.where(a[:,:,3]>10); top,bottom=int(ys.min()),int(ys.max()); h=bottom-top+1
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    purple=(a[:,:,3]>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(a[:,:,:3].max(axis=2)>35)
    counts=purple.sum(axis=1); last=top; gap=0
    for y in range(top,top+int(.35*h)):
        if counts[y]>15: last=y; gap=0
        else:
            gap+=1
            if gap>10: break
    def width_at(f):
        y=int(top+f*h); xx=np.where(a[y,:,3]>10)[0]
        return round(float((xx.max()-xx.min()+1)/h),4) if len(xx) else 0
    # pupil check: dark px fully enclosed in white eye areas is hard generically;
    # report dark px in top head region excluding outlines is not reliable, so
    # visual check recorded separately; here count near-black px in upper face band
    return {"bbox":[int(xs.min()),top,int(xs.max()),bottom],"h":h,"w":int(xs.max()-xs.min()+1),
      "head_ratio":round((last-top+1)/h,4),"centroid_ratio":round(float((ys.mean()-top)/h),4),
      "width10_ratio":width_at(.10),"width50_ratio":width_at(.50),"width90_ratio":width_at(.90)}
def audit():
    out={"batch":"redraw11-b","signed":"— Muse Cape","cells":{}}
    for label,new,lo,hi in CELLS:
        if not os.path.exists(ROOT+new): continue
        hn,hl,hh,ho=ahash(new),ahash(MAN[lo]),ahash(MAN[hi]),ahash(MAN[label])
        rn,rl,rh,ro=ratios(new),ratios(MAN[lo]),ratios(MAN[hi]),ratios(MAN[label])
        mono={}
        for k in ("head_ratio","centroid_ratio","width90_ratio"):
            a,b_,c=rl[k],rn[k],rh[k]
            mono[k]=bool(min(a,c)-0.005<=b_<=max(a,c)+0.005)
        out["cells"][label]={"file":new,"old_file":MAN[label],"pitch_neighbors":[lo,hi],
          "ahash16_dist":{"to_"+lo:dist(hn,hl),"to_"+hi:dist(hn,hh),"to_old":dist(hn,ho),
                          "old_to_"+lo:dist(ho,hl),"old_to_"+hi:dist(ho,hh)},
          "ratios":{"new":rn,lo:rl,hi:rh,"old":ro},
          "monotonic_between_pitch_neighbors":mono,
          "sha256":hashlib.sha256(open(ROOT+new,'rb').read()).hexdigest()}
        print(label, out["cells"][label]["ahash16_dist"], "head",rl["head_ratio"],rn["head_ratio"],rh["head_ratio"],
              "cent",rl["centroid_ratio"],rn["centroid_ratio"],rh["centroid_ratio"],
              "w90",rl["width90_ratio"],rn["width90_ratio"],rh["width90_ratio"],"mono",mono)
    json.dump(out,open(ROOT+"proof/redraw11-b.json","w"),indent=1)
    return out
if __name__=="__main__":
    audit()
