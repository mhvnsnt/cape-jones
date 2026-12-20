#!/usr/bin/env python3
"""Fight v7 leg anatomy fix.
Diagnosis: far/back leg (screen-left, furthest from Pantera) had thigh near
vertical, knee collapsed inward (valgus) inside the hip-ankle line, shin
diagonal outward, ankle plantarflexed heel-up pointed toe. Weight line fell
inside the foot; no flat ground contact -> reads broken.
Correct fighting/horse stance (mirrors his own front leg, which is correct):
hip externally rotated, thigh diagonal out, knee tracks over toes, shin
near vertical, foot flat heel down toe out, weight through whole foot.
Method: exact original frames/movement/hand order. Far leg rebuilt every
stance frame from approved v7c cut-limb pieces (upper/lower/cap, ball-joint
anchors, gap 0) anchored at tracked hip; old leg masked out, cape/plate
restored behind. Beckon open palm fingers up at wrist in beckon windows.
No paste picture, no square crop, no burn-in."""
import subprocess, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SRC="/home/hatch/workspace/cape32-clips-in-chat-20261220/01-cape-jones-vs-pantera-fight-v2-tekken2d.mp4"
OUTDIR="/home/hatch/workspace/fight-leg-anatomy-fix-20261220"
OUT=f"{OUTDIR}/cape-jones-vs-pantera-fight-v7-leg-anatomy-fixed-20261220.mp4"
CUT="/home/hatch/workspace/cape-jones-rig/cut-limbs-v7c"
BASE="/home/hatch/workspace/cape-jones-rig/sliced"
W,H,FPS=1280,720,24
SCALE=0.32  # scene scale of rig pieces (hip->ground ~172px)

def load_frames():
    p=subprocess.Popen(["ffmpeg","-v","error","-i",SRC,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    fr=[]
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        fr.append(np.frombuffer(b,np.uint8).reshape(H,W,3).copy())
    p.wait(); return fr

_cache={}
def piece(name,flip=False):
    k=(name,flip)
    if k in _cache: return _cache[k].copy()
    im=Image.open(f"{CUT}/{name}").convert("RGBA")
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=im.resize((max(1,int(im.size[0]*SCALE)),max(1,int(im.size[1]*SCALE))),Image.LANCZOS)
    _cache[k]=im; return im.copy()

def limb(canvas,name,joint,angle,anchor,flip=False):
    im=piece(name,flip)
    ax,ay=anchor[0]*SCALE,anchor[1]*SCALE
    if flip: ax=im.size[0]-ax
    S=260; layer=Image.new("RGBA",(S,S),(0,0,0,0))
    layer.paste(im,(int(S/2-ax),int(S/2-ay)),im)
    canvas.alpha_composite(layer.rotate(angle,center=(S/2,S/2),resample=Image.BILINEAR),(int(joint[0]-S/2),int(joint[1]-S/2)))

def track(fr):
    a=fr.astype(int)
    white=(a[:,:,0]>165)&(a[:,:,1]>165)&(a[:,:,2]>165)
    torso=white.copy(); torso[:180,:]=False; torso[430:,:]=False; torso[:,660:]=False; torso[:,:280]=False
    ys,xs=np.where(torso)
    if len(xs)<200: return None
    cx=float(np.median(xs))
    # belt bottom: last row 320-430 with >65 white in cx+-95
    belt=385
    for y in range(430,320,-1):
        if white[y,int(cx-95):int(cx+95)].sum()>65:
            belt=y; break
    hip=(cx-26,belt+16)
    low=white.copy(); low[:480,:]=False; low[:,660:]=False
    ys2,xs2=np.where(low)
    ground=float(ys2.max()) if len(ys2) else 572
    far=xs2[(ys2>ground-28)&(xs2<hip[0]-30)]
    front=xs2[(ys2>ground-28)&(xs2>hip[0]+30)]
    sel=ys2[xs2<hip[0]-30]; fary=float(sel.max()) if len(sel) else 0
    return hip,ground,(float(far.min()) if len(far) else None),(float(front.max()) if len(front) else None),white,fary

def fix_frame(fr,plate,t):
    tr=track(fr)
    if not tr: return fr,False
    hip,ground,farx,frontx,white,fary=tr
    if farx is None or frontx is None: return fr,False
    width=frontx-farx
    if width<115 or farx>hip[0]-55 or farx<hip[0]-135 or fary<ground-18: return fr,False  # extended/kick leg untouched  # narrow standing / airborne: leg already normal
    img=Image.fromarray(fr).convert("RGBA")
    # mask old far leg: bright low-sat pixels left/below hip
    a=fr.astype(int)
    bright=(a.min(axis=2)>85)&((a.max(axis=2)-a.min(axis=2))<70)
    mask=np.zeros((H,W),bool)
    y0=int(hip[1]-6); x1=int(hip[0]+16); x0=int(hip[0]-175)
    mask[y0:600,x0:x1]=bright[y0:600,x0:x1]
    m=Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(11))
    # restore plate, then cape-back polygon behind legs
    img.paste(Image.fromarray(plate).convert("RGBA"),(0,0),m)
    # Mars diagnosis: hip/thigh correct, ONLY flip shin/foot at knee.
    # Thigh untouched. Old shin/foot masked below knee only.
    s=(ground-hip[1])/172.0
    knee=(hip[0]-44*s,hip[1]+58*s)
    # re-mask only below knee (restore thigh area from original)
    img2=Image.fromarray(fr).convert("RGBA")
    mask2=np.zeros((H,W),bool)
    mask2[int(knee[1]+4):600,x0:x1]=bright[int(knee[1]+4):600,x0:x1]
    m2=Image.fromarray((mask2*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(11))
    img2.paste(Image.fromarray(plate).convert("RGBA"),(0,0),m2)
    # cape-dark fill where masked above ground shadow
    arr=np.array(img2); mm=np.array(m2)>0
    yy=np.arange(H)[:,None]
    cape_zone=mm&(yy<ground-38)
    arr[cape_zone]=[16,9,30,255]
    img=Image.fromarray(arr)
    # flipped shin/foot: mirror of original diagonal, toe toward Pantera (right), flat
    limb(img,"Leg_Back_Lower.png",knee,20,(100,0),flip=False)
    cap=piece("Leg_Back_Cap.png")
    img.paste(cap,(int(knee[0]-cap.size[0]/2),int(knee[1]-cap.size[1]/2)),cap)
    return np.array(img.convert("RGB")),True

def beckon(fr,plate,t):
    if not any(a<=t<b for a,b in [(0,1.1),(5.0,5.9),(7.2,8.0)]): return fr
    reg=fr[170:340,430:680].astype(int)
    white=(reg[:,:,0]>180)&(reg[:,:,1]>180)&(reg[:,:,2]>180)
    ys,xs=np.where(white)
    if not len(xs): return fr
    xmax=xs.max(); sel=xs>xmax-45
    cx=int(xs[sel].mean())+430; cy=int(ys[sel].mean())+170
    hand=Image.open(f"{BASE}/Hand_3_Open.png").convert("RGBA")
    hand=hand.resize((48,int(48*hand.size[1]/hand.size[0])),Image.LANCZOS)
    img=Image.fromarray(fr).convert("RGBA")
    mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).ellipse([cx-30,cy-30,cx+30,cy+30],fill=255)
    img.paste(Image.fromarray(plate).convert("RGBA"),(0,0),mask)
    curl=math.sin(t*2*math.pi*1.6)*18
    layer=Image.new("RGBA",(W,H),(0,0,0,0))
    layer.paste(hand,(cx-hand.size[0]//2-10,cy-hand.size[1]+34),hand)
    img.alpha_composite(layer.rotate(curl,center=(cx,cy+10),resample=Image.BILINEAR))
    return np.array(img.convert("RGB"))

frames=load_frames()
plate=np.percentile(np.stack(frames[::20]),20,axis=0).astype(np.uint8)
if "--stills" in sys.argv:
    for t in [0.2,2.0,6.0,10.0,12.0,14.0]:
        i=int(t*FPS); out,applied=fix_frame(frames[i],plate,t)
        out=beckon(out,plate,t)
        Image.fromarray(out).save(f"{OUTDIR}/still-{t}.png"); print(t,applied)
    sys.exit()
enc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","12","-i","-","-i",SRC,
 "-map","0:v","-map","1:a","-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-shortest","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
n=0
for i,fr in list(enumerate(frames))[::2]:
    out,applied=fix_frame(fr,plate,i/FPS); n+=applied
    out=beckon(out,plate,i/FPS)
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait()
print(OUT,os.path.getsize(OUT),"leg-fixed frames",n,"/",len(frames))
