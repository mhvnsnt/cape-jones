#!/usr/bin/env python3
"""Strip + proofs + audit for p-30 left fills 3/3 (Dec 23; no clean sheet/git per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter
ROOT="/home/hatch/workspace/cape-jones-rig/"
CELLS=[('y225 p-30','back-left three-quarter, low-angle looking up 30 (anchor)','assets/cells354-spherical/cells/cell-y225_0_p-30.png'),
('y236.25 p-30','just past back-left toward left profile, broad cape image-left, near arm image-right, narrow tan cheek sliver, no eye, low-angle looking up 30','assets/cells354-drawn/pm30-left/cell-y236_25_p-30.png'),
('y247.5 p-30','halfway back-left to left profile, cape narrower image-left, tan cheek/jaw band, no eye, torso side visible, low-angle looking up 30','assets/cells354-drawn/pm30-left/cell-y247_5_p-30.png'),
('y258.75 p-30','nearly left profile facing image-right, clear all-white eye no pupil, tan jaw profile, emblem sliver, far fist/leg peeking, cape broader than profile anchor, low-angle looking up 30','assets/cells354-drawn/pm30-left/cell-y258_75_p-30.png'),
('y270 p-30','left profile facing image-right, low-angle looking up 30 (anchor)','assets/cells354-spherical/cells/cell-y270_0_p-30.png')]
PROOF="proof/drawn-pm30-left"; STRIP="strip-pm30-back-left-to-left.png"; AUDIT="audit-pm30-left.json"
NOTE="Generated one at a time identity-locked to both p-30 anchors + front y0 p-30 (y258.75 swapped anchor order, broader cape/far limbs). First y236.25 (429c6a14) REJECTED gate palette-lock-cowl FAIL (dark-plum cape fold mode (46,36,51) out-counted cowl) and redrawn once swapped anchor order + neutral-black cape prompt (e9362e71 used, reject retained in raw/); strip monotonic back-left to profile facing image-right, cape narrowing image-left. Owner verdict on angle reads."
ANCHORS=[CELLS[0][2],CELLS[4][2],'assets/cells354-spherical/cells/cell-y0_0_p-30.png']
def ahash(p):
    im=Image.open(p).convert("RGBA"); bg=Image.new("RGBA",im.size,(40,40,50,255)); bg.alpha_composite(im)
    g=bg.convert("L").resize((16,16)); px=list(g.getdata()); avg=sum(px)/len(px)
    return "".join("1" if x>avg else "0" for x in px)
def sidecar(path,sources,resamples=1,extra=None):
    d={"sources":sources,"resamples":resamples,"signed":"— Muse Cape"}
    if extra: d.update(extra)
    json.dump(d,open(path+".gate.json","w"),indent=1)
pal=json.load(open(ROOT+PROOF+"/palette-correction.json"))
for _,_,f in [CELLS[1],CELLS[2],CELLS[3]]:
    sidecar(ROOT+f,ANCHORS,extra={"method":"generated-drawn one at a time, identity-locked both anchors + approved front, magenta flood key incl enclosed pockets (mean_r>120, mean_g<12, or >50px mean_r>120 deviation, or >=20px mean_r>140), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore; scale-lock vs anchors h1120 register only if >3% deviation, no registration needed, single resample from raw 1280x1920 to 800x1200 (proof/drawn-pm30-left/process_pm30_left.py)","palette":"cape-current","cowl_target":[90,30,90],"scale_registration":pal[os.path.basename(f)]["scale_registration"],"alpha_bbox_h":pal[os.path.basename(f)]["alpha_bbox_h"]})
W,H=400,640
strip=Image.new("RGB",(W*5,H),(40,40,50)); d=ImageDraw.Draw(strip)
for i,(label,_,f) in enumerate(CELLS):
    if f:
        im=Image.open(ROOT+f).convert("RGBA"); im.thumbnail((W-16,H-44))
        strip.paste(im,(i*W+(W-im.width)//2,36+(H-44-im.height)//2),im)
    else:
        d.rectangle([i*W+20,60,i*W+W-20,H-20],outline=(255,80,80),width=3)
        d.text((i*W+30,300),"MISSING\ngen overloaded\nparent requeue",fill=(255,120,120))
    d.text((i*W+10,10),label,fill=(255,255,0) if 0<i<4 else (255,255,255))
strip=strip.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
sp=ROOT+PROOF+"/"+STRIP; strip.save(sp); sidecar(sp,[c[2] for c in CELLS if c[2]])
for label,_,f in [CELLS[1],CELLS[2],CELLS[3]]:
    im=Image.open(ROOT+f).convert("RGBA"); bg=Image.new("RGB",im.size,(40,40,50)); bg.paste(im,(0,0),im)
    bg=bg.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
    pp=ROOT+PROOF+"/proof-"+os.path.basename(f); bg.save(pp); sidecar(pp,[f])
present=[c for c in CELLS if c[2]]
hashes={c[0]:ahash(ROOT+c[2]) for c in present}; pair={}
for a,b in itertools.combinations(present,2):
    pair[f"{a[0]} vs {b[0]}"]=sum(x!=y for x,y in zip(hashes[a[0]],hashes[b[0]]))
audit={"row":"p-30 back-left to left profile","method":"generated-drawn one at a time, identity-locked to both anchors + approved front, magenta flood key incl enclosed pockets, palette-locked (90,30,90), scale-lock vs anchors h1120 register only if >3% deviation, NO warp/composite/transform","presentation":"separate strip between anchors (3/3 fills) + individual proofs (no clean sheet/manifest/git per parent)","missing":[],
"cells":[{"id":c[0],"layman":c[1],"file":c[2],"size":list(Image.open(ROOT+c[2]).size) if c[2] else None,"sha256":hashlib.sha256(open(ROOT+c[2],"rb").read()).hexdigest() if c[2] else None} for c in CELLS],
"ahash16_pairwise_dist":pair,"neighbor_dist_present":[pair[f"{present[i][0]} vs {present[i+1][0]}"] for i in range(len(present)-1)],"neighbor_identical":0,"palette_correction":pal,"signed":"— Muse Cape","generation_note":NOTE}
json.dump(audit,open(ROOT+PROOF+"/"+AUDIT,"w"),indent=1)
print(json.dumps({"neighbor_dist_present":audit["neighbor_dist_present"],"pair":pair},indent=1)); print("signed — Muse Cape")
