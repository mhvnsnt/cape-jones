#!/usr/bin/env python3
"""Rig Jones V3 dancers: FK cutout puppets from owner exploded sheets.
Hierarchy Master-P > Pelvis > torso/neck/head/hair/mouth, arms+hands,
legs+heels. Chowder Unmoving Plaid: screen-space pattern, outfit mask,
ink/cel preserved on top."""
import math, pathlib, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=pathlib.Path.home()/"workspace/cape-dancers-rigjones-v3-dec19"
W,H,FPS=1280,720,24
CHARS=["VELVET","ROXIE","SABLE"]
# target heights (px in character space, ~640 tall)
TH={"HAIR_BACK":{"VELVET":250,"ROXIE":330,"SABLE":215},"HAIR_FRONT":115,"HEAD":170,"NECK":75,
 "UARM_L":145,"UARM_R":145,"FARM_L":130,"FARM_R":130,"MOUTH":34,"THIGH_L":190,"THIGH_R":190,
 "CALF_L":170,"CALF_R":170,"HEEL_L":90,"HEEL_R":90,"HAND":60,"PENDANT":70,"STRAPS_X":120}
TW={"TORSO_UPPER":185,"PELVIS":180}
def load(name):
    d=ROOT/"rigs"/f"CH_{name}_RIG_V3"; parts={}
    for f in d.glob(f"{name}_*_01.png"):
        part=f.stem[len(name)+1:-3]; im=Image.open(f).convert("RGBA")
        if part in TW:
            w=TW[part]; im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
        else:
            key=part.rsplit("_",1)[0] if part.rsplit("_",1)[-1].isdigit() else part
            th=TH.get(part,TH.get(key))
            if isinstance(th,dict): th=th[name]
            if th: im=im.resize((max(1,int(im.width*th/im.height)),th),Image.LANCZOS)
        parts[part]=im
    if name=="SABLE":
        for part,ang in (("UARM_L",32),("FARM_L",32),("UARM_R",-32),("FARM_R",-32)):
            parts[part]=parts[part].rotate(ang,resample=Image.BICUBIC,expand=True)
    return parts
P={n:load(n) for n in CHARS}
_sq={}
def paste(cv,name,part,pivot_src,dst,deg):
    """pivot_src normalized in part; rotate about pivot, place pivot at dst."""
    key=(name,part)
    if key not in _sq:
        im=P[name][part]; piv=np.array([pivot_src[0]*im.width,pivot_src[1]*im.height])
        R=int(max(piv[0],im.width-piv[0],piv[1],im.height-piv[1]))+3
        sq=Image.new("RGBA",(2*R,2*R),(0,0,0,0)); sq.alpha_composite(im,(int(R-piv[0]),int(R-piv[1])))
        _sq[key]=(sq,R)
    sq,R=_sq[key]
    im=sq.rotate(-deg,resample=Image.BILINEAR,center=(R,R)) if abs(deg)>0.01 else sq
    cv.alpha_composite(im,(int(dst[0]-R),int(dst[1]-R)))
def rot(p,c,deg):
    t=math.radians(deg); d=np.array(p,float)-np.array(c,float)
    return np.array(c,float)+np.array([d[0]*math.cos(t)-d[1]*math.sin(t),d[0]*math.sin(t)+d[1]*math.cos(t)])
def limb(cv,name,part,root,deg,length):
    """part drawn hanging down from top pivot; deg from straight-down, + = CCW in screen (toward viewer-left up)"""
    paste(cv,name,part,(0.5,0.07),root,deg)
    end=np.array(root,float)+np.array([-math.sin(math.radians(deg)),math.cos(math.radians(deg))])*length
    return end

def render_char(name,t,phase,extreme=False):
    cv=Image.new("RGBA",(520,720),(0,0,0,0))
    beat=t*2+phase; s=math.sin(beat*math.pi); s2=-s
    if extreme: s,s2=1,-1
    bounce=-10*abs(math.sin(beat*math.pi)) if not extreme else 0
    pelvis=np.array([260.,400+bounce]); sway=10*s
    torso_deg=8*s if not extreme else 22
    chest=rot([260,255+bounce],[260,400+bounce],torso_deg)+np.array([sway*0.4,0])
    pelvis_c=pelvis+np.array([sway,0])
    # legs first
    for side,ph in (("L",s),("R",s2)):
        hip=pelvis_c+np.array([-42 if side=="L" else 42,55])
        th_deg=(20*ph) if not extreme else (55 if side=="L" else -40)
        knee=limb(cv,name,f"THIGH_{side}",hip,th_deg,168)
        ca_deg=th_deg-(30*max(0,ph) if not extreme else (70 if side=="L" else 10))
        ankle=limb(cv,name,f"CALF_{side}",knee,ca_deg,148)
        paste(cv,name,f"HEEL_{side}",(0.5,0.12),ankle,ca_deg*0.4)
    # back hair (lag)
    head_c=rot([260,150+bounce],[260,400+bounce],torso_deg)+np.array([sway*0.5,0])
    hair_lag=6*math.sin(beat*math.pi-0.9)
    hb_off={"VELVET":(0,-6),"ROXIE":(0,55),"SABLE":(0,8)}[name]
    paste(cv,name,"HAIR_BACK",(0.5,0.5),head_c+np.array(hb_off),torso_deg+hair_lag)
    # pelvis + torso (Velvet unified one-piece: same spine angle, no gap)
    paste(cv,name,"PELVIS",(0.5,0.5),pelvis_c,torso_deg*0.55)
    paste(cv,name,"TORSO_UPPER",(0.5,0.72),chest+np.array([0,30]),torso_deg)
    if name=="SABLE":  # X-straps floating peg: average torso/pelvis
        avg=(chest+pelvis_c)/2+np.array([0,38])
        paste(cv,name,"STRAPS_X",(0.5,0.5),avg,torso_deg*0.78)
    if name=="ROXIE":  # pendant pendulum
        pend=14*math.sin(beat*math.pi-1.2)
        paste(cv,name,"PENDANT",(0.5,0.05),chest+np.array([0,-38]),pend)
    # arms + swap hands
    hand_idx=int(t*2+phase)%6+1
    for side,ph in (("L",s),("R",s2)):
        sh=rot([260+(-82 if side=="L" else 82),245+bounce],[260,400+bounce],torso_deg)+np.array([sway*0.4,0])
        base=16 if side=="L" else -16
        ua_deg=base+46*ph if not extreme else (150 if side=="L" else -150)
        elbow=limb(cv,name,f"UARM_{side}",sh,ua_deg,132)
        fa_deg=ua_deg+(40*math.sin(beat*math.pi*2+(0 if side=="L" else 2))) if not extreme else ua_deg+(60 if side=="L" else -60)
        wrist=limb(cv,name,f"FARM_{side}",elbow,fa_deg,118)
        paste(cv,name,f"HAND_{hand_idx:02d}",(0.25,0.25),wrist,fa_deg)
    # neck/head/hair front/mouth
    neck=rot([260,215+bounce],[260,400+bounce],torso_deg)+np.array([sway*0.45,0])
    paste(cv,name,"NECK",(0.5,0.5),neck,torso_deg)
    head_deg=torso_deg+8*s2 if not extreme else 30
    paste(cv,name,"HEAD",(0.5,0.62),head_c,head_deg)
    if name in ("ROXIE","SABLE"):
        paste(cv,name,"HAIR_FRONT",(0.5,0.55),head_c+np.array([0,-66]),head_deg+hair_lag*0.7)
    else:  # Velvet bangs bounce, head already has bangs; cluster adds volume
        paste(cv,name,"HAIR_FRONT",(0.5,0.6),head_c+np.array([0,-58+3*abs(math.sin(beat*math.pi))]),head_deg)
    mouth_idx=int(t*4+phase)%6+1
    if name!="VELVET":  # viseme swap over mouth area
        mp=head_c+rot([0,40],[0,0],head_deg)
        paste(cv,name,f"MOUTH_{mouth_idx:02d}",(0.5,0.5),mp,head_deg)
    return cv

# background + screen-space patterns
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); grad=1-yy/H
bg=np.zeros((H,W,3),np.float32)
bg[...,0]=26+38*grad; bg[...,1]=8+10*grad; bg[...,2]=44+52*grad
dd=np.sqrt(((xx-W/2)/680)**2+((yy-330)/400)**2); glow=np.clip(1-dd,0,1)**2
bg[...,0]+=70*glow; bg[...,1]+=22*glow; bg[...,2]+=46*glow; bg[620:]=[18,6,30]
BG=Image.fromarray(np.clip(bg,0,255).astype(np.uint8)).convert("RGBA")
ov=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(ov)
for c in (300,640,980): dr.polygon([(c-35,0),(c+35,0),(c+200,625),(c-200,625)],fill=(255,210,240,26))
dr.line([0,620,W,620],fill=(255,120,200,150),width=3)
BG.alpha_composite(ov.filter(ImageFilter.GaussianBlur(6)))
sh=Image.new("RGBA",(W,H),(0,0,0,0))
for c in (300,640,980): ImageDraw.Draw(sh).ellipse([c-140,612,c+140,644],fill=(0,0,0,140))
BG.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
cell=46.; cx=(xx+(np.floor(yy/cell)%2)*cell/2)%cell-cell/2; cy=yy%cell-cell/2
d=np.sqrt(cx*cx+cy*cy)
PAT={"VELVET":np.maximum(np.clip(1-np.abs(d-11)/4,0,1)*.8,np.clip(1-d/5,0,1)),
     "ROXIE":np.clip(1-np.abs(((xx+yy*0.35)%52)-26)/7,0,1),
     "SABLE":np.clip(1-d/9,0,1)*0.7}
def outfit_mask(a,name):
    r,g,b=a[...,0],a[...,1],a[...,2]
    if name=="VELVET": m=(r>150)&(g>95)&(b<125)&(r-b>85)
    elif name=="ROXIE": m=(r>165)&(g>85)&(g<175)&(b<105)&(r-b>95)
    else: m=(r>175)&(g>175)&(b>175)&(np.abs(r-b)<28)
    ink=(r<70)&(g<70)&(b<70)
    return (m&~ink).astype(np.float32)
def frame(t,extreme=False):
    canvas=BG.copy(); masks={}
    for i,name in enumerate(CHARS):
        ch=render_char(name,t,i*0.66,extreme)
        x=[40,380,720][i]; ch=ch.resize((458,634),Image.LANCZOS); canvas.alpha_composite(ch,(x+31,52))
        masks[name]=(x+31,52)
    a=np.asarray(canvas).astype(np.float32)
    for name,(x,y) in masks.items():
        sub=a[y:y+634,x:x+458]
        m=outfit_mask(sub,name); pat=PAT[name][y:y+634,x:x+458]
        comb=(pat*m*0.55)[...,None]; col=np.array([46,26,10],np.float32)
        sub[...,:3]=sub[...,:3]*(1-comb)+col*comb; a[y:y+634,x:x+458]=sub
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert("RGB")
if __name__=="__main__":
    mode=sys.argv[1] if len(sys.argv)>1 else "stills"
    if mode=="stills":
        frame(0.3).save(ROOT/"still-a.png"); frame(0.9).save(ROOT/"still-b.png")
        frame(0,extreme=True).save(ROOT/"stress-test.png"); print("stills done")
    else:
        fd=ROOT/"frames"; fd.mkdir(exist_ok=True)
        for f in range(FPS*6): frame(f/FPS).save(fd/f"f{f:04d}.png")
        print("frames",FPS*6)
