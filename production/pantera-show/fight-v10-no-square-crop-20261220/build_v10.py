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
OUT="/home/hatch/workspace/fight-no-crop-fix-20261220"; os.makedirs(OUT,exist_ok=True)
SCALE=0.95
RS=0.45
CW,CH=int(2300*RS),int(2300*RS)
OX,OY=600,400  # oversized canvas offset: limbs NEVER cropped by rig canvas
SHOULDER={"L":(430,445),"R":(670,445)}; HIP={"L":(470,740),"R":(615,740)}
ARM={"L":((60,222),(76,30)),"R":((99,222),(76,30))}
LEG={"L":((100,315),(55,55)),"R":((110,320),(60,60))}  # knee ball, hip ball centres in piece
_CACHE={}
def load(p,scale=None,flip=False):
    scale=(SCALE if scale is None else scale)*RS
    k=(p,round(scale,3),flip)
    if k in _CACHE: return _CACHE[k].copy()
    im=Image.open(p).convert("RGBA")
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    r=im.resize((max(1,int(im.size[0]*scale)),max(1,int(im.size[1]*scale))),Image.LANCZOS); _CACHE[k]=r; return r.copy()
def paste_at(c,im,cx,top): c.paste(im,(int((cx+OX)*RS-im.size[0]/2),int((top+OY)*RS)),im)
def limb(c,path,joint,angle,anchor,flip=False):
    # rotate on its OWN oversized layer (anchor at centre) - piece can never be square-cropped
    im=load(path,flip=flip); ax,ay=anchor[0]*SCALE*RS,anchor[1]*SCALE*RS
    if flip: ax=im.size[0]-ax
    D=int((im.size[0]**2+im.size[1]**2)**0.5)+8
    layer=Image.new("RGBA",(D,D),(0,0,0,0)); layer.paste(im,(int(D/2-ax),int(D/2-ay)),im)
    layer=layer.rotate(angle,center=(D/2,D/2),expand=False,resample=Image.BILINEAR)
    c.alpha_composite(layer,(int((joint[0]+OX)*RS-D/2),int((joint[1]+OY)*RS-D/2)))
def cap_at(c,path,joint):
    im=load(path); c.paste(im,(int((joint[0]+OX)*RS-im.size[0]/2),int((joint[1]+OY)*RS-im.size[1]/2)),im)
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
        limb(c,low,knee,cfg["legL"][side],((70,25) if side=="L" else (90,25)),flip=(side=="L"))  # anchor = centre of lower-leg top alpha, knee gap 0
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
        w=rot_vec((0,185),cfg["armL"][side]); wrists[side]=(elbows[side][0]+w[0]*SCALE,elbows[side][1]+w[1]*SCALE)
    if beckon_curl is not None:
        # open palm swapped at right wrist, fingers UP, curling upward; covers fist piece end
        hand=load(f"{BASE}/Hand_3_Open.png",scale=1.05)
        D=int((hand.size[0]**2+hand.size[1]**2)**0.5)+8; layer=Image.new("RGBA",(D,D),(0,0,0,0)); layer.paste(hand,(int(D/2-hand.size[0]/2),int(D/2-hand.size[1]+30*RS)),hand); layer=layer.rotate(beckon_curl,center=(D/2,D/2),expand=False,resample=Image.BILINEAR); c.alpha_composite(layer,(int((wrists["R"][0]+OX)*RS-D/2),int((wrists["R"][1]+OY)*RS-D/2)))
    paste_at(c,load(f"{BASE}/Neck.png",scale=1.05),550,360); paste_at(c,load(f"{BASE}/Head_Front.png"),550,250)
    return c
# keyframes: t, armU L/R, armL L/R, legU L/R, legL L/R, dx, dy, beckon(0/1)
K=[
 (0.0,-30,80,60,95,-24,16,0,8,0,0,1),(0.5,-30,85,60,95,-24,16,0,8,4,0,1),
 (1.0,-70,90,-70,90,-30,20,-8,10,8,0,0),(1.5,-70,90,-70,90,-30,20,-8,10,8,0,0),
 (2.0,-85,85,-85,85,-34,24,-10,12,4,0,0),(2.5,-30,80,60,95,-24,16,0,8,0,0,1),
 (3.0,-20,120,40,150,-24,16,0,8,6,-4,0),(3.5,-30,85,60,90,-26,18,0,10,2,0,0),
 (4.0,-80,88,-80,88,-36,26,-12,12,0,2,0),(4.5,-25,70,55,110,-24,16,0,8,4,0,0),
 (5.0,-20,115,45,145,-24,16,0,8,6,-4,0),(5.5,-30,80,60,95,-24,16,0,8,2,0,1),
 (6.0,-40,40,-40,40,-20,88,-6,58,10,-6,0),(6.5,-30,80,60,95,-24,16,0,8,4,0,0),
 (7.0,-25,85,55,100,-26,18,0,10,6,0,0),(7.5,-30,75,60,110,-24,16,0,8,2,0,0),
 (8.0,-45,60,-20,80,-28,20,-8,10,0,4,0),(8.5,-50,55,-30,70,-30,22,-10,12,2,6,0),
 (9.0,-60,40,-90,40,-24,70,-8,68,4,-8,0),(9.5,-55,45,-80,45,-24,65,-8,66,4,-6,0),
 (10.0,-35,75,50,105,-26,18,0,10,6,0,0),(10.5,-80,85,-80,85,-34,24,-10,12,10,0,0),
 (11.0,-30,80,60,95,-24,16,0,8,12,0,0),(11.5,-65,65,-65,65,-32,22,-10,10,14,2,0),
 (12.0,-40,70,-10,90,-40,30,-14,14,8,10,0),(12.5,-25,90,55,100,-26,18,0,10,4,0,0),
 (13.0,-18,18,-18,18,-14,14,-6,8,0,0,0),(13.5,-18,18,-18,18,-14,14,-6,8,0,0,0),
 (14.0,-18,18,-18,18,-14,14,-6,8,0,0,0),(15.0,-18,18,-18,18,-14,14,-6,8,0,0,0)]
def interp(t):
    for i in range(len(K)-1):
        if K[i][0]<=t<=K[i+1][0]:
            a,b=K[i],K[i+1]; f=(t-a[0])/max(1e-6,b[0]-a[0]); f=f*f*(3-2*f)
            v=[a[j]+(b[j]-a[j])*f for j in range(1,11)]; beck=a[11] if f<0.5 else b[11]
            return {"armU":{"L":v[0],"R":v[1]},"armL":{"L":v[2],"R":v[3]},"legU":{"L":v[4],"R":v[5]},"legL":{"L":v[6],"R":v[7]}},v[8],v[9],beck
    a=K[-1]; return {"armU":{"L":a[1],"R":a[2]},"armL":{"L":a[3],"R":a[4]},"legU":{"L":a[5],"R":a[6]},"legL":{"L":a[7],"R":a[8]}},a[9],a[10],a[11]
fps=24
src_dir="/tmp/v8src"; os.makedirs(src_dir,exist_ok=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",SRC,"-q:v","3",f"{src_dir}/s%04d.jpg"],check=True)
files=sorted(os.listdir(src_dir)); frames=[np.array(Image.open(f"{src_dir}/{f}").convert("RGB")) for f in files]
print("frames",len(frames))
median=np.median(np.stack(frames[::6]),axis=0).astype(np.uint8)  # true temporal median = clean plate, no ghost rig
# plate: median left of x=640 (Cape area clean bg), original right (Pantera)
tmp="/tmp/v10frames"; os.makedirs(tmp,exist_ok=True)
import time; print("median done",time.time(),flush=True)
for i,fr in enumerate(frames[::2]):
    i=i*2
    # clean plate = temporal median everywhere; Pantera composited by diff mask (no seam, no ghost rig)
    diff=np.abs(fr.astype(int)-median.astype(int)).max(axis=2)
    mask=(diff>28).astype(np.float32)
    mask[:,:620]=0; mask[:,620:680]*=np.linspace(0,1,60)[None,:]
    from PIL import ImageFilter
    mask=np.array(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255
    plate=(median*(1-mask[:,:,None])+fr*mask[:,:,None]).astype(np.uint8)
    t=i/fps; cfg,dx,dy,beck=interp(t)
    curl=(math.sin(t*2*math.pi*1.6)*22) if beck else None  # beckon curl upward cycle
    cape=render_cape(cfg,beckon_curl=curl)
    # rig canvas 1100x1500, feet ~1240, head 250 -> scale 0.40, centre x 430, feet y 592
    # trim EMPTY alpha only, scale WHOLE character to fit margins, gate bbox
    bbox=cape.getchannel("A").getbbox(); assert bbox, "empty cape"
    cape_t=cape.crop(bbox)
    # anchor: rig centre x=550, feet y=1240 in rig coords -> trimmed coords
    ax=(550+OX)*RS-bbox[0]; ay=(1240+OY)*RS-bbox[1]
    s=0.40/RS
    # fit: left>=24, top>=24, bottom<=696, right<=1256 with centre 430, feet 600
    s=min(s,(430+dx-24)/max(ax,1),(600+dy-24)/max(ay,1),(696-(600+dy))/max(cape_t.size[1]-ay,1),(1256-(430+dx))/max(cape_t.size[0]-ax,1))
    small=cape_t.resize((max(1,int(cape_t.size[0]*s)),max(1,int(cape_t.size[1]*s))),Image.LANCZOS)
    px,py=int(430+dx-ax*s),int(600+dy-ay*s)
    assert px>=24 and py>=24 and px+small.size[0]<=1256 and py+small.size[1]<=696, f"NO-CROP GATE FAIL f{i} bbox {px},{py},{small.size}"
    scene=Image.fromarray(plate).convert("RGBA")
    scene.alpha_composite(small,(px,py))
    scene.convert("RGB").save(f"{tmp}/f{i//2:04d}.jpg")
out=f"{OUT}/cape-jones-vs-pantera-fight-v10-no-square-crop-20261220.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-framerate","12","-i",f"{tmp}/f%04d.jpg","-i",SRC,
 "-map","0:v","-map","1:a","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",out],check=True)
print(out,os.path.getsize(out))
