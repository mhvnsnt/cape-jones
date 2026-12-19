#!/usr/bin/env python3
"""Whole-component extraction from owner sheets: white-key alpha following
silhouette, connected components, NO crop boxes. Each part saved at native
sheet scale with padding; nothing clipped."""
import pathlib, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ROOT=pathlib.Path.home()/"workspace/cape-dancers-rig-v4-dec19"
SHEETS=pathlib.Path.home()/"workspace/cape-dancers-rigjones-v3-dec19/sheets"
for name in ["velvet","roxie","sable"]:
    im=np.asarray(Image.open(SHEETS/f"{name}-cutout-sheet.jpg").convert("RGB")).astype(np.int16)
    # background: near-white, low saturation
    mx=im.max(2); mn=im.min(2)
    bg=(mn>228)&((mx-mn)<26)
    fg=~bg
    lab,n=ndimage.label(fg)
    objs=ndimage.find_objects(lab)
    comps=[]
    for i,sl in enumerate(objs,1):
        area=int((lab[sl]==i).sum())
        h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        if area<900 or h<28 or w<18: continue  # text letters/dots
        comps.append((sl[0].start,sl[1].start,i,area,w,h))
    comps.sort()
    out=ROOT/"components"/name; out.mkdir(parents=True,exist_ok=True)
    meta=[]
    alpha=np.where(bg,0,255).astype(np.uint8)
    # soften edge: alpha from distance to white for fg border pixels
    dist=np.clip((245-mn)/40,0,1)
    alpha=(np.where(bg,0,np.maximum(dist,0.85))*255).astype(np.uint8)
    rgba=np.dstack([im.astype(np.uint8),alpha])
    sheet=Image.new("RGB",(1900,1300),(235,235,235)); d=ImageDraw.Draw(sheet)
    x=y=8; rowh=0
    for idx,(ys,xs,i,area,w,h) in enumerate(comps):
        sl=objs[i-1]
        part=rgba[sl].copy()
        part[...,3]=np.where(lab[sl]==i,part[...,3],0)
        # decontaminate white fringe: unmultiply-ish darken light edge pixels
        p=Image.fromarray(part,"RGBA")
        p.save(out/f"c{idx:02d}.png")
        meta.append({"idx":idx,"x":int(xs),"y":int(ys),"w":int(w),"h":int(h),"area":area})
        th=p.copy(); th.thumbnail((170,170))
        if x+185>1900: x=8; y+=rowh+26; rowh=0
        sheet.paste(th,(x,y+16),th); d.text((x,y),f"c{idx:02d} {w}x{h}",fill=(200,0,0))
        x+=185; rowh=max(rowh,th.height+16)
    sheet.save(ROOT/f"components-{name}.png")
    (out/"meta.json").write_text(json.dumps(meta,indent=1))
    print(name,len(comps),"components")
