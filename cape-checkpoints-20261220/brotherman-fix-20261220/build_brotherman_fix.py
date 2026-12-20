#!/usr/bin/env python3
"""Fixed Khali/Big Show template: Cape (right, taller) + BROTHERMAN Rig Jones 3 (left).
Duplicate overlay: Cape ghost fades/slides into Cape, BROTHERMAN ghost into BROTHERMAN.
Cape = approved v7c/Motorcycle placement via donor builders; BROTHERMAN = accepted
Rig Jones 3 (production/2d-parking-lot/brotherman-v3, docs/BROTHERMAN.md), measured
pivots, face_v3 mouth/blink. No guessed placement, no burn-in labels."""
import os,sys,math,subprocess
sys.path.insert(0,os.path.expanduser("~/workspace/cape-jones-rig/apply-donor-to-rigs-20261220"))
sys.path.insert(0,os.path.expanduser("~/workspace/cape-jones-rig/apply-donor-to-rigs-v2-20261220"))
RIGDIR=os.environ.get("BROTHERMAN_RIG","/tmp/brother-fix/rig")
sys.path.insert(0,RIGDIR)
import build_applied_clip as v1, build_v2_v3 as b23
from rig_v3 import Rig, aim
import face_v3
from PIL import Image,ImageDraw
OUT=os.path.expanduser("~/workspace/brotherman-fix-20261220"); os.makedirs(OUT,exist_ok=True)
rig=Rig(os.path.join(RIGDIR,"rig_v3.json"))
HEAD_OFF=tuple(rig.spec["pieces"]["Head"]["offset"])
_head_cache={}
def bro_head(mouth,eyes):
    k=(mouth,eyes)
    if k not in _head_cache:
        _head_cache[k]=face_v3.apply(rig.img["Head"],HEAD_OFF,mouth=mouth,eyes=eyes)
    return _head_cache[k]
def cape_char(cfg):
    bob=int(cfg.get("bob",0)); c=Image.new("RGBA",(1100,1500),(0,0,0,0))
    v1.paste_at(c,v1.load(os.path.join(v1.BASE,"Cape_Back_Main.png")),550,410+bob)
    for side in ("L","R"):
        hip=(v1.HIP[side][0],v1.HIP[side][1]+bob); ball,anch=v1.LEG[side]
        vec=(ball[0]-anch[0],ball[1]-anch[1]); up,low,cap=v1.LEG_PIECES[side]
        v1.limb(c,os.path.join(v1.CUT,up),hip,cfg["leg_upper"][side],anch)
        rv=v1.rot(vec,cfg["leg_upper"][side]); knee=(hip[0]+rv[0]*v1.SCALE,hip[1]+rv[1]*v1.SCALE)
        v1.limb(c,os.path.join(v1.CUT,low),knee,cfg["leg_lower"][side],(ball[0],0)); v1.cap_at(c,os.path.join(v1.CUT,cap),knee)
    elbows={}
    for side in ("L","R"):
        ball,anch=v1.ARM[side]; vec=(ball[0]-anch[0],ball[1]-anch[1]); up,_,_=v1.ARM_PIECES[side]
        sh=(v1.SHOULDER[side][0],v1.SHOULDER[side][1]+bob)
        v1.limb(c,os.path.join(v1.CUT,up),sh,cfg["arm_upper"][side],anch)
        rv=v1.rot(vec,cfg["arm_upper"][side]); elbows[side]=(sh[0]+rv[0]*v1.SCALE,sh[1]+rv[1]*v1.SCALE)
    for name,y in [("Pelvis.png",680),("Cape_Collar.png",370),("Torso_Chest.png",400),("Belt_Overlay.png",670)]:
        v1.paste_at(c,v1.load(os.path.join(v1.BASE,name)),550,y+bob)
    for side in ("L","R"):
        _,low,cap=v1.ARM_PIECES[side]; ball,_=v1.ARM[side]
        v1.limb(c,os.path.join(v1.CUT,low),elbows[side],cfg["arm_lower"][side],(ball[0],0)); v1.cap_at(c,os.path.join(v1.CUT,cap),elbows[side])
    v1.paste_at(c,v1.load(os.path.join(v1.BASE,"Neck.png"),scale=1.05),550,360+bob)
    v1.paste_at(c,v1.load(os.path.join(v1.BASE,"Head_Front.png")),550,250+bob)
    b23.skin_cover(c,bob); b23.clean_mouth(c,cfg.get("mouth","Mouth_Smile.png"),bob)
    return c
def bro_char(cfg,t):
    au,al,lu,ll=cfg["arm_upper"],cfg["arm_lower"],cfg["leg_upper"],cfg["leg_lower"]
    def cl(v,lo,hi): return max(lo,min(hi,v))
    targets={
      "UpperArmR": cl(abs(au["L"])*0.85,0,125), "ForearmR": cl(abs(al["L"])*0.9,0,150),
      "UpperArmL": -cl(abs(au["R"])*0.85,0,125), "ForearmL": -cl(abs(al["R"])*0.9,0,150),
      "ThighR": cl(abs(lu["L"])*0.8,0,32), "ShinR": cl(ll["L"]*0.8,-28,28),
      "ThighL": -cl(abs(lu["R"])*0.8,0,32), "ShinL": cl(ll["R"]*0.8,-28,28)}
    if t>=8.5:
        targets["UpperArmR"]=125; targets["ForearmR"]=150
        targets["UpperArmL"]=-38; targets["ForearmL"]=-72
    pose=aim(rig,targets)
    mouth="A" if cfg.get("mouth")=="Mouth_Shout.png" else ("E" if cfg.get("mouth") in ("Mouth_Open.png","Mouth_Teeth.png") else "smile")
    eyes="closed" if ((t+1.4)%3.0)<0.12 else "open"
    c=Image.new("RGBA",(720,1280),(0,0,0,0))
    rig.draw(c,pose,at=(205,703+int(cfg.get("bob",0)*0.6)),scale=0.42,swaps={"Head":bro_head(mouth,eyes)})
    return c
def interp(keys,t):
    if t<=keys[0][0]: return {k:(dict(v) if isinstance(v,dict) else v) for k,v in keys[0][1].items()}
    for (t0,a),(t1,b) in zip(keys,keys[1:]):
        if t<=t1:
            u=v1.ease((t-t0)/(t1-t0)); out={}
            for k in a:
                if isinstance(a[k],dict): out[k]={s:a[k][s]+(b[k][s]-a[k][s])*u for s in a[k]}
                elif isinstance(a[k],(int,float)): out[k]=a[k]+(b[k]-a[k])*u
                else: out[k]=a[k]
            return out
    return {k:(dict(v) if isinstance(v,dict) else v) for k,v in keys[-1][1].items()}
def P(au,al,lu,ll,bob=0,mouth="Mouth_Smile.png"):
    return {"arm_upper":{"L":au[0],"R":au[1]},"arm_lower":{"L":al[0],"R":al[1]},"leg_upper":{"L":lu[0],"R":lu[1]},"leg_lower":{"L":ll[0],"R":ll[1]},"bob":bob,"mouth":mouth}
def bg_lot(w,h):
    c=Image.new("RGB",(w,h),(135,190,225)); d=ImageDraw.Draw(c)
    d.rectangle((0,int(h*.58),w,h),fill=(82,86,92))
    for x in range(-100,w,180): d.line((x,h,x+220,int(h*.58)),fill=(245,220,90),width=8)
    d.rectangle((0,int(h*.48),w,int(h*.58)),fill=(170,170,165))
    for x in range(40,w,220): d.rectangle((x,int(h*.38),x+130,int(h*.50)),fill=(210,200,180))
    return c
def paste_cape(canvas,im,cx,bottom,scale,alpha=255):
    im=im.resize((int(1100*scale),int(1500*scale)),Image.LANCZOS)
    if alpha<255:
        im.putalpha(im.getchannel("A").point(lambda v:v*alpha//255))
    canvas.alpha_composite(im,(int(cx-im.size[0]/2),int(bottom-im.size[1])))
def ghost(canvas,im,dx,alpha):
    g=im.copy(); g.putalpha(g.getchannel("A").point(lambda v:v*alpha//255))
    canvas.alpha_composite(g,(dx,0))
K2=[(0,P((-30,30),(-40,40),(-14,14),(-6,6),0)),
(1.5,P((-80,80),(-95,95),(-20,20),(-10,10),-12,"Mouth_Open.png")),
(3,P((-95,95),(-60,60),(-38,38),(28,-28),55,"Mouth_Teeth.png")),
(4.5,P((-70,90),(-120,70),(-24,24),(-8,8),-8,"Mouth_Open.png")),
(6,P((-25,95),(-35,130),(-12,18),(-6,10),0)),
(7.5,P((-30,100),(-40,135),(-16,14),(-8,8),-6)),
(9,P((-130,45),(-155,80),(-26,20),(18,-8),-10,"Mouth_Shout.png")),
(11,P((-140,40),(-160,85),(-30,24),(20,-10),-6,"Mouth_Shout.png"))]
def frame(t):
    c=bg_lot(720,1280).convert("RGBA"); cfg=interp(K2,t)
    cfg["bob"]+=int(abs(math.sin(t*math.pi*2.2))*-12)
    cape=Image.new("RGBA",(720,1280),(0,0,0,0)); paste_cape(cape,cape_char(cfg),515,1240,0.72)
    bro=bro_char(cfg,t)
    for beat in (6.5,9.0):
        if beat<=t<beat+0.7:
            u=(t-beat)/0.7; off=int((1-u)*110); alpha=int(110*(1-u)+30)
            ghost(c,bro,-off,alpha)
            ghost(c,cape,off,alpha)
    c.alpha_composite(bro,(0,0)); c.alpha_composite(cape,(0,0))
    return c.convert("RGB")
def _render_one(args):
    f,path=args; im=frame(f/12); im.save(path); return path
def encode(name,dur,src_audio):
    from multiprocessing import Pool
    mp4=os.path.join(OUT,name); n=int(dur*12)
    fdir="/tmp/brother-fix/frames"; os.makedirs(fdir,exist_ok=True)
    jobs=[(f,os.path.join(fdir,f"{f:04d}.png")) for f in range(n)]
    with Pool(3) as pool: pool.map(_render_one,jobs)
    for f in (0,44,78,84,108,131):
        if f<n:
            import shutil; shutil.copy(os.path.join(fdir,f"{f:04d}.png"),os.path.join(OUT,name.replace(".mp4",f"-f{f*2}.png")))
    subprocess.run(["ffmpeg","-y","-framerate","12","-i",os.path.join(fdir,"%04d.png"),"-i",src_audio,"-map","0:v","-map","1:a","-t",str(dur),"-r","24","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-shortest","-movflags","+faststart",mp4],check=True,capture_output=True)
    print(mp4,os.path.getsize(mp4))
if __name__=="__main__":
    encode("cape-brotherman-khali-bigshow-parkinglot-fixed-20261220.mp4",11.0,"/var/tmp/tiktok-free/7720750617639128359-play.mp4")
