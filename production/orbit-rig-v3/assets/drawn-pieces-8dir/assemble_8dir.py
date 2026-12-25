#!/usr/bin/env python3
"""Assemble + register drawn pieces per direction vs reference; verdict sheets.
Translate + uniform scale only (rig placement), no warp/crossfade/partition.
— Muse Cape (complete rig lane A)"""
import json, os
import numpy as np
from PIL import Image, ImageDraw

ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT=os.path.join(ROOT,"assets/drawn-pieces-8dir"); PROOF=os.path.join(ROOT,"proof/drawn-pieces-8dir")
os.makedirs(PROOF,exist_ok=True)
W,H=800,1400
REF={"front":"cape-jones-front","3qR":"cape-jones-3q-front-right","sideR":"cape-jones-side-right",
 "3qBR":"cape-jones-3q-back-right","back":"cape-jones-back","3qBL":"cape-jones-3q-back-left",
 "sideL":"cape-jones-side-left","3qFL":"cape-jones-3q-front-left"}

def load_ref(d):
    im=Image.open(os.path.join(ROOT,"assets/directions",REF[d]+".png")).convert("RGBA")
    s=1380/im.height; im=im.resize((int(im.width*s),1380),Image.LANCZOS)
    c=Image.new("RGBA",(W,H),(0,0,0,0)); c.alpha_composite(im,((W-im.width)//2,10)); return c

def piece(d,name):
    p=os.path.join(OUT,d,name+".png")
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None

# initial placement cx,top,w as fractions of canvas
BASE={"cape":(.5,.045,.60),"head_cowl":(.5,.02,.175),"face":(.5,.088,.115),"torso":(.5,.15,.43),
 "arm_near":(.335,.165,.165),"arm_far":(.665,.165,.165),"hand_near":(.32,.425,.115),"hand_far":(.68,.425,.115),
 "pelvis":(.5,.405,.30),"leg_near":(.405,.475,.165),"leg_far":(.595,.475,.165),"boots":(.5,.875,.35),
 "eyes_default":(.5,.058,.125),"cape_collar":(.5,.105,.34)}
SIDE=dict(BASE,cape=(.42,.06,.30),head_cowl=(.52,.02,.20),face=(.56,.09,.10),torso=(.47,.15,.34),
 arm_near=(.47,.165,.15),arm_far=(.58,.165,.14),hand_near=(.47,.43,.12),hand_far=(.58,.43,.11),
 pelvis=(.50,.405,.24),leg_near=(.48,.475,.17),leg_far=(.57,.475,.16),boots=(.52,.875,.30),eyes_default=(.55,.06,.07))
LAYERS_VIS=["cape","arm_far","leg_far","pelvis","leg_near","boots","torso","arm_near","hand_far","hand_near","face","head_cowl","eyes_default"]
LAYERS_BACK=["leg_far","leg_near","boots","pelvis","torso","cape","arm_far","arm_near","hand_far","hand_near","cape_collar","head_cowl"]

_cache={}
def render(pieces,place,layers,scale=1.0):
    c=Image.new("RGBA",(int(W*scale),int(H*scale)),(0,0,0,0))
    for name in layers:
        if name not in pieces or pieces[name] is None: continue
        cx,top,w=place[name]; im=pieces[name]
        nw=max(4,int(w*W*scale)); nh=max(4,int(im.height*nw/im.width))
        key=(id(im),nw)
        if key not in _cache: _cache[key]=im.resize((nw,nh),Image.BILINEAR)
        c.alpha_composite(_cache[key],(int(cx*W*scale-nw/2),int(top*H*scale)))
    return c

def score(asm,ref):
    a=np.asarray(asm.resize((200,350))).astype(np.int16); r=np.asarray(ref.resize((200,350))).astype(np.int16)
    aa,ra=a[...,3]>128,r[...,3]>128
    iou=(aa&ra).sum()/max(1,(aa|ra).sum())
    diff=np.abs(a[...,:3]-r[...,:3])[aa|ra].mean() if (aa|ra).any() else 255
    return float(diff+160*(1-iou)),float(iou),float(diff)

def optimize(pieces,place,layers,ref):
    place=dict(place); best=score(render(pieces,place,layers,.25),ref)[0]
    for step,ss in [(.03,1.10),(.012,1.04),(.005,1.015)]:
        for _ in range(1):
            for name in layers:
                if name not in pieces or pieces[name] is None: continue
                for dcx,dtop,sw in [(step,0,1),(-step,0,1),(0,step,1),(0,-step,1),(0,0,ss),(0,0,1/ss)]:
                    trial=dict(place); cx,top,w=place[name]
                    trial[name]=(cx+dcx,top+dtop,w*sw)
                    s=score(render(pieces,trial,layers,.25),ref)[0]
                    if s<best-0.01: place,best=trial,s
    return place,score(render(pieces,place,layers),ref)

results={}
for d in ["3qR","sideR","3qBR","back","3qBL","sideL","3qFL"]:
    back=d in ("back","3qBR","3qBL"); layers=LAYERS_BACK if back else LAYERS_VIS
    pieces={n:piece(d,n) for n in layers}
    place={n:(SIDE if d.startswith("side") else BASE)[n] for n in layers if n in BASE}
    HT={"cape":.80,"head_cowl":.135,"face":.06,"torso":.30,"arm_near":.30,"arm_far":.30,
        "hand_near":.08,"hand_far":.08,"pelvis":.115,"leg_near":.42,"leg_far":.42,"boots":.07,
        "eyes_default":.028,"cape_collar":.065}
    if d in ("3qR","3qFL"): HT["cape"]=.62
    if d in ("3qBR","3qBL"): HT["cape"]=.74
    for n in list(place):
        if pieces[n] is not None and n in HT:
            cx,top,w=place[n]; place[n]=(cx,top,HT[n]*H*pieces[n].width/pieces[n].height/W)
    if d in ("3qFL","sideL","3qBL"):  # near side flips
        for a,b in [("arm_near","arm_far"),("hand_near","hand_far"),("leg_near","leg_far")]:
            place[a],place[b]=place[b],place[a]
    if d=="3qBR": place["cape"]=(.42,place["cape"][1],place["cape"][2])
    if d=="3qBL": place["cape"]=(.58,place["cape"][1],place["cape"][2])
    place["boots"]=(place["boots"][0],.905,place["boots"][2])
    ref=load_ref(d); place,sc=optimize(pieces,place,layers,ref)
    asm=render(pieces,place,layers); asm.save(os.path.join(PROOF,f"assembled-{d}.png"))
    results[d]={"place":{k:[round(x,4) for x in v] for k,v in place.items()},
                "score":round(sc[0],1),"alpha_iou":round(sc[1],3),"mean_rgb_diff":round(sc[2],1),
                "layers":layers,"pieces_used":[n for n in layers if pieces[n]]}
    print(d,results[d]["alpha_iou"],results[d]["mean_rgb_diff"])

# ---- front: EXISTING rig reused (owner correction), exact offsets, no new pieces
piv=json.load(open(os.path.join(ROOT,"assets/pieces-front/body-pivots.json")))
asm=Image.new("RGBA",(644,1416),(0,0,0,0))
order=["cape","thigh_L","thigh_R","pelvis","shin_boot_L","shin_boot_R","torso","upper_arm_L","upper_arm_R","forearm_hand_L","forearm_hand_R","head"]
for n in order:
    im=Image.open(os.path.join(ROOT,"assets/pieces-front",n+".png")).convert("RGBA")
    asm.alpha_composite(im,tuple(piv["pieces"][n]["offset_fig"]))
asm.save(os.path.join(PROOF,"assembled-front-existing-rig.png"))
ref0=Image.open(os.path.join(ROOT,"assets/directions/cape-jones-front.png")).convert("RGBA")
a=np.asarray(asm).astype(np.int16); r=np.asarray(ref0).astype(np.int16)
aa,ra=a[...,3]>128,r[...,3]>128
results["front"]={"existing_rig_reused":True,"new_front_pieces_built":0,
 "alpha_iou":round(float((aa&ra).sum()/(aa|ra).sum()),4),
 "mean_rgb_diff_union":round(float(np.abs(a[...,:3]-r[...,:3])[aa|ra].mean()),2)}
print("front existing",results["front"])
json.dump(results,open(os.path.join(PROOF,"assembly-8dir.json"),"w"),indent=1)
