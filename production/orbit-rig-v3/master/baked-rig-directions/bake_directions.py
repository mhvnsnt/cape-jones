#!/usr/bin/env python3
"""Bake side/back/3Q/sitting candidate rigs from drawn 8dir pieces.
No approved/baked side/back/3Q/sitting rig existed (see doc). Pieces are
drawn-separate verdict-owed candidates; baking locks placements/pivots/
layering/hash so mirror flip cannot drift. Raw alpha untouched, no
partition/square/band pieces, no crossfade. — Muse Cape (side back rig lane)"""
import json, os, hashlib, math, subprocess
from PIL import Image, ImageDraw
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT=os.path.join(ROOT,"master/baked-rig-directions"); PROOF=os.path.join(ROOT,"proof/baked-rig-directions")
os.makedirs(PROOF,exist_ok=True)
W,H=800,1400
asm=json.load(open(os.path.join(ROOT,"proof/drawn-pieces-8dir/assembly-8dir.json")))
block=set(json.load(open(os.path.join(ROOT,"assets/UNUSED-BLOCKLIST.json"))).get("hashes",[])) if os.path.exists(os.path.join(ROOT,"assets/UNUSED-BLOCKLIST.json")) else set()
# blocklist format fallback
if not block:
    d=json.load(open(os.path.join(ROOT,"assets/UNUSED-BLOCKLIST.json")))
    block=set(d if isinstance(d,list) else d.get("unused",[]))
DIRS={"sideR":"side","back":"back","3qR":"3q"}
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
_LC={}
def layer(d,name,mirror=False,place=None):
    k=(d,name,mirror)
    if k in _LC: return _LC[k]
    cx,top,w=(place or asm[d]["place"])[name]
    im=Image.open(os.path.join(ROOT,"assets/drawn-pieces-8dir",d,name+".png")).convert("RGBA")
    nw=max(4,int(w*W)); nh=max(4,int(im.height*nw/im.width))
    im=im.resize((nw,nh),Image.BILINEAR)
    x0=int(round(cx*W-nw/2))
    if mirror: im=im.transpose(Image.FLIP_LEFT_RIGHT); x0=W-x0-nw
    c=Image.new("RGBA",(W,H),(0,0,0,0)); c.alpha_composite(im,(x0,int(top*H)))
    _LC[k]=(c,(cx*W,top*H,nw,nh)); return _LC[k]
def render(d,mirror=False,rots=None,place=None,dy=0):
    rots=rots or {}; c=Image.new("RGBA",(W,H),(0,0,0,0))
    for name in asm[d]["layers"]:
        if name not in asm[d]["pieces_used"]: continue
        lay,box=layer(d,name,mirror,place)
        if name in rots:
            ang,piv=rots[name]
            if mirror: ang=-ang; piv=(W-piv[0],piv[1])
            lay=lay.rotate(ang,center=piv,resample=Image.BILINEAR)
        if dy: 
            tmp=Image.new("RGBA",(W,H),(0,0,0,0)); tmp.alpha_composite(lay,(0,dy)); lay=tmp
        c.alpha_composite(lay)
    return c
def pivots(d):
    p=asm[d]["place"]; out={}
    def topc(n): return [round(p[n][0]*W),round(p[n][1]*H)]
    if "arm_near" in p: out["shoulder_near"]=topc("arm_near")
    if "arm_far" in p: out["shoulder_far"]=topc("arm_far")
    if "leg_near" in p: out["hip_near"]=topc("leg_near")
    if "leg_far" in p: out["hip_far"]=topc("leg_far")
    if "head_cowl" in p:
        im=Image.open(os.path.join(ROOT,"assets/drawn-pieces-8dir",d,"head_cowl.png"))
        nh=p["head_cowl"][2]*W*im.height/im.width
        out["neck"]=[round(p["head_cowl"][0]*W),round(p["head_cowl"][1]*H+nh*0.92)]
    if "pelvis" in p: out["waist"]=topc("pelvis")
    return out
manifest={"name":"cape-jones-baked-rig-directions","version":"2026-12-25",
 "approval":"NOT owner-approved: no approved/baked side/back/3Q/sitting rig found; drawn 8dir pieces verdict owed. Baking locks candidate placements/pivots only.",
 "law":"GOLDEN-RIG-METHOD-LAW + BAND-SLICE BAN; raw alpha; no partition/square/band; no crossfade; default eyes all-white",
 "canvas":[W,H],"rigs":{}}
gate=[]
for d,label in DIRS.items():
    pv=pivots(d); pieces={}
    for n in asm[d]["pieces_used"]:
        path=os.path.join(ROOT,"assets/drawn-pieces-8dir",d,n+".png"); h=sha(path)
        pieces[n]={"file":f"assets/drawn-pieces-8dir/{d}/{n}.png","sha256":h,"place_cx_top_w":asm[d]["place"][n]}
        gate.append((f"{d}/{n} blocklist",h not in block))
    manifest["rigs"][label]={"dir":d,"layers":asm[d]["layers"],"pivots_px":pv,
      "mirror_rule":"cx'=1-cx, piece flipped, pivot x'=800-x, rotation sign flips; layer order unchanged",
      "pieces":pieces,"assembly_iou_vs_ref":asm[d]["alpha_iou"]}
    base=render(d); mir=render(d,mirror=True)
    flip=base.transpose(Image.FLIP_LEFT_RIGHT)
    import numpy as np
    diff=float(np.abs(np.asarray(mir).astype(int)-np.asarray(flip).astype(int)).mean())
    manifest["rigs"][label]["mirror_diff_mean"]=round(diff,4)
    gate.append((f"{label} mirror diff<2",diff<2))
    # movement frames: arm+hand swing, head tilt, leg swing, exact frames
    frames=[]
    for i in range(48):
        t=i/48*2*math.pi; a=28*math.sin(t); hd=6*math.sin(t+1); lg=14*math.sin(t+2)
        rots={}
        if "arm_near" in asm[d]["pieces_used"]: rots["arm_near"]=(a,tuple(pv["shoulder_near"]))
        if "hand_near" in asm[d]["pieces_used"]: rots["hand_near"]=(a,tuple(pv["shoulder_near"]))
        for n in ("head_cowl","face","eyes_default","cape_collar"):
            if n in asm[d]["pieces_used"]: rots[n]=(hd,tuple(pv["neck"]))
        if "leg_near" in asm[d]["pieces_used"]: rots["leg_near"]=(lg,tuple(pv["hip_near"]))
        fr=Image.new("RGBA",(W,H),(38,34,58,255)); fr.alpha_composite(render(d,rots=rots))
        frames.append(fr.convert("RGB"))
    # mirror segment appended in same proof: flipped rig moving
    for i in range(24):
        t=i/24*2*math.pi; a=28*math.sin(t)
        rots={"arm_near":(a,tuple(pv["shoulder_near"])),"hand_near":(a,tuple(pv["shoulder_near"]))} if "arm_near" in asm[d]["pieces_used"] else {}
        fr=Image.new("RGBA",(W,H),(58,34,48,255)); fr.alpha_composite(render(d,mirror=True,rots=rots))
        frames.append(fr.convert("RGB"))
    tmp=os.path.join(PROOF,f".{label}-frames"); os.makedirs(tmp,exist_ok=True)
    for i,f in enumerate(frames): f.resize((400,700)).save(f"{tmp}/{i:03d}.jpg",quality=88)
    subprocess.run(["ffmpeg","-y","-framerate","24","-i",f"{tmp}/%03d.jpg","-c:v","libx264","-pix_fmt","yuv420p",
      os.path.join(PROOF,f"{label}-rig-movement-mirror-proof.mp4")],check=True,capture_output=True)
    # contact sheet base | mirror | posed
    sheet=Image.new("RGB",(1200,700),(38,34,58))
    for j,im in enumerate([base,mir,frames[6].convert("RGBA").resize((W,H))]):
        bg=Image.new("RGBA",(W,H),(38,34,58,255)); bg.alpha_composite(im if im.size==(W,H) else im.resize((W,H)))
        sheet.paste(bg.convert("RGB").resize((400,700)),(j*400,0))
    dr=ImageDraw.Draw(sheet); dr.text((10,10),f"{label} base | mirror-flip | posed (verdict owed)",fill=(255,255,0))
    sheet.save(os.path.join(PROOF,f"{label}-rig-sheet.jpg"),quality=90)
    print(label,"mirror_diff",round(diff,4),"pieces",len(pieces))
# sitting pose candidate from 3qR: legs rotated forward at baked hips, body lowered
d="3qR"; pv=pivots(d); frames=[]
for i in range(48):
    s=min(1,i/24); e=s*s*(3-2*s)
    rots={"leg_near":(-72*e,tuple(pv["hip_near"])),"leg_far":(-72*e,tuple(pv["hip_far"])),
          "arm_near":(18*e,tuple(pv["shoulder_near"])),"hand_near":(18*e,tuple(pv["shoulder_near"]))}
    fr=Image.new("RGBA",(W,H),(38,34,58,255))
    dr=ImageDraw.Draw(fr); dr.ellipse([180,1010,620,1080],fill=(70,62,92,255))  # seat shadow, comp only
    fr.alpha_composite(render(d,rots=rots,dy=int(210*e)))
    frames.append(fr.convert("RGB"))
tmp=os.path.join(PROOF,".sitting-frames"); os.makedirs(tmp,exist_ok=True)
for i,f in enumerate(frames): f.resize((400,700)).save(f"{tmp}/{i:03d}.jpg",quality=88)
subprocess.run(["ffmpeg","-y","-framerate","24","-i",f"{tmp}/%03d.jpg","-c:v","libx264","-pix_fmt","yuv420p",
  os.path.join(PROOF,"sitting-pose-proof.mp4")],check=True,capture_output=True)
sheet=Image.new("RGB",(800,700),(38,34,58))
sheet.paste(frames[0].resize((400,700)),(0,0)); sheet.paste(frames[-1].resize((400,700)),(400,0))
ImageDraw.Draw(sheet).text((10,10),"3Q standing -> sitting pose candidate (no approved sitting rig found)",fill=(255,255,0))
sheet.save(os.path.join(PROOF,"sitting-pose-sheet.jpg"),quality=90)
manifest["rigs"]["sitting"]={"base":"3q","pose":"legs -72deg at baked hips, body dy+210, arms +18deg",
 "approval":"candidate pose only; no approved sitting rig/scene reference found in repo"}
manifest["gate"]=[{"check":k,"pass":bool(v)} for k,v in gate]
json.dump(manifest,open(os.path.join(OUT,"baked-rig-directions.json"),"w"),indent=1)
print("GATE",sum(v for _,v in gate),"/",len(gate))
