#!/usr/bin/env python3
"""Rebuild Cape vs Pantera fight FROM RIG PIECES (no paste overlay on old video).
Plate = median background (left, Cape removed) + original right side (Pantera).
Cape = approved v7c pieces, ball-joint pivots, every frame.
Fixes: back (left, furthest from Pantera) shin/foot toe toward Pantera (mirrored
lower-leg piece at knee ball, knee-feet same direction); beckon = open palm
Hand_3_Open swapped at wrist, fingers up, curling upward.
"""
import os, math, subprocess
import numpy as np
from PIL import Image
SRC="/home/hatch/workspace/cape32-clips-in-chat-20261220/01-cape-jones-vs-pantera-fight-v2-tekken2d.mp4"
BASE="/home/hatch/workspace/cape-jones-rig/sliced"; CUT="/home/hatch/workspace/cape-jones-rig/cut-limbs-v7c"
OUT="/home/hatch/workspace/fight-fix-correct-20261220"; os.makedirs(OUT,exist_ok=True)
SCALE=0.95
RS=0.45
CW,CH=int(1100*RS),int(1500*RS)
SHOULDER={"L":(430,445),"R":(670,445)}; HIP={"L":(470,740),"R":(615,740)}
ARM={"L":((60,222),(76,30)),"R":((99,222),(76,30))}
LEG={"L":((95,314),(77,40)),"R":((100,314),(84,40))}
_CACHE={}
def load(p,scale=None,flip=False):
    scale=(SCALE if scale is None else scale)*RS
    k=(p,round(scale,3),flip)
    if k in _CACHE: return _CACHE[k].copy()
    im=Image.open(p).convert("RGBA")
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    r=im.resize((max(1,int(im.size[0]*scale)),max(1,int(im.size[1]*scale))),Image.LANCZOS); _CACHE[k]=r; return r.copy()
def paste_at(c,im,cx,top): c.paste(im,(int(cx*RS-im.size[0]/2),int(top*RS)),im)
def limb(c,path,joint,angle,anchor,flip=False):
    im=load(path,flip=flip); ax,ay=anchor[0]*SCALE*RS,anchor[1]*SCALE*RS
    if flip: ax=im.size[0]-ax
    j=(joint[0]*RS,joint[1]*RS)
    layer=Image.new("RGBA",(CW,CH),(0,0,0,0)); layer.paste(im,(int(j[0]-ax),int(j[1]-ay)),im)
    c.alpha_composite(layer.rotate(angle,center=j,expand=False,resample=Image.BILINEAR))
def cap_at(c,path,joint):
    im=load(path); c.paste(im,(int(joint[0]*RS-im.size[0]/2),int(joint[1]*RS-im.size[1]/2)),im)
def rot_vec(v,a):
    a=math.radians(a); x,y=v; return (x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a))
def render_cape(cfg,beckon_curl=None):
    c=Image.new("RGBA",(CW,CH),(0,0,0,0))
    paste_at(c,load(f"{BASE}/Cape_Back_Main.png"),550,410)
    # legs: L = back leg furthest from Pantera, lower mirrored so toe -> Pantera (right)
    for side in ("L","R"):
        hip=HIP[side]; ball,anch=LEG[side]; vec=(ball[0]-anch[0],ball[1]-anch[1])
        up=f"{CUT}/Leg_{'Front' if side=='L' else 'Back'}_Upper.png"
        low=f"{CUT}/Leg_{'Front' if side=='L' else 'Back'}_Lower.png"
        cap=f"{CUT}/Leg_{'Front' if side=='L' else 'Back'}_Cap.png"
        limb(c,up,hip,cfg["legU"][side],anch)
        knee=(hip[0]+rot_vec(vec,cfg["legU"][side])[0]*SCALE,hip[1]+rot_vec(vec,cfg["legU"][side])[1]*SCALE)
        limb(c,low,knee,cfg["legL"][side],(ball[0],0),flip=(side=="L"))
        cap_at(c,cap,knee)
    elbows={}
    for side in ("L","R"):
        ball,anch=ARM[side]; vec=(ball[0]-anch[0],ball[1]-anch[1]); sh=SHOULDER[side]
        limb(c,f"{CUT}/Arm_{'Front' if side=='L' else 'Back'}_Upper.png",sh,cfg["armU"][side],anch)
        elbows[side]=(sh[0]+rot_vec(vec,cfg["armU"][side])[0]*SCALE,sh[1]+rot_vec(vec,cfg["armU"][side])[1]*SCALE)
    paste_at(c,load(f"{BASE}/Pelvis.png"),550,680); paste_at(c,load(f"{BASE}/Cape_Collar.png"),550,370)
    paste_at(c,load(f"{BASE}/Torso_Chest.png"),550,400); paste_at(c,load(f"{BASE}/Belt_Overlay.png"),550,670)
    wrists={}
    for side in ("L","R"):
        ball,_=ARM[side]
        limb(c,f"{CUT}/Arm_{'Front' if side=='L' else 'Back'}_Lower.png",elbows[side],cfg["armL"][side],(ball[0],0))
        cap_at(c,f"{CUT}/Arm_{'Front' if side=='L' else 'Back'}_Cap.png",elbows[side])
        # wrist = elbow + rotated lower-arm vector (ball to wrist ~ (0,250) in piece)
        w=rot_vec((0,250),cfg["armL"][side]); wrists[side]=(elbows[side][0]+w[0]*SCALE,elbows[side][1]+w[1]*SCALE)
    if beckon_curl is not None:
        # open palm swapped at right wrist, fingers UP, curling upward; covers fist piece end
        hand=load(f"{BASE}/Hand_3_Open.png",scale=1.05)
        layer=Image.new("RGBA",(CW,CH),(0,0,0,0))
        wx,wy=wrists["R"][0]*RS,wrists["R"][1]*RS; layer.paste(hand,(int(wx-hand.size[0]/2),int(wy-hand.size[1]+30*RS)),hand)
        c.alpha_composite(layer.rotate(beckon_curl,center=(wx,wy),expand=False,resample=Image.BILINEAR))
    paste_at(c,load(f"{BASE}/Neck.png",scale=1.05),550,360); paste_at(c,load(f"{BASE}/Head_Front.png"),550,250)
    return c
# keyframes: t, armU L/R, armL L/R, legU L/R, legL L/R, dx, dy, beckon(0/1)
K=[
 (0.0,-20,35,70,130,-22,14,18,10,0,0,1),(1.0,-20,35,70,130,-22,14,18,10,0,0,1),
 (1.6,-40,88,-40,88,-26,18,14,12,10,0,0),(2.4,-40,88,-40,88,-26,18,14,12,10,0,0),
 (3.2,-70,120,-70,140,-22,14,-12,10,0,-6,0),(4.2,-70,140,-70,160,-22,14,-12,10,0,-6,0),
 (5.0,-20,35,70,130,-22,14,18,10,0,0,1),(5.8,-20,35,70,130,-22,14,18,10,0,0,1),
 (6.4,-40,88,-40,88,-26,18,14,12,12,0,0),(7.2,-20,35,70,130,-22,14,18,10,0,0,1),
 (8.0,-60,150,-60,170,-24,16,-12,10,-6,-8,0),(8.8,-30,30,-30,30,-20,80,-10,80,14,-4,0),
 (9.6,-30,30,-30,30,-20,80,-10,80,14,-4,0),(10.4,-45,80,-45,80,-24,16,-12,10,8,2,0),
 (11.4,-65,45,-100,45,-22,14,-12,10,0,0,0),(12.4,-50,60,-50,60,-30,22,-16,14,-8,0,0),
 (13.4,-18,18,-18,18,-10,10,-8,8,0,0,0),(15.0,-18,18,-18,18,-10,10,-8,8,0,0,0)]
def interp(t):
    for i in range(len(K)-1):
        if K[i][0]<=t<=K[i+1][0]:
            a,b=K[i],K[i+1]; f=(t-a[0])/max(1e-6,b[0]-a[0]); f=f*f*(3-2*f)
            v=[a[j]+(b[j]-a[j])*f for j in range(1,11)]; beck=a[11] if f<0.5 else b[11]
            return {"armU":{"L":v[0],"R":v[1]},"armL":{"L":v[2],"R":v[3]},"legU":{"L":v[4],"R":v[5]},"legL":{"L":v[6],"R":v[7]}},v[8],v[9],beck
    a=K[-1]; return {"armU":{"L":a[1],"R":a[2]},"armL":{"L":a[3],"R":a[4]},"legU":{"L":a[5],"R":a[6]},"legL":{"L":a[7],"R":a[8]}},a[9],a[10],a[11]
