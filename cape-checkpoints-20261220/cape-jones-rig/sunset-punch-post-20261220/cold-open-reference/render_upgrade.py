#!/usr/bin/env python3
"""Upgraded cold-open pensive-window cut: SAME beat sheet/placements/camera
as original production/cold-open-pensive-window/cold-open-pensive-window.mp4
(SCENE.md 30s/720f), golden dancers, Jones approved 2D rig steeple seated
pink wingback, upgraded room/exterior/post, Chowder curtains/patterns."""
import importlib.util, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=os.path.dirname(os.path.abspath(__file__)); W,H=1920,1080; GROUND=930
sys.path.insert(0, os.path.expanduser('~/workspace/cape-dance-cutscene-dec19'))
import dances
def load_mod(name,path):
    spec=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
GOLD=os.path.expanduser('~/workspace/cape-dancers-golden-dec19'); VELV=os.path.expanduser('~/workspace/cape-velvet-golden-dec19')
RIGS={'velvet':load_mod('velvet_rig',f'{VELV}/rig.py'),'roxie':load_mod('roxie_rig',f'{GOLD}/roxie/rig.py'),'sable':load_mod('sable_rig',f'{GOLD}/sable/rig.py')}
sys.path.insert(0, os.path.expanduser('~/workspace/cape-pantera-round8/scene'))
import jones_common as jc
NEUTRAL_H={'velvet':(971,0.82),'roxie':(967,0.78),'sable':(940,0.92)}
LAYOUT=[('sable',380,602),('velvet',680,640),('roxie',965,685)]  # orig wide placements
def trio_pelvis(mod,name,height):
    nh,ns=NEUTRAL_H[name]; scale=height/nh*ns
    base=tuple(mod.SPEC.get('pelvis_default',(540/0.82,1215/0.82-565)))
    py=GROUND-(1207-ns*base[1])*(scale/ns)
    return scale,(410/scale,py/scale)
_SPOTS=None
def spots(canvas):
    global _SPOTS
    if _SPOTS is None or _SPOTS.shape!=(canvas[1],canvas[0]): _SPOTS=RIGS['roxie']._spots(canvas)
    return _SPOTS
_DL={}
def dancer_layer(name,beat,freeze_beat=None):
    key=(name,round(beat*6)%12,freeze_beat is not None)
    if key in _DL: return _DL[key]
    out=_dancer_layer(name,beat,freeze_beat); _DL[key]=out; return out
def _dancer_layer(name,beat,freeze_beat=None):
    mod=RIGS[name]; cx,height=[x for x in LAYOUT if x[0]==name][0][1:]
    scale,pelvis=trio_pelvis(mod,name,height)
    lib=dances.LIBRARY['original-party-dance']; style,phase=lib['styles'][name],lib['phases'][name]
    if freeze_beat is not None:
        p=dances.dance_pose(beat,phase=phase,style=style,freeze=dances.dance_pose(freeze_beat,phase=phase,style=style))
    else: p=dances.dance_pose(beat,phase=phase,style=style)
    pose=dances.retarget(mod,p,pelvis)
    if name=='sable': pose.eye_L=pose.eye_R='closed' if any(abs(beat-b)<0.18 for b in (2.5,6.5,10.5,14.5,18.5,22.5,26.5)) else None
    saved=mod.SPEC['scale']; mod.SPEC['scale']=scale
    crop=(820,H)
    if name=='velvet': mod.SPOTS=spots(crop)
    c=mod.render_character(pose,canvas=crop) if name=='velvet' else mod.render_character(pose,canvas=crop,spots=spots(crop))
    mod.SPEC['scale']=saved
    full=np.zeros((H,W,4),dtype=np.uint8); x0=cx-410; sx=max(-x0,0); dx=max(x0,0); w=min(820-sx,W-dx); full[:,dx:dx+w]=np.clip(c[:,sx:sx+w],0,255).astype(np.uint8)
    return full
def jones_fig(tap=0,blink=False):
    p=jc.pose(upper_R=-20,fore_R=215+tap,upper_L=20,fore_L=125-tap,thigh_L=64,shin_L=-58,
              thigh_R=58,shin_R=-52,head_x=8,nod=3,mouth='closed',eyes='closed' if blink else 'pupil',cape_sweep=-0.04)
    fig,ax,fy=jc.jones_fig_a(p); s=800/400.0
    return fig.resize((round(fig.width*s),round(fig.height*s)),Image.LANCZOS),ax*s,fy*s
_JC={}
def jones_cached(k,blink=False):
    key=(k,blink)
    if key not in _JC: _JC[key]=jones_fig(tap=2.5*math.sin(k/12*6.28),blink=blink)
    return _JC[key]
def room():
    yy,xx=np.mgrid[0:H,0:W].astype(np.float64); u=(yy/H)[...,None]
    top=np.array([122,42,110.]); mid=np.array([196,84,168.]); bot=np.array([96,34,92.])
    img=np.where(u<0.68,top+(mid-top)*(u/0.68),mid+(bot-mid)*((u-0.68)/0.32))
    # reflective floor
    fl=yy>GROUND-30; img[fl]=img[fl]*0.45+np.array([70,24,80.])*0.55
    for i in range(9):  # floor boards sheen
        img[np.abs(yy-(GROUND+18*i))<2]*=0.82
    im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA')
    # panel moulding + neon trim
    for i in range(5):
        x0=180+i*360; d.rounded_rectangle([x0,90,x0+300,760],18,outline=(255,150,220,90),width=4)
        d.rounded_rectangle([x0+18,108,x0+282,742],14,outline=(90,20,90,120),width=3)
    # window behind dancers (night) with frame
    d.rounded_rectangle([250,120,1080,640],10,fill=(24,18,64,255),outline=(46,16,52,255),width=16)
    for x in (457,665,872): d.line([(x,120),(x,640)],fill=(46,16,52,255),width=12)
    d.line([(250,380),(1080,380)],fill=(46,16,52,255),width=12)
    rng=np.random.default_rng(7)
    for _ in range(90):
        x,y=rng.integers(270,1060),rng.integers(140,620); d.ellipse([x,y,x+3,y+3],fill=(255,255,230,200))
    d.ellipse([330,160,400,230],fill=(250,240,200,255))  # moon in window
    # Chowder curtains both sides of window, screen-space plaid
    pat=np.zeros((H,W,3)); pat[:]=[150,30,110]
    pat[((xx//46)+(yy//46))%2==0]=[196,52,140]; pat[(xx%92)<10]=[255,170,220]
    arr=np.asarray(im).astype(np.float64)
    for side in (0,1):
        edge=250-70*np.sin(np.clip(yy/H,0,1)*math.pi)**1.2
        mask=(xx<edge) if side==0 else (xx>1080+(250-edge))
        if side==1: mask=(xx>1080)&(xx<1330-(250-edge))
        fold=0.7+0.3*np.sin(xx/24.0); arr[mask]=pat[mask]*fold[mask][:,None]
    im=Image.fromarray(np.clip(arr,0,255).astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA')
    d.rectangle([210,86,1120,132],fill=(96,20,84,255))
    for x in range(230,1120,72): d.ellipse([x-30,104,x+42,176],fill=(128,28,108,255))
    # lamps + side tables with drinks (orig placements)
    for cx in (1180,1740):
        d.polygon([(cx-52,470),(cx+52,470),(cx+34,390),(cx-34,390)],fill=(255,214,170,255),outline=(60,20,60,255))
        d.line([(cx,470),(cx,700)],fill=(50,18,54,255),width=10)
        d.ellipse([cx-90,700,cx+90,742],fill=(70,26,76,255)); d.rectangle([cx-10,730,cx+10,930],fill=(44,16,50,255))
        d.polygon([(cx+38,650),(cx+66,650),(cx+57,692),(cx+47,692)],fill=(255,170,60,235))
    # pink wingback chair (Jones) upgraded tufting/trim
    d.rounded_rectangle([1240,300,1680,980],90,fill=(214,96,150,255),outline=(70,20,64,255),width=8)
    d.rounded_rectangle([1290,350,1630,900],70,fill=(232,122,172,255))
    for x in range(1340,1620,70):
        for y in range(420,860,80): d.ellipse([x-7,y-7,x+7,y+7],fill=(176,70,122,255))
    d.rounded_rectangle([1200,640,1360,960],55,fill=(204,84,140,255),outline=(70,20,64,255),width=7)
    d.rounded_rectangle([1560,640,1720,960],55,fill=(204,84,140,255),outline=(70,20,64,255),width=7)
    d.rounded_rectangle([1260,820,1660,970],45,fill=(222,108,160,255),outline=(70,20,64,255),width=6)
    # spot cones
    for cx in (380,680,965):
        d.polygon([(cx-36,40),(cx+36,40),(cx+280,GROUND),(cx-280,GROUND)],fill=(255,170,230,20))
    return im
_ROOM=None
def interior(k,freeze=False,blink=False):
    global _ROOM
    if _ROOM is None: _ROOM=room()
    beat=k/6.0  # k drawings at 12fps, 2 beats/sec, 1s cycle k=0..11
    chars=[dancer_layer(n,beat,freeze_beat=38.0 if freeze else None) for n,_,_ in LAYOUT]
    base=np.asarray(_ROOM).astype(np.float64)
    sil=np.max([c[...,3] for c in chars],axis=0)
    sh=np.asarray(Image.fromarray(sil.astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(np.float64)/255
    base*=(1-0.38*np.roll(sh,14,axis=0)[...,None])
    for c in chars:
        a=c[...,3:4]/255; base=c[...,:3]+base*(1-a)
    im=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).convert('RGBA')
    fig,ax,fy=jones_cached(k%12,blink=blink)
    im.alpha_composite(fig.convert('RGBA'),(round(1460-ax),round(968-fy)))
    return im.convert('RGB')
_INT={}
def interior_cached(k,freeze=False,blink=False):
    key=(k%12,freeze,blink)
    if key not in _INT: _INT[key]=interior(k,freeze,blink)
    return _INT[key]
def exterior(k):
    # 2560x1440 plate, house + pink window silhouettes animated
    EW,EH=2560,1440; yy,xx=np.mgrid[0:EH,0:EW].astype(np.float64); u=(yy/EH)[...,None]
    img=(np.array([10,12,44.])*(1-u)+np.array([34,26,78.])*u)
    im=Image.fromarray(img.astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA')
    rng=np.random.default_rng(3)
    for _ in range(260):
        x,y=rng.integers(0,EW),rng.integers(0,700); r=rng.integers(1,4); d.ellipse([x,y,x+r,y+r],fill=(255,255,235,220))
    d.ellipse([2050,90,2180,220],fill=(252,244,205,255)); d.ellipse([2025,80,2145,205],fill=(16,16,52,255))  # crescent-ish moon glow
    d.ellipse([2062,102,2172,212],fill=(252,244,205,255))
    # palms silhouettes
    for px in (180,360,2260,2420):
        d.line([(px,980),(px+30,560)],fill=(8,20,26,255),width=26)
        for a in range(-70,80,24):
            ex=px+30+260*math.sin(math.radians(a)); ey=560-150*math.cos(math.radians(a))+abs(a)
            d.line([(px+30,560),(ex,ey)],fill=(8,26,30,255),width=13)
    # lawn + path
    d.rectangle([0,980,EW,EH],fill=(24,66,44,255))
    for i in range(14): d.line([(0,1010+i*32),(EW,990+i*32)],fill=(18,52,36,255),width=5)
    d.polygon([(980,1440),(1180,1440),(1120,1080),(1040,1080)],fill=(92,88,96,255))
    # house body siding
    d.rectangle([430,430,2130,1080],fill=(176,158,128,255))
    for y in range(450,1080,34): d.line([(430,y),(2130,y)],fill=(146,128,100,255),width=4)
    d.polygon([(360,450),(1280,240),(2200,450)],fill=(96,58,44,255),outline=(40,22,20,255))
    for i in range(7): d.line([(430+i*40,438-i*28),(2130-i*40,438-i*28)],fill=(74,42,34,255),width=6)
    # door + porch lamp + mailbox + bushes
    d.rectangle([760,650,940,1080],fill=(110,66,44,255),outline=(50,30,24,255),width=8)
    d.ellipse([895,860,920,885],fill=(240,200,90,255))
    d.ellipse([985,640,1035,700],fill=(255,220,150,255))
    d.rectangle([300,900,420,980],fill=(70,80,96,255)); d.line([(360,980),(360,1120)],fill=(60,50,44,255),width=14)
    for bx in (500,620,1960,2080):
        d.ellipse([bx-90,960,bx+110,1100],fill=(26,84,50,255))
    # dark window left
    d.rectangle([500,560,720,800],fill=(22,26,58,255),outline=(240,235,220,255),width=14)
    d.line([(610,560),(610,800)],fill=(240,235,220,255),width=10); d.line([(500,680),(720,680)],fill=(240,235,220,255),width=10)
    # pink lit window right (the pensive window)
    wx0,wy0,wx1,wy1=1420,540,2020,920
    grad=np.zeros((wy1-wy0,wx1-wx0,3)); gu=np.linspace(0,1,wy1-wy0)[:,None,None]
    grad[:]=np.array([255,150,220.])*(1-gu)+np.array([226,84,190.])*gu
    win=Image.fromarray(grad.astype(np.uint8)).convert('RGBA')
    # dancer silhouettes inside window (2 full + third partial at edge)
    beat=k/6.0
    for name,cx,hh in [('sable',90,300),('velvet',300,330),('roxie',560,350)]:
        lay=dancer_layer(name,beat)  # full-canvas alpha, crop bbox
        a=lay[...,3]; ys,xs=np.where(a>10)
        if len(xs)==0: continue
        sub=Image.fromarray(a[ys.min():ys.max(),xs.min():xs.max()].astype(np.uint8))
        s=hh/sub.height; sub=sub.resize((round(sub.width*s),hh))
        sil=Image.new('RGBA',sub.size,(74,18,84,255)); sil.putalpha(sub.point(lambda v:int(v*0.92)))
        win.alpha_composite(sil,(cx-sub.width//2,wy1-wy0-hh-8))
    im.paste(win,(wx0,wy0))
    d=ImageDraw.Draw(im,'RGBA')
    d.rectangle([wx0,wy0,wx1,wy1],outline=(245,238,224,255),width=18)
    d.line([((wx0+wx1)//2,wy0),((wx0+wx1)//2,wy1)],fill=(245,238,224,255),width=12)
    d.line([(wx0,(wy0+wy1)//2),(wx1,(wy0+wy1)//2)],fill=(245,238,224,255),width=12)
    return im
_EXT={}
def exterior_cached(k):
    if k%12 not in _EXT: _EXT[k%12]=exterior(k)
    return _EXT[k%12]
def eye_insert(k):
    # Jones eye close-up: purple cowl, white eye, twitch/blink (orig insert)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float64); u=(yy/H)[...,None]
    img=np.array([86,36,140.])*(1-u)+np.array([52,18,96.])*u
    im=Image.fromarray(img.astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA')
    # cowl shading folds
    for i in range(6): d.arc([-300+i*80,-500,1500+i*80,900],200,320,fill=(40,14,78,160),width=26)
    twitch=6*math.sin(k*2.4) if k%12 in (3,4,8,9) else 0
    blink=0.12 if k%12 in (6,) else 1.0
    cx,cy=960,540+twitch; ew,eh=620,300*blink
    d.polygon([(cx-ew,cy),(cx-ew*0.35,cy-eh),(cx+ew*0.45,cy-eh*0.82),(cx+ew,cy-eh*0.1),(cx+ew*0.3,cy+eh*0.72),(cx-ew*0.4,cy+eh*0.62)],fill=(248,246,240,255),outline=(24,8,36,255))
    d.line([(cx-ew,cy),(cx-ew*0.35,cy-eh),(cx+ew*0.45,cy-eh*0.82),(cx+ew,cy-eh*0.1)],fill=(24,8,36,255),width=18)
    if blink>0.5: d.ellipse([cx-55,cy-80,cx+55,cy+80],fill=(30,16,40,255))
    return im
def zoom(im,cx,cy,scale):
    w,h=int(W/scale),int(H/scale); x0=int(np.clip(cx-w/2,0,im.width-w)); y0=int(np.clip(cy-h/2,0,im.height-h))
    return im.crop((x0,y0,x0+w,y0+h)).resize((W,H),Image.BICUBIC)
def smooth(a,b,t): t=min(max(t,0),1); t=t*t*(3-2*t); return a+(b-a)*t
_yy,_xx=np.mgrid[0:H,0:W].astype(np.float64)
_VIG=1-0.4*np.clip(((_xx-960)/1180)**2+((_yy-540)/740)**2,0,1)
def post(im,i):
    arr=np.asarray(im).astype(np.float64)
    small=im.resize((480,270)); bloom=np.asarray(small.filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BILINEAR)).astype(np.float64)
    arr=255-(255-arr)*(255-bloom*0.32)/255
    arr*=_VIG[...,None]
    rng=np.random.default_rng(i); arr+=np.asarray(Image.fromarray((rng.normal(128,3.0,(270,480))).clip(0,255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(np.float64)[...,None]-128
    arr=np.clip((arr-128)*1.06+128,0,255); arr[...,0]*=1.03; arr[...,2]*=1.06
    return Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
def frame(i):
    """i = drawing index 0..359 at 12fps (on twos), 30s. Beat sheet frames/2."""
    f=i*2; k=i
    if f<96:   # EXT wide push
        im=zoom(exterior_cached(k),1500,760,smooth(0.75,0.95,f/96))
    elif f<192:  # EXT window push
        im=zoom(exterior_cached(k),1720,730,smooth(0.95,1.9,(f-96)/96))
    elif f<264:  # dissolve through glass to INT wide
        a=zoom(exterior_cached(k),1720,730,1.9); b=interior_cached(k)
        t=smooth(0,1,(f-192)/36) if f<228 else 1
        im=Image.blend(a,b,t)
    elif f<408:  # INT push to MCU Jones steeple
        im=zoom(interior_cached(k),smooth(960,1330,(f-264)/144),smooth(540,500,(f-264)/144),smooth(1,1.7,(f-264)/144))
    elif f<456:  # eye insert
        im=eye_insert(k)
    elif f<492:  # scratch freeze medium
        im=zoom(interior_cached(k,freeze=True),1180,520,1.45)
    elif f<528:  # held, blink
        im=zoom(interior_cached(k,freeze=True,blink=(500<=f<512)),1180,520,1.45)
    elif f<576:  # dance resumes medium
        im=zoom(interior_cached(k),1180,520,1.45)
    elif f<640:  # pull back wide
        im=zoom(interior_cached(k),smooth(1180,960,(f-576)/64),540,smooth(1.45,1,(f-576)/64))
    elif f<672:  # dissolve back through window
        a=interior_cached(k); b=zoom(exterior_cached(k),1720,730,1.9)
        im=Image.blend(a,b,smooth(0,1,(f-640)/32))
    else:        # exterior pull out + fade
        im=zoom(exterior_cached(k),1500,760,smooth(0.95,0.72,(f-672)/48))
        if f>=700:
            im=Image.blend(im,Image.new('RGB',(W,H),(0,0,0)),smooth(0,1,(f-700)/20))
    return post(im,i)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='test':
        for name,i in [('ext',24),('window',84),('wide',130),('mcu',190),('eye',216),('freeze',238),('resume',276),('out',345)]:
            frame(i).save(f'{ROOT}/test-{name}.png'); print(name,'saved')
    else:
        os.makedirs(f'{ROOT}/frames',exist_ok=True)
        lo,hi=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,360)
        for i in range(lo,hi):
            if os.path.exists(f'{ROOT}/frames/f{i:03d}.png'): continue
            frame(i).save(f'{ROOT}/frames/f{i:03d}.png',compress_level=1)
            if i%30==0: print(i,flush=True)
        if lo>0 or len(os.listdir(f'{ROOT}/frames'))<360: raise SystemExit
        idx=[24,84,130,190,216,238,276,345]
        sheet=Image.new('RGB',(4*640,2*360),(20,8,34))
        for j,i in enumerate(idx):
            im=Image.open(f'{ROOT}/frames/f{i:03d}.png'); im.thumbnail((640,360)); sheet.paste(im,((j%4)*640,(j//4)*360))
        sheet.save(f'{ROOT}/upgrade-contact-sheet.png'); print('done')
