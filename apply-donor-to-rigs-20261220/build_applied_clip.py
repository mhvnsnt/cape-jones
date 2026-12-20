#!/usr/bin/env python3
"""Applied test: Cape Jones v7c pieces ONLY.
Systems wired:
 A) Frankie/Foster-style symbol substitution library (mouth set from sliced/)
 B) Gumball Sc057/Sc059 timing description (holds/spacing) as dance preset
 C) Charlie/Rick peg hierarchy as layer order (cape<legs<upper arms<torso<lower arms<head<mouth)
Donor art: NONE used. Timing description from audit, Cape Jones pieces only.
"""
from PIL import Image, ImageDraw
import os, math, json, subprocess

ROOT=os.path.expanduser("~/workspace/cape-jones-rig")
BASE=os.path.join(ROOT,"sliced"); CUT=os.path.join(ROOT,"cut-limbs-v7c")
OUT=os.path.join(ROOT,"apply-donor-to-rigs-20261220")
FR=os.path.join(OUT,"frames"); os.makedirs(FR,exist_ok=True)
SCALE=0.95
SHOULDER={"L":(430,445),"R":(670,445)}; HIP={"L":(470,740),"R":(615,740)}
ARM={"L":((60,222),(76,30)),"R":((99,222),(76,30))}
LEG={"L":((95,314),(77,40)),"R":((100,314),(84,40))}
LEG_PIECES={"L":("Leg_Front_Upper.png","Leg_Front_Lower.png","Leg_Front_Cap.png"),
            "R":("Leg_Back_Upper.png","Leg_Back_Lower.png","Leg_Back_Cap.png")}
ARM_PIECES={"L":("Arm_Front_Upper.png","Arm_Front_Lower.png","Arm_Front_Cap.png"),
            "R":("Arm_Back_Upper.png","Arm_Back_Lower.png","Arm_Back_Cap.png")}
MOUTHS=["Mouth_Closed.png","Mouth_Smile.png","Mouth_Open.png","Mouth_Teeth.png","Mouth_Shout.png","Mouth_Smile.png"]

def load(p,scale=SCALE):
    im=Image.open(p).convert("RGBA")
    return im.resize((max(1,int(im.size[0]*scale)),max(1,int(im.size[1]*scale))),Image.LANCZOS)
def paste_at(c,im,cx,top): c.paste(im,(int(cx-im.size[0]/2),int(top)),im)
def limb(c,path,joint,angle,anchor):
    im=load(path); ax,ay=anchor[0]*SCALE,anchor[1]*SCALE
    layer=Image.new("RGBA",(1100,1500),(0,0,0,0))
    layer.paste(im,(int(joint[0]-ax),int(joint[1]-ay)),im)
    c.alpha_composite(layer.rotate(angle,center=joint,expand=False))
def cap_at(c,path,joint):
    im=load(path); c.paste(im,(int(joint[0]-im.size[0]/2),int(joint[1]-im.size[1]/2)),im)
def rot(v,a):
    r=math.radians(a); x,y=v
    return (x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r))
def ease(t): return t*t*(3-2*t)

# Timing preset derived from Sc057 (198f/25fps, 59/197 pairs diff>0.5) +
# Sc059 (105f, 35/104): roughly 1 moving beat in 3 sampled pairs -> dance on
# 2s with a held accent every 12 frames. This is a timing DESCRIPTION only.
def pose(f):
    beat=(f%24)/24.0; sway=math.sin(beat*2*math.pi)
    hold=1.0 if (f%12)>=10 else ease((f%12)/10.0)  # held accent
    twist=sway*18*hold
    return {
      "arm_upper":{"L":-60+twist,"R":60-twist},
      "arm_lower":{"L":-60-twist*1.4,"R":60+twist*1.4},
      "leg_upper":{"L":-10+sway*6,"R":10+sway*6},
      "leg_lower":{"L":-10-sway*6,"R":10-sway*6},
      "bob":int(abs(math.sin(beat*math.pi))*-14),
      "mouth":MOUTHS[(f//12)%len(MOUTHS)],
    }

def frame(f):
    cfg=pose(f); bob=cfg["bob"]
    c=Image.new("RGBA",(1100,1500),(52,58,72,255))
    d=ImageDraw.Draw(c); d.rectangle((0,1280,1100,1500),fill=(34,38,48,255))
    # peg order: cape_back < legs (shins visible in front of cape) < upper arms
    paste_at(c,load(os.path.join(BASE,"Cape_Back_Main.png")),550,410+bob)
    for side in ("L","R"):
        hip=(HIP[side][0],HIP[side][1]+bob); ball,anch=LEG[side]
        vec=(ball[0]-anch[0],ball[1]-anch[1]); up,low,cap=LEG_PIECES[side]
        limb(c,os.path.join(CUT,up),hip,cfg["leg_upper"][side],anch)
        rv=rot(vec,cfg["leg_upper"][side]); knee=(hip[0]+rv[0]*SCALE,hip[1]+rv[1]*SCALE)
        limb(c,os.path.join(CUT,low),knee,cfg["leg_lower"][side],(ball[0],0))
        cap_at(c,os.path.join(CUT,cap),knee)
    elbows={}
    for side in ("L","R"):
        ball,anch=ARM[side]; vec=(ball[0]-anch[0],ball[1]-anch[1])
        up,_,_=ARM_PIECES[side]; sh=(SHOULDER[side][0],SHOULDER[side][1]+bob)
        limb(c,os.path.join(CUT,up),sh,cfg["arm_upper"][side],anch)
        rv=rot(vec,cfg["arm_upper"][side]); elbows[side]=(sh[0]+rv[0]*SCALE,sh[1]+rv[1]*SCALE)
    paste_at(c,load(os.path.join(BASE,"Pelvis.png")),550,680+bob)
    paste_at(c,load(os.path.join(BASE,"Cape_Collar.png")),550,370+bob)
    paste_at(c,load(os.path.join(BASE,"Torso_Chest.png")),550,400+bob)
    paste_at(c,load(os.path.join(BASE,"Belt_Overlay.png")),550,670+bob)
    for side in ("L","R"):  # lower arms above torso (arm-snap slot)
        _,low,cap=ARM_PIECES[side]; ball,_=ARM[side]
        limb(c,os.path.join(CUT,low),elbows[side],cfg["arm_lower"][side],(ball[0],0))
        cap_at(c,os.path.join(CUT,cap),elbows[side])
    paste_at(c,load(os.path.join(BASE,"Neck.png"),scale=1.05),550,360+bob)
    paste_at(c,load(os.path.join(BASE,"Head_Front.png")),550,250+bob)
    # substitution mouth: scale sliced mouth (~100px) to face width, centred
    m=Image.open(os.path.join(BASE,cfg["mouth"])).convert("RGBA")
    mw=54; m=m.resize((mw,int(m.size[1]*mw/m.size[0])),Image.LANCZOS)
    c.paste(m,(550-mw//2,352+bob),m)
    d=ImageDraw.Draw(c)
    d.text((24,24),"CAPE JONES APPLIED TEST - v7c pieces only",fill=(255,255,255,255))
    d.text((24,48),"mouth substitution + Gumball timing description",fill=(200,210,225,255))
    return c.convert("RGB"),cfg

if __name__=="__main__":
    log=[]
    for f in range(96):
        im,cfg=frame(f); im.save(os.path.join(FR,f"f{f:03d}.png"))
        log.append({"frame":f,"mouth":cfg["mouth"],"bob":cfg["bob"]})
    json.dump(log,open(os.path.join(OUT,"applied-clip-log.json"),"w"),indent=1)
    mp4=os.path.join(OUT,"cape-jones-applied-donor-systems-test-20261220.mp4")
    subprocess.run(["ffmpeg","-y","-framerate","24","-i",os.path.join(FR,"f%03d.png"),
      "-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-movflags","+faststart",mp4],
      check=True,capture_output=True)
    # contact sheet: 6 frames
    sheet=Image.new("RGB",(1100,1000),(20,20,20))
    for i,f in enumerate([0,12,24,36,48,72]):
        im=Image.open(os.path.join(FR,f"f{f:03d}.png")).resize((366,500))
        sheet.paste(im,((i%3)*366,(i//3)*500))
    sheet.save(os.path.join(OUT,"contact-sheet-applied-20261220.png"))
    print(mp4,os.path.getsize(mp4))
