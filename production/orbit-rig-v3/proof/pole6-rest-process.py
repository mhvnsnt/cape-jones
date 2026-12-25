#!/usr/bin/env python3
"""Pole6 rest (5 pending near-pole) — same method as redraw11-c: key/palette/scale-lock. One at a time generated,
identity-locked anchors, magenta flood key incl enclosed pockets (mean r>120 g<12),
cowl correction to (90,30,90) alpha restore, uniform registration to anchor-interp
height in the SINGLE resample from raw (crop bbox -> resize once -> canvas),
unsharp RGB 60x3. No warp/composite/transform. — Muse Cape"""
import json, collections, hashlib, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ROOT="/home/hatch/workspace/cape-jones-rig/"
TARGET=(90,30,90)
CELLS=[
 dict(label="y120 p+82.5", out="assets/cells354-drawn/pole6/cell-y120_0_p+82_5.png",
      raw="assets/cells354-drawn/pole6/raw/media-generation-draw-one-single-full-body-cart-0-a1246c4b-b34a-4636-904a-17177661084c.webp",
      sources=["assets/cells354-spherical/cells/cell-pole-top_p+90.png","assets/cells354-drawn/p75-back-right/cell-y123_75_p+75.png"],
      interp={"h":854,"top":164,"bottom":1018,"basis":"pole-top h700 bottom950 / nearest y123.75 p+75 drawn h1007 bottom1085 midpoint"}),
 dict(label="y240 p+82.5", out="assets/cells354-drawn/pole6/cell-y240_0_p+82_5.png",
      raw="assets/cells354-drawn/pole6/raw/media-generation-draw-one-single-full-body-cart-0-8b1d5453-c476-41dc-92c9-4814e266a5ad.webp",
      sources=["assets/cells354-spherical/cells/cell-pole-top_p+90.png","assets/cells354-drawn/p75-left/cell-y236_25_p+75.png"],
      interp={"h":815,"top":189,"bottom":1004,"basis":"pole-top h700 bottom950 / nearest y236.25 p+75 drawn h930 bottom1057 midpoint"}),
 dict(label="y0 p-82.5", out="assets/cells354-drawn/pole6/cell-y0_0_p-82_5.png",
      raw="assets/cells354-drawn/pole6/raw/media-generation-draw-one-single-full-body-cart-0-35229812-b24b-4d90-9b8f-74c5a4b1ddbc.webp",
      sources=["assets/cells354-spherical/cells/cell-pole-bottom_p-90.png","assets/cells354-spherical/cells/cell-y0_0_p-75.png"],
      interp={"h":791,"top":205,"bottom":996,"basis":"pole-bottom h792 bottom996 / y0 p-75 h790 bottom995 midpoint"}),
 dict(label="y120 p-82.5", out="assets/cells354-drawn/pole6/cell-y120_0_p-82_5.png",
      raw="assets/cells354-drawn/pole6/raw/media-generation-draw-one-single-full-body-cart-0-2db5c95e-3efc-43a6-b082-0a2e3a1aadf1.webp",
      sources=["assets/cells354-spherical/cells/cell-pole-bottom_p-90.png","assets/cells354-drawn/pm75-back-right/cell-y123_75_p-75.png"],
      interp={"h":892,"top":172,"bottom":1064,"basis":"pole-bottom h792 bottom996 / nearest y123.75 p-75 drawn h992 bottom1132 midpoint"}),
 dict(label="y240 p-82.5", out="assets/cells354-drawn/pole6/cell-y240_0_p-82_5.png",
      raw="assets/cells354-drawn/pole6/raw/media-generation-draw-one-single-full-body-cart-0-976fdac9-1d22-465e-9f0e-8f96e003c16f.webp",
      sources=["assets/cells354-spherical/cells/cell-pole-bottom_p-90.png","assets/cells354-drawn/pm75-left/cell-y236_25_p-75.png"],
      interp={"h":897,"top":168,"bottom":1065,"basis":"pole-bottom h792 bottom996 / nearest y236.25 p-75 drawn h1001 bottom1133 midpoint"}),
]
def purple_mask(a):
    rgb=a[:,:,:3]; r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    return (a[:,:,3]>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(rgb.max(axis=2)>35)
def mode_of(a,mask):
    px=a[:,:,:3][mask]
    return collections.Counter(map(tuple,px.tolist())).most_common(1)[0][0]
report={}
for c in CELLS:
    a=np.array(Image.open(ROOT+c["raw"]).convert("RGB")).astype(float)
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    bg_like=(g<90)&(r>g+80)&(b>g+60)&(r>110)
    lab,n=ndimage.label(bg_like)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border))
    enc=bg_like&~bg; lab_e,n_e=ndimage.label(enc); pocket_px=0
    if n_e:
        means=np.asarray(ndimage.mean(r,lab_e,range(1,n_e+1))); gmeans=np.asarray(ndimage.mean(g,lab_e,range(1,n_e+1)))
        sizes=np.asarray(ndimage.sum(enc,lab_e,range(1,n_e+1)))
        pocket=np.isin(lab_e,np.where((means>140)|((sizes>50)&(means>120))|((means>120)&(gmeans<12)))[0]+1)
        pocket_px=int(pocket.sum()); bg=bg|pocket
    alpha=np.where(bg,0,255).astype(float)
    fringe=ndimage.binary_dilation(bg,iterations=1)&~bg&bg_like; alpha[fringe]=0
    out=np.dstack([a,alpha])
    edge=ndimage.binary_dilation(bg,iterations=2)&(alpha>0)
    for ch in (0,2):
        cap=out[:,:,1]+60; sel=edge&(out[:,:,ch]>cap)&(out[:,:,1]<90); out[:,:,ch][sel]=cap[sel]
    mask=purple_mask(out); interior=ndimage.binary_erosion(mask,iterations=3)
    if interior.sum()<200: interior=mask
    before=mode_of(out,interior)
    dil=ndimage.binary_dilation(mask,iterations=2); rgb=out[:,:,:3]
    rr,gg,bb=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    e2=dil&~mask&(out[:,:,3]>80)&(rr>=gg)&(bb>=gg)&(rgb.max(axis=2)>35)&(rgb.max(axis=2)<210)
    src=np.array(before,float); tgt=np.array(TARGET,float)
    for region,w in ((mask,1.0),(e2,0.6)):
        corrected=tgt+(rgb[region]-src)*0.25
        rgb[region]=rgb[region]*(1-w)+corrected*w
    out[:,:,:3]=np.clip(rgb,0,255); out[:,:,3][mask]=255; out[out[:,:,3]==0,:3]=0
    im=Image.fromarray(out.astype(np.uint8),"RGBA")
    bb0=im.getchannel("A").getbbox(); raw_h=bb0[3]-bb0[1]; raw_w=bb0[2]-bb0[0]
    scale=c["interp"]["h"]/raw_h; nw=round(raw_w*scale)
    crop=im.crop(bb0).resize((nw,c["interp"]["h"]),Image.LANCZOS)  # the one resample
    canvas=Image.new("RGBA",(800,1200),(0,0,0,0))
    canvas.alpha_composite(crop,((800-nw)//2,c["interp"]["bottom"]-c["interp"]["h"]))
    for _ in range(3):
        rr_,gg_,bb_,aa_=canvas.split()
        rgb2=Image.merge("RGB",(rr_,gg_,bb_)).filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
        canvas=Image.merge("RGBA",(*rgb2.split(),aa_))
    canvas.save(ROOT+c["out"])
    a2=np.array(canvas).astype(float); m2=purple_mask(a2)
    inter2=ndimage.binary_erosion(m2,iterations=3)
    bb=canvas.getchannel("A").getbbox()
    semi=int(((a2[:,:,3]>20)&(a2[:,:,3]<235)&m2).sum())
    report[c["label"]]={"file":c["out"],"raw":c["raw"],"sources":c["sources"],
      "cowl_target":list(TARGET),"cowl_before_mode":before,
      "cowl_after_mode":mode_of(a2,inter2 if inter2.sum()>=200 else m2),
      "semi_transparent_purple_px":semi,"enclosed_magenta_pocket_px_keyed":pocket_px,
      "raw_bbox":list(bb0),"scale":round(scale,4),"interp":c["interp"],
      "bbox_after":list(bb),"height_after":bb[3]-bb[1],"width_after":bb[2]-bb[0],
      "sha256":hashlib.sha256(open(ROOT+c["out"],"rb").read()).hexdigest()}
    side={"sources":c["sources"],"resamples":1,"signed":"— Muse Cape",
      "method":f"generated-drawn one at a time serially, identity-locked anchors {c['sources']}, pitch halfway {c['label']}, magenta flood key incl enclosed pockets (signature mean r>120 g<12), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore, uniform scale registration to anchor-interp height {c['interp']['h']} in single resample from raw 1024x1536, unsharp RGB 60x3 (proof/pole6-rest-process.py, method proof/redraw11-c-process.py)",
      "palette":"cape-current","cowl_target":list(TARGET)}
    json.dump(side,open(ROOT+c["out"]+".gate.json","w"),indent=1)
    print(c["label"],report[c["label"]])
json.dump(report,open(ROOT+"proof/pole6-rest.json","w"),indent=1)
print("signed — Muse Cape")
