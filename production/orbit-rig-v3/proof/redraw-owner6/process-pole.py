#!/usr/bin/env python3
"""Owner-rejected Dec24 pole redraw (y0/y120/y240 p+82.5): magenta flood key incl
enclosed pockets, cowl mode correction to (90,30,90) preserving 55% shading
variation (prior 25% flattening read as purple blob), alpha restore, uniform
scale registration to prior placement height/bottom in SINGLE resample from raw,
unsharp RGB 60x3. Generated drawn one at a time, no warp/composite. — Muse Cape"""
import json, collections, hashlib, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage
ROOT="/home/hatch/workspace/cape-jones-rig/"
TARGET=(90,30,90)
CELLS=[
 dict(label="y0 p+82.5", n=355, out="assets/cells354-drawn/redraw-owner6/cell-y0_0_p+82_5-redraw-owner6.png",
  raw="assets/cells354-drawn/redraw-owner6/raw/media-generation-draw-one-single-full-body-cart-0-dacb0b20-f889-4969-98c2-e2e03d393919.webp",
  sources=["assets/cells354-spherical/cells/cell-pole-top_p+90.png","assets/cells354-spherical/cells/cell-y0_0_p+75.png"],
  interp={"h":728,"bottom":964,"basis":"pole-top h700 / y0 p+75 h756 midpoint; prior placement retained"},
  strip=[("y0 p+75","assets/cells354-spherical/cells/cell-y0_0_p+75.png"),("NEW y0 p+82.5",None),("pole-top p+90","assets/cells354-spherical/cells/cell-pole-top_p+90.png")],
  strip_out="proof/redraw-owner6/strip-pole-y0-p82_5.png"),
 dict(label="y120 p+82.5", n=356, out="assets/cells354-drawn/redraw-owner6/cell-y120_0_p+82_5-redraw-owner6.png",
  raw="assets/cells354-drawn/redraw-owner6/raw/media-generation-draw-one-single-full-body-cart-0-3d1f7f1f-dea0-472b-be20-5c9a37f3a2b2.webp",
  rejected_raw="assets/cells354-drawn/redraw-owner6/raw/media-generation-draw-one-single-full-body-cart-0-b4a78f96-9575-4b07-9eb7-c66e09af42ea.webp (cape off back, not used)",
  sources=["assets/cells354-spherical/cells/cell-pole-top_p+90.png","assets/cells354-drawn/p75-back-right/cell-y112_5_p+75.png","assets/cells354-drawn/p75-back-right/cell-y123_75_p+75.png"],
  interp={"h":854,"bottom":1018,"basis":"p+75 neighbors h1007 toward pole-top h700; prior placement retained"},
  strip=[("y112.5 p+75","assets/cells354-drawn/p75-back-right/cell-y112_5_p+75.png"),("NEW y120 p+82.5",None),("y123.75 p+75","assets/cells354-drawn/p75-back-right/cell-y123_75_p+75.png"),("pole-top p+90","assets/cells354-spherical/cells/cell-pole-top_p+90.png")],
  strip_out="proof/redraw-owner6/strip-pole-y120-p82_5.png"),
 dict(label="y240 p+82.5", n=357, out="assets/cells354-drawn/redraw-owner6/cell-y240_0_p+82_5-redraw-owner6.png",
  raw="assets/cells354-drawn/redraw-owner6/raw/media-generation-draw-one-single-full-body-cart-0-ef1d7499-9afb-4230-91dd-b2328c2c35bf.webp",
  sources=["assets/cells354-spherical/cells/cell-pole-top_p+90.png","assets/cells354-drawn/p75-left/cell-y236_25_p+75.png","assets/cells354-drawn/p75-left/cell-y247_5_p+75.png"],
  interp={"h":815,"bottom":1004,"basis":"p+75 neighbors h930/886 toward pole-top h700; prior placement retained"},
  strip=[("y236.25 p+75","assets/cells354-drawn/p75-left/cell-y236_25_p+75.png"),("NEW y240 p+82.5",None),("y247.5 p+75","assets/cells354-drawn/p75-left/cell-y247_5_p+75.png"),("pole-top p+90","assets/cells354-spherical/cells/cell-pole-top_p+90.png")],
  strip_out="proof/redraw-owner6/strip-pole-y240-p82_5.png"),
]
def purple_mask(a):
    rgb=a[:,:,:3]; r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    return (a[:,:,3]>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(rgb.max(axis=2)>35)
def mode_of(a,mask):
    return collections.Counter(map(tuple,a[:,:,:3][mask].tolist())).most_common(1)[0][0]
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
        corrected=tgt+(rgb[region]-src)*0.55
        rgb[region]=rgb[region]*(1-w)+corrected*w
    out[:,:,:3]=np.clip(rgb,0,255); out[:,:,3][mask]=255; out[out[:,:,3]==0,:3]=0
    # magenta despill: fringe px brighter than any cowl tone capped to purple range
    rr,gg,bb=out[:,:,0],out[:,:,1],out[:,:,2]
    spill=(out[:,:,3]>0)&(rr>140)&(bb>140)&(gg<70)
    rr[spill]=np.minimum(rr[spill],135); bb[spill]=np.minimum(bb[spill],145); out[:,:,0]=rr; out[:,:,2]=bb
    im=Image.fromarray(out.astype(np.uint8),"RGBA")
    bb0=im.getchannel("A").getbbox(); raw_h=bb0[3]-bb0[1]; raw_w=bb0[2]-bb0[0]
    scale=c["interp"]["h"]/raw_h; nw=round(raw_w*scale)
    crop=im.crop(bb0).resize((nw,c["interp"]["h"]),Image.LANCZOS)
    canvas=Image.new("RGBA",(800,1200),(0,0,0,0))
    canvas.alpha_composite(crop,((800-nw)//2,c["interp"]["bottom"]-c["interp"]["h"]))
    for _ in range(3):
        rr_,gg_,bb_,aa_=canvas.split()
        rgb2=Image.merge("RGB",(rr_,gg_,bb_)).filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
        canvas=Image.merge("RGBA",(*rgb2.split(),aa_))
    # post-unsharp magenta despill (unsharp overshoot re-creates fringe)
    ca=np.array(canvas).astype(float)
    spill=(ca[:,:,3]>0)&(ca[:,:,0]>140)&(ca[:,:,2]>140)&(ca[:,:,1]<70)
    ca[:,:,0][spill]=np.minimum(ca[:,:,0][spill],135)
    # chained indexing above is a no-op in numpy; do it via channel views:
    rch=ca[:,:,0]; rch[spill]=np.minimum(rch[spill],135); ca[:,:,0]=rch
    bch=ca[:,:,2]; bch[spill]=np.minimum(bch[spill],145); ca[:,:,2]=bch
    canvas=Image.fromarray(ca.astype(np.uint8),"RGBA")
    canvas.save(ROOT+c["out"])
    a2=np.array(canvas).astype(float); m2=purple_mask(a2)
    inter2=ndimage.binary_erosion(m2,iterations=3)
    bb=canvas.getchannel("A").getbbox()
    semi=int(((a2[:,:,3]>20)&(a2[:,:,3]<235)&m2).sum())
    magenta=int(((a2[:,:,3]>200)&(a2[:,:,0]>150)&(a2[:,:,1]<60)&(a2[:,:,2]>150)).sum())
    report[c["label"]]={"n":c["n"],"file":c["out"],"raw":c["raw"],"rejected_raw":c.get("rejected_raw"),
      "archived_rejected":f"assets/superseded-do-not-use/owner-rejected-dec24/cell-y{c['label'].split()[0][1:]}_0_p+82_5-owner-rejected.png",
      "sources":c["sources"],"cowl_target":list(TARGET),"cowl_before_mode":before,
      "cowl_after_mode":mode_of(a2,inter2 if inter2.sum()>=200 else m2),
      "semi_transparent_purple_px":semi,"magenta_residue_px":magenta,
      "enclosed_magenta_pocket_px_keyed":pocket_px,"raw_bbox":list(bb0),"scale":round(scale,4),
      "interp":c["interp"],"bbox_after":list(bb),"height_after":bb[3]-bb[1],"width_after":bb[2]-bb[0],
      "sha256":hashlib.sha256(open(ROOT+c["out"],"rb").read()).hexdigest()}
    side={"sources":c["sources"],"resamples":1,"signed":"— Muse Cape",
      "method":f"owner-rejected Dec24 redraw, generated-drawn one at a time serially, identity-locked pole-top + p+75 neighbors {c['sources']}, near-top-down p+82.5 full body readable normal head proportion, magenta flood key incl enclosed pockets, no warp/composite/transform; cowl mode correction to (90,30,90) preserving 55% shading + alpha restore, uniform scale registration to height {c['interp']['h']} single resample from raw 1024x1536, unsharp RGB 60x3 (proof/redraw-owner6/process-pole.py)",
      "palette":"cape-current","cowl_target":list(TARGET)}
    json.dump(side,open(ROOT+c["out"]+".gate.json","w"),indent=1)
    # neighbor strip
    tiles=[]
    for label,path in c["strip"]:
        p=path or c["out"]
        tiles.append((label,Image.open(ROOT+p).convert("RGBA")))
    W=400; H=600
    strip=Image.new("RGBA",(W*len(tiles),H+40),(255,255,255,255))
    d=ImageDraw.Draw(strip)
    for i,(label,im2) in enumerate(tiles):
        t=im2.resize((W,H),Image.LANCZOS)
        bgc=Image.new("RGBA",(W,H),(255,255,255,255)); bgc.alpha_composite(t)
        strip.paste(bgc,(i*W,40)); d.text((i*W+10,12),label,fill=(0,0,0,255))
        if label.startswith("NEW"): d.rectangle([i*W+2,40,i*W+W-3,H+38],outline=(200,0,0,255),width=4)
    strip.convert("RGB").save(ROOT+c["strip_out"])
    print(c["label"],report[c["label"]]["cowl_before_mode"],"->",report[c["label"]]["cowl_after_mode"],"bbox",bb,"semi",semi,"magenta",magenta)
json.dump({"cells":report,"signed":"— Muse Cape","note":"manifest/sheet/video NOT edited; not pushed"},open(ROOT+"proof/redraw-owner6/audit-pole.json","w"),indent=1)
print("signed — Muse Cape")
