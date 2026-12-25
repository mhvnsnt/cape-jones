#!/usr/bin/env python3
"""ONE magenta-dominance key only, no other processing. RGB untouched.
bg_like: g<90 & r>g+80 & b>g+60 & r>110 (cowl 90,30,90 safe: r<=110).
Alpha binary 0/255. — Muse Cape (raw-alpha regen ib14-17 lane)"""
import numpy as np, shutil
from PIL import Image
GEN={
14:"media-generation-single-panel-only-exactly-one-0-ad2a1b43-8e7f-4a80-bffb-cf1375f9401f.webp",
15:"media-generation-single-panel-only-exactly-one-0-02fba715-704b-404f-87d8-96bba99b8da4.webp",
16:"media-generation-single-panel-only-exactly-one-0-60b34dcf-7da9-4f1b-90fd-c4a2bb4d5a1b.webp",
17:"media-generation-single-panel-only-exactly-one-0-9197bafe-102a-4a5a-b640-67861e3516c9.webp"}
for ib,name in GEN.items():
    a=np.asarray(Image.open(f"proof/raw-ib/regen-14-17/gen/{name}").convert("RGB")).astype(int)
    assert a.shape==(1200,800,3), a.shape
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    bg=(g<90)&(r>g+80)&(b>g+60)&(r>110)
    alpha=np.where(bg,0,255).astype(np.uint8)
    out=np.dstack([a.astype(np.uint8),alpha])
    p=f"proof/raw-ib/regen-14-17/ib-{ib:03d}.png"
    Image.fromarray(out,"RGBA").save(p)
    shutil.copy(f"assets/inbetween-raw/ib-{ib:03d}.png.gate.json",p+".gate.json")
    ys,xs=np.where(alpha>10)
    print(p,"bbox x",xs.min(),xs.max(),"y",ys.min(),ys.max(),
          "margins L",xs.min(),"R",799-xs.max(),"T",ys.min(),"B",1199-ys.max(),
          "keyed",int(bg.sum()))
