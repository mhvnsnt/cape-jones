#!/usr/bin/env python3
"""Strip+proofs+audit p+60 back-left y191.25/202.5/213.75 (y213.75 redrawn Dec23 after prior service_overloaded). NO clean sheet/manifest (parent integrates). — Muse Cape"""
import json, hashlib, itertools, os
from PIL import Image, ImageDraw, ImageFilter
ROOT="/home/hatch/workspace/cape-jones-rig/"
CELLS=[('y180 p+60', 'straight back high-angle (anchor)', 'assets/cells354-spherical/cells/cell-y180_0_p+60.png'), ('y191.25 p+60', 'nearly straight back, no face, left arm slightly more prominent, cape near symmetric, high angle', 'assets/cells354-drawn/p60-back-left/cell-y191_25_p+60.png'), ('y202.5 p+60', 'halfway back to back-left, tiny cheek hint, left arm prominent, right arm smaller, cape asymmetric, high angle', 'assets/cells354-drawn/p60-back-left/cell-y202_5_p+60.png'), ('y213.75 p+60', 'three-quarters toward back-left, small cheek sliver, left arm prominent, right arm barely peeking, cape asymmetric, high angle', 'assets/cells354-drawn/p60-back-left/cell-y213_75_p+60.png'), ('y225 p+60', 'back-left 3/4 high-angle (anchor)', 'assets/cells354-spherical/cells/cell-y225_0_p+60.png')]
NEW=[1, 2, 3]
STRIP="proof/drawn-p60-back-left/strip-p60-back-to-back-left.png"
AUDIT="proof/drawn-p60-back-left/audit-p60-back-left.json"
ROW="p+60 back to back-left (complete 3/3)"
NOTE="y191.25/y202.5 each 1 generation Dec23; y213.75 prior generation failed service_overloaded, redrawn 1 generation Dec23 identity-locked to both anchors, reads three-quarters toward back-left with small cheek sliver and right arm barely peeking. y202.5 alpha bbox height smaller than anchors (scale flag). Owner verdict on angle reads."
def ahash(p):
    im=Image.open(p).convert("RGBA"); bg=Image.new("RGBA",im.size,(40,40,50,255)); bg.alpha_composite(im)
    g=bg.convert("L").resize((16,16)); px=list(g.getdata()); avg=sum(px)/len(px)
    return "".join("1" if x>avg else "0" for x in px)
def sidecar(path,sources,resamples=1,extra=None):
    d={"sources":sources,"resamples":resamples,"signed":"— Muse Cape"}
    if extra: d.update(extra)
    json.dump(d,open(path+".gate.json","w"),indent=1)
anchors=[CELLS[0][2],CELLS[-1][2]]
for i in NEW:
    sidecar(ROOT+CELLS[i][2],anchors,1,{"method":"generated-drawn one at a time, identity-locked both anchors, magenta flood key incl enclosed pockets, no warp/composite/transform; measured cowl palette correction to (90,30,90) incl alpha restore; raw 1280x1920 resized once to 800x1200; mild unsharp RGB-only percent60 x3","palette":"cape-current","cowl_target":[90,30,90]})
W,H=400,640
strip=Image.new("RGB",(W*len(CELLS),H),(40,40,50)); d=ImageDraw.Draw(strip)
for i,(label,_,f) in enumerate(CELLS):
    im=Image.open(ROOT+f).convert("RGBA"); im.thumbnail((W-16,H-44))
    strip.paste(im,(i*W+(W-im.width)//2,36+(H-44-im.height)//2),im)
    d.text((i*W+10,10),label,fill=(255,255,0) if i in NEW else (255,255,255))
strip=strip.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
sp=ROOT+STRIP; strip.save(sp); sidecar(sp,[c[2] for c in CELLS])
for i in NEW:
    label,_,f=CELLS[i]; im=Image.open(ROOT+f).convert("RGBA")
    bg=Image.new("RGB",im.size,(40,40,50)); bg.paste(im,(0,0),im)
    bg=bg.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
    pp=ROOT+"proof/drawn-p60-back-left/proof-"+os.path.basename(f); bg.save(pp); sidecar(pp,[f])
hashes={c[0]:ahash(ROOT+c[2]) for c in CELLS}
pair={}
for a,b in itertools.combinations(CELLS,2):
    pair[f"{a[0]} vs {b[0]}"]=sum(x!=y for x,y in zip(hashes[a[0]],hashes[b[0]]))
neigh=[pair[f"{CELLS[i][0]} vs {CELLS[i+1][0]}"] for i in range(len(CELLS)-1)]
pal=json.load(open(ROOT+"proof/drawn-p60-back-left/palette-correction.json"))
audit={"row":ROW,"method":"generated-drawn one at a time, identity-locked to both anchors, magenta flood key incl enclosed pockets, palette-locked (90,30,90), NO warp/composite/transform, NO cells354-spherical intermediate warp cells as sources",
"cells":[{"id":c[0],"layman":c[1],"file":c[2],"size":list(Image.open(ROOT+c[2]).size),"sha256":hashlib.sha256(open(ROOT+c[2],"rb").read()).hexdigest()} for c in CELLS],
"ahash16_pairwise_dist":pair,"neighbor_dist":neigh,"neighbor_identical":sum(1 for x in neigh if x==0),
"palette_correction":pal,"signed":"— Muse Cape","generation_note":NOTE,
"clean_sheet_manifest":"NOT built in this lane per parent instruction (parent integrates sequentially)"}
json.dump(audit,open(ROOT+AUDIT,"w"),indent=1)
print(json.dumps({k:audit[k] for k in ("row","neighbor_dist","neighbor_identical")},indent=1))
