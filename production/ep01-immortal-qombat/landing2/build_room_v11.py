#!/usr/bin/env python3
"""v11 room: ACTUAL articulated 2D rig (rig2d.py, held FLA pieces/pivots).
Seated ass-on-cushion feet-floor -> stand (pose lerp + root rise) -> walk
(IK feet, arm sway opposite) -> squat -> arms-forward Superman fly head-first
cape flutter -> scale/phase into TV glass -> wormhole 2D rig morphs to 3D rig.
Never feet-first, never stiff seated picture moved."""
import math, os, random, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import rig2d
ROOT = os.path.expanduser("~/workspace/cape-jones-work"); W, H, FPS = 1280, 720, 24
FF = os.path.expanduser("~/workspace/tools/ffmpeg-static/ffmpeg")
OUT = os.path.join(ROOT, "production/ep01-immortal-qombat/scenes-v11")
FR = os.path.join(OUT, ".scratch/room"); os.makedirs(FR, exist_ok=True)
PLATE = Image.open(os.path.join(ROOT, "production/cold-open-pensive-window/concepts/house-int-wide-plate-v2.webp")).convert("RGB").resize((W, H), Image.LANCZOS)
TV = [(206,392),(294,383),(294,468),(208,477)]
def lerp(a,b,t): return a+(b-a)*t
def clamp01(t): return max(0.,min(1.,t))
def ease(t): t=clamp01(t); return t*t*(3-2*t)
def tv_content(base, sec):
    cw,ch=320,240; c=Image.new("RGB",(cw,ch),(30,70,110)); d=ImageDraw.Draw(c)
    for y in range(ch): d.line([(0,y),(cw,y)],fill=(30+y//5,70+y//6,110))
    d.rectangle([0,180,cw,ch],fill=(60,50,80)); d.ellipse([70,20,250,110],fill=(255,170,80))
    d.rectangle([16,14,140,26],fill=(90,230,120),outline=(255,220,120)); d.rectangle([180,14,304,26],fill=(240,80,90),outline=(255,220,120))
    d.ellipse([215,70,255,115],fill=(20,16,24)); d.rectangle([205,110,265,185],fill=(120,40,160))
    d.ellipse([70,75,105,115],fill=(240,240,250)); d.rectangle([62,112,112,185],fill=(235,235,245))
    for yy in range(0,ch,4): d.line([(0,yy),(cw,yy)],fill=(0,0,0))
    src=[(0,0),(cw,0),(cw,ch),(0,ch)]; M=[]
    for p1,p2 in zip(TV,src):
        M.append([p1[0],p1[1],1,0,0,0,-p2[0]*p1[0],-p2[0]*p1[1]])
        M.append([0,0,0,p1[0],p1[1],1,-p2[1]*p1[0],-p2[1]*p1[1]])
    coeffs=tuple(np.array(np.linalg.solve(np.matrix(M,dtype=float),np.array(src).reshape(8))).reshape(8))
    warped=c.transform((W,H),Image.PERSPECTIVE,coeffs,Image.BICUBIC)
    mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).polygon(TV,fill=255)
    out=base.copy(); out.paste(warped,(0,0),mask.filter(ImageFilter.GaussianBlur(0.7)))
    g=Image.new("RGBA",(W,H),(0,0,0,0))
    ImageDraw.Draw(g).polygon(TV,fill=(190,120,255,int(60+35*math.sin(sec*7))))
    return Image.alpha_composite(out.convert("RGBA"),g.filter(ImageFilter.GaussianBlur(18))).convert("RGB")
def place_rig(base, cfg, sec, cx, feet_y, h, rot=0, alpha=255, shadow=True, cape_amp=10):
    sp = rig2d.render(cfg, t=sec, cape_amp=cape_amp)
    bb = sp.getchannel("A").getbbox(); sp = sp.crop(bb)
    sp = sp.resize((max(8,int(sp.width*h/sp.height)), h), Image.LANCZOS)
    if rot: sp = sp.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 255: sp.putalpha(sp.getchannel("A").point(lambda v: v*alpha//255))
    im = base.convert("RGBA")
    if shadow:
        sh = Image.new("RGBA",(W,H),(0,0,0,0))
        ImageDraw.Draw(sh).ellipse([cx-h*0.26,feet_y-9,cx+h*0.26,feet_y+11],fill=(0,0,0,130))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7)))
    im.alpha_composite(sp, (int(cx-sp.width/2), int(feet_y-sp.height)))
    return im.convert("RGB")
def seated_cfg(sec):
    cfg = rig2d.lerp_cfg(rig2d.SEATED, rig2d.SEATED, 0)
    br = 3*math.sin(sec*2.0)
    cfg["arm_upper"] = {"L": -20+br, "R": 20-br}
    cfg["arm_lower"] = {"L": -55+2*br, "R": 55-2*br}
    return cfg
# Chair in plate: cushion top ~y505 x980-1140, floor front of chair ~y640.
# Seated rig h=400: pelvis (rig y740/1500 of cropped ~0.52) lands ~y505 when feet_y=640.
def room_frame(sec):
    base = tv_content(PLATE, sec)
    if sec < 2:   # seated flush, breathing
        return place_rig(base, seated_cfg(sec), sec, 1052, 650, 396, shadow=False, cape_amp=5)
    if sec < 4:   # stand up: pose lerp seated->stand, root rises, lean fwd then straight
        t = ease((sec-2)/2)
        cfg = rig2d.lerp_cfg(seated_cfg(sec), rig2d.STAND, t)
        return place_rig(base, cfg, sec, int(lerp(1052,1010,t)), int(lerp(650,648,t)),
                         int(lerp(396,452,t)), rot=int(-6*math.sin(t*math.pi)), cape_amp=8)
    if sec < 8:   # walk toward TV: IK steps + arm sway, grounded bob
        t = (sec-4)/4; ph = sec*5.2
        bob = int(abs(math.sin(ph))*7)
        return place_rig(base, rig2d.walk_cfg(ph), sec, int(lerp(1010,600,ease(t))),
                         648-bob, 452, rot=int(2.5*math.sin(ph)), cape_amp=14)
    if sec < 9.5: # squat down, arms back, root drops
        t = ease((sec-8)/1.5)
        cfg = rig2d.lerp_cfg(rig2d.STAND, rig2d.SQUAT, t)
        return place_rig(base, cfg, sec, 600, int(lerp(648,652,t)), int(lerp(452,392,t)),
                         rot=int(-4*t), cape_amp=10)
    # Superman fly: arms forward overhead, body pitches head-first toward TV (left),
    # cape flutter big, scale down phase into TV glass. Head leads, never feet.
    t = ease((sec-9.5)/2.5)
    cfg = rig2d.lerp_cfg(rig2d.SQUAT, rig2d.FLY, clamp01((sec-9.5)/0.7))
    cx = int(lerp(600, 252, t)); cy = int(lerp(470, 428, t)); h = int(lerp(430, 150, t))
    im = base.convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for k in range(16):
        yy = cy-50+k*7
        d.line([(cx+int(h*0.42),yy),(cx+int(h*0.42)+int(170*(1-t))+50,yy+int(14*math.sin(k+sec*6)))],
               fill=(205,175,255,110), width=3)
    alpha = int(255*(1-0.8*clamp01((sec-11.2)/0.8)))
    return place_rig(im.convert("RGB"), cfg, sec, cx, cy+h//2, h,
                     rot=int(lerp(0, 82, clamp01((sec-9.5)/0.9))), alpha=alpha,
                     shadow=False, cape_amp=30)
def cape3d(i):
    d = os.path.join(ROOT, "production/ep01-immortal-qombat/scenes-v3/cape-alpha")
    fs = sorted(os.listdir(d)); return Image.open(os.path.join(d, fs[i % len(fs)])).convert("RGBA")
def worm(sec):
    t = clamp01(sec/3.0); cx, cy = W//2, H//2-10
    bg = Image.new("RGB",(W,H),(10,5,26)); d = ImageDraw.Draw(bg,"RGBA")
    for ring in range(18):
        rt = (ring/18 + sec*0.55) % 1; r = 24+rt*660
        col = (170,110,255,int(215*(1-rt))) if ring%3 else (90,220,255,int(215*(1-rt)))
        d.ellipse([cx-r,cy-r*0.62,cx+r,cy+r*0.62],outline=col,width=max(2,int(9*(1-rt))))
    r = random.Random(int(sec*24))
    for _ in range(130):
        a=r.uniform(0,6.28); r0=r.uniform(50,580); ln=r.uniform(30,150)
        d.line([cx+math.cos(a)*r0,cy+math.sin(a)*r0*0.62,
                cx+math.cos(a)*(r0+ln),cy+math.sin(a)*(r0+ln)*0.62],fill=(225,205,255,150),width=2)
    h = int(440-70*math.sin(t*math.pi)); im = bg
    if t < 0.98:  # 2D rig flying head-first (rot 82 = head left/forward), fading as 3D takes over
        im = place_rig(im, rig2d.FLY, sec, cx, cy+h//2, h, rot=82+int(6*math.sin(t*6.28)),
                       alpha=int(255*max(0.25,1-t)), shadow=False, cape_amp=34)
    if t > 0.02:
        sp = cape3d(int(sec*12)); sp = sp.crop(sp.getchannel("A").getbbox())
        sp = sp.resize((max(8,int(sp.width*h/sp.height)),h),Image.LANCZOS)
        sp = sp.rotate(82, expand=True, resample=Image.BICUBIC)
        sp.putalpha(sp.getchannel("A").point(lambda v:int(v*max(0.4,t))))
        im2 = im.convert("RGBA"); im2.alpha_composite(sp,(cx-sp.width//2,cy-sp.height//2))
        im = im2.convert("RGB")
        if 0.15 < t < 0.85:
            arr = np.array(im); sh = int(9*math.sin(t*math.pi))
            arr[:,:,0]=np.roll(arr[:,:,0],sh,axis=1); arr[:,:,2]=np.roll(arr[:,:,2],-sh,axis=1)
            im = Image.fromarray(arr)
    return im
def job(args):
    kind, i = args; sec = i/FPS
    if kind == "a":
        im = room_frame(min(sec, 1.99))
        z = 1+0.10*ease(sec/8); cw,ch = int(W/z),int(H/z); x,y = (W-cw)//2,(H-ch)//2
        im = im.crop((x,y,x+cw,y+ch)).resize((W,H),Image.LANCZOS)
    else:
        im = room_frame(sec) if sec < 12 else worm(sec-12)
    im.save(os.path.join(FR, f"{kind}{i:04d}.jpg"), quality=91)
def enc(pat, name, dur):
    subprocess.run([FF,"-y","-v","error","-framerate",str(FPS),"-i",os.path.join(FR,pat),
      "-stream_loop","-1","-i",os.path.join(OUT,"music/ghost-surf-rock.ogg"),
      "-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-frames:v",str(dur*FPS),
      "-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-ar","48000",
      "-filter_complex","[1:a]volume=0.16[mu];[2:a]volume=1.0[vo];[mu][vo]amix=inputs=2:duration=first:dropout_transition=0,apad[a]",
      "-map","0:v","-map","[a]","-t",str(dur),os.path.join(OUT,name)],check=True)
if __name__ == "__main__":
    os.makedirs(os.path.join(OUT,"music"),exist_ok=True)
    src = os.path.join(ROOT,"production/ep01-immortal-qombat/scenes-v10/music/ghost-surf-rock.ogg")
    if not os.path.exists(os.path.join(OUT,"music/ghost-surf-rock.ogg")):
        import shutil; shutil.copy(src, os.path.join(OUT,"music/ghost-surf-rock.ogg"))
    jobs = [("a",i) for i in range(8*FPS)] + [("b",i) for i in range(15*FPS)]
    with Pool(3) as p: p.map(job, jobs)
    enc("a%04d.jpg","01-whole-room-tv-zoom.mp4",8)
    enc("b%04d.jpg","05-stand-walk-lunge-wormhole.mp4",15)
    print("ROOM V11 DONE")
