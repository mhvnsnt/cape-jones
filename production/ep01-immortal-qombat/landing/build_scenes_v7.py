#!/usr/bin/env python3
"""EP01 scenes v5 PARTIAL — boss 2026-12-20 upgrade orders:
1. After cold open/title: NEW scenes, never reuse same scene/angles. Every post-cold-open
   segment is a NEW camera angle (medium recliner push, TV-screen close angle, over-shoulder
   gameplay angle, recliner close, portal angle, arena pans) — no cold-open wide reused.
2. 2D living room, TV in room, Pantera ON the TV screen (perspective-warped into the
   plate TV's own screen shape), different angles each beat.
3. Fly into TV starts 2D in room -> wormhole/time-warp -> Cape slowly morphs 2D->3D
   (Jimmy/Timmy style: rings, streaks, chromatic split, scale/rotation) -> lands 3D arena.
   Reverse 3D->2D built same system, shipped as separate proof clip (script: no return Ep1).
4. Fight: clean alphas ONLY, NO square crop boxes/windows ever. Fighters pasted as FULL
   uncropped sprites (whole cell canvas, padded), limbs at full extension never cut by a box.
   Alpha eroded 1px to kill fringe/ghost rectangle.
Cold open = approved v9 endcard-fade original 30s speed + audio, scaled only.
Shortfalls named in README. No spend/taps/push.
"""
import math, os, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

ROOT = os.path.expanduser("~/workspace/cape-jones-work")
W, H, FPS = 1280, 720, 24
FF = os.path.expanduser("~/workspace/tools/ffmpeg-static/ffmpeg")
OUT = os.path.join(ROOT, "production/ep01-immortal-qombat/scenes-v7")
TMP = os.path.join(OUT, ".scratch"); FR = os.path.join(TMP, "out")
os.makedirs(FR, exist_ok=True); os.makedirs(OUT, exist_ok=True)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(FB, s)
def load(p): return Image.open(p).convert("RGB")
def cover(im, w=W, h=H):
    s = max(w/im.width, h/im.height); im = im.resize((int(im.width*s+1), int(im.height*s+1)), Image.LANCZOS)
    x, y = (im.width-w)//2, (im.height-h)//2; return im.crop((x, y, x+w, y+h))
def label(im, txt):
    return im  # v6: production notes OFF screen, actual episode
def vo(im, line):
    return im  # boss VO later, no card on screen
def static(im, amt, seed):
    r = random.Random(seed); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(int(amt*2200)):
        x, y = r.randrange(W), r.randrange(H); g = r.randrange(90,255)
        d.rectangle([x, y, x+r.randrange(2,24), y+2], fill=(g,g,g,140))
    return im
def lerp(a, b, t): return a + (b-a)*t
def cam(im, box0, box1, t):
    """Camera move: crop box lerp in source coords, resize full frame. New angle per segment."""
    box = tuple(int(lerp(box0[i], box1[i], t)) for i in range(4))
    return im.crop(box).resize((W, H), Image.LANCZOS)

# ---------- sources (regenerate scratch if missing) ----------
if not os.path.isdir(os.path.join(TMP, "panraw")) or not os.listdir(os.path.join(TMP, "panraw")):
    os.makedirs(os.path.join(TMP, "panraw"), exist_ok=True)
    subprocess.run([FF,"-y","-v","error","-i",
        os.path.join(ROOT,"production/pantera-show/proof/pantera-all6-motion.mp4"),
        "-vf","fps=12", os.path.join(TMP,"panraw/f%03d.png")], check=True)
if not os.path.exists(os.path.join(TMP, "seated-src.jpg")):
    subprocess.run([FF,"-y","-v","error","-ss","20","-i",
        os.path.join(ROOT,"production/cold-open-pensive-window/scene-upgraded-v9/pensive-window-upgraded-v9-endcard-fade.mp4"),
        "-frames:v","1", os.path.join(TMP,"seated-src.jpg")], check=True)
PAN = sorted(os.path.join(TMP,"panraw",f) for f in os.listdir(os.path.join(TMP,"panraw")))
CAPE3D = sorted(os.path.join(ROOT,"production/ep01-immortal-qombat/scenes-v3/cape-alpha",f)
                for f in os.listdir(os.path.join(ROOT,"production/ep01-immortal-qombat/scenes-v3/cape-alpha")))
TITLE = load(os.path.join(ROOT,"production/ep01-immortal-qombat/assets/immortal-qombat-title-card-4k.png"))
PLATE = load(os.path.join(ROOT,"production/cold-open-pensive-window/concepts/house-int-wide-plate-v2.webp")).resize((W,H), Image.LANCZOS)
EXT = cover(load(os.path.join(ROOT,"production/cold-open-pensive-window/concepts/house-ext-plate-v2.webp")))
TV_POLY = [(206,392),(294,383),(294,468),(208,477)]  # plate TV screen inner glass, measured own-eyes v6

def flood_cut(im, tol=22):
    a = np.array(im).astype(int)
    bgc = np.array([22,25,34]); floor = np.array([37,40,51])  # measured cell bg/floor
    sim = (np.abs(a-bgc).sum(axis=2) < 20) | (np.abs(a-floor).sum(axis=2) < 20)
    sim[:30,:] = True  # label bar
    sim[455:,:] = sim[455:,:] | (np.abs(a[455:]-np.array([37,40,51])).sum(axis=2) < 45)  # floor band out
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
    alpha = ndimage.binary_erosion(alpha > 0, np.ones((3,3))).astype(np.uint8)*255  # kill fringe
    out = Image.fromarray(np.dstack([np.array(im), alpha]), "RGBA")
    out.putalpha(out.getchannel("A").filter(ImageFilter.GaussianBlur(0.8)))
    return out

_pan = {}
def pantera(i):
    """FULL classic cell 360x510, never cropped — limbs keep full extension."""
    i %= len(PAN)
    if i not in _pan:
        cell = flood_cut(load(PAN[i]).crop((0, 0, 360, 510)))
        pad = Image.new("RGBA",(520,640),(0,0,0,0)); pad.alpha_composite(cell,(80,60))
        _pan[i] = pad  # padded transparent canvas: no square crop window, limbs never box-cut
    return _pan[i]
def cape3d(i): return Image.open(CAPE3D[i % len(CAPE3D)]).convert("RGBA")
_c2={}
def cape2d(i):
    # ACTUAL 2D rig only (cj_sit_rig steeple render, clean alpha) - never 3D before wormhole
    i%=24
    if i not in _c2: _c2[i]=Image.open(os.path.join(OUT,f"sprites-2d/cape2d_{i:02d}.png")).convert("RGBA")
    return _c2[i]

def paste_full(base, sprite, cx, ground_y, height, flip=False, alpha=255, rot=0):
    """Paste WHOLE sprite canvas (padded, no bbox crop, no square window).
    Feet = alpha bbox bottom inside the full canvas; canvas itself never cut."""
    if flip: sprite = sprite.transpose(Image.FLIP_LEFT_RIGHT)
    bb = sprite.getchannel("A").getbbox()
    scale = height / max(1, (bb[3]-bb[1])) if bb else height/sprite.height
    nw, nh = max(1,int(sprite.width*scale)), max(1,int(sprite.height*scale))
    sp = sprite.resize((nw, nh), Image.LANCZOS)
    if rot: sp = sp.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 255:
        a = sp.getchannel("A").point(lambda v: v*alpha//255); sp.putalpha(a)
    feet_off = int(bb[3]*scale) if bb else nh
    cx_off = int((bb[0]+bb[2])/2*scale) if bb else nw//2
    if rot: cx_off, feet_off = sp.width//2, sp.height
    sh = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(sh)
    sw = max(30, (bb[2]-bb[0])*scale*0.42) if bb else 60
    d.ellipse([cx-sw, ground_y-12, cx+sw, ground_y+12], fill=(0,0,0,int(120*alpha/255)))
    base = Image.alpha_composite(base.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(8)))
    base.alpha_composite(sp, (int(cx-cx_off), int(ground_y-feet_off)))
    return base.convert("RGB")

# ---------- seated 2D Cape extract (approved v9 frame, feather mask, no cover-up) ----------
def seated_sprite():
    return cape2d(0)  # actual 2D rig, clean alpha, no circle/polygon crop
SEATED = seated_sprite()
def room_with_seated():
    im = PLATE.copy().convert("RGBA")
    sp = SEATED.resize((int(SEATED.width*0.36), int(SEATED.height*0.36)), Image.LANCZOS)
    im.alpha_composite(sp, (885,185)); return im.convert("RGB")
ROOM = room_with_seated()

# ---------- TV screen content warped into plate TV shape ----------
def find_coeffs(target, source):
    matrix = []
    for p1, p2 in zip(source, target):
        matrix.append([p1[0],p1[1],1,0,0,0,-p2[0]*p1[0],-p2[0]*p1[1]])
        matrix.append([0,0,0,p1[0],p1[1],1,-p2[1]*p1[0],-p2[1]*p1[1]])
    A = np.matrix(matrix, dtype=float); B = np.array(target).reshape(8)
    return np.array(np.linalg.solve(A, B)).reshape(8)
def tv_screen(base, content):
    """Clean-alpha TV glass: content fitted INSIDE screen polygon only (2D green-screen
    way), scanlines + glass sheen + violet spill so it reads ON the TV every appearance."""
    cw, ch = 640, 480
    content = cover(content, cw, ch)
    d = ImageDraw.Draw(content, "RGBA")
    for yy in range(0, ch, 4): d.line([(0,yy),(cw,yy)], fill=(0,0,0,42))  # CRT scanlines
    d.polygon([(0,0),(cw*0.55,0),(cw*0.25,ch),(0,ch)], fill=(255,255,255,26))  # glass sheen
    coeffs = find_coeffs([(0,0),(cw,0),(cw,ch),(0,ch)], TV_POLY)
    warped = content.transform((W,H), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
    mask = Image.new("L",(W,H),0); ImageDraw.Draw(mask).polygon(TV_POLY, fill=255)
    out = base.copy(); out.paste(warped, (0,0), mask.filter(ImageFilter.GaussianBlur(0.7)))
    rim = Image.new("RGBA",(W,H),(0,0,0,0))
    ImageDraw.Draw(rim).polygon(TV_POLY, outline=(10,4,24,255), width=3)  # bezel inner edge
    out = Image.alpha_composite(out.convert("RGBA"), rim)
    glow = Image.new("RGBA",(W,H),(0,0,0,0))
    ImageDraw.Draw(glow).polygon(TV_POLY, fill=(190,120,255,95))
    return Image.alpha_composite(out, glow.filter(ImageFilter.GaussianBlur(26))).convert("RGB")
def gameplay(sec):
    bg = Image.new("RGB",(640,480),(38,90,140)); d = ImageDraw.Draw(bg)
    for yy in range(480):
        d.line([(0,yy),(640,yy)], fill=(38+yy//6,90+yy//8,150))
    d.rectangle([0,360,640,480], fill=(70,52,96)); d.ellipse([90,30,550,190], fill=(255,170,80))
    im = paste_full(bg.resize((W,H)), pantera(int(sec*12)), 820, 640, 470)
    im = paste_full(im, cape3d(int(sec*12)), 430, 640, 450)
    im = im.resize((640,480)); d = ImageDraw.Draw(im)
    d.rectangle([28,22,292,44], fill=(20,20,30), outline=(255,220,120), width=3)
    d.rectangle([32,26,32+int(256*0.82),40], fill=(90,230,120))
    d.rectangle([348,22,612,44], fill=(20,20,30), outline=(255,220,120), width=3)
    d.rectangle([612-int(256*0.64),26,608,40], fill=(240,80,90))
    return im
# ---------- arena substitute plate: median of GTA-style proof frames (Cape moves out) ----------
def arena_plate():
    cache = os.path.join(TMP,"arena-v5.jpg")
    if not os.path.exists(cache):
        d = os.path.join(TMP,"shot01"); os.makedirs(d, exist_ok=True)
        subprocess.run([FF,"-y","-v","error","-i",
            os.path.join(ROOT,"production/pantera-show/test-shot-01/pantera-test-shot-01.mp4"),
            "-vf","fps=6", os.path.join(d,"f%03d.jpg")], check=True)
        ims = [np.array(cover(load(os.path.join(d,f)))) for f in sorted(os.listdir(d))]
        Image.fromarray(np.median(ims, axis=0).astype(np.uint8)).save(cache, quality=95)
    return load(cache)
def jungle_plate():
    im=Image.new("RGB",(W,H),(16,42,30)); d=ImageDraw.Draw(im,"RGBA")
    for y in range(H): d.line([(0,y),(W,y)],fill=(16+y//18,52+y//10,34+y//22))
    d.ellipse([880,40,1120,280],fill=(255,190,90,70))  # sun haze
    # temple/outpost silhouette centre-back
    d.polygon([(430,520),(500,250),(780,250),(850,520)],fill=(58,66,52))
    d.polygon([(520,250),(640,130),(760,250)],fill=(74,82,62))
    d.rectangle([600,330,680,520],fill=(24,30,24)); d.rectangle([470,300,540,520],fill=(48,56,44)); d.rectangle([740,300,810,520],fill=(48,56,44))
    for x in range(450,840,38): d.line([(x,520),(x+18,270)],fill=(30,38,30,120),width=3)
    # canopy layers
    import random as _r; r=_r.Random(7)
    for layer,(yy,col) in enumerate([(90,(18,70,38)),(170,(24,92,46)),(560,(14,58,32))]):
        for _ in range(90):
            x=r.randrange(-40,W); rad=r.randrange(28,95)
            d.ellipse([x-rad,yy-rad//2,x+rad,yy+rad//2],fill=col+(210,))
    for x in (90,180,1080,1180):  # trunks + vines
        d.rectangle([x,80,x+34,620],fill=(52,38,26))
        for k in range(5): d.line([(x+16,90+k*20),(x-30+k*18,300+k*55)],fill=(36,110,52),width=5)
    d.rectangle([0,600,W,H],fill=(54,48,34))  # stone/dirt fighting floor
    for x in range(0,W,90): d.line([(x,600),(x+45,H)],fill=(36,34,26),width=3)
    d.line([(0,600),(W,600)],fill=(120,110,80),width=4)
    for x in (300,950):  # torches
        d.rectangle([x,470,x+10,600],fill=(70,45,25)); d.ellipse([x-18,420,x+28,480],fill=(255,140,40,190)); d.ellipse([x-8,435,x+18,475],fill=(255,220,120,220))
    im=im.filter(ImageFilter.GaussianBlur(1.2)); return im
ARENA = jungle_plate(); GROUND_Y = 620

segments = []; count = [0]
ONLY = set(os.environ.get("ONLY","").split(",")) - {""}
def add(name, dur, fn):
    start = count[0]; n = int(dur*FPS)
    if ONLY and name not in ONLY:
        count[0] += n; segments.append((name, start, count[0])); return
    for i in range(n):
        fn(i/FPS, i, count[0]).save(os.path.join(FR, f"f{count[0]:04d}.jpg"), quality=90)
        count[0] += 1
    segments.append((name, start, count[0]))

# 01 WHOLE ROOM — chair + TV both visible, Pantera/MK on TV, LED gag, zoom toward TV.
def s1(sec, i, f):
    t = sec/8.0
    base = tv_screen(ROOM, gameplay(sec) if sec > 2 else cover(TITLE))
    im = cam(base, (0,0,1280,720), (60,50,1220,700), t)
    flick = 0.05+0.05*abs(math.sin(f*0.35)) if (f//18)%3 else 0.12
    im = Image.blend(im, Image.new("RGB",(W,H),(115,26,229)), flick*0.30)
    return label(im, "WHOLE ROOM — Chair + TV visible, Pantera on TV, violet LED gag. Zooming to TV.")
add("01-whole-room-tv-zoom", 8, s1)

# 02 NEW ANGLE B — TV close angle, channel flips ON the TV screen in the room.
flip_content = [lambda sec: EXT, lambda sec: cover(TITLE), lambda sec: gameplay(sec), lambda sec: EXT]
flip_caps = ["house bump on TV", "title tease on TV", "fighter channel on TV", "own show on TV"]
for k in range(4):
    def s2(sec, i, f, k=k):
        t = sec/2.5
        base = tv_screen(PLATE, flip_content[k](sec))
        im = cam(base, (0,180,760,720), (40,210,700,690), t)
        return label(static(im, 0.5 if sec < 0.3 else 0.03, f),
                     f"NEW ANGLE — TV close in room, channel flip: {flip_caps[k]}.")
    add(f"02-tv-flip-{k+1}", 2.5, s2)

# 03 title on TV, push INTO screen until title fills frame (new move, not a reused card)
def s3(sec, i, f):
    t = min(1, sec/6.0); e = t*t*(3-2*t)
    base = tv_screen(ROOM, cover(TITLE))
    box = tuple(int(lerp(a,b,e)) for a,b in zip((0,150,900,720),(218,382,300,452)))
    # keep 16:9-ish final by expanding around screen centre
    cx, cy = (box[0]+box[2])//2, (box[1]+box[3])//2
    wdt = max(box[2]-box[0], 160); hgt = int(wdt*9/16)
    box = (cx-wdt//2, cy-hgt//2, cx+wdt//2, cy+hgt//2)
    return label(cam(base, box, box, 0), "NEW ANGLE — Push into TV: IMMORTAL QOMBAT title. Cape stops flipping.")
add("03-title-tv-push", 6, s3)

# 04 NEW ANGLE C — over-shoulder: seated Cape foreground right, Pantera gameplay on TV left.
def s4(sec, i, f):
    t = sec/7.0
    base = tv_screen(ROOM, gameplay(sec))
    im = cam(base, (120,120,1280,720), (170,150,1280,700), t)
    return label(im, "NEW ANGLE — Over-shoulder: Cape plays, Pantera on the TV screen.")
add("04-plays-pantera-ots", 7, s4)
# line1 recliner close (new angle D)
add("04-line1-close", 5, lambda sec,i,f: label(
    vo(cam(ROOM,(760,90,1280,720),(800,120,1280,700),sec/5.0), "I'm gonna go fight that guy."),
    "NEW ANGLE — Recliner close. Controller drops, silence for the line."))

# 05 PORTAL — 2D room -> wormhole -> slowly 2D->3D morph -> arena. Jimmy/Timmy style.
def wormhole(sec, t, reverse=False):
    """t 0..1 through wormhole. Cape morphs 2D seated extract <-> 3D rig alpha."""
    cx, cy = W//2, H//2-20
    bg = Image.new("RGB",(W,H),(12,6,28)); d = ImageDraw.Draw(bg,"RGBA")
    for ring in range(14):
        rt = (ring/14 + sec*0.55) % 1.0
        r = 30 + rt*620; a = int(200*(1-rt))
        col = (170,110,255,a) if ring%3 else (90,220,255,a)
        d.ellipse([cx-r, cy-r*0.62, cx+r, cy+r*0.62], outline=col, width=max(2,int(7*(1-rt))))
    r = random.Random(int(sec*24))
    for _ in range(90):  # time-warp streaks
        ang = r.uniform(0, 6.283); r0 = r.uniform(60,560); ln = r.uniform(30,130)
        d.line([cx+math.cos(ang)*r0, cy+math.sin(ang)*r0*0.62,
                cx+math.cos(ang)*(r0+ln), cy+math.sin(ang)*(r0+ln)*0.62],
               fill=(220,200,255,150), width=2)
    morph = t if not reverse else 1-t          # 0 = 2D, 1 = 3D
    hgt = int(430 - 90*math.sin(t*math.pi))     # shrink mid-warp, grow out
    rot = int(14*math.sin(t*6.28))
    im = bg
    if morph < 0.98:  # 2D Cape fading/stretching out
        rig = cape2d(int(sec*12)); bb=rig.getchannel("A").getbbox(); rig=rig.crop(bb)
        sp = rig.resize((max(8,int(rig.width*hgt/rig.height)), hgt), Image.LANCZOS)
        a = sp.getchannel("A").point(lambda v: int(v*max(0.35,1-morph)))
        sp.putalpha(a)
        im = im.convert("RGBA"); im.alpha_composite(sp.rotate(rot,expand=True,resample=Image.BICUBIC),
                                                    (cx-sp.width//2, cy-hgt//2)); im = im.convert("RGB")
    if morph > 0.02:  # 3D Cape fading in, chromatic split while morphing
        im = paste_full(im, cape3d(int(sec*12)), cx, cy+hgt//2, hgt,
                        alpha=int(255*max(0.45,morph)), rot=-rot)
        if 0.15 < morph < 0.85:
            arr = np.array(im); shift = int(10*math.sin(morph*math.pi))
            arr[:,:,0] = np.roll(arr[:,:,0], shift, axis=1)
            arr[:,:,2] = np.roll(arr[:,:,2], -shift, axis=1)
            im = Image.fromarray(arr)
    return im
def s5(sec, i, f):
    if sec < 5:  # 2D: stand from chair, walk few steps, lunge, fly, scale+phase into TV
        base = tv_screen(PLATE, gameplay(sec))  # empty chair: Cape himself is the moving sprite
        im = cam(base, (0,40,1280,720), (40,80,1240,710), sec/5.0).convert("RGBA")
        if sec < 1.2:      # stand up from chair
            t = sec/1.2; sc = lerp(0.80, 0.72, t); x, y, rot = 925, int(lerp(205,150,t)), 0
            cap = "PORTAL 2D — Cape stands up from the chair."
        elif sec < 3.0:    # walk few steps toward TV (bob = steps)
            t = (sec-1.2)/1.8; sc = 0.72; rot = int(3*math.sin(sec*9))
            x = int(lerp(925, 560, t)); y = int(150 + abs(math.sin(sec*9))*10)
            cap = "PORTAL 2D — Cape walks a few steps toward the TV."
        else:              # lunge + fly, scale down, phase into screen
            t = (sec-3.0)/2.0; e = t*t; sc = lerp(0.72, 0.20, e); rot = int(lerp(0,-62,e))  # pitch into horizontal flight
            x = int(lerp(560, 235, e)); y = int(lerp(150, 330, e))
            cap = "PORTAL 2D — Lunge, fly, scale down, phase INTO the TV screen."
        rig = cape2d(int(sec*12)); bb=rig.getchannel("A").getbbox(); rig=rig.crop(bb)
        hh=max(8,int(560*sc)); sp = rig.resize((max(8,int(rig.width*hh/rig.height)), hh), Image.LANCZOS)
        if rot: sp = sp.rotate(rot, expand=True, resample=Image.BICUBIC)
        if sec >= 4.2:  # phasing: fade as he enters screen plane
            a = sp.getchannel("A").point(lambda v: int(v*max(0.15, 1-(sec-4.2)/0.8)))
            sp.putalpha(a)
        im.alpha_composite(sp, (x, y))
        glow = Image.new("RGBA",(W,H),(0,0,0,0))
        ImageDraw.Draw(glow).ellipse([90,150,560,600], fill=(170,110,255,int(100*min(1,sec/5))))
        im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(30)))
        return label(static(im.convert("RGB"), 0.18*min(1,sec/5), f), cap)
    t = (sec-5)/7.0
    return label(wormhole(sec, t),
                 "WORMHOLE — Time warp: Cape slowly turns 2D -> 3D. Nothing comes out.")
add("05-stand-walk-lunge-wormhole", 12, s5)

# 06 arena + fight: clean alpha full sprites, NO square boxes, camera pans = new angles
def arena(sec, pan_cx, cape_cx=430, pan_frame=None, cape_frame=None, cam_box=None, cape_h=430, pan_h=420):
    im = ARENA.copy()
    im = paste_full(im, cape3d(int(sec*12) if cape_frame is None else cape_frame), cape_cx, GROUND_Y, cape_h)
    im = paste_full(im, pantera(int(sec*12) if pan_frame is None else pan_frame), pan_cx, GROUND_Y, pan_h)
    if cam_box: im = cam(im, cam_box[0], cam_box[1], min(1,sec/7.0))
    return im
add("06-arena-arrival", 6, lambda sec,i,f: label(
    arena(sec, 900, cam_box=((0,40,1280,720),(60,70,1280,720))),
    "ARENA — SUBSTITUTE Purple Lot (Jungle Outpost NOT held). 3D Cape lands, Pantera waiting."))
add("06-line2", 5, lambda sec,i,f: label(vo(arena(sec,900), "I don't even want to be here."),
    "ARENA — Cape lands face to face with Pantera."))
add("06-pantera-growl", 4, lambda sec,i,f: label(
    arena(sec, 880, cam_box=((200,60,1280,720),(260,90,1280,720))),
    "ARENA — Pantera growls (King bank, Western Heart repo). Clean alpha, no boxes."))
def health(im,cape_hp,pan_hp):
    d=ImageDraw.Draw(im,"RGBA")
    for x,hp,col in [(60,cape_hp,(90,230,120)),(760,pan_hp,(240,80,90))]:
        d.rectangle([x,28,x+460,52],fill=(15,15,25,220),outline=(255,220,120),width=3)
        d.rectangle([x+4,32,x+4+int(452*hp),48],fill=col)
    return im
def impact(im,x,y,r,a=200):
    fx=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(fx)
    for k in range(10):
        ang=k*0.628; d.line([(x,y),(x+r*__import__("math").cos(ang),y+r*__import__("math").sin(ang))],fill=(255,230,140,a),width=5)
    d.ellipse([x-r//3,y-r//3,x+r//3,y+r//3],fill=(255,255,230,a))
    return Image.alpha_composite(im.convert("RGBA"),fx.filter(ImageFilter.GaussianBlur(2))).convert("RGB")
def fight_open(sec,i,f):
    # in-depth exchange: circle -> Cape jab advance -> Pantera block/counter -> clinch -> throw, Cape down/getup
    if sec<2: cx,px,pf,cf=430,900,int(sec*12),int(sec*12)
    elif sec<4: t=(sec-2)/2; cx,px,pf,cf=430+int(180*t),900-int(60*t),int(sec*12)+24,int(sec*12)
    elif sec<6: t=(sec-4)/2; cx,px,pf,cf=610-int(120*t),840-int(170*t),int(sec*12)+40,int(sec*12)
    elif sec<8: t=(sec-6)/2; cx,px,pf,cf=560,670,int(sec*12)+55,int(sec*12)  # clinch, bodies together
    else: t=(sec-8)/2; cx,px,pf,cf=560-int(220*t),670+int(90*t),int(sec*12)+70,16  # throw
    im=ARENA.copy()
    rot=int(72*min(1,max(0,(sec-8)/1.2))) if sec>=8 else 0
    gy=GROUND_Y-(int(120*__import__("math").sin(min(1,max(0,(sec-8)/2))*3.14)) if sec>=8 else 0)
    im=paste_full(im,cape3d(cf),cx,gy,430,rot=rot)
    im=paste_full(im,pantera(pf),px,GROUND_Y,420)
    if 3.7<sec<4.1: im=impact(im,760,330,90)
    if 5.7<sec<6.1: im=impact(im,620,350,110)
    if 9.6<sec<10.0: im=impact(im,360,600,120)
    return im
add("06-fight-opening", 14, lambda sec,i,f: health(fight_open(min(sec,9.99),i,f) if sec<10 else arena(sec,760,cape_cx=430,pan_frame=int(sec*12)+80), max(.45,1-sec/28), max(.55,1-sec/36)))
add("06-fight-one-hit", 8, lambda sec,i,f: impact(arena(sec,730+int(50*min(1,sec/2)),pan_frame=int(sec*12)+40),700,340,100) if 2.8<sec<3.3 else arena(sec,730+int(50*min(1,sec/2)),pan_frame=int(sec*12)+40))
def comeback(sec, i, f):
    # chain grapple: Pantera closes, lifts Cape, slam, Cape down, Pantera win pose
    im = ARENA.copy()
    if sec < 2.5:
        t=sec/2.5; im=paste_full(im,cape3d(int(sec*12)),490,GROUND_Y,430)
        im=paste_full(im,pantera(int(sec*12)+40),780-int(190*t),GROUND_Y,420)
    elif sec < 5:
        t=(sec-2.5)/2.5; im=paste_full(im,cape3d(16),500,GROUND_Y-int(170*__import__("math").sin(t*3.14)),430,rot=int(95*t))
        im=paste_full(im,pantera(int(sec*12)+70),590,GROUND_Y,430)
    else:
        ft=min(1,(sec-5)/1.2); im=paste_full(im,cape3d(16),430-int(80*ft),GROUND_Y,430,rot=int(82*ft))
        im=paste_full(im,pantera(88+int(sec*6)),640,GROUND_Y,430)  # win arm-raise frames
        if sec<5.5: im=impact(im,380,600,130)
    return im
add("06-fight-comeback", 12, lambda sec,i,f: health(comeback(min(sec,7.99),i,f) if sec<8 else arena(sec,640,cape_cx=350,pan_frame=100+int(sec*6),cape_frame=16), max(.05,.45-sec/22), .08))
add("07-tag", 5, lambda sec,i,f: label(cover(TITLE), "TAG — Freeze/title. Music reprise or silence: boss call."))
print("frames", count[0], "dur", count[0]/FPS)

VOICE = os.path.join(ROOT,"production/ep01-immortal-qombat/scenes-v3/pantera-voice")
AUDIO = {"06-pantera-growl":"pantera-t2-16.ogg","06-fight-opening":"pantera-t2-09.ogg","06-fight-one-hit":"pantera-t2-01.ogg",
         "06-fight-comeback":"pantera-t2-11.ogg"}
def encode(name, start, end, outdir=OUT):
    out = os.path.join(outdir, name+".mp4")
    cmd = [FF,"-y","-v","error","-framerate",str(FPS),"-start_number",str(start),
           "-i", os.path.join(FR,"f%04d.jpg")]
    MUSIC=os.path.join(OUT,"music/ghost-surf-rock.ogg")
    cmd += ["-stream_loop","-1","-i",MUSIC]
    if name in AUDIO: cmd += ["-i", os.path.join(VOICE, AUDIO[name])]
    else: cmd += ["-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
    cmd += ["-frames:v",str(end-start),"-shortest","-c:v","libx264","-crf","18",
            "-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-ar","48000",
            "-filter_complex","[1:a]volume=0.16[mu];[2:a]volume=1.0[vo];[mu][vo]amix=inputs=2:duration=first:dropout_transition=0,apad[a]","-map","0:v","-map","[a]","-t",str((end-start)/FPS), out]
    subprocess.run(cmd, check=True); print(out)

if not ONLY:
    cold_src = os.path.join(ROOT,"production/cold-open-pensive-window/scene-upgraded-v9/pensive-window-upgraded-v9-endcard-fade.mp4")
    subprocess.run([FF,"-y","-v","error","-i",cold_src,"-vf",f"scale={W}:{H}",
                    "-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",
                    "-c:a","aac","-ar","48000", os.path.join(OUT,"00-cold-open.mp4")], check=True)
for name, s, e in segments:
    if not ONLY or name in ONLY: encode(name, s, e)
if ONLY:
    print("ONLY DONE"); raise SystemExit
lst = os.path.join(TMP,"concat7.txt")
with open(lst,"w") as fh:
    fh.write(f"file '{os.path.join(OUT,'00-cold-open.mp4')}'\n")
    for name,s,e in segments: fh.write(f"file '{os.path.join(OUT,name+'.mp4')}'\n")
subprocess.run([FF,"-y","-v","error","-f","concat","-safe","0","-i",lst,
                "-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",
                "-c:a","aac","-ar","48000", os.path.join(OUT,"EP01-PARTIAL-scenes-v7-full.mp4")], check=True)

# reverse transition proof (same wormhole system, 3D->2D) — separate clip, not in Ep1 cut
rev_dir = os.path.join(TMP,"rev"); os.makedirs(rev_dir, exist_ok=True)
for i in range(7*FPS):
    sec = i/FPS
    label(wormhole(sec, sec/7.0, reverse=True),
          "REVERSE PROOF — Wormhole 3D -> 2D (same system, for return trips).").save(
          os.path.join(rev_dir, f"f{i:04d}.jpg"), quality=90)
subprocess.run([FF,"-y","-v","error","-framerate",str(FPS),"-i",os.path.join(rev_dir,"f%04d.jpg"),
                "-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-shortest","-c:v","libx264",
                "-crf","18","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-ar","48000",
                "-t","7", os.path.join(OUT,"08-wormhole-reverse-3d-to-2d-proof.mp4")], check=True)
with open(os.path.join(OUT,"SEGMENTS.md"),"w") as fh:
    fh.write("# EP01 scenes v5 PARTIAL\nCold open approved v9 original speed/audio. "
             "After title every segment NEW angle, no reused scene. TV in 2D room, "
             "Pantera on screen. Wormhole 2D->3D + reverse proof. Fight clean alpha "
             "full sprites, NO square crop boxes/windows.\n\n- 00-cold-open.mp4 30.0s\n")
    for n,s,e in segments: fh.write(f"- {n}.mp4 {(e-s)/FPS:.1f}s\n")
    fh.write("- 08-wormhole-reverse-3d-to-2d-proof.mp4 7.0s (separate proof)\n")
print("DONE")
