#!/usr/bin/env python3
"""Redraw11 batch B processor, one cell at a time: magenta flood key incl enclosed
pockets, palette correction cowl->(90,30,90) + alpha restore, uniform scale
registration to pitch-neighbor mean bbox height/top (one resample, documented;
NO warp/composite), unsharp RGB60x3. Usage: redraw11-b-process.py <label>
— Muse Cape"""
import json, collections, hashlib, os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ROOT="/home/hatch/workspace/cape-jones-rig/"
TARGET=(90,30,90)
JOBS={
 "y123.75 p-15": dict(raw="assets/cells354-drawn/redraw11/raw/media-generation-draw-one-single-full-body-cart-0-4ddf2662-70af-4d39-92f5-d05724633e68.webp",
   out="assets/cells354-drawn/redraw11/cell-y123_75_p-15.png", target_h=1110, target_top=55,
   sources=["assets/cells354-drawn/pm30-back-right/cell-y123_75_p-30.png","assets/cells354-drawn/p0-back-right/cell-y123_75_p+0.png"]),
 "y146.25 p+15": dict(raw="assets/cells354-drawn/redraw11/raw/media-generation-draw-one-single-full-body-cart-0-05b887af-0e0f-4f27-841b-043d30fa0196.webp",
   out="assets/cells354-drawn/redraw11/cell-y146_25_p+15.png", target_h=1107, target_top=55,
   sources=["assets/cells354-drawn/p0-back/cell-y146_25_p+0.png","assets/cells354-drawn/p30-back/cell-y146_25_p+30.png"]),
 "y315 p+15": dict(raw="assets/cells354-drawn/redraw11/raw/media-generation-draw-one-single-full-body-cart-0-b05ab35d-ab4e-4410-bf68-aa925a6062bc.webp",
   out="assets/cells354-drawn/redraw11/cell-y315_0_p+15.png", target_h=1120, target_top=48,
   sources=["assets/cells354-spherical/cells/cell-y315_0_p+0.png","assets/cells354-spherical/cells/cell-y315_0_p+30.png"]),
 "y33.75 p-15": dict(raw="assets/cells354-drawn/redraw11/raw/media-generation-draw-one-single-full-body-cart-0-a2623548-94c6-4dbc-8aa2-5be25369194b.webp",
   out="assets/cells354-drawn/redraw11/cell-y33_75_p-15.png", target_h=1117, target_top=50,
   sources=["assets/cells354-drawn/pm30-front-right/cell-y33_75_p-30.png","assets/cells354-drawn/p0-front-right/cell-y33_75_p+0.png"]),
}
def purple_mask(a):
    rgb=a[:,:,:3]; r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    return (a[:,:,3]>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(rgb.max(axis=2)>35)
def mode_of(a,mask):
    return collections.Counter(map(tuple,a[:,:,:3][mask].astype(int).tolist())).most_common(1)[0][0]
def process(label):
    job=JOBS[label]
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
    bbox=im.getchannel("A").getbbox(); crop=im.crop(bbox)
    scale=job["target_h"]/crop.height
    new=crop.resize((round(crop.width*scale),job["target_h"]),Image.LANCZOS)
    canvas=Image.new("RGBA",(800,1200),(0,0,0,0))
    x=(800-new.width)//2; canvas.alpha_composite(new,(x,job["target_top"])); im=canvas
    for _ in range(3):
        r_,g_,b_,a_=im.split()
        rgbim=Image.merge("RGB",(r_,g_,b_)).filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
        im=Image.merge("RGBA",(*rgbim.split(),a_))
    os.makedirs(os.path.dirname(ROOT+job["out"]),exist_ok=True)
    im.save(ROOT+job["out"])
    gate={"sources":job["sources"],"resamples":1,"signed":"— Muse Cape",
      "method":"generated-drawn one at a time (redraw11 batch B), identity/scale-locked to pitch neighbors, magenta flood key, uniform scale registration to pitch-neighbor mean height/top, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore (proof/redraw11-b-process.py); unsharp RGB-only percent60 x3",
      "palette":"cape-current","cowl_target":[90,30,90]}
    json.dump(gate,open(ROOT+job["out"]+".gate.json","w"),indent=1)
    a2=np.array(Image.open(ROOT+job["out"]).convert("RGBA")).astype(float); m2=purple_mask(a2)
    lab3,n3=ndimage.label(m2); s3=ndimage.sum(m2,lab3,range(1,n3+1)); comp2=np.isin(lab3,np.argsort(-s3)[:2]+1)
    ys,xs=np.where(a2[:,:,3]>10)
    rep={"label":label,"file":job["out"],"raw":job["raw"],"before_mode":before_mode,"after_mode":mode_of(a2,comp2),
      "semi_transparent_purple_px":int(((a2[:,:,3]>20)&(a2[:,:,3]<235)&m2).sum()),
      "pocket_px":pocket_px,"pre_reg_bbox":list(bbox),"scale":round(scale,4),
      "alpha_bbox":[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
      "h":int(ys.max()-ys.min()+1),"target_h":job["target_h"],
      "sha256":hashlib.sha256(open(ROOT+job["out"],"rb").read()).hexdigest()}
    print(json.dumps(rep,indent=1)); return rep
if __name__=="__main__":
    process(sys.argv[1])
