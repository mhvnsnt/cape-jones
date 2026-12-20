import os,sys,math,subprocess
sys.path.insert(0,os.path.expanduser("~/workspace/cape-jones-rig/apply-donor-to-rigs-20261220"))
sys.path.insert(0,os.path.expanduser("~/workspace/cape-jones-rig/apply-donor-to-rigs-v2-20261220"))
import build_applied_clip as v1, build_v2_v3 as b23
from PIL import Image,ImageDraw
OUT="/var/tmp/tiktok-free/out"; os.makedirs(OUT,exist_ok=True)
def char(cfg):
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
def interp(keys,t):
    # keys [(time, dict angles...)] smoothstep between
    if t<=keys[0][0]: return keys[0][1]
    for (t0,a),(t1,b) in zip(keys,keys[1:]):
        if t<=t1:
            u=v1.ease((t-t0)/(t1-t0)); out={}
            for k in a:
                if isinstance(a[k],dict): out[k]={s:a[k][s]+(b[k][s]-a[k][s])*u for s in a[k]}
                elif isinstance(a[k],(int,float)): out[k]=a[k]+(b[k]-a[k])*u
                else: out[k]=a[k]
            return out
    return keys[-1][1]
def P(au,al,lu,ll,bob=0,mouth="Mouth_Smile.png"):
    return {"arm_upper":{"L":au[0],"R":au[1]},"arm_lower":{"L":al[0],"R":al[1]},"leg_upper":{"L":lu[0],"R":lu[1]},"leg_lower":{"L":ll[0],"R":ll[1]},"bob":bob,"mouth":mouth}
def bg_room(w,h):
    c=Image.new("RGB",(w,h),(238,226,205)); d=ImageDraw.Draw(c)
    d.rectangle((0,int(h*.72),w,h),fill=(150,105,70))
    for i in range(6): d.line((0,int(h*.72)+i*55,w,int(h*.72)+i*55),fill=(120,82,52),width=3)
    d.rectangle((int(w*.08),int(h*.55),int(w*.92),int(h*.73)),fill=(196,178,160))
    d.rectangle((int(w*.15),int(h*.12),int(w*.35),int(h*.42)),fill=(250,244,220),outline=(160,140,110),width=6)
    return c
def bg_lot(w,h):
    c=Image.new("RGB",(w,h),(135,190,225)); d=ImageDraw.Draw(c)
    d.rectangle((0,int(h*.58),w,h),fill=(82,86,92))
    for x in range(-100,w,180): d.line((x,h,x+220,int(h*.58)),fill=(245,220,90),width=8)
    d.rectangle((0,int(h*.48),w,int(h*.58)),fill=(170,170,165))
    for x in range(40,w,220): d.rectangle((x,int(h*.38),x+130,int(h*.50)),fill=(210,200,180))
    return c
def paste_char(canvas,im,cx,bottom,scale,alpha=255):
    im=im.resize((int(1100*scale),int(1500*scale)),Image.LANCZOS)
    if alpha<255:
        a=im.getchannel("A").point(lambda v:v*alpha//255); im.putalpha(a)
    canvas.alpha_composite(im,(int(cx-im.size[0]/2),int(bottom-im.size[1])))
def encode(name,frames_fn,dur,src_audio,w=720,h=1280):
    mp4=os.path.join(OUT,name); n=int(dur*24)
    ff=subprocess.Popen(["ffmpeg","-y","-framerate","24","-f","image2pipe","-vcodec","png","-i","-","-i",src_audio,"-map","0:v","-map","1:a","-t",str(dur),"-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-shortest","-movflags","+faststart",mp4],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for f in range(n):
        im=frames_fn(f/24); im.save(ff.stdin,"PNG")
        if f in (0,n//3,2*n//3,n-1): im.save(os.path.join(OUT,name.replace(".mp4",f"-f{f}.png")))
    ff.stdin.close(); ff.wait(); print(mp4,os.path.getsize(mp4),ff.returncode)
# Dance 1 observed: side hand-to-mouth sway, low swings, clasp, raise/wave, both up, down, face frame; geeky leg steps throughout
K1=[(0,P((-35,45),(-95,35),(-18,14),(-8,18),0,"Mouth_Open.png")),
(1,P((-55,25),(-70,70),(-24,8),(-14,24),-8,"Mouth_Open.png")),
(2,P((-20,55),(-35,95),(8,-20),(20,-10),0,"Mouth_Smile.png")),
(3,P((-45,45),(-80,80),(-16,16),(-6,6),-10,"Mouth_Teeth.png")),
(4,P((-120,70),(-150,55),(-22,10),(-12,22),-16,"Mouth_Shout.png")),
(5,P((-135,135),(-160,160),(10,-24),(22,-12),-20,"Mouth_Shout.png")),
(6,P((-40,40),(-60,60),(-18,18),(-8,8),0,"Mouth_Smile.png")),
(7,P((-105,105),(-165,165),(-14,14),(-6,6),-6,"Mouth_Open.png")),
(7.94,P((-105,105),(-165,165),(-14,14),(-6,6),-6,"Mouth_Open.png"))]
def f1(t):
    c=bg_room(720,1280).convert("RGBA"); cfg=interp(K1,t)
    cfg["bob"]+=int(abs(math.sin(t*math.pi*2))*-10)
    paste_char(c,char(cfg),360,1240,0.78); return c.convert("RGB")
encode("cape-jones-tiktok-dance-fullbody-20261220.mp4",f1,7.94,"/var/tmp/tiktok-free/7720864288553880846-play.mp4")
# Dance2 observed two-person: bounce, arms out, squat lean, rise twist, hand wave/hip, duplicate slide ~6.5 & 9, dab-lean finish
K2=[(0,P((-30,30),(-40,40),(-14,14),(-6,6),0)),
(1.5,P((-80,80),(-95,95),(-20,20),(-10,10),-12,"Mouth_Open.png")),
(3,P((-95,95),(-60,60),(-38,38),(28,-28),55,"Mouth_Teeth.png")),
(4.5,P((-70,90),(-120,70),(-24,24),(-8,8),-8,"Mouth_Open.png")),
(6,P((-25,95),(-35,130),(-12,18),(-6,10),0)),
(7.5,P((-30,100),(-40,135),(-16,14),(-8,8),-6)),
(9,P((-130,45),(-155,80),(-26,20),(18,-8),-10,"Mouth_Shout.png")),
(11,P((-140,40),(-160,85),(-30,24),(20,-10),-6,"Mouth_Shout.png"))]
def f2(t):
    c=bg_lot(720,1280).convert("RGBA"); cfg=interp(K2,t)
    cfg["bob"]+=int(abs(math.sin(t*math.pi*2.2))*-12)
    # duplicate overlay: ghost copies slide onto themselves at observed beats
    for beat in (6.5,9.0):
        if beat<=t<beat+0.7:
            u=(t-beat)/0.7; off=int((1-u)*260)
            paste_char(c,char(cfg),205-off,1220,0.62,110); paste_char(c,char(cfg),515+off,1240,0.72,110)
    paste_char(c,char(cfg),205,1220,0.62); paste_char(c,char(cfg),515,1240,0.72)
    return c.convert("RGB")
encode("cape-brotherman-khali-bigshow-parkinglot-20261220.mp4",f2,11.0,"/var/tmp/tiktok-free/7720750617639128359-play.mp4")
print("done")
