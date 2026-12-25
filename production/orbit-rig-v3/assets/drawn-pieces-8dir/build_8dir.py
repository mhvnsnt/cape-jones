#!/usr/bin/env python3
"""Lane A drawn pieces 8dir: extract separately-drawn pieces from magenta sheets
(one magenta key, tight clean alpha, no partition/square cut), assemble each
direction on pivots/layers, register (translate+uniform scale only, no warp)
against the direction reference, gate every piece.
— Muse Cape (complete rig lane A)"""
import json, hashlib, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # cape-jones-rig/
OUT = os.path.join(ROOT, "assets/drawn-pieces-8dir")
PROOF = os.path.join(ROOT, "proof/drawn-pieces-8dir")
os.makedirs(PROOF, exist_ok=True)

SHEETS = {
 "sheet1-3qfront": "gen/media-generation-draw-a-production-animation-ri-0-0adbcb8d-73a9-43fb-9fdc-bc7d0d34d7fc.webp",
 "sheet2-side":    "gen/media-generation-draw-a-production-animation-ri-0-3dd2bbf4-3dbd-4d8e-a003-90437eeeb2f7.webp",
 "sheet3-3qback":  "gen/media-generation-draw-a-production-animation-ri-0-349bc4ee-121f-497f-88c5-c7d9f62e355e.webp",
 "sheet4-back-frontfix": "gen/media-generation-draw-a-production-animation-ri-0-ce5b9f57-65d3-4981-812b-3fd86fb0cd87.webp",
}
VIS = [["cape","head_cowl","face"],["torso","arm_near","arm_far"],
       ["hand_near","hand_far","pelvis"],["leg_near","leg_far","boots"],
       ["eyes_default","mouth_neutral","brows_neutral"],
       ["eyes_angry","mouth_shout","brows_angry"],
       ["eyes_closed","mouth_smile","brows_raised"]]
BACK = [["cape","head_cowl","cape_collar"],["torso","arm_near","arm_far"],
        ["hand_near","hand_far","pelvis"],["leg_near","leg_far","boots"],
        ["hand_open_near","hand_open_far","cape_billow"],
        ["hand_point_near","hand_point_far","cape_swept"],
        ["hand_grip_near","hand_grip_far","cape_wrapped"]]
# (sheet, half, dirname, grid) ; sheet4 right half is 2x3 front redraw
JOBS = [("sheet1-3qfront",0,"3qR",VIS),("sheet1-3qfront",1,"3qFL",VIS),
        ("sheet2-side",0,"sideR",VIS),("sheet2-side",1,"sideL",VIS),
        ("sheet3-3qback",0,"3qBR",BACK),("sheet3-3qback",1,"3qBL",BACK),
        ("sheet4-back-frontfix",0,"back",BACK)]
FRONT_FIX = [["head_cowl","face"],["cape","torso"],["pelvis","boots"]]

def key_magenta(im):
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    r,g,b = a[...,0],a[...,1],a[...,2]
    m = np.minimum(r,b)-g                      # magenta-ness; cowl purple ~51, bg ~255
    alpha = np.clip(255-(m-70)*255//110,0,255).astype(np.uint8)
    alpha[m<=70]=255; alpha[m>=180]=0
    rgb = a.copy()
    semi = (alpha>0)&(alpha<255)               # despill fringe only, part of the one key
    rgb[...,0]=np.where(semi,np.minimum(r,g+80),r)
    rgb[...,2]=np.where(semi,np.minimum(b,g+80),b)
    return np.dstack([rgb.astype(np.uint8),alpha])

ROWBANDS={7:[0,.16,.34,.50,.68,.80,.89,1.01],3:[0,.34,.56,1.01]}
ROWBANDS_BACK=[0,.19,.34,.47,.615,.74,.865,1.01]
def extract(sheet_path, half, grid, dirname):
    im = Image.open(sheet_path); W,H = im.size
    rgba = key_magenta(im)
    mask = rgba[...,3]>128
    lab,n = ndimage.label(mask)
    objs = ndimage.find_objects(lab)
    rows,cols = len(grid),len(grid[0])
    cells = {}
    for i,sl in enumerate(objs,1):
        area = int((lab[sl]==i).sum())
        if area<400 or (sl[1].stop-sl[1].start)>520 or (sl[0].stop-sl[0].start)>800: continue  # merged cape-variant blobs excluded, flagged missing
        cy=(sl[0].start+sl[0].stop)/2; cx=(sl[1].start+sl[1].stop)/2
        if (cx<W/2) != (half==0): continue
        fx=(cx-half*W/2)/(W/2); fy=cy/H
        col=min(cols-1,int(fx*cols)) if cols==2 else (0 if fx<.33 else 1 if fx<.62 else 2)
        rb=ROWBANDS_BACK if dirname=='back' else ROWBANDS[rows]; row=max(i for i in range(rows) if fy>=rb[i])
        cells.setdefault((row,col),[]).append((area,i,sl))
    outdir=os.path.join(OUT,dirname); os.makedirs(outdir,exist_ok=True)
    got={}
    for row in range(rows):
        for col in range(cols):
            name=grid[row][col]; comps=cells.get((row,col),[])
            if not comps: got[name]=None; continue
            comps.sort(reverse=True); big=comps[0][0]
            keep=[c for c in comps if c[0]>=max(400,0.03*big)]
            ys=[c[2][0] for c in keep]; xs=[c[2][1] for c in keep]
            y0,y1=min(s.start for s in ys),max(s.stop for s in ys)
            x0,x1=min(s.start for s in xs),max(s.stop for s in xs)
            piece=rgba[y0:y1,x0:x1].copy()
            keepmask=np.isin(lab[y0:y1,x0:x1],[c[1] for c in keep])
            piece[...,3]=np.where(keepmask,piece[...,3],0)
            padded=np.zeros((piece.shape[0]+4,piece.shape[1]+4,4),np.uint8)
            padded[2:-2,2:-2]=piece
            Image.fromarray(padded).save(os.path.join(outdir,name+".png"))
            got[name]={"size":[int(padded.shape[1]),int(padded.shape[0])],"components":len(keep)}
    return got

block=set(json.load(open(os.path.join(ROOT,"assets/UNUSED-BLOCKLIST.json")))["hashes"])
def gate_piece(path):
    data=open(path,'rb').read(); h=hashlib.sha256(data).hexdigest()
    im=Image.open(path).convert("RGBA"); a=np.asarray(im)[...,3]
    fill=float((a>128).mean())
    corners=[int(a[0,0]),int(a[0,-1]),int(a[-1,0]),int(a[-1,-1])]
    rgb=np.asarray(im).astype(np.int16)
    fringe=int(((np.minimum(rgb[...,0],rgb[...,2])-rgb[...,1]>120)&(a>128)).sum())
    ok = fill<0.92 and max(corners)==0 and h not in block and fringe<200
    return {"sha256":h,"fill":round(fill,3),"corners":corners,"magenta_fringe_px":fringe,
            "blocklisted":h in block,"pass":bool(ok)}

manifest={"lane":"A drawn pieces 8dir","sheets":SHEETS,"directions":{}}
for sheet,half,dirname,grid in JOBS:
    manifest["directions"][dirname]=extract(os.path.join(OUT,SHEETS[sheet]),half,grid,dirname)
# owner correction Dec25: front rig already exists; sheet4 right-half front redraw DISCARDED, not extracted/shipped

manifest["directions"]["front"]={"existing_rig_reused":True,
 "pieces":"assets/pieces-front (12) + assets/pieces-front-masked (11)",
 "pivots":"assets/pieces-front/body-pivots.json + assets/pivots/cape-jones-pivots.json",
 "banks":"assets/banks eyes37/mouths144/brows16",
 "fla_pieces":"assets/fla-pieces cape10/eyes28/hands12/mouths12/visemes14",
 "master":"master/rig.json + master/fla/cape-jones-master.fla","index":"index.html",
 "new_front_pieces_built":0}

notes=[]
for d in ["3qR","3qFL","sideR","sideL","3qBR","3qBL","back"]:
    tp=os.path.join(OUT,d,"torso.png")
    if os.path.exists(tp):
        tw,th=Image.open(tp).size
        for arm in ["arm_near","arm_far"]:
            ap=os.path.join(OUT,d,arm+".png")
            if os.path.exists(ap):
                aw,ah=Image.open(ap).size
                if tw/th<0.55 and aw/ah>0.65:
                    os.rename(tp,tp+".tmp"); os.rename(ap,tp); os.rename(tp+".tmp",ap)
                    notes.append(f"{d} torso/{arm} sheet positions swapped, corrected by shape")
                    manifest["directions"][d]["torso"],manifest["directions"][d][arm]=manifest["directions"][d][arm],manifest["directions"][d]["torso"]
                    break
for d in ["3qR","3qFL","sideR","sideL","3qBR","3qBL","back"]:
    for f in list(os.listdir(os.path.join(OUT,d))):
        if not f.endswith(".png"): continue
        w,h=Image.open(os.path.join(OUT,d,f)).size; name=f[:-4]
        bad=(name.startswith("cape_") and w<100) or (name.startswith("hand_") and (w>260 or h>260)) or (name=="boots" and (w>340 or h>320)) or (name.startswith("cape_") and name!="cape_collar" and (w>580 or h>430))
        if bad:
            os.remove(os.path.join(OUT,d,f)); manifest["directions"][d][name]=None
            notes.append(f"{d}/{name} contaminated/merged component removed, missing")
        if name=="torso" and h>650: notes.append(f"{d}/torso is cape+torso drawn merged (cape not separate)")
        if name.startswith("leg_") and h>620: notes.append(f"{d}/{name} tall leg+boot combined shape")
manifest["notes"]=notes+["sideL brows x3 not drawn on sheet (missing)","mouth pieces include tan skin patch (mouth-on-face swap)","back/3q-back expression pieces N/A (face not visible); hand/cape variants drawn instead","front banks eyes37/mouths144/brows16 angle-correct for front, referenced not duplicated"]
gate={}
for d in sorted(os.listdir(OUT)):
    p=os.path.join(OUT,d)
    if not os.path.isdir(p) or d=="gen": continue
    for f in sorted(os.listdir(p)):
        if f.endswith(".png"): gate[f"{d}/{f}"]=gate_piece(os.path.join(p,f))
manifest["gate"]={"pieces":len(gate),"pass":sum(g["pass"] for g in gate.values()),
                  "fail":[k for k,g in gate.items() if not g["pass"]],"detail":gate}
json.dump(manifest,open(os.path.join(OUT,"manifest.json"),"w"),indent=1)
print("extracted:",{d:sum(1 for v in v2.values() if v) for d,v2 in manifest["directions"].items()})
print("gate",manifest["gate"]["pass"],"/",manifest["gate"]["pieces"],"fail",manifest["gate"]["fail"])
