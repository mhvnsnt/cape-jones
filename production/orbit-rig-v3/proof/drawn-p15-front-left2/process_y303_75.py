#!/usr/bin/env python3
"""Key + palette-lock retry cell y303.75 p+15 front-left2. Dec 23.
Same method as process_p15_front_left2.py: magenta flood key, enclosed
pockets, despill, cowl correction to (90,30,90), alpha restore, unsharp
RGB-only 60 x3. Raw native 800x1200, 0 resamples. NO warp/composite.
Merges entry into palette-correction.json (existing y315/326.25 kept).
— Muse Cape"""
import json, collections, hashlib
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ROOT="/home/hatch/workspace/cape-jones-rig/"
NAME="cell-y303_75_p+15.png"
UID="acd66586-a307-4629-8a2b-03f108711e1a"
TARGET=(90,30,90)
def purple_mask(a):
    rgb=a[:,:,:3]; r,g,b=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
    return (a[:,:,3]>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(rgb.max(axis=2)>35)
def mode_of(a,mask):
    return collections.Counter(map(tuple,a[:,:,:3][mask].tolist())).most_common(1)[0][0]
raw_path=ROOT+f"proof/drawn-p15-front-left2/raw/media-generation-draw-one-single-full-body-cart-0-{UID}.webp"
a=np.array(Image.open(raw_path).convert("RGB")).astype(float)
print("raw size",a.shape)
r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
bg_like=(g<90)&(r>g+80)&(b>g+60)&(r>110)
lab,n=ndimage.label(bg_like)
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bg=np.isin(lab,list(border)); enc=bg_like&~bg
lab_e,n_e=ndimage.label(enc); pocket_px=0
if n_e:
    means=ndimage.mean(r,lab_e,range(1,n_e+1))
    pocket=np.isin(lab_e,np.where(np.asarray(means)>140)[0]+1)
    pocket_px=int(pocket.sum()); bg=bg|pocket
print("enclosed magenta pocket px keyed:",pocket_px)
alpha=np.where(bg,0,255).astype(float)
fringe=ndimage.binary_dilation(bg,iterations=1)&~bg&bg_like
alpha[fringe]=0
out=np.dstack([a,alpha])
edge=ndimage.binary_dilation(bg,iterations=2)&(alpha>0)
for c in (0,2):
    cap=out[:,:,1]+60
    sel=edge&(out[:,:,c]>cap)&(out[:,:,1]<90)
    out[:,:,c][sel]=cap[sel]
mask=purple_mask(out); lab2,n2=ndimage.label(mask)
sizes=ndimage.sum(mask,lab2,range(1,n2+1))
comp=np.isin(lab2,np.argsort(-sizes)[:2]+1)
before_mode=mode_of(out,comp); before_mean=out[:,:,:3][comp].mean(axis=0)
dil=ndimage.binary_dilation(comp,iterations=2)
rgb=out[:,:,:3]; rr,gg,bb=rgb[:,:,0],rgb[:,:,1],rgb[:,:,2]
e2=dil&~comp&(out[:,:,3]>80)&(rr>=gg)&(bb>=gg)&(rgb.max(axis=2)>35)&(rgb.max(axis=2)<210)
src=np.array(before_mode,float); tgt=np.array(TARGET,float)
for region,w in ((comp,1.0),(e2,0.6)):
    corrected=tgt+(rgb[region]-src)*0.5
    rgb[region]=rgb[region]*(1-w)+corrected*w
out[:,:,:3]=np.clip(rgb,0,255); out[:,:,3][comp]=255
path=ROOT+"assets/cells354-drawn/p15-front-left2/"+NAME
Image.fromarray(out.astype(np.uint8),"RGBA").save(path)
# unsharp RGB-only x3 (same as lane)
im=Image.open(path).convert("RGBA")
for _ in range(3):
    r_,g_,b_,a_=im.split()
    rgbim=Image.merge("RGB",(r_,g_,b_)).filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
    im=Image.merge("RGBA",(*rgbim.split(),a_))
im.save(path)
a2=np.array(Image.open(path).convert("RGBA")).astype(float)
m2=purple_mask(a2); lab3,n3=ndimage.label(m2)
s3=ndimage.sum(m2,lab3,range(1,n3+1)); comp2=np.isin(lab3,np.argsort(-s3)[:2]+1)
semi=int(((a2[:,:,3]>20)&(a2[:,:,3]<235)&m2).sum())
ys,xs=np.where(a2[:,:,3]>10)
entry={"target":TARGET,"before_mode":before_mode,"before_mean":before_mean.round(1).tolist(),
 "after_mode":mode_of(a2,comp2),"after_mean":a2[:,:,:3][comp2].mean(axis=0).round(1).tolist(),
 "corrected_px":int(comp.sum()),"semi_transparent_purple_px":semi,
 "enclosed_magenta_pocket_px_keyed":pocket_px,
 "alpha_bbox":[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
 "sha256":hashlib.sha256(open(path,"rb").read()).hexdigest(),
 "unsharp":"RGB-only radius2 percent60 x3","raw":raw_path.split("cape-jones-rig/")[1]}
print(NAME,entry)
rep=json.load(open(ROOT+"proof/drawn-p15-front-left2/palette-correction.json"))
rep[NAME]=entry
json.dump(rep,open(ROOT+"proof/drawn-p15-front-left2/palette-correction.json","w"),indent=1)
print("signed — Muse Cape")
