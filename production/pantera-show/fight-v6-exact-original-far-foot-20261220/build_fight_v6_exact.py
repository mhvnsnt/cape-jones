#!/usr/bin/env python3
"""Exact original movement/hand order. Only fix: beckon fist -> open palm
fingers up at wrist (t<1.1s). Far/back leg foot already toes other
direction (left, away from Pantera) in original and is untouched;
stance is original, not widened. No invented keyframes, no paste legs."""
import subprocess, math, os
import numpy as np
from PIL import Image, ImageDraw
SRC="/home/hatch/workspace/cape32-clips-in-chat-20261220/01-cape-jones-vs-pantera-fight-v2-tekken2d.mp4"
OUT="/home/hatch/workspace/fight-far-foot-fix-20261220/cape-jones-vs-pantera-fight-v6-exact-original-far-foot-20261220.mp4"
W,H,FPS=1280,720,24
def frames():
    p=subprocess.Popen(["ffmpeg","-v","error","-i",SRC,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
    p.wait()
sample=[f for i,f in enumerate(frames()) if i%20==0]
plate=np.percentile(np.stack(sample),20,axis=0).astype(np.uint8)
hand=Image.open("/home/hatch/workspace/cape-jones-rig/sliced/Hand_3_Open.png").convert("RGBA")
hand=hand.resize((48,int(48*hand.size[1]/hand.size[0])),Image.LANCZOS)
enc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",SRC,
 "-map","0:v","-map","1:a","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
for i,fr in enumerate(frames()):
    t=i/FPS
    if t<1.1:
        # track extended fist: white pixels in beckon region, rightmost cluster
        reg=fr[170:340,430:680].astype(int)
        white=(reg[:,:,0]>180)&(reg[:,:,1]>180)&(reg[:,:,2]>180)
        ys,xs=np.where(white)
        if len(xs):
            xmax=xs.max(); sel=xs>xmax-45
            cx=int(xs[sel].mean())+430; cy=int(ys[sel].mean())+170
            img=Image.fromarray(fr).convert("RGBA")
            mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).ellipse([cx-30,cy-30,cx+30,cy+30],fill=255)
            img.paste(Image.fromarray(plate).convert("RGBA"),(0,0),mask)
            curl=math.sin(t*2*math.pi*1.6)*18
            layer=Image.new("RGBA",(W,H),(0,0,0,0))
            layer.paste(hand,(cx-hand.size[0]//2-10,cy-hand.size[1]+34),hand)
            img.alpha_composite(layer.rotate(curl,center=(cx,cy+10),resample=Image.BILINEAR))
            fr=np.array(img.convert("RGB"))
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait()
print(OUT,os.path.getsize(OUT))
