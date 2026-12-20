import os,math,json,glob,subprocess
from PIL import Image,ImageDraw
import numpy as np, mediapipe as mp
W=os.path.dirname(os.path.abspath(__file__)); SRC=f"{W}/source.mp4"
P=os.path.expanduser("~/workspace/cape-jones-rig/sliced")
_C={}
def piece(n):
    if n not in _C: _C[n]=Image.open(f"{P}/{n}").convert("RGBA")
    return _C[n]
def paste(c,im,cx,cy):
    c.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))
def rot_paste(c,im,pivot,angle,at):
    # rotate piece about pivot (in piece coords), place pivot at `at`; angle deg CW positive screen
    big=Image.new("RGBA",(im.width*3,im.height*3),(0,0,0,0))
    big.alpha_composite(im,(im.width,im.height))
    bp=(pivot[0]+im.width,pivot[1]+im.height)
    r=big.rotate(-angle,center=bp,resample=Image.BICUBIC)
    c.alpha_composite(r,(int(at[0]-bp[0]),int(at[1]-bp[1])))
def split(im,y): return im.crop((0,0,im.width,y)),im.crop((0,y,im.width,im.height))
def ball(im,cx,cy,r=34):
    b=im.crop((cx-r,cy-r,cx+r,cy+r)).copy(); m=Image.new("L",(2*r,2*r),0)
    ImageDraw.Draw(m).ellipse([0,0,2*r,2*r],fill=255); b.putalpha(m); return b
ARMS={"L":piece("Arm_Front.png"),"R":piece("Arm_Back.png")}  # L=screen left
LEGS={"L":piece("Leg_Front_CLEAN.png"),"R":piece("Leg_Back_CLEAN.png")}
ELBOW={"L":(76,222),"R":(76,222)}; KNEE={"L":(95,314),"R":(100,314)}
def char(cfg):
    c=Image.new("RGBA",(1100,1500),(0,0,0,0)); bob=cfg["bob"]
    paste(c,piece("Cape_Back_Main.png"),550,430+833//2+bob//2)
    for s in "LR":  # legs front of cape
        hip=(470 if s=="L" else 615,740+bob); up,lo=split(LEGS[s],KNEE[s][1])
        rot_paste(c,up,(KNEE[s][0],0),cfg["leg_upper"][s],hip)
        a=math.radians(cfg["leg_upper"][s]); knee=(hip[0]-math.sin(a)*KNEE[s][1]*-1 if False else hip[0]+math.sin(a)*KNEE[s][1],hip[1]+math.cos(a)*KNEE[s][1])
        # CW rotation: down vector -> (sin,cos) for screen-left positive? use sign per side in cfg
        rot_paste(c,lo,(KNEE[s][0],0),cfg["leg_lower"][s],knee); paste(c,ball(LEGS[s],KNEE[s][0],KNEE[s][1],30),knee[0],knee[1])
    paste(c,piece("Pelvis.png"),550,725+bob)
    paste(c,piece("Cape_Collar.png"),550,430+bob)
    paste(c,piece("Torso_Chest.png"),550,545+bob)
    paste(c,piece("Belt_Overlay.png"),550,700+bob)
    for s in "LR":  # arms snap above torso
        sh=(430 if s=="L" else 670,445+bob); up,lo=split(ARMS[s],ELBOW[s][1])
        rot_paste(c,up,(ELBOW[s][0],0),cfg["arm_upper"][s],sh)
        a=math.radians(cfg["arm_upper"][s]); el=(sh[0]+math.sin(a)*ELBOW[s][1],sh[1]+math.cos(a)*ELBOW[s][1])
        rot_paste(c,lo,(ELBOW[s][0],0),cfg["arm_lower"][s],el); paste(c,ball(ARMS[s],ELBOW[s][0],ELBOW[s][1],32),el[0],el[1])
    paste(c,piece("Neck.png"),550,405+bob)
    paste(c,piece("Head_Front.png"),550,300+bob)
    return c
def bg():
    c=Image.new("RGBA",(720,1280),(233,220,196,255)); d=ImageDraw.Draw(c)
    d.rectangle([110,140,250,560],fill=(246,238,205),outline=(150,125,90),width=4)
    d.rectangle([55,720,665,980],fill=(196,178,158))
    d.rectangle([0,980,720,1280],fill=(154,104,66))
    for y in range(1020,1280,64): d.line([0,y,720,y],fill=(120,78,46),width=3)
    return c
# mocap
os.makedirs(f"{W}/srcframes",exist_ok=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",SRC,"-vf","fps=30,scale=360:640",f"{W}/srcframes/%04d.jpg"],check=True)
pose=mp.solutions.pose.Pose(static_image_mode=False,model_complexity=1,min_detection_confidence=0.5,min_tracking_confidence=0.5)
frames=[]; files=sorted(glob.glob(f"{W}/srcframes/*.jpg"))
for i,fn in enumerate(files):
    fr=np.array(Image.open(fn).convert("RGB"))
    r=pose.process(fr)
    if r.pose_landmarks: frames.append({"t":i/30,"lm":[(p.x,p.y,p.visibility or 0) for p in r.pose_landmarks.landmark]})
print("mocap",len(frames),"of",len(files))
json.dump(frames,open(f"{W}/mocap-landmarks.json","w"))
def th(a,b): return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
def wrap(a):
    while a>180:a-=360
    while a<-180:a+=360
    return a
# person right->Cape screen L, person left->Cape screen R. Angle CW from straight-down.
MAP={"L":(12,14,16,24,26,28),"R":(11,13,15,23,25,27)}
def ang_down(a,b): return wrap(th(a,b)-90)  # 0=down, + = toward screen right(CW)
def cfg_of(lm):
    au={};al={};lu={};ll={}
    for s,(sh,el,wr,hip,knee,ank) in MAP.items():
        au[s]=max(-170,min(170,ang_down(lm[sh],lm[el])))
        al[s]=max(-175,min(175,ang_down(lm[el],lm[wr])))
        lu[s]=max(-35,min(35,ang_down(lm[hip],lm[knee])))
        ll[s]=max(-40,min(40,ang_down(lm[knee],lm[ank])))
    hipy=(lm[23][1]+lm[24][1])/2
    return {"arm_upper":au,"arm_lower":al,"leg_upper":lu,"leg_lower":ll,
      "bob":int(max(-26,min(26,(hipy-0.80)*170))),"sway":int((lm[0][0]-0.5)*80),
      "mouth":"Mouth_Open.png" if abs(lm[9][1]-lm[10][1])>0.014 else "Mouth_Smile.png"}
cfgs=json.load(open(f"{W}/mocap-rig-angles.json")) if os.path.exists(f"{W}/mocap-rig-angles.json") else [cfg_of(f["lm"]) for f in frames]
def smooth(cs,w=2):
    out=[]
    for i,c in enumerate(cs):
        seg=cs[max(0,i-w):i+w+1]; o={"mouth":c["mouth"]}
        for k in ("arm_upper","arm_lower","leg_upper","leg_lower"):
            o[k]={s:sum(x[k][s] for x in seg)/len(seg) for s in "LR"}
        o["bob"]=int(sum(x["bob"] for x in seg)/len(seg)); o["sway"]=int(sum(x["sway"] for x in seg)/len(seg)); out.append(o)
    return out
cfgs=cfgs if os.path.exists(f"{W}/mocap-rig-angles.json") else smooth(cfgs); json.dump(cfgs,open(f"{W}/mocap-rig-angles.json","w"),indent=1)
for idx in (0,len(cfgs)//4,len(cfgs)//2,3*len(cfgs)//4,len(cfgs)-1): print(idx,round(frames[idx]["t"],2),cfgs[idx])
os.makedirs(f"{W}/frames",exist_ok=True)
dur=7.92; n=int(dur*24)
for i in range(n):
    t=i/24; cfg=cfgs[min(len(cfgs)-1,int(t*30))]
    c=bg(); ch=char(cfg); ch=ch.resize((858,1170))
    c.alpha_composite(ch,(int(360+cfg["sway"]-429),1240-1170))
    c.convert("RGB").save(f"{W}/frames/{i:04d}.png")
    if i in (0,n//4,n//2,3*n//4,n-1): c.convert("RGB").save(f"{W}/v2-check-{i}.png")
out=f"{W}/../cape-jones-tiktok-dance-V2-mocap-20261220.mp4"
subprocess.run(["ffmpeg","-y","-v","error","-framerate","24","-i",f"{W}/frames/%04d.png","-i",SRC,
 "-map","0:v","-map","1:a","-t",str(dur),"-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-c:a","aac","-movflags","+faststart",out],check=True)
print(out,os.path.getsize(out))
