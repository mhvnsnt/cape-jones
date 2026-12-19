#!/usr/bin/env python3
"""Extract exploded cutout parts from owner-supplied sheets: white key,
largest connected component per named region, clean shaped alpha."""
import pathlib, json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ROOT=pathlib.Path.home()/"workspace/cape-dancers-rigjones-v3-dec19"
SHEETS={
"VELVET":("sheets/velvet-cutout-sheet.jpg",{
 "HAIR_BACK":(.14,.12,.37,.42),"HAIR_FRONT":(.42,.17,.54,.34),"HEAD":(.595,.17,.695,.40),
 "NECK":(.74,.20,.815,.35),"TORSO_UPPER":(.05,.48,.16,.74),"PELVIS":(.175,.52,.29,.74),
 "UARM_L":(.31,.54,.365,.74),"UARM_R":(.38,.54,.435,.74),"FARM_L":(.465,.55,.515,.74),"FARM_R":(.535,.55,.585,.74),
 "THIGH_L":(.615,.47,.695,.76),"THIGH_R":(.71,.47,.79,.76),"CALF_L":(.835,.39,.885,.63),"CALF_R":(.915,.39,.965,.63),
 "HEEL_L":(.825,.65,.885,.78),"HEEL_R":(.91,.65,.97,.78)}),
"ROXIE":("sheets/roxie-cutout-sheet.jpg",{
 "HAIR_BACK":(.015,.12,.195,.55),"HAIR_FRONT":(.20,.14,.30,.29),"HEAD":(.205,.32,.295,.57),
 "NECK":(.055,.60,.145,.73),"PENDANT":(.21,.63,.29,.75),"TORSO_UPPER":(.325,.12,.475,.44),
 "PELVIS":(.315,.47,.475,.78),"UARM_L":(.55,.17,.60,.42),"UARM_R":(.61,.17,.66,.42),
 "FARM_L":(.55,.43,.595,.66),"FARM_R":(.615,.43,.66,.66),"THIGH_L":(.76,.12,.83,.43),
 "THIGH_R":(.865,.12,.935,.43),"CALF_L":(.765,.44,.82,.70),"CALF_R":(.87,.44,.925,.70),
 "HEEL_L":(.755,.70,.83,.855),"HEEL_R":(.86,.70,.935,.855)}),
"SABLE":("sheets/sable-cutout-sheet.jpg",{
 "UARM_L":(.09,.19,.175,.38),"FARM_L":(.09,.38,.165,.52),"THIGH_L":(.20,.32,.275,.59),
 "CALF_L":(.21,.60,.265,.79),"HEEL_L":(.20,.79,.27,.925),"HAIR_BACK":(.295,.19,.42,.46),
 "HEAD":(.435,.19,.555,.46),"HAIR_FRONT":(.575,.20,.70,.46),"NECK":(.475,.44,.545,.54),
 "TORSO_UPPER":(.30,.55,.435,.85),"STRAPS_X":(.445,.58,.565,.76),"PELVIS":(.575,.57,.71,.73),
 "THIGH_R":(.735,.32,.805,.59),"CALF_R":(.74,.60,.80,.79),"HEEL_R":(.735,.79,.805,.925),
 "UARM_R":(.815,.19,.885,.38),"FARM_R":(.83,.38,.895,.52)}),
}
# swap rows: hands 6 + visemes 6 (+ sable eyes 4), normalized boxes per sheet
SWAPS={
"VELVET":{"HAND":[(.045+i*.082,.855,.115+i*.082,.955) for i in range(6)],
          "MOUTH":[(.54+i*.075,.875,.605+i*.075,.945) for i in range(6)]},
"ROXIE":{"HAND":[(.025+i*.082,.86,.095+i*.082,.95) for i in range(6)],
         "MOUTH":[(.525+i*.079,.855,.595+i*.079,.94) for i in range(6)]},
"SABLE":{"HAND":[(.03+i*.062,.925,.09+i*.062,.99) for i in range(6)],
         "EYE":[(.425+i*.068,.915,.485+i*.068,.975) for i in range(4)],
         "MOUTH":[(.715+i*.046,.915,.758+i*.046,.975) for i in range(6)]},
}
def extract(img,box,part=''):
    W,H=img.size; x0,y0,x1,y1=[int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)]
    crop=img.crop((x0,y0,x1,y1)); a=np.asarray(crop).astype(np.int16)
    white=(a[...,0]>238)&(a[...,1]>238)&(a[...,2]>238)
    fg=~white
    lab,n=ndimage.label(fg)
    if n==0: raise ValueError(box)
    sizes=ndimage.sum(fg,lab,range(1,n+1)); keep=1+int(np.argmax(sizes))
    # keep components touching/near largest (straps, necklace chain pieces)
    mask=np.isin(lab,[keep])
    if part.startswith('HEEL'):
        mask=np.isin(lab,[i for i,sz in enumerate(sizes,1) if sz>250])
    dil=ndimage.binary_dilation(mask,iterations=6)
    for i,s in enumerate(sizes,1):
        if i!=keep and s>40 and (dil&(lab==i)).any(): mask|=lab==i
    alpha=np.where(mask,255,0).astype(np.uint8)
    out=Image.fromarray(np.dstack([a.astype(np.uint8),alpha]),"RGBA")
    out.putalpha(out.split()[3].filter(ImageFilter.GaussianBlur(0.7)))
    bb=out.split()[3].point(lambda v:255 if v>20 else 0).getbbox()
    return out.crop(bb)
for name,(path,parts) in SHEETS.items():
    img=Image.open(ROOT/path).convert("RGB")
    outdir=ROOT/"rigs"/f"CH_{name}_RIG_V3"; outdir.mkdir(parents=True,exist_ok=True)
    meta={}
    allparts=dict(parts)
    for kind,boxes in SWAPS[name].items():
        for i,b in enumerate(boxes): allparts[f"{kind}_{i+1:02d}"]=b
    for part,box in allparts.items():
        im=extract(img,box,part)
        fname=f"{name}_{part}_01.png"; im.save(outdir/fname)
        meta[part]={"file":fname,"size":im.size,"sheet_box_norm":box}
        print(name,part,im.size)
    json.dump(meta,open(outdir/"parts.json","w"),indent=1)
print("done")
