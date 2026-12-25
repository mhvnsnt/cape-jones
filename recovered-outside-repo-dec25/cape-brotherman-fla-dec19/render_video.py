import os, math, subprocess, sys
sys.path.insert(0,os.path.expanduser("~/workspace/cape-brotherman-fla-dec19"))
from rig import render, POSES
from PIL import Image, ImageDraw, ImageFilter
root=os.path.expanduser("~/workspace/cape-brotherman-fla-dec19")
keys=[POSES["rest"],POSES["flex"],POSES["laugh"],POSES["grab"],POSES["point"],POSES["rest"]]
# fill defaults
def norm(p):
    d=dict(upper_R=-16,upper_L=16,fore_R=-10,fore_L=10,hand_R="fist",hand_L="fist",
           handphi_R=190,handphi_L=-190,head="head",lean=0,root_y=0,head_tilt=0,
           thigh_R=-7,thigh_L=7,shin_R=-4,shin_L=4)
    d.update(p); return d
keys=[norm(k) for k in keys]
frames=[]
N=60
import os as _o
for i in range(int(_o.environ.get('START',0)),int(_o.environ.get('END',N))):
    t=i/(N-1)*(len(keys)-1); seg=min(int(t),len(keys)-2); f=t-seg
    f=f*f*(3-2*f)
    a,b=keys[seg],keys[seg+1]; p={}
    for k in a:
        if isinstance(a[k],(int,float)): p[k]=a[k]+(b[k]-a[k])*f
        else: p[k]=a[k] if f<0.5 else b[k]
    # bounce / breathing
    p["root_y"]=math.sin(i*0.55)*4
    p["head_tilt"]=math.sin(i*0.35)*2
    im=render(p,W=1100,H=1150)
    # club backdrop grade: vignette-ish border + floor
    bg=Image.new("RGBA",(1280,720),(26,16,52,255))
    d=ImageDraw.Draw(bg)
    for r in range(420,0,-40):
        d.ellipse([640-r*1.4,330-r,640+r*1.4,330+r],fill=(38,22,72,255))
    d.rectangle([0,600,1280,720],fill=(18,12,38,255))
    ch=im.resize((int(1100*0.60),int(1150*0.60)),Image.LANCZOS)
    bg.alpha_composite(ch,(640-ch.width//2,18))
    bg.convert("RGB").save(f"/tmp/bmframes/{i:03d}.png") if os.path.isdir("/tmp/bmframes") else None
    frames.append(i)
    print(i,flush=True)
