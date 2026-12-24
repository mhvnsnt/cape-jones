#!/usr/bin/env python3
"""Redraw y202.5 + y337.5 p+60 scale-drift fix. Magenta flood key incl enclosed
pockets (magenta signature), palette correction cowl->(90,30,90), alpha restore,
uniform scale registration to neighbor-interpolated bbox height/top (one resample,
documented; NO warp/composite), unsharp RGB60x3. Archives old cells. — Muse Cape"""
import json, collections, hashlib, os, shutil
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ROOT="/home/hatch/workspace/cape-jones-rig/"
TARGET=(90,30,90)
JOBS=[
 dict(name="cell-y202_5_p+60.png", raw="proof/drawn-p60-back-left/raw-redraw202/media-generation-draw-one-single-full-body-cart-0-3dedb99c-9c2c-4a4c-b41b-e7047361a83b.webp",
      out="assets/cells354-drawn/p60-back-left/cell-y202_5_p+60.png", target_h=1105, target_top=52,
      archive="assets/superseded-do-not-use/scale-drift-y202_5-p60/"),
 dict(name="cell-y337_5_p+60.png", raw="proof/drawn-p60-front/raw-redraw337b/media-generation-draw-one-single-full-body-cart-0-67462502-41ea-4f62-9ef5-305b36ab5276.webp",
      out="assets/cells354-drawn/p60-front/cell-y337_5_p+60.png", target_h=1079, target_top=61,
      archive="assets/superseded-do-not-use/scale-drift-y337_5-p60/"),
]
def purple_mask(a):
    rgb=a[:,:,:3]; r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    return (a[:,:,3]>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(rgb.max(axis=2)>35)
def mode_of(a,mask):
    return collections.Counter(map(tuple,a[:,:,:3][mask].tolist())).most_common(1)[0][0]
report={}
for job in JOBS:
    old=ROOT+job["out"]
    if os.path.exists(old):
        os.makedirs(ROOT+job["archive"],exist_ok=True)
        shutil.copy2(old,ROOT+job["archive"]+job["name"])
    a=np.array(Image.open(ROOT+job["raw"]).convert("RGB").resize((800,1200),Image.LANCZOS)).astype(float)
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    bg_like=(g<90)&(r>g+80)&(b>g+60)&(r>110)
    lab,n=ndimage.label(bg_like)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border))
    enc=bg_like&~bg; lab_e,n_e=ndimage.label(enc); pocket_px=0
    if n_e:
        means_r=ndimage.mean(r,lab_e,range(1,n_e+1)); means_g=ndimage.mean(g,lab_e,range(1,n_e+1))
        pocket=np.isin(lab_e,np.where((np.asarray(means_r)>120)&(np.asarray(means_g)<12))[0]+1)
        pocket_px=int(pocket.sum()); bg=bg|pocket
    alpha=np.where(bg,0,255).astype(float)
    fringe=ndimage.binary_dilation(bg,iterations=1)&~bg&bg_like; alpha[fringe]=0
    out=np.dstack([a,alpha])
    edge=ndimage.binary_dilation(bg,iterations=2)&(alpha>0)
    for c in (0,2):
        cap=out[:,:,1]+60; sel=edge&(out[:,:,c]>cap)&(out[:,:,1]<90); out[:,:,c][sel]=cap[sel]
    mask=purple_mask(out); lab2,n2=ndimage.label(mask)
    sizes=ndimage.sum(mask,lab2,range(1,n2+1)); comp=np.isin(lab2,np.argsort(-sizes)[:2]+1)
    before_mode=mode_of(out,comp)
    dil=ndimage.binary_dilation(comp,iterations=2); rgb=out[:,:,:3]
    rr,gg,bb=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    e2=dil&~comp&(out[:,:,3]>80)&(rr>=gg)&(bb>=gg)&(rgb.max(axis=2)>35)&(rgb.max(axis=2)<210)
    src=np.array(before_mode,float); tgt=np.array(TARGET,float)
    for region,w in ((comp,1.0),(e2,0.6)):
        corrected=tgt+(rgb[region]-src)*0.5; rgb[region]=rgb[region]*(1-w)+corrected*w
    out[:,:,:3]=np.clip(rgb,0,255); out[:,:,3][comp]=255
    im=Image.fromarray(out.astype(np.uint8),"RGBA")
    # scale registration: uniform scale cropped figure to target height, center x, target top
    bbox=im.getchannel("A").getbbox(); crop=im.crop(bbox)
    scale=job["target_h"]/crop.height
    new=crop.resize((round(crop.width*scale),job["target_h"]),Image.LANCZOS)
    canvas=Image.new("RGBA",(800,1200),(0,0,0,0))
    x=(800-new.width)//2; canvas.alpha_composite(new,(x,job["target_top"])); im=canvas
    for _ in range(3):
        r_,g_,b_,a_=im.split()
        rgbim=Image.merge("RGB",(r_,g_,b_)).filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
        im=Image.merge("RGBA",(*rgbim.split(),a_))
    im.save(old)
    a2=np.array(Image.open(old).convert("RGBA")).astype(float); m2=purple_mask(a2)
    lab3,n3=ndimage.label(m2); s3=ndimage.sum(m2,lab3,range(1,n3+1)); comp2=np.isin(lab3,np.argsort(-s3)[:2]+1)
    ys,xs=np.where(a2[:,:,3]>10)
    report[job["name"]]={"before_mode":before_mode,"after_mode":mode_of(a2,comp2),
      "semi_transparent_purple_px":int(((a2[:,:,3]>20)&(a2[:,:,3]<235)&m2).sum()),
      "pocket_px":pocket_px,"pre_reg_bbox":list(bbox),"scale":round(scale,4),
      "alpha_bbox":[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
      "h":int(ys.max()-ys.min()+1),"target_h":job["target_h"],
      "sha256":hashlib.sha256(open(old,"rb").read()).hexdigest()}
    print(job["name"],report[job["name"]])
json.dump(report,open(ROOT+"proof/redraw-scale-dec23.json","w"),indent=1)
print("signed — Muse Cape")
