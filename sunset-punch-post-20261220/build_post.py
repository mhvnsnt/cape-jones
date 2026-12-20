#!/usr/bin/env python3
"""Sunset Punch post-production upgrade 2026-12-20.
Mars order: improved cut too simple/procedural/plain. Upgrade backgrounds feel,
SFX/all sound (dialogue slots left for Mars improv), grading/LUT/color coding,
ambient/AO, god rays, high-level VFX, club lights to cold-open pensive-window
three-dancers standard (disco refraction flecks/glints, bloom, pink key,
AO crease, rim/bleed, vignette/grain — production/cold-open-pensive-window
upgraded-cut + scene-upgraded-v6 PROCESS.md, COLOR-KEY-VFX-STACK-10,
LIGHTING-LEVELS Level 3).
Rig animation untouched: Motorcycle Version 1 v4 standard frames are the
input; post layers only, no placement changes, clean mouth/two eyes preserved.
"""
import subprocess, os, math, json, wave, struct
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from scipy import ndimage

ROOT=os.path.expanduser("~/workspace/cape-jones-rig")
SRC=f"{ROOT}/sunset-punch-improved-20261220/sunset-punch-improved-rigs-20261220.mp4"
OUTDIR=os.environ.get("POST_OUT",f"{ROOT}/sunset-punch-post-20261220")
W,H,FPS,N=1280,720,24,2160
rng=np.random.default_rng(20261220)

# ---------- LUTs (existing approved showcase .cube set) ----------
def parse_cube(path):
    size=None; rows=[]
    for line in open(path):
        line=line.strip()
        if line.startswith("LUT_3D_SIZE"): size=int(line.split()[1]); continue
        p=line.split()
        if len(p)==3:
            try: rows.append([float(x) for x in p])
            except: pass
    lut=np.array(rows,dtype=np.float32).reshape(-1,3)
    assert len(lut)==size**3,(path,size,len(lut))
    return lut,size
LUTDIR=f"{ROOT}/showcase/luts-30"
LUTS={}
for name in ["lut-06-golden-hour","lut-14-purple-neon","lut-12-neon-alley-pink-cyan",
             "lut-11-sunset-rooftop","lut-03-warm-interior","lut-02-night-city",
             "lut-10-spotlight","lut-25-warm-sunset","lut-04-purple","lut-19-red-alert"]:
    LUTS[name]=parse_cube(f"{LUTDIR}/{name}.cube")
def apply_lut(img,name,amt):
    lut,size=LUTS[name]
    q=np.clip(np.rint(img.astype(np.float32)/255*(size-1)),0,size-1).astype(np.int32)
    idx=(q[:,:,2]*size+q[:,:,1])*size+q[:,:,0]
    graded=np.clip(lut[idx]*255,0,255)
    return img*(1-amt)+graded*amt

# ---------- shot colour script ----------
# shot: (lut, amt, key RGB, godray source xy or None, mode)
CLUB=( "lut-14-purple-neon",0.34,(255,45,190),(0.5,0.08),"club")
CFG={}
for s in [1,2,4,6,7]: CFG[s]=("lut-06-golden-hour",0.55,(255,170,70),(0.72,0.30),"golden")
for s in [3,5,9,10,11]: CFG[s]=CLUB
CFG[8]=("lut-12-neon-alley-pink-cyan",0.6,(255,60,180),(0.5,0.15),"neon")
CFG[30]=("lut-12-neon-alley-pink-cyan",0.65,(80,220,255),(0.5,0.12),"neon")
for s in [12,13,14,15]: CFG[s]=("lut-25-warm-sunset",0.5,(255,180,90),(0.5,0.42),"sky")
for s in [16,18,19]: CFG[s]=("lut-10-spotlight",0.55,(255,210,130),(0.5,0.05),"stage")
for s in [17,20]: CFG[s]=("lut-03-warm-interior",0.5,(255,190,120),(0.78,0.25),"interior")
for s in [21,22,29]: CFG[s]=("lut-02-night-city",0.55,(120,180,255),(0.5,0.2),"city")
for s in [23,24,25,26]: CFG[s]=("lut-03-warm-interior",0.52,(255,180,110),(0.8,0.28),"interior")
CFG[27]=("lut-19-red-alert",0.45,(255,70,50),(0.5,0.2),"red")
CFG[28]=("lut-11-sunset-rooftop",0.58,(255,160,70),(0.68,0.35),"golden")

# ---------- precomputed masks / sprites ----------
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
cx,cy=(xx-W/2)/(W/2),(yy-H/2)/(H/2)
vig=np.clip(1-0.42*np.clip(cx*cx+cy*cy-0.35,0,None),0.55,1)[...,None].astype(np.float32)
floor_ao=(1-0.28*np.clip((yy/H-0.72)/0.28,0,1)**2)[...,None].astype(np.float32)
top_haze=np.clip(1-yy/H,0,1)[...,None].astype(np.float32)

def soft_sprite(size,hard=0.0):
    y,x=np.mgrid[0:size,0:size].astype(np.float32); c=(size-1)/2
    d=np.sqrt((x-c)**2+(y-c)**2)/c
    a=np.clip(1-d,0,1)**2.2
    return a
BOKEH=soft_sprite(96)
def star_sprite(size=72):
    y,x=np.mgrid[0:size,0:size].astype(np.float32); c=(size-1)/2
    dx,dy=np.abs(x-c)/c,np.abs(y-c)/c
    core=np.exp(-(dx*dx+dy*dy)*38)
    spike=np.exp(-dy*dy*260)*np.clip(1-dx,0,1)**1.6+np.exp(-dx*dx*260)*np.clip(1-dy,0,1)**1.6
    diag=np.exp(-((dx-dy)**2)*180)*np.clip(1-np.sqrt(dx*dx+dy*dy),0,1)*0.35
    return np.clip(core+spike*0.9+diag,0,1)
STAR=star_sprite()
# club beams: 48 phases, half-res alpha with soft edge + noise breakup
def beam_frames():
    bw,bh=640,360; y,x=np.mgrid[0:bh,0:bw].astype(np.float32)
    noise=ndimage.gaussian_filter(rng.random((bh//4,bw//4)).astype(np.float32),2)
    noise=np.asarray(Image.fromarray((noise/noise.max()*255).astype(np.uint8)).resize((bw,bh),Image.BILINEAR),dtype=np.float32)/255
    frames=[]
    for ph in range(48):
        total=np.zeros((bh,bw),np.float32)
        for k,base in enumerate([-0.55,-0.18,0.18,0.55]):
            ang=base+0.38*math.sin(2*math.pi*(ph/48)+k*1.7)
            ox=bw*(0.18+0.21*k); oy=-10
            # distance to ray
            vx,vy=math.sin(ang),math.cos(ang)
            t=(x-ox)*vx+(y-oy)*vy
            d=np.abs((x-ox)*vy-(y-oy)*vx)
            width=14+t*0.16
            beam=np.exp(-(d/width)**2)*np.clip(t/bh,0,1)*np.exp(-t/(bh*1.25))
            total+=beam*(0.55+0.45*noise)
        frames.append(np.clip(total,0,1.4))
    return frames
BEAMS=beam_frames()
BEAMS_FULL=[np.asarray(Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR),dtype=np.float32)/255 for b in BEAMS]
CLUB_COLS=[(255,40,190),(40,220,255),(255,190,40),(150,70,255)]
GRAINS=[rng.normal(0,5.5,(H,W,1)).astype(np.float32) for _ in range(12)]
# seeded sparkles/dust per mode
def seeds(n,x0,x1,y0,y1):
    return [(rng.uniform(x0,x1),rng.uniform(y0,y1),rng.uniform(0,6.28),rng.uniform(0.5,1.4)) for _ in range(n)]
SPARKS=seeds(90,40,W-40,30,H-120)
DUST=seeds(46,0,W,0,H)
FLECKS=seeds(240,20,W-20,20,H-40)

_sprite_cache={}
def paste_add(img,sprite,x,y,scale,color,alpha):
    s=int(sprite.shape[0]*scale)
    if s<4: return
    key=(id(sprite),s); sp=_sprite_cache.get(key)
    if sp is None:
        sp=np.asarray(Image.fromarray((sprite*255).astype(np.uint8)).resize((s,s),Image.BILINEAR),dtype=np.float32)/255
        _sprite_cache[key]=sp
    x0,y0=int(x-s/2),int(y-s/2)
    xs,xe=max(0,x0),min(W,x0+s); ys,ye=max(0,y0),min(H,y0+s)
    if xs>=xe or ys>=ye: return
    sub=sp[ys-y0:ye-y0,xs-x0:xe-x0][...,None]
    img[ys:ye,xs:xe]+=sub*np.array(color,np.float32)*alpha

def bloom(img,strength,thr=150):
    small=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).resize((320,180),Image.BILINEAR)
    a=np.asarray(small,dtype=np.float32)
    lum=a.max(axis=2,keepdims=True)
    bright=a*np.clip((lum-thr)/(255-thr),0,1)**1.5
    b=Image.fromarray(np.clip(bright,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    b=b.resize((W,H),Image.BILINEAR)
    ba=np.asarray(b,dtype=np.float32)*strength
    return 255-(255-img)*(255-np.clip(ba,0,255))/255  # screen

_ray_maps={}
def godrays(img,src,strength):
    key=(round(src[0],2),round(src[1],2))
    sw,sh=320,180
    small=np.asarray(Image.fromarray(np.clip(img,0,255).astype(np.uint8)).resize((sw,sh),Image.BILINEAR),dtype=np.float32)
    lum=small.max(axis=2,keepdims=True)
    bright=small*np.clip((lum-165)/90,0,1)**2
    if key not in _ray_maps:
        y,x=np.mgrid[0:sh,0:sw].astype(np.float32)
        sx,sy=src[0]*sw,src[1]*sh; maps=[]
        for i in range(10):
            f=1-0.055*i  # sample toward source = radial streaks
            maps.append((sy+(y-sy)*f,sx+(x-sx)*f))
        _ray_maps[key]=maps
    acc=np.zeros_like(bright)
    for i,(my,mx) in enumerate(_ray_maps[key]):
        w=0.92**i
        for c in range(3):
            acc[:,:,c]+=ndimage.map_coordinates(bright[:,:,c],(my,mx),order=1,mode="nearest")*w
    acc/=sum(0.92**i for i in range(10))
    up=np.asarray(Image.fromarray(np.clip(acc,0,255).astype(np.uint8)).resize((W,H),Image.BILINEAR),dtype=np.float32)
    return 255-(255-img)*(255-np.clip(up*strength,0,255))/255

def grade(img,shot,t):
    lut,amt,key,src,mode=CFG[shot]
    img=apply_lut(np.clip(img,0,255),lut,amt)
    # lift/gamma/gain colour coding
    x=img/255
    if mode=="club":
        pulse=0.5+0.5*math.sin(2*math.pi*2.0*t)  # beat pulse
        gain=np.array([1.06,0.94,1.10])+0.05*pulse*np.array([1,-0.4,0.6])
        lift=np.array([0.035,0.0,0.05])
    elif mode in ("golden","sky"):
        gain=np.array([1.09,1.0,0.88]); lift=np.array([0.03,0.012,0.0])
    elif mode in ("neon","city"):
        gain=np.array([0.96,1.0,1.10]); lift=np.array([0.01,0.02,0.05])
    elif mode=="red":
        gain=np.array([1.10,0.92,0.90]); lift=np.array([0.04,0.0,0.0])
    else:
        gain=np.array([1.05,1.0,0.94]); lift=np.array([0.025,0.015,0.005])
    vals=np.arange(256,dtype=np.float32)/255
    tables=np.stack([np.clip(vals**0.96*gain[c]+lift[c]*(1-vals),0,1)*255 for c in range(3)],axis=1)
    img=tables[np.clip(img,0,255).astype(np.uint8),np.arange(3)]
    # saturation
    luma=(0.299*img[:,:,0]+0.587*img[:,:,1]+0.114*img[:,:,2])[...,None]
    sat=1.16 if mode in ("club","neon") else 1.14
    img=np.clip(luma+(img-luma)*sat,0,255)
    # ambient colour wash (occlusion of colour: stronger in shadows)
    shadow=np.clip(1-luma/255,0,1)**1.6
    img=img+shadow*np.array(key,np.float32)*0.055
    return img

def post(frame,idx):
    shot=idx//72+1; f=idx%72; t=idx/FPS
    lut,amt,key,src,mode=CFG[shot]
    img=frame.astype(np.float32)
    img=grade(img,shot,t)
    # atmospheric haze by depth (top/background), foreground dust later
    haze_col=np.array(key,np.float32)
    img=img*(1-0.10*top_haze)+haze_col*(0.10*top_haze)
    if mode=="club":
        ph=int((t*2)%1*48)
        beam=BEAMS_FULL[ph]
        col=np.array(CLUB_COLS[int(t*2)%4],np.float32)
        col2=np.array(CLUB_COLS[(int(t*2)+2)%4],np.float32)
        beam_rgb=beam[...,None]*(col*0.75+col2*0.25)
        img=255-(255-img)*(255-np.clip(beam_rgb*0.48,0,255))/255
        # disco refraction flecks (cold-open standard): coloured glints everywhere
        for i,(x,y,p,s) in enumerate(FLECKS):
            tw=max(0,math.sin(t*7+p*3))**6
            if tw>0.25:
                c=CLUB_COLS[i%4]
                paste_add(img,BOKEH,x+18*math.sin(t*0.7+p),y,0.10*s,c,0.55*tw)
        for i,(x,y,p,s) in enumerate(SPARKS[:55]):
            tw=max(0,math.sin(t*5.2+p))**8
            if tw>0.2: paste_add(img,STAR,x,y,0.55*s,CLUB_COLS[i%4],0.9*tw)
        # floor light pools
        for k in range(4):
            px=W*(0.18+0.21*k)+70*math.sin(t*2+k*1.7)
            paste_add(img,BOKEH,px,H*0.88,2.6,CLUB_COLS[k],0.20)
    if src and mode in ("golden","sky","stage","club","neon","city"):
        img=godrays(img,src,0.55)
    img=bloom(img,0.62 if mode in ("club","neon") else 0.55,thr=150 if mode=="club" else 165)
    if mode not in ("club",):
        for i,(x,y,p,s) in enumerate(SPARKS[:34]):
            tw=max(0,math.sin(t*3.4+p))**10
            if tw>0.3: paste_add(img,STAR,x,y,0.42*s,key,0.65*tw)
    # foreground dust / bokeh parallax
    for i,(x,y,p,s) in enumerate(DUST):
        dx=(x+t*14*s)%(W+120)-60; dy=y+16*math.sin(t*0.5+p)
        paste_add(img,BOKEH,dx,dy,0.5*s,key,0.045)
    # punch impact / speed energy
    if shot==3 and f<14:
        flash=(1-f/14)**2
        img=img+(255-img)*flash*0.45
        # radial chromatic split on impact
        scale=1+0.012*flash
        pil=Image.fromarray(np.clip(img,0,255).astype(np.uint8))
        big=pil.resize((int(W*scale),int(H*scale)),Image.BILINEAR)
        ox,oy=(big.width-W)//2,(big.height-H)//2
        zoom=np.asarray(big.crop((ox,oy,ox+W,oy+H)),dtype=np.float32)
        img[:,:,0]=zoom[:,:,0]; img[:,:,2]=np.roll(zoom[:,:,2],3,axis=1)
    if shot in (2,5,14,21,22):  # motion streak bloom horizontal
        small=np.asarray(Image.fromarray(np.clip(img,0,255).astype(np.uint8)).resize((160,180),Image.BILINEAR),dtype=np.float32)
        streak=np.asarray(Image.fromarray(np.clip(small,0,255).astype(np.uint8)).resize((W,H),Image.BILINEAR),dtype=np.float32)
        img=img*0.88+streak*0.12
    # AO / vignette / contact floor
    img=img*vig*floor_ao
    # promo transition flash at shot heads (not first)
    if f<5 and shot>1:
        img=img+(np.array(key,np.float32)-img)*((5-f)/5)**2*0.22
    # end title
    if shot==30 and f>=36:
        a=min(1,(f-36)/18)
        pil=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).convert("RGBA")
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
        font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",92)
        font2=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",34)
        txt="SUNSET PUNCH"
        bb=d.textbbox((0,0),txt,font=font); tw=bb[2]-bb[0]
        d.text(((W-tw)/2+4,H*0.78+4),txt,font=font,fill=(0,0,0,int(200*a)))
        d.text(((W-tw)/2,H*0.78),txt,font=font,fill=(255,214,120,int(255*a)))
        txt2="CAPE JONES"
        bb=d.textbbox((0,0),txt2,font=font2); tw=bb[2]-bb[0]
        d.text(((W-tw)/2,H*0.78+108),txt2,font=font2,fill=(255,255,255,int(230*a)))
        img=np.asarray(Image.alpha_composite(pil,ov).convert("RGB"),dtype=np.float32)
    img=img+GRAINS[idx%12]
    return np.clip(img,0,255).astype(np.uint8)

# ---------- audio: full SFX/music design, dialogue slots left ----------
SR=48000; DUR=90.0
def build_audio(path):
    n=int(SR*DUR); L=np.zeros(n); R=np.zeros(n); tt=np.arange(n)/SR
    # original track as bed (stereo widened later via ffmpeg? decode mono here)
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",SRC,"-vn","-ac","1","-ar",str(SR),"-f","f32le","-"])
    orig=np.frombuffer(raw,dtype=np.float32).astype(np.float64)
    orig=orig[:n] if len(orig)>=n else np.pad(orig,(0,n-len(orig)))
    # gentle highpass-ish difference + bed level, ducked in dialogue slots
    bed=orig*0.55
    duck=np.ones(n)
    for s in range(23,28):  # CJ23-27 dialogue slots 66-81s
        a,b=int((s-1)*3*SR),int(s*3*SR); duck[a:b]=0.45
    duck=ndimage.uniform_filter1d(duck,SR//4)
    L+=bed*duck; R+=np.roll(bed,240)*duck  # Haas widen
    def add(sig,start,pan=0.0,gain=1.0):
        a=int(start*SR); b=min(n,a+len(sig))
        if a>=n or b<=0: return
        s=sig[:b-a]*gain
        L[a:b]+=s*math.cos((pan+1)*math.pi/4); R[a:b]+=s*math.sin((pan+1)*math.pi/4)
    def env(m,attack=0.005,decay=None):
        e=np.ones(m); ai=int(attack*SR)
        if ai>0: e[:ai]=np.linspace(0,1,ai)
        if decay: e*=np.exp(-np.arange(m)/(decay*SR))
        return e
    def noise(dur,lo=None):
        x=rng.normal(0,1,int(dur*SR))
        if lo:
            k=max(3,int(lo*4))
            for _ in range(3): x=ndimage.uniform_filter1d(x,k)
        return x/(np.max(np.abs(x))+1e-9)
    def whoosh(dur=0.7,up=True):
        x=noise(dur); # swept bandpass approx via time-varying smoothing
        y=np.zeros_like(x); k=40 if up else 4
        for i in range(0,len(x),512):
            kk=int(k+(4-k)*i/len(x)) if up else int(4+(40-4)*i/len(x))
            y[i:i+512]=ndimage.uniform_filter1d(x[i:i+512],max(1,kk*4))
        return y*np.sin(np.pi*np.arange(len(x))/len(x))**1.5
    def boom(dur=1.2,f0=110):
        t=np.arange(int(dur*SR))/SR; f=f0*np.exp(-t*3)+38
        ph=np.cumsum(2*np.pi*f/SR)
        return (np.sin(ph)*0.9+noise(dur,2)*0.25*np.exp(-t*9))*env(len(t),0.003,0.38)
    def kick():
        t=np.arange(int(0.28*SR))/SR; f=150*np.exp(-t*18)+45
        return np.sin(np.cumsum(2*np.pi*f/SR))*env(len(t),0.002,0.11)
    def hat(open_=False):
        x=noise(0.18 if open_ else 0.06); x=x-ndimage.uniform_filter1d(x,12)
        return x*env(len(x),0.001,0.05 if open_ else 0.018)
    def clap():
        x=noise(0.25); x=x-ndimage.uniform_filter1d(x,8)
        e=np.zeros(len(x))
        for d in [0,0.012,0.024,0.04]: e[int(d*SR):]+=np.exp(-np.arange(len(x)-int(d*SR))/(0.05*SR))
        return x*e
    def bass(note,dur=0.24):
        t=np.arange(int(dur*SR))/SR
        return (np.sin(2*np.pi*note*t)+0.4*np.sin(4*np.pi*note*t))*env(len(t),0.004,0.16)
    def chime(f=1568,dur=0.8):
        t=np.arange(int(dur*SR))/SR
        return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.76*t))*env(len(t),0.002,0.28)
    # club groove CJ03,05,09,10,11 + dance energy; 124 BPM
    bpm=124; beat=60/bpm; bassline=[55,55,65.4,49,55,55,73.4,82.4]
    for shot in [3,5,9,10,11,16,18]:
        start=(shot-1)*3
        for i in range(6):
            t0=start+i*beat
            if t0>=start+3: break
            add(kick(),t0,0,0.85); add(hat(),t0+beat/2,0.25,0.28)
            if i%2==1: add(clap(),t0,-0.15,0.4)
            add(bass(bassline[i%8]),t0,0,0.5)
            add(chime(1175+220*(i%3),0.35),t0+beat*0.75,0.4 if i%2 else -0.4,0.10)
    # punch whooshes/impacts
    for shot,pan in [(1,-0.3),(2,0.3),(5,-0.2),(19,0.2),(20,-0.2)]:
        add(whoosh(0.8), (shot-1)*3+0.4,pan,0.5)
    add(boom(1.4,130),6.0,0,1.0)          # CJ03 impact head
    add(boom(0.9,100),45.0,0,0.7)         # CJ16 flex
    add(boom(0.9,100),51.0,0,0.7)         # CJ18
    add(boom(1.1,90),63.0,0,0.8)          # CJ22 landing
    # street / city ambience, wind flight, room tone, rooftop
    def amb(start,dur,gain,pan,lo):
        x=noise(dur,lo); x*=0.7+0.3*np.sin(2*np.pi*0.13*np.arange(len(x))/SR)
        add(x*env(len(x),0.4,None)*np.linspace(1,1,len(x)),start,pan,gain)
    amb(0,21,0.05,-0.3,30); amb(0,21,0.05,0.3,36)       # street
    amb(33,12,0.16,-0.4,8); amb(33,12,0.16,0.4,11)      # flight wind CJ12-15
    for s in [12,13,14,15]: add(whoosh(1.6,up=(s%2==0)),(s-1)*3+0.7,0.3 if s%2 else -0.3,0.28)
    amb(60,6,0.06,0,20)                                  # jump city
    amb(66,15,0.018,0,60)                                # room tone dialogue slots
    amb(81,9,0.10,-0.3,14); amb(81,9,0.10,0.3,17)        # rooftop/alley wind
    # sparkle chimes sky/rooftop/title
    for t0 in [34,37,40,43,82,85,87.5,88.5]:
        add(chime(rng.choice([1318,1568,1760,2093])),t0,rng.uniform(-0.5,0.5),0.16)
    # risers into club/finale, record-scratch-ish stop before dialogue
    for t0 in [5.2,23.2,86.2]:
        x=noise(0.8); x=x-ndimage.uniform_filter1d(x,8)
        add(x*np.linspace(0,1,len(x))**2,t0,0,0.22)
    # footsteps walk CJ06-08
    for shot in [6,7,8]:
        for i in range(6):
            add(boom(0.18,80),(shot-1)*3+i*0.5,-0.25 if i%2 else 0.25,0.22)
    # reverb: generated exponential stereo impulse, FFT convolution
    ir_len=int(1.4*SR); ir_t=np.arange(ir_len)/SR
    for ch in range(2):
        ir=rng.normal(0,1,ir_len)*np.exp(-ir_t*4.5); ir[:int(0.02*SR)]=0
        src=L if ch==0 else R
        from scipy.signal import fftconvolve
        wet=fftconvolve(src,ir)[:n]; wet/= (np.max(np.abs(wet))+1e-9)
        if ch==0: L=L+wet*0.16
        else: R=R+wet*0.16
    # soft limit
    L=np.tanh(L*1.15); R=np.tanh(R*1.15)
    peak=max(np.max(np.abs(L)),np.max(np.abs(R))); L*=0.89/peak; R*=0.89/peak
    inter=np.empty(n*2,dtype=np.int16)
    inter[0::2]=(L*32767).astype(np.int16); inter[1::2]=(R*32767).astype(np.int16)
    with wave.open(path,"wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(inter.tobytes())
    print("audio",path,"peak",peak,flush=True)

def main():
    os.makedirs(OUTDIR,exist_ok=True)
    seg_start=int(os.environ.get("SHOT_START","1")); seg_end=int(os.environ.get("SHOT_END","30"))
    silent=f"{OUTDIR}/seg-{seg_start:02d}-{seg_end:02d}.mp4" if (seg_start,seg_end)!=(1,30) else f"{OUTDIR}/sunset-punch-post-video-silent-20261220.mp4"
    dec=subprocess.Popen(["ffmpeg","-v","error","-ss",str((seg_start-1)*3),"-i",SRC,"-an","-f","rawvideo","-pix_fmt","rgb24","-"],
                         stdout=subprocess.PIPE)
    enc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
        "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","fast",
        "-crf","17","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709",
        "-colorspace","bt709","-movflags","+faststart",silent],stdin=subprocess.PIPE)
    stills={36:"still-CJ01-golden-punch",180:"still-CJ03-club-impact",648:"still-CJ10-club-dance",
            756:"still-CJ11-club-finale",972:"still-CJ14-sky-godrays",1188:"still-CJ17-interior",
            1548:"still-CJ22-city-jump",1980:"still-CJ28-rooftop",2124:"still-CJ30-title-neon"}
    for idx in range((seg_start-1)*72,seg_end*72):
        raw=dec.stdout.read(W*H*3)
        if len(raw)<W*H*3: print("short at",idx); break
        frame=np.frombuffer(raw,dtype=np.uint8).reshape(H,W,3)
        out=post(frame,idx)
        enc.stdin.write(out.tobytes())
        if idx in stills:
            Image.fromarray(out).save(f"{OUTDIR}/{stills[idx]}-20261220.jpg",quality=92)
        if idx%240==0: print(idx,flush=True)
    dec.stdout.close(); enc.stdin.close(); enc.wait(); dec.wait()
    print("video done",enc.returncode,flush=True)
    if (seg_start,seg_end)!=(1,30): return
    wav=f"{OUTDIR}/sunset-punch-post-audio-20261220.wav"
    build_audio(wav)
    final=f"{OUTDIR}/sunset-punch-post-upgrade-20261220.mp4"
    # loudnorm to -14 LUFS delivery, true peak -1.5
    subprocess.check_call(["ffmpeg","-y","-v","error","-i",silent,"-i",wav,
        "-c:v","copy","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k",
        "-ac","2","-ar","48000","-shortest","-movflags","+faststart",final])
    # contact sheet from stills
    names=sorted([f for f in os.listdir(OUTDIR) if f.startswith("still-")])
    sheet=Image.new("RGB",(1280,720),(10,10,16))
    for i,nm in enumerate(names[:9]):
        im=Image.open(f"{OUTDIR}/{nm}").resize((426,240))
        sheet.paste(im,((i%3)*426,(i//3)*240))
    sheet.save(f"{OUTDIR}/sunset-punch-post-contact-sheet-20261220.jpg",quality=92)
    print("FINAL",final,os.path.getsize(final),flush=True)

if __name__=="__main__":
    main()
