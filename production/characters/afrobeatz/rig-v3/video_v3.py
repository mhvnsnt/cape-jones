#!/usr/bin/env python3
"""Fluid FK performance: eased keyframe interpolation, beat bounce,
elbow/wrist lag, chain pendulum, tails sway, head counter-tilt."""
import math, os, subprocess
from rig3 import render, POSES
ROOT=os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{ROOT}/renders/frames',exist_ok=True)
# timeline: (time, pose, eyes, mouth, hand_r, hand_l, chain)
TL=[(0.0,'idle',None,None,None,None,True),(1.2,'rap_point','eyes_angry','mouth_shout','hand_point',None,True),
 (2.6,'rap_open','eyes_wide','mouth_o','hand_open_palm','hand_open_back',True),
 (4.0,'grab_mic','eyes_half','mouth_grin','hand_grab',None,True),
 (5.4,'shout','eyes_angry','mouth_shout','fist_r','fist_l',True),
 (6.8,'laugh','eyes_closed','mouth_grin',None,None,True),
 (8.2,'rap_open','eyes_wide','mouth_o','hand_open_palm','hand_open_back',False),
 (9.6,'idle_nochain',None,None,None,None,False)]
NUM=['sh_r','sh_l','el_r','el_l','wr_r','wr_l','bob','head_tilt','sway']
def pose_kw(name):
    d=dict(sh_r=0,sh_l=0,el_r=0,el_l=0,wr_r=0,wr_l=0,bob=0,head_tilt=0,sway=0)
    for k,v in POSES[name].items():
        if k in d: d[k]=v
    return d
FPS=20; DUR=10.8
for f in range(int(FPS*DUR)):
    t=f/FPS
    i=max(0,min(len(TL)-2,next((j for j in range(len(TL)-1) if TL[j][0]<=t<TL[j+1][0]),len(TL)-2)))
    t0,t1=TL[i][0],TL[i+1][0]; u=min(1,max(0,(t-t0)/(t1-t0)))
    u=u*u*(3-2*u)  # smoothstep
    a,b=pose_kw(TL[i][1]),pose_kw(TL[i+1][1])
    kw={k:a[k]+(b[k]-a[k])*u for k in NUM}
    beat=math.sin(t*2*math.pi*1.5)  # 90 BPM bounce
    kw['bob']+=beat*2.2; kw['head_tilt']+=math.sin(t*2*math.pi*0.75)*1.6
    kw['el_r']+=math.sin(t*2*math.pi*1.5-0.7)*4; kw['el_l']+=math.sin(t*2*math.pi*1.5-0.7)*4
    kw['wr_r']+=math.sin(t*2*math.pi*1.5-1.3)*6; kw['wr_l']+=math.sin(t*2*math.pi*1.5-1.3)*6
    src=TL[i] if u<0.5 else TL[i+1]
    im=render(chain=src[6],eyes=src[2],mouth=src[3],hand_r=src[4],hand_l=src[5],
        chain_swing=math.sin(t*2*math.pi*0.75-0.9)*3.5,
        tail_sway=math.sin(t*2*math.pi*0.75-1.4)*7,**kw)
    im.crop((170,0,1070,1560)).convert('RGB').save(f'{ROOT}/renders/frames/f{f:04d}.jpg',quality=88)
    if f%40==0: print(f,flush=True)
audio=os.path.expanduser('~/workspace/cape-afrobeatz-dec19/audio/took-all-my-hoes-mix-v3.mp3')
subprocess.run(['ffmpeg','-y','-framerate',str(FPS),'-i',f'{ROOT}/renders/frames/f%04d.jpg',
 '-i',audio,'-t',str(DUR),'-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',
 f'{ROOT}/renders/afrobeatz-rig-v3-proof.mp4'],check=True,capture_output=True)
print('video done')
