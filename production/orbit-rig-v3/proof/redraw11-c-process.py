#!/usr/bin/env python3
"""Redraw batch C + near-pole: key/palette/scale-lock. One at a time generated,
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
 dict(label="y45 p-15", out="assets/cells354-drawn/redraw11/cell-y45_0_p-15.png",
      raw="assets/cells354-drawn/redraw11/raw/media-generation-draw-one-single-full-body-cart-0-2fce4a74-6750-40b2-ae74-3f5c83babf31.webp",
      sources=["assets/cells354-spherical/cells/cell-y45_0_p-30.png","assets/cells354-spherical/cells/cell-y45_0_p+0.png"],
      interp={"h":1120,"top":48,"bottom":1168,"basis":"p0 h1120 / p-30 h1120 midpoint"}),
 dict(label="y56.25 p+15", out="assets/cells354-drawn/redraw11/cell-y56_25_p+15.png",
      raw="assets/cells354-drawn/redraw11/raw/media-generation-draw-one-single-full-body-cart-0-ff5cc37b-f15d-4d78-b56a-a97f16bcf6d4.webp",
      sources=["assets/cells354-drawn/p0-right/cell-y56_25_p+0.png","assets/cells354-drawn/p30-right/cell-y56_25_p+30.png"],
      interp={"h":1095,"top":58,"bottom":1153,"basis":"p0 h1101 / p+30 h1089 midpoint"}),
 dict(label="y67.5 p+15", out="assets/cells354-drawn/redraw11/cell-y67_5_p+15.png",
      raw="assets/cells354-drawn/redraw11/raw/media-generation-draw-one-single-full-body-cart-0-8c6f371f-0ad1-4ee8-957c-3f56555c661f.webp",
      sources=["assets/cells354-drawn/p0-right/cell-y67_5_p+0.png","assets/cells354-drawn/p30-right/cell-y67_5_p+30.png"],
      interp={"h":1108,"top":54,"bottom":1162,"basis":"p0 h1116 / p+30 h1100 midpoint"}),
 dict(label="y0 p+82.5", out="assets/cells354-drawn/pole6/cell-y0_0_p+82_5.png",
      raw="assets/cells354-drawn/pole6/raw/media-generation-draw-one-single-full-body-cart-0-eb4c9ff9-54c0-4321-aa3f-66d793fb9dd9.webp",
      sources=["assets/cells354-spherical/cells/cell-pole-top_p+90.png","assets/cells354-spherical/cells/cell-y0_0_p+75.png"],
      interp={"h":728,"top":236,"bottom":964,"basis":"pole-top h700 / y0 p+75 h756 midpoint"}),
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
      "method":f"generated-drawn one at a time serially, identity-locked anchors {c['sources']}, pitch halfway {c['label']}, magenta flood key incl enclosed pockets (signature mean r>120 g<12), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore, uniform scale registration to anchor-interp height {c['interp']['h']} in single resample from raw 1024x1536, unsharp RGB 60x3 (proof/redraw11-c-process.py)",
      "palette":"cape-current","cowl_target":list(TARGET)}
    json.dump(side,open(ROOT+c["out"]+".gate.json","w"),indent=1)
    print(c["label"],report[c["label"]])
json.dump(report,open(ROOT+"proof/redraw11-c-process.json","w"),indent=1)
print("signed — Muse Cape")
