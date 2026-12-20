#!/usr/bin/env python3
"""Fight v7 leg anatomy fix, fast polygon-mask version.
Hip/thigh correct untouched; only shin/foot flip at knee (Mars diagnosis).
Exact original movements/hand order, beckon open palm up, approved v7c
lower-leg piece + cap gap 0, no paste picture/crop/burn-in. On 2s."""
import subprocess, math, os
import numpy as np
from PIL import Image, ImageDraw
SRC="/home/hatch/workspace/cape32-clips-in-chat-20261220/01-cape-jones-vs-pantera-fight-v2-tekken2d.mp4"
OUTDIR="/home/hatch/workspace/fight-leg-anatomy-fix-20261220"
OUT=f"{OUTDIR}/cape-jones-vs-pantera-fight-v7-leg-anatomy-fixed-20261220.mp4"
CUT="/home/hatch/workspace/cape-jones-rig/cut-limbs-v7c"; BASE="/home/hatch/workspace/cape-jones-rig/sliced"
W,H,FPS,SCALE=1280,720,24,0.32
p=subprocess.Popen(["ffmpeg","-v","error","-i",SRC,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
frames=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    frames.append(np.frombuffer(b,np.uint8).reshape(H,W,3).copy())
p.wait()
plate=Image.fromarray(np.percentile(np.stack(frames[::30]),20,axis=0).astype(np.uint8)).convert("RGBA")
_cache={}
def piece(name):
    if name not in _cache:
        im=Image.open(f"{CUT}/{name}").convert("RGBA")
        _cache[name]=im.resize((int(im.size[0]*SCALE),int(im.size[1]*SCALE)),Image.LANCZOS)
    return _cache[name].copy()
def limb(canvas,name,joint,angle,anchor):
    im=piece(name); S=260
    layer=Image.new("RGBA",(S,S),(0,0,0,0))
    layer.paste(im,(int(S/2-anchor[0]*SCALE),int(S/2-anchor[1]*SCALE)),im)
    canvas.alpha_composite(layer.rotate(angle,center=(S/2,S/2),resample=Image.BILINEAR),
                           (int(joint[0]-S/2),int(joint[1]-S/2)))
hand=Image.open(f"{BASE}/Hand_3_Open.png").convert("RGBA")
hand=hand.resize((48,int(48*hand.size[1]/hand.size[0])),Image.LANCZOS)
enc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","12","-i","-","-i",SRC,
 "-map","0:v","-map","1:a","-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
n=0
for i in range(0,len(frames),2):
    fr=frames[i]; t=i/FPS
    small=fr[::4,::4].astype(int)
    white=(small[:,:,0]>165)&(small[:,:,1]>165)&(small[:,:,2]>165)
    torso=white.copy(); torso[:45,:]=False; torso[108:,:]=False; torso[:,165:]=False; torso[:,:70]=False
    ys,xs=np.where(torso)
    img=Image.fromarray(fr).convert("RGBA")
    if len(xs)>20:
        cx=float(np.median(xs))*4
        belt=385
        for y in range(107,80,-1):
            if white[y,int(cx/4-24):int(cx/4+24)].sum()>16:
                belt=y*4; break
        hip=(cx-26,belt+16)
        low=white.copy(); low[:120,:]=False; low[:,165:]=False
        ys2,xs2=np.where(low)
        if len(ys2):
            ground=float(ys2.max())*4
            far=xs2[(ys2>ground/4-7)&(xs2<hip[0]/4-8)]*4
            front=xs2[(ys2>ground/4-7)&(xs2>hip[0]/4+8)]*4
            sel=ys2[xs2<hip[0]/4-8]*4; fary=float(sel.max()) if len(sel) else 0
            if len(far) and len(front):
                farx,frontx=float(far.min()),float(front.max())
                if frontx-farx>=115 and hip[0]-135<=farx<=hip[0]-55 and fary>=ground-18:
                    n+=1
                    s=(ground-hip[1])/172.0
                    knee=(hip[0]-44*s,hip[1]+58*s)
                    # mask old shin/foot polygon only (thigh untouched)
                    mask=Image.new("L",(W,H),0)
                    ImageDraw.Draw(mask).polygon([
                        (knee[0]-26,knee[1]+2),(knee[0]+24,knee[1]+2),
                        (farx+58,ground+4),(farx-8,ground+4)],fill=255)
                    img.paste(plate,(0,0),mask)
                    d=ImageDraw.Draw(img)
                    d.polygon([(knee[0]-26,knee[1]+2),(knee[0]+24,knee[1]+2),
                               (farx+58,ground-38),(knee[0]-24,ground-38)],fill=(16,9,30,255))
                    limb(img,"Leg_Back_Lower.png",knee,20,(100,0))
                    cap=piece("Leg_Back_Cap.png")
                    img.paste(cap,(int(knee[0]-cap.size[0]/2),int(knee[1]-cap.size[1]/2)),cap)
    if any(a<=t<b for a,b in [(0,1.1),(5.0,5.9),(7.2,8.0)]):
        reg=fr[170:340,430:680].astype(int)
        wht=(reg[:,:,0]>180)&(reg[:,:,1]>180)&(reg[:,:,2]>180)
        ys,xs=np.where(wht)
        if len(xs):
            xmax=xs.max(); sel=xs>xmax-45
            cx=int(xs[sel].mean())+430; cy=int(ys[sel].mean())+170
            mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).ellipse([cx-30,cy-30,cx+30,cy+30],fill=255)
            img.paste(plate,(0,0),mask)
            curl=math.sin(t*2*math.pi*1.6)*18; S=160
            layer=Image.new("RGBA",(S,S),(0,0,0,0))
            layer.paste(hand,(S//2-hand.size[0]//2-10,S//2-hand.size[1]+34),hand)
            img.alpha_composite(layer.rotate(curl,center=(S//2,S//2+10),resample=Image.BILINEAR),
                                (cx-S//2,cy-S//2))
    enc.stdin.write(np.array(img.convert("RGB")).tobytes())
enc.stdin.close(); enc.wait()
print(OUT,os.path.getsize(OUT),"leg-fixed",n)
