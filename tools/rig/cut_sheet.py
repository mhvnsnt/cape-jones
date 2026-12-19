#!/usr/bin/env python3
"""Cut an exploded puppet sheet into clean-alpha pieces. NO square crops:
white/near-white background is flood-keyed, pieces are connected components
of the ink mask, each exported with alpha following the art silhouette.
Usage: cut_sheet.py sheet.jpg outdir/ PREFIX"""
import sys, pathlib, json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
src,out,prefix=sys.argv[1],pathlib.Path(sys.argv[2]),sys.argv[3]
out.mkdir(parents=True,exist_ok=True)
im=Image.open(src).convert("RGB"); a=np.asarray(im).astype(int)
# background = near-white connected to border (labels/text excluded by size+shape filters below)
nearwhite=(a.min(axis=2)>232)
lab,n=ndimage.label(nearwhite)
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bg=np.isin(lab,list(border))
ink=~bg
ink=ndimage.binary_closing(ink,iterations=2)
lab,n=ndimage.label(ink)
objs=ndimage.find_objects(lab); pieces=[]
for i,sl in enumerate(objs,1):
    h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start; area=int((lab[sl]==i).sum())
    if area<2500 or h<28 or w<18: continue          # text labels, dots, specks
    if w>im.width*0.55 and h<90: continue            # title bars
    mask=(lab[sl]==i)
    # alpha from distance-to-white inside component, feathered 1px: clean AA edge, no fringe
    sub=a[sl]; whiteness=sub.min(axis=2)
    alpha=np.where(mask,np.clip((248-whiteness)*6,0,255),0).astype(np.uint8)
    alpha=np.asarray(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.7)))
    rgba=np.dstack([sub.astype(np.uint8),alpha])
    # decontaminate fringe: un-multiply white from semi-transparent pixels
    af=alpha.astype(float)[...,None]/255.0
    rgb=np.clip((rgba[...,:3].astype(float)-(1-af)*255)/np.maximum(af,0.05),0,255)
    rgba[...,:3]=np.where(af>0.03,rgb,0).astype(np.uint8)
    name=f"{prefix}_piece_{len(pieces)+1:02d}.png"
    Image.fromarray(rgba).save(out/name)
    pieces.append({"file":name,"sheet_bbox":[int(sl[1].start),int(sl[0].start),int(w),int(h)],"area":area})
json.dump({"source":src,"pieces":pieces},open(out/"pieces.json","w"),indent=1)
print(f"cut {len(pieces)} clean-alpha pieces -> {out}")
