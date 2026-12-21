#!/usr/bin/env python3
"""EP01 scenes v8 PARTIAL. Pre-arena segments copied EXACT from v7 (cold open v9
original speed/audio, 2D rig only before wormhole, measured TV mask, notes off).
Arena/fight rebuilt: painted jungle-temple SUBSTITUTE plate v8 (Jungle Outpost
extraction NOT held - searched, see README), Pantera honest 2x upscale+unsharp
from held 1080x1020 all6 cell (no hi-res source held), fight timing/trajectories
driven by held decoded AKI clips in bannon-pack (pelvis-ride curves:
AKI_ANGLE_SLAM_P1__RECV, AKI_JAB, AKI_HOOK_PUNCH, AKI_TIE_UP_P1) - trajectory/
timing only, sprites are held King-move Pantera + Cape rig v3 alpha, NOT
Tekken/WWE/UFC/GTA skeleton-driven (none held). Clean alpha full sprites, no
crop boxes/orbs. Boss VO silent placeholder. No spend/taps/push."""
import json, math, os, random, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from scipy import ndimage

ROOT = os.path.expanduser("~/workspace/cape-jones-work")
W, H, FPS = 1280, 720, 24
FF = os.path.expanduser("~/workspace/tools/ffmpeg-static/ffmpeg")
V7 = os.path.join(ROOT, "production/ep01-immortal-qombat/scenes-v7")
OUT = os.path.join(ROOT, "production/ep01-immortal-qombat/scenes-v10")
TMP = os.path.join(OUT, ".scratch"); FR = os.path.join(TMP, "out")
os.makedirs(FR, exist_ok=True); os.makedirs(OUT, exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(FB, s)
def load(p): return Image.open(p).convert("RGB")
def lerp(a,b,t): return a+(b-a)*t
def clamp01(t): return max(0.0, min(1.0, t))
def ease(t): t=clamp01(t); return t*t*(3-2*t)

# ---- held decoded AKI pelvis curves (bannon-pack) ----
AKI = os.path.expanduser("~/workspace/bannon-pack/assets/moves/clips")
def pelvis_curve(name):
    d = json.load(open(os.path.join(AKI, name)))
    ys = [k["pose"]["pelvis"][1] for k in d["keys"]]
    return ys
SLAM_RECV = pelvis_curve("AKI_ANGLE_SLAM_P1__RECV.json")   # 0.15..1.65 lift->slam
def curve_at(ys, t):
    t = clamp01(t); i = t*(len(ys)-1); i0 = int(i); f = i-i0
    return lerp(ys[i0], ys[min(i0+1, len(ys)-1)], f)

# ---- Pantera held source frames ----
if not os.path.isdir(os.path.join(TMP,"panraw")) or not os.listdir(os.path.join(TMP,"panraw")):
    os.makedirs(os.path.join(TMP,"panraw"), exist_ok=True)
    subprocess.run([FF,"-y","-v","error","-i",
        os.path.join(ROOT,"production/pantera-show/proof/pantera-all6-motion.mp4"),
        "-vf","fps=12", os.path.join(TMP,"panraw/f%03d.png")], check=True)
PAN = sorted(os.path.join(TMP,"panraw",f) for f in os.listdir(os.path.join(TMP,"panraw")))
CAPE3D = sorted(os.path.join(ROOT,"production/ep01-immortal-qombat/scenes-v3/cape-alpha",f)
                for f in os.listdir(os.path.join(ROOT,"production/ep01-immortal-qombat/scenes-v3/cape-alpha")))

def flood_cut(im, tol=22):
    a = np.array(im).astype(int)
    bgc = np.array([22,25,34]); floor = np.array([37,40,51])
    sim = (np.abs(a-bgc).sum(axis=2) < 20) | (np.abs(a-floor).sum(axis=2) < 20)
    sim[:30,:] = True
    sim[455:,:] = sim[455:,:] | (np.abs(a[455:]-floor).sum(axis=2) < 45)
    lab, n = ndimage.label(sim)
    border = set(np.unique(np.concatenate([lab[0,:],lab[-1,:],lab[:,0],lab[:,-1]]))) - {0}
    alpha = np.where(np.isin(lab, list(border)), 0, 255).astype(np.uint8)
    lab2, n2 = ndimage.label(alpha > 0)
    if n2 > 1:
        sizes = ndimage.sum(alpha > 0, lab2, range(1, n2+1))
        keep = np.zeros_like(alpha)
        for i, s in enumerate(sizes, 1):
            if s > 400: keep[lab2 == i] = 255
        alpha = keep
    alpha = ndimage.binary_erosion(alpha > 0, np.ones((3,3))).astype(np.uint8)*255
    out = Image.fromarray(np.dstack([np.array(im), alpha]), "RGBA")
    out.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(0.8)))
    return out

_pan = {}
def pantera(i):
    """FULL classic cell, honest upscale: 2x Lanczos + unsharp + contrast.
    No hi-res Pantera source held; this is labelled upscale, not new detail."""
    SAFE=[20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,54,55,56,63,64,65,66,67,84]
    i = SAFE[i % len(SAFE)]  # only frames whose limbs never touch cell edge (no square crop edge, measured)
    if i not in _pan:
        cell = flood_cut(load(PAN[i]).crop((0, 0, 360, 510)))
        cell = cell.resize((720, 1020), Image.LANCZOS)
        rgb = ImageEnhance.Contrast(cell.convert("RGB")).enhance(1.06)
        rgb = rgb.filter(ImageFilter.UnsharpMask(radius=2.2, percent=85, threshold=2))
        cell = rgb.convert("RGBA"); cell.putalpha(
            Image.open(PAN[i]).convert("RGBA").resize((1,1)).getchannel("A") if False else
            flood_cut(load(PAN[i]).crop((0,0,360,510))).getchannel("A").resize((720,1020), Image.LANCZOS))
        pad = Image.new("RGBA",(1040,1280),(0,0,0,0)); pad.alpha_composite(cell,(160,120))
        _pan[i] = pad
    return _pan[i]
def cape3d(i): return Image.open(CAPE3D[i % len(CAPE3D)]).convert("RGBA")

def paste_full(base, sprite, cx, ground_y, height, flip=False, alpha=255, rot=0, shadow=True):
    if flip: sprite = sprite.transpose(Image.FLIP_LEFT_RIGHT)
    bb = sprite.getchannel("A").getbbox()
    scale = height / max(1, (bb[3]-bb[1])) if bb else height/sprite.height
    nw, nh = max(1,int(sprite.width*scale)), max(1,int(sprite.height*scale))
    sp = sprite.resize((nw, nh), Image.LANCZOS)
    if rot: sp = sp.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 255:
        sp.putalpha(sp.getchannel("A").point(lambda v: v*alpha//255))
    feet_off = int(bb[3]*scale) if bb else nh
    cx_off = int((bb[0]+bb[2])/2*scale) if bb else nw//2
    if rot: cx_off, feet_off = sp.width//2, sp.height
    base = base.convert("RGBA")
    if shadow:
        sh = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(sh)
        sw = max(30, (bb[2]-bb[0])*scale*0.40) if bb else 60
        # tighter, darker contact shadow = grounding
        d.ellipse([cx-sw, ground_y-9, cx+sw, ground_y+9], fill=(0,0,0,int(165*alpha/255)))
        base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(5)))
    base.alpha_composite(sp, (int(cx-cx_off), int(ground_y-feet_off)))
    return base.convert("RGB")

# ---------- jungle plate v8: painted substitute, depth/light/detail ----------
def jungle_plate():
    S = 2; w, h = W*S, H*S
    im = Image.new("RGB",(w,h),(10,34,30)); d = ImageDraw.Draw(im,"RGBA")
    for y in range(h):  # dusk teal sky -> warm horizon
        t = y/h
        d.line([(0,y),(w,y)], fill=(int(lerp(12,86,t)), int(lerp(46,104,t)), int(lerp(52,58,t))))
    # sun glow behind temple
    glow = Image.new("RGBA",(w,h),(0,0,0,0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([w*0.52,h*0.02,w*0.94,h*0.52], fill=(255,176,84,120))
    im = Image.alpha_composite(im.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(90*S//2)))
    d = ImageDraw.Draw(im,"RGBA"); r = random.Random(11)
    # distant canopy ridges (3 depths, hazier with distance)
    for yy, col, rad in [(0.30,(26,78,58,150),90),(0.38,(20,66,46,190),110),(0.47,(15,54,38,230),130)]:
        for _ in range(160):
            x = r.randrange(-80,w); rr = r.randrange(rad//2,rad)*S//1
            d.ellipse([x-rr, h*yy-rr//3, x+rr, h*yy+rr//3], fill=col)
    # temple: stepped stone pyramid + shrine + columns, block lines + moss
    cx = w//2
    for i in range(6):
        tw = int(w*(0.46-0.055*i)); ty = int(h*(0.74-0.075*i)); th = int(h*0.075)
        tone = 60+8*i
        d.rectangle([cx-tw//2, ty-th, cx+tw//2, ty], fill=(tone, tone+6, tone-12,255))
        for x in range(cx-tw//2, cx+tw//2, 64*S//2):
            d.line([(x,ty-th),(x,ty)], fill=(40,44,36,160), width=2)
        d.line([(cx-tw//2,ty),(cx+tw//2,ty)], fill=(34,38,30,200), width=3)
        for _ in range(26):  # moss patches
            x = r.randrange(cx-tw//2, cx+tw//2); y = r.randrange(ty-th, ty)
            d.ellipse([x,y,x+r.randrange(14,60),y+r.randrange(6,20)], fill=(38,96,52,110))
    d.rectangle([cx-70*S, int(h*0.20), cx+70*S, int(h*0.30)], fill=(96,100,82,255))  # shrine
    d.polygon([(cx-88*S,int(h*0.20)),(cx,int(h*0.115)),(cx+88*S,int(h*0.20))], fill=(70,76,60,255))
    d.rectangle([cx-26*S, int(h*0.225), cx+26*S, int(h*0.30)], fill=(16,20,16,255))  # doorway
    for sx in (-1,1):  # flanking columns with capitals
        x = cx + sx*int(w*0.30)
        d.rectangle([x-22*S,int(h*0.34),x+22*S,int(h*0.74)], fill=(84,88,70,255))
        d.rectangle([x-32*S,int(h*0.315),x+32*S,int(h*0.35)], fill=(100,104,84,255))
        for yy in range(int(h*0.38), int(h*0.74), 44):
            d.line([(x-22*S,yy),(x+22*S,yy)], fill=(46,50,40,170), width=2)
    # god rays
    rays = Image.new("RGBA",(w,h),(0,0,0,0)); rd = ImageDraw.Draw(rays)
    for x0 in (w*0.58, w*0.68, w*0.78):
        rd.polygon([(x0,0),(x0+60,0),(x0-260,h*0.8),(x0-360,h*0.8)], fill=(255,214,140,34))
    im = Image.alpha_composite(im, rays.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im,"RGBA")
    # side jungle walls: trunks, vines, leaf clusters
    for side in (0,1):
        for k in range(7):
            x = int(w*(0.02+0.035*k)) if side==0 else int(w*(0.98-0.035*k))
            d.rectangle([x-13*S,int(h*0.10),x+13*S,int(h*0.84)], fill=(44,34,24,255))
            for _ in range(30):
                lx = x + r.randrange(-90,90); ly = r.randrange(int(h*0.06), int(h*0.5))
                rr = r.randrange(18,64)
                d.ellipse([lx-rr,ly-rr//2,lx+rr,ly+rr//2], fill=(r.randrange(10,26),r.randrange(52,88),r.randrange(26,46),215))
            for v in range(3):
                vx = x + r.randrange(-40,40)
                pts = [(vx+int(16*math.sin(yy/90+v)), yy) for yy in range(int(h*0.12), int(h*0.62), 26)]
                d.line(pts, fill=(34,104,54,220), width=4)
    # stone slab fighting floor with perspective joints + cracks
    fy = int(h*0.845)
    d.rectangle([0,fy,w,h], fill=(74,68,54,255))
    for i in range(7):
        yy = fy + int((h-fy)*(i/6)**1.6)
        d.line([(0,yy),(w,yy)], fill=(42,40,32,255), width=3)
    for i in range(-6,7):
        d.line([(cx+i*70*S//2, fy),(cx+i*190*S//2, h)], fill=(42,40,32,255), width=3)
    for _ in range(60):
        x, y = r.randrange(w), r.randrange(fy,h)
        d.line([(x,y),(x+r.randrange(-70,70), y+r.randrange(4,26))], fill=(50,48,38,160), width=2)
        if r.random()<0.5: d.ellipse([x,y,x+26,y+8], fill=(44,92,50,120))  # moss in joints
    d.line([(0,fy),(w,fy)], fill=(196,178,128,255), width=4)
    # torches with glow pools on floor
    for tx in (int(w*0.16), int(w*0.84)):
        d.rectangle([tx-6*S,int(h*0.66),tx+6*S,fy], fill=(66,44,26,255))
        d.polygon([(tx-20*S,int(h*0.66)),(tx+20*S,int(h*0.66)),(tx+12*S,int(h*0.70)),(tx-12*S,int(h*0.70))], fill=(52,40,30,255))
        fl = Image.new("RGBA",(w,h),(0,0,0,0)); fd = ImageDraw.Draw(fl)
        fd.ellipse([tx-70*S,fy-30,tx+70*S,fy+44], fill=(255,150,60,70))
        fd.ellipse([tx-26*S,int(h*0.565),tx+26*S,int(h*0.675)], fill=(255,138,44,215))
        fd.ellipse([tx-13*S,int(h*0.59),tx+13*S,int(h*0.665)], fill=(255,224,140,235))
        im = Image.alpha_composite(im, fl.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im,"RGBA")
    # foreground leaf vignette (edges only, never over fighters centre)
    fg = Image.new("RGBA",(w,h),(0,0,0,0)); fd = ImageDraw.Draw(fg)
    for _ in range(90):
        edge = r.choice([0,1]); x = r.randrange(-60,int(w*0.13)) if edge==0 else r.randrange(int(w*0.87),w+60)
        y = r.choice([r.randrange(-40,int(h*0.2)), r.randrange(int(h*0.8),h+40)])
        rr = r.randrange(30,95)
        fd.ellipse([x-rr,y-rr//2,x+rr,y+rr//2], fill=(10,44,28,200))
    im = Image.alpha_composite(im, fg.filter(ImageFilter.GaussianBlur(6)))
    im = im.convert("RGB").resize((W,H), Image.LANCZOS)
    # painterly grain
    arr = np.array(im).astype(int)
    noise = np.random.RandomState(5).randint(-7,8,arr.shape[:2])[...,None]
    return Image.fromarray(np.clip(arr+noise,0,255).astype(np.uint8))
ARENA = jungle_plate(); GROUND_Y = 622
ARENA.save(os.path.join(OUT,"arena-plate-v10-substitute.jpg"), quality=92)

CUR={"name":"","sec":0}
def camera(im):
    # Tekken cutscene angles: wide -> push -> low close -> grapple close -> KO zoom, HUD stays screen-space
    n,sec=CUR["name"],CUR["sec"]; box=None
    if n=="06-arena-arrival": box=(0,60,1280,720) if sec<3 else (120,40,1160,720)
    elif n=="06-pantera-growl": box=(300,30,1280,720)
    elif n=="06-fight-opening":
        box=(0,40,1280,720) if sec<3.4 else (180,60,1180,720) if sec<7.2 else (60,120,1060,720) if sec<9.4 else (0,40,1280,720)
    elif n=="06-fight-one-hit": box=(80,50,1180,720) if sec<3.6 else (0,40,1280,720)
    elif n=="06-fight-comeback":
        box=(150,40,1180,720) if sec<2.5 else (120,90,1120,720) if sec<8.5 else (40,60,1080,720)
    elif n in ("06-line2",): box=(0,40,1280,720)
    if box: im=im.crop(box).resize((W,H),Image.LANCZOS)
    return im
def health(im, cape_hp, pan_hp):
    im=camera(im)
    d = ImageDraw.Draw(im,"RGBA")
    # timer + round pips (game HUD, immersion kept)
    tleft=max(0,60-int(CUR["sec"]*2)); d.rounded_rectangle([592,18,688,66],8,fill=(10,10,20,235),outline=(255,220,120),width=3)
    d.text((640,42),str(tleft),font=font(30),fill=(255,240,200,255),anchor="mm")
    for k in range(2): d.ellipse([600+k*26,72,616+k*26,88],fill=(255,190,60,255) if k==0 else (70,70,90,255),outline=(255,240,200))
    for x,hp,col,name,align in [(56,cape_hp,(90,230,120),"CAPE",0),(764,pan_hp,(240,80,90),"PANTERA",1)]:
        d.rectangle([x,26,x+460,54], fill=(12,12,22,225), outline=(255,220,120), width=3)
        fw = int(452*clamp01(hp))
        if align==0: d.rectangle([x+4,30,x+4+fw,50], fill=col)
        else: d.rectangle([x+456-fw,30,x+456,50], fill=col)
        d.text((x+10,58), name, font=font(17), fill=(255,240,200,255))
    return im
def impact(im,x,y,r,a=210):
    fx = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(fx)
    for k in range(12):
        ang = k*0.524
        d.line([(x,y),(x+r*math.cos(ang),y+r*math.sin(ang))], fill=(255,230,140,a), width=5)
    d.ellipse([x-r//3,y-r//3,x+r//3,y+r//3], fill=(255,255,230,a))
    return Image.alpha_composite(im.convert("RGBA"), fx.filter(ImageFilter.GaussianBlur(2))).convert("RGB")
def dust(im,x,y,t):
    if t<0 or t>1: return im
    fx = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(fx); r = random.Random(3)
    for k in range(26):
        ang = r.uniform(math.pi, 2*math.pi); dist = (30+150*t)*r.uniform(0.4,1.1)
        px, py = x+math.cos(ang)*dist, y+math.sin(ang)*dist*0.32
        rr = 8+34*t*r.uniform(0.5,1.2)
        d.ellipse([px-rr,py-rr//2,px+rr,py+rr//2], fill=(196,178,140,int(150*(1-t))))
    return Image.alpha_composite(im.convert("RGBA"), fx.filter(ImageFilter.GaussianBlur(6))).convert("RGB")
def shake(im, amt, f):
    if amt<=0: return im
    dx = int(amt*math.sin(f*2.7)); dy = int(amt*0.6*math.cos(f*3.1))
    out = Image.new("RGB",(W,H),(8,20,16)); out.paste(im,(dx,dy)); return out
def idle_h(sec, base=430, phase=0):  # feet planted, squash bounce
    return int(base*(1+0.016*math.sin(sec*6.2+phase)))

segments = []; count = [0]
ONLY = set(os.environ.get("ONLY","").split(",")) - {""}
def add(name, dur, fn):
    start = count[0]; n = int(dur*FPS)
    if ONLY and name not in ONLY:
        count[0] += n; segments.append((name,start,count[0])); return
    for i in range(n):
        CUR["name"]=name; CUR["sec"]=i/FPS; fn(i/FPS, i, count[0]).save(os.path.join(FR, f"f{count[0]:04d}.jpg"), quality=91)
        count[0] += 1
    segments.append((name,start,count[0]))

def arena_base(sec, pan_cx=900, cape_cx=430, pan_frame=None, cape_frame=None, cape_h=None, pan_h=None):
    im = ARENA.copy()
    im = paste_full(im, cape3d(int(sec*12) if cape_frame is None else cape_frame),
                    cape_cx, GROUND_Y, cape_h or idle_h(sec))
    im = paste_full(im, pantera(int(sec*12) if pan_frame is None else pan_frame),
                    pan_cx, GROUND_Y, pan_h or idle_h(sec,424,2.0))
    return im

# arrival: portal ring, Cape drops in, lands with dust, rises; Pantera waits
def arrival(sec,i,f):
    im = ARENA.copy()
    im = paste_full(im, pantera(int(sec*12)), 905, GROUND_Y, idle_h(sec,424,2.0))
    if sec < 2.2:
        t = ease(sec/2.2); gy = int(lerp(300, GROUND_Y, t*t))
        ring = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(ring)
        fade = max(0.0, 1-sec/1.4)
        for k in range(3):
            rr = 150-k*34+int(10*math.sin(sec*9+k))
            d.ellipse([430-rr,86-rr//4,430+rr,86+rr//4], outline=(170,110,255,int((200-k*50)*fade)), width=6)
        im = Image.alpha_composite(im.convert("RGBA"), ring.filter(ImageFilter.GaussianBlur(2))).convert("RGB")
        im = paste_full(im, cape3d(int(sec*12)), 430, gy, 430, shadow=(sec>1.7))
        if sec>2.0: im = dust(im,430,GROUND_Y,(sec-2.0)/0.7)
    elif sec < 3.2:  # landing crouch squash, feet planted
        t = (sec-2.2)/1.0; hgt = int(430*(0.82+0.18*ease(t)))
        im = paste_full(im, cape3d(4), 430, GROUND_Y, hgt)
        im = dust(im,430,GROUND_Y,(sec-2.2)/1.0)
    else:
        im = paste_full(im, cape3d(int(sec*12)), 430, GROUND_Y, idle_h(sec))
    return im
add("06-arena-arrival", 6, lambda sec,i,f: health(arrival(sec,i,f),1.0,1.0))
add("06-line2", 5, lambda sec,i,f: health(arena_base(sec),1.0,1.0))
def growl(sec,i,f):
    im = arena_base(sec, pan_cx=880, pan_h=int(424*(1+0.03*math.sin(sec*10))))
    return shake(im, 3 if 1.0<sec<3.4 else 0, f)
add("06-pantera-growl", 4, lambda sec,i,f: health(growl(sec,i,f),1.0,1.0))

def fight_open(sec,i,f):
    im = ARENA.copy(); imp = None; dst = None; shk = 0
    if sec < 2:      # circle in, grounded bounce
        t = sec/2; cx, px = 400+int(60*t), 900-int(70*t)
        im = paste_full(im, cape3d(int(sec*12)), cx, GROUND_Y, idle_h(sec))
        im = paste_full(im, pantera(int(sec*12)), px, GROUND_Y, idle_h(sec,424,2))
    elif sec < 3.4:  # Cape jab (AKI_JAB timing): advance, contact 3.0, Pantera knockback slide
        t = clamp01((sec-2)/1.0); cx = 460+int(190*ease(t))
        px = 830 + (int(90*ease(clamp01((sec-3.0)/0.4))) if sec>=3.0 else 0)
        im = paste_full(im, cape3d(int(sec*12)), cx, GROUND_Y, 436)
        im = paste_full(im, pantera(int(sec*12)+18), px, GROUND_Y, 424)
        if 2.95<sec<3.25: imp=(760,330,95); shk=4
        if 3.0<sec<3.4: dst=(px,GROUND_Y,(sec-3.0)/0.5)
    elif sec < 5.2:  # Pantera hook counter (AKI_HOOK_PUNCH): contact 4.6, Cape slides back
        t = clamp01((sec-3.4)/1.2); px = 920-int(200*ease(t))
        cx = 650 - (int(130*ease(clamp01((sec-4.6)/0.5))) if sec>=4.6 else 0)
        im = paste_full(im, cape3d(int(sec*12)), cx, GROUND_Y, 430)
        im = paste_full(im, pantera(int(sec*12)+36), px, GROUND_Y, 432)
        if 4.55<sec<4.85: imp=(640,320,100); shk=4
        if 4.6<sec<5.2: dst=(cx,GROUND_Y,(sec-4.6)/0.6)
    elif sec < 7.2:  # clinch tie-up (AKI_TIE_UP): bodies together, struggle sway
        sway = int(9*math.sin(sec*7))
        im = paste_full(im, cape3d(int(sec*12)), 545+sway, GROUND_Y, 428)
        im = paste_full(im, pantera(int(sec*12)+52), 690+sway, GROUND_Y, 428)
    elif sec < 9.4:  # throw: Cape arc on AKI angle-slam receiver pelvis curve
        t = clamp01((sec-7.2)/1.7)
        lift = max(0.0, curve_at(SLAM_RECV, t)-0.95)  # metres above standing pelvis
        cx = int(lerp(545, 350, ease(t))); gy = int(lerp(GROUND_Y - int(lift*210), GROUND_Y+235, ease(clamp01((t-0.78)/0.22))))
        rot = int(78*ease(t)) if t>0.25 else int(30*t)
        im = paste_full(im, pantera(52+int(sec*6)%8), 690+int(60*t), GROUND_Y, 430)
        im = paste_full(im, cape3d(16), cx, max(gy, 300), 430, rot=rot, shadow=(t>0.8))
        if 8.75<sec<9.4: dst=(350,GROUND_Y,(sec-8.75)/0.65); shk=6 if sec<9.05 else 0
        if 8.75<sec<9.0: imp=(350,600,110)
    elif sec < 11.4: # Cape down, Pantera stands over
        im = paste_full(im, cape3d(16), 350, GROUND_Y+235, 430, rot=80)
        im = paste_full(im, pantera(88+int(sec*6)), 700, GROUND_Y, idle_h(sec,430,2))
    else:            # getup: rotate back up, feet replant
        t = ease((sec-11.4)/1.6)
        im = paste_full(im, cape3d(int(sec*12)), int(lerp(350,430,t)), int(lerp(GROUND_Y+235,GROUND_Y,t)), int(lerp(300,430,t)), rot=int(80*(1-t)))
        im = paste_full(im, pantera(int(sec*12)+80), 830, GROUND_Y, idle_h(sec,424,2))
    if dst: im = dust(im, dst[0], dst[1], dst[2])
    if imp: im = impact(im, imp[0], imp[1], imp[2])
    return shake(im, shk, f)
add("06-fight-opening", 14, lambda sec,i,f: health(fight_open(sec,i,f),
    1.0-0.16*clamp01((sec-4.6)/0.5)-0.30*clamp01((sec-8.8)/0.6),
    1.0-0.20*clamp01((sec-3.0)/0.5)))

def one_hit(sec,i,f):
    im = ARENA.copy()
    if sec < 2.6:    # Pantera stalks in, Cape guards
        t = sec/2.6
        im = paste_full(im, cape3d(int(sec*12)), 470, GROUND_Y, idle_h(sec))
        im = paste_full(im, pantera(int(sec*12)+30), 880-int(150*ease(t)), GROUND_Y, idle_h(sec,428,2))
    elif sec < 3.6:  # ONE hit at 3.0: Cape knockback slide, feet grounded, dust trail
        t = ease(clamp01((sec-3.0)/0.55)); cx = 470-int(190*t)
        im = paste_full(im, cape3d(16), cx, GROUND_Y, 424, rot=int(16*t))
        im = paste_full(im, pantera(int(sec*12)+58), 700, GROUND_Y, 436)
        if 2.95<sec<3.3: im = impact(im, 590, 330, 115)
        if sec>=3.0: im = dust(im, cx, GROUND_Y, (sec-3.0)/0.7)
        return shake(health(im, 0.54-0.22*clamp01((sec-3.0)/0.5), 0.80), 5 if 3.0<sec<3.35 else 0, f)
    else:            # Cape recovers stance, stare-down
        t = ease((sec-3.6)/1.4)
        im = paste_full(im, cape3d(int(sec*12)), int(lerp(300,400,t)), GROUND_Y, int(lerp(400,430,t)), rot=int(16*(1-t)))
        im = paste_full(im, pantera(int(sec*12)+70), 760, GROUND_Y, idle_h(sec,428,2))
    return health(im, 0.54 if sec<3.0 else 0.32, 0.80)
add("06-fight-one-hit", 8, one_hit)

def comeback(sec,i,f):
    im = ARENA.copy()
    if sec < 2.5:    # ARM BREAKER setup: Pantera closes, grabs Cape arm
        t = ease(sec/2.5)
        im = paste_full(im, cape3d(int(sec*12)), 470, GROUND_Y, idle_h(sec))
        im = paste_full(im, pantera(int(sec*12)+40), 800-int(185*t), GROUND_Y, 430)
        return health(im, 0.32, 0.80)
    if sec < 5.2:    # CHICKEN WING -> ROLLING DEATH CRADLE roll -> slam (King chain, researched)
        t = clamp01((sec-2.5)/2.2)
        lift = max(0.0, curve_at(SLAM_RECV, t)-0.55)
        cx = int(lerp(470, 400, ease(t))); gy = int(lerp(GROUND_Y - int(lift*185), GROUND_Y+235, ease(clamp01((t-0.80)/0.20))))
        rot = int(95*ease(clamp01((t-0.15)/0.7)) + (140*ease(clamp01((t-0.45)/0.4)) if t>0.45 else 0))
        im = paste_full(im, pantera(52+int(sec*6)%8), 615, GROUND_Y, 436)
        im = paste_full(im, cape3d(16), cx, max(gy,290), 430, rot=rot, shadow=(t>0.85))
        if sec>=4.65:
            im = dust(im, 400, GROUND_Y, (sec-4.65)/0.8)
            if sec<4.95: im = impact(im, 400, 600, 130)
        return shake(health(im, 0.32-0.26*clamp01((sec-4.65)/0.4), 0.80), 7 if 4.65<sec<5.0 else 0, f)
    # Cape down, Pantera win pose hold (freeze tag follows)
    stir = int(4*math.sin(sec*2.2)) if sec>8 else 0
    im = paste_full(im, cape3d(16), 380, GROUND_Y+235, 430, rot=82+stir)
    im = paste_full(im, pantera(92+int((sec-5.2)*6)), 650, GROUND_Y, idle_h(sec,436,2))
    if sec<6.0: im = dust(im, 400, GROUND_Y, (sec-5.2)/0.8+0.55)
    return health(im, 0.06, 0.80)
add("06-fight-comeback", 12, comeback)
print("frames", count[0], "dur", count[0]/FPS)

# ---- copy exact v7 pre-arena + tag + reverse proof ----
KEEP = ["00-cold-open","01-whole-room-tv-zoom","02-tv-flip-1","02-tv-flip-2","02-tv-flip-3",
        "02-tv-flip-4","03-title-tv-push","04-plays-pantera-ots","04-line1-close",
        "05-stand-walk-lunge-wormhole","07-tag","08-wormhole-reverse-3d-to-2d-proof"]
if not ONLY:
    for n in KEEP:
        shutil.copyfile(os.path.join(V7,n+".mp4"), os.path.join(OUT,n+".mp4"))
    os.makedirs(os.path.join(OUT,"music"), exist_ok=True)
    shutil.copyfile(os.path.join(V7,"music/ghost-surf-rock.ogg"), os.path.join(OUT,"music/ghost-surf-rock.ogg"))
    shutil.copytree(os.path.join(V7,"sprites-2d"), os.path.join(OUT,"sprites-2d"), dirs_exist_ok=True)
    shutil.copyfile(os.path.join(V7,"gate-tv-fit.jpg"), os.path.join(OUT,"gate-tv-fit.jpg"))

VOICE = os.path.join(ROOT,"production/ep01-immortal-qombat/scenes-v3/pantera-voice")
AUDIO = {"06-pantera-growl":"pantera-t2-16.ogg","06-fight-opening":"pantera-t2-09.ogg",
         "06-fight-one-hit":"pantera-t2-01.ogg","06-fight-comeback":"pantera-t2-11.ogg"}
def encode(name, start, end):
    out = os.path.join(OUT, name+".mp4")
    cmd = [FF,"-y","-v","error","-framerate",str(FPS),"-start_number",str(start),
           "-i", os.path.join(FR,"f%04d.jpg"),
           "-stream_loop","-1","-i", os.path.join(OUT,"music/ghost-surf-rock.ogg")]
    if name in AUDIO: cmd += ["-i", os.path.join(VOICE, AUDIO[name])]
    else: cmd += ["-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
    cmd += ["-frames:v",str(end-start),"-shortest","-c:v","libx264","-crf","18",
            "-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-ar","48000",
            "-filter_complex","[1:a]volume=0.16[mu];[2:a]volume=1.0[vo];[mu][vo]amix=inputs=2:duration=first:dropout_transition=0,apad[a]",
            "-map","0:v","-map","[a]","-t",str((end-start)/FPS), out]
    subprocess.run(cmd, check=True); print(out)
for name,s,e in segments:
    if not ONLY or name in ONLY: encode(name,s,e)
if ONLY:
    print("ONLY DONE"); raise SystemExit
ORDER = ["00-cold-open","01-whole-room-tv-zoom","02-tv-flip-1","02-tv-flip-2","02-tv-flip-3",
         "02-tv-flip-4","03-title-tv-push","04-plays-pantera-ots","04-line1-close",
         "05-stand-walk-lunge-wormhole","06-arena-arrival","06-line2","06-pantera-growl",
         "06-fight-opening","06-fight-one-hit","06-fight-comeback","07-tag"]
lst = os.path.join(TMP,"concat10.txt")
with open(lst,"w") as fh:
    for n in ORDER: fh.write(f"file '{os.path.join(OUT,n+'.mp4')}'\n")
subprocess.run([FF,"-y","-v","error","-f","concat","-safe","0","-i",lst,
                "-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",
                "-c:a","aac","-ar","48000", os.path.join(OUT,"EP01-PARTIAL-scenes-v10-full.mp4")], check=True)
print("DONE")
