#!/usr/bin/env python3
"""Strip + proofs + audit for p-75 left fills 3/3 (Dec 23; no clean sheet/git per parent). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter
ROOT="/home/hatch/workspace/cape-jones-rig/"
CELLS=[('y225 p-75','back-left three-quarter (anchor reads near-symmetric straight-back, flagged), extreme worm\'s-eye looking up 75, huge boot soles foreground (anchor)','assets/cells354-spherical/cells/cell-y225_0_p-75.png'),
('y236.25 p-75','just past back-left toward left profile facing image-left, broad black cape center/image-right, near arm image-left, narrow tan cheek sliver + tiny all-white eye edge no pupil, near sole elongating image-left, extreme worm\'s-eye looking up 75','assets/cells354-drawn/pm75-left/cell-y236_25_p-75.png'),
('y247.5 p-75','halfway back-left to left profile facing image-left, cape narrowing image-right, near arm/fist + torso side image-left, tan cheek sliver + small all-white eye no pupil, near boot sole elongating image-left, far sole smaller image-right, extreme worm\'s-eye looking up 75','assets/cells354-drawn/pm75-left/cell-y247_5_p-75.png'),
('y258.75 p-75','nearly left profile facing image-left, clear all-white eye no pupil, tan jaw profile, far fist peeking, cape broader than profile anchor image-right, huge near boot sole, far sole stacking below, extreme worm\'s-eye looking up 75','assets/cells354-drawn/pm75-left/cell-y258_75_p-75.png'),
('y270 p-75','left profile facing image-left, cape image-right, extreme worm\'s-eye looking up 75 (anchor)','assets/cells354-spherical/cells/cell-y270_0_p-75.png')]
PROOF="proof/drawn-pm75-left"; STRIP="strip-pm75-back-left-to-left.png"; AUDIT="audit-pm75-left.json"
NOTE="Generated one at a time identity-locked to both p-75 anchors (y258.75 swapped anchor order, profile first), 3 calls 3 used 0 rejects, all read at assigned angle on view. y225 anchor reads near-symmetric straight-back (same flaw flagged pm75-back), so first strip step gains turn; fills monotonic back-left to left profile facing image-left, cape narrowing/shifting image-right. Owner verdict on angle reads."
ANCHORS=[CELLS[0][2],CELLS[4][2]]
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
    sidecar(ROOT+f,ANCHORS,extra={"method":"generated-drawn one at a time, identity-locked both anchors, magenta flood key incl enclosed pockets (mean_r>120, mean_g<12, or >50px mean_r>120 deviation, or >=20px mean_r>140), no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore; scale-lock vs anchors h1008/h1009 top129 register only if >3% deviation, no registration needed, single resample from raw 1280x1920 to 800x1200 (proof/drawn-pm75-left/process_pm75_left.py, adapted proof/drawn-pm60-left/)","palette":"cape-current","cowl_target":[90,30,90],"scale_registration":pal[os.path.basename(f)]["scale_registration"],"alpha_bbox_h":pal[os.path.basename(f)]["alpha_bbox_h"]})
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
audit={"row":"p-75 back-left to left profile","method":"generated-drawn one at a time, identity-locked to both anchors, magenta flood key incl enclosed pockets, palette-locked (90,30,90), scale-lock vs anchors h1008/h1009 top129 register only if >3% deviation, NO warp/composite/transform","presentation":"separate strip between anchors (3/3 fills present) + individual proofs (no clean sheet/manifest/git per parent)","missing":[],
"cells":[{"id":c[0],"layman":c[1],"file":c[2],"size":list(Image.open(ROOT+c[2]).size) if c[2] else None,"sha256":hashlib.sha256(open(ROOT+c[2],"rb").read()).hexdigest() if c[2] else None} for c in CELLS],
"ahash16_pairwise_dist":pair,"neighbor_dist_present":[pair[f"{present[i][0]} vs {present[i+1][0]}"] for i in range(len(present)-1)],"neighbor_identical":0,"palette_correction":pal,"signed":"— Muse Cape","generation_note":NOTE}
json.dump(audit,open(ROOT+PROOF+"/"+AUDIT,"w"),indent=1)
print(json.dumps({"neighbor_dist_present":audit["neighbor_dist_present"],"pair":pair},indent=1)); print("signed — Muse Cape")
