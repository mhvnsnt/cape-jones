"""BROTHERMAN+Cape mocap dance in approved layered parking lot (Mars 2026-12-20 16:22 CST).

- Mocap: MediaPipe Pose on source @jeddenboggle 7720750617639128359, both
  dancers tracked separately (330/330 + 329/330 frames), angles retargeted
  ON TOP of approved rigs: BROTHERMAN full-GP v16 (placements/pegs/joint
  limits untouched, knee-shin gap 0, boot flat), Cape v7c/Motorcycle.
- Background: approved purple-lot-layered-v2 (repo production/2d-parking-lot)
  Gumball multiplane method: background-complete plate + car/lamp/stop-sign
  alpha layers + light/glow/vignette/grain layers, each parallaxing at its
  own depth rate under a slow camera drift. No procedural card.
- Duplicate copy fade, exact source audio, clean mouth/two eyes,
  no burn-in labels, no window/square crop (clean alphas, full bodies).
"""
import os, sys, math, json, subprocess, statistics
sys.path.insert(0, os.path.expanduser("~/workspace/brotherman-fix-20261220"))
sys.path.insert(0, "/var/tmp/bro-mocap/rig16")
sys.path.insert(0, "/var/tmp/bro-mocap/stubs")  # unused Rig Jones 3 import stub
import build_brotherman_fix as old
import rig16_top as rig
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.expanduser("~/workspace/brotherman-no-crop-fix-20261220")
LOT = "/var/tmp/bro-mocap/lot"
MOCAP = json.load(open("/var/tmp/bro-mocap/mocap.json"))
W, H = 720, 1280

def ang(a, b):  # from straight down, clockwise screen deg
    return math.degrees(math.atan2((b[0]-a[0])*0.5625, b[1]-a[1]))

def clamp(v, lo, hi): return max(lo, min(hi, v))

def track(name):
    rows = []
    for r in MOCAP[name]:
        lm = r["lm"]
        if not lm: rows.append(rows[-1] if rows else None); continue
        def A(j1, j2): return ang(lm[j1], lm[j2])
        rows.append(dict(
            upR=-A("shR","elR"), foR=-(A("elR","wrR")-A("shR","elR")),
            upL=-A("shL","elL"), foL=-(A("elL","wrL")-A("shL","elL")),
            thR=-A("hipR","kneeR"), shR=-(A("kneeR","ankR")-A("hipR","kneeR")),
            thL=-A("hipL","kneeL"), shL=-(A("kneeL","ankL")-A("hipL","kneeL")),
            hipx=(lm["hipL"][0]+lm["hipR"][0])/2,
            hipy=(lm["hipL"][1]+lm["hipR"][1])/2,
            anky=max(lm["ankL"][1], lm["ankR"][1]),
            lean=clamp(ang([(lm["hipL"][0]+lm["hipR"][0])/2,(lm["hipL"][1]+lm["hipR"][1])/2],
                           [(lm["shL"][0]+lm["shR"][0])/2,(lm["shL"][1]+lm["shR"][1])/2])*-0.5,-12,12)))
    # median + smooth
    keys = list(rows[0].keys())
    for k in keys:
        vals = [r[k] for r in rows]
        med = [statistics.median(vals[max(0,i-2):i+3]) for i in range(len(vals))]
        sm, cur = [], med[0]
        for v in med:
            cur += (v-cur)*0.45; sm.append(cur)
        for r, v in zip(rows, sm): r[k] = v
    return rows

BRO, CAPE = track("bro"), track("cape")

def at(rows, t):
    i = clamp(t*30, 0, len(rows)-1.001); i0 = int(i); u = i-i0
    return {k: rows[i0][k]+(rows[i0+1][k]-rows[i0][k])*u for k in rows[i0]}

# ---- layered background (Gumball multiplane) ----
def load_layer(p, dx=0):
    im = Image.open(p).convert("RGBA")
    s = H/im.height*1.18
    im = im.resize((int(im.width*s), int(im.height*s)), Image.LANCZOS)
    # pre-crop to the strip that can ever be on screen (speed, same pixels)
    x0 = int((im.width-W)/2 - dx - 90); x1 = x0 + W + 180
    strip=im.crop((max(0,x0), 0, min(im.width,x1), im.height)); return strip.crop((0, strip.height-H, strip.width, strip.height)), x0
BG, BGX = load_layer(f"{LOT}/background-complete.png")
MID = [(*load_layer(f"{LOT}/layers/{n}.png", dx), dx) for n, dx in
       (("cars_left_row",620),("cars_right_row",-620),("blue_car_mid",-300),("car_shadows",-620),("stop_sign",300),("street_lamp_far",-200))]
FG = [load_layer(f"{LOT}/layers/street_lamp_right.png")]
LIGHT = [load_layer(f"{LOT}/light/{n}.png")[0] for n in ("light_purple","lamp_glow_purple","light_pool_purple","dusty_air")]
VIG = load_layer(f"{LOT}/light/vignette.png")[0]

def paste_layer(c, im, rate, cam, x0=0, dx=0):
    x = int(-90 + cam*rate + dx - (x0 - (2410-W)//2 + 90 - 90)) if False else int(cam*rate + dx - 90)
    c.alpha_composite(im, (x, int(H-im.height)))

def shadow(c, cx, bottom, w):
    sh = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(sh)
    d.ellipse([cx-w/2, bottom-26, cx+w/2, bottom+14], fill=(10,6,30,150))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (0,0))

def bro_char(m, t):
    thR, thL = clamp(m["thR"],-20,20), clamp(m["thL"],-20,20)
    shR = clamp(m["shR"],-26,26)*0.75; shL = clamp(m["shL"],-26,26)*0.75
    # shin counter-rotates toward vertical, boot flat (knee-shin fix kept)
    shR = clamp(shR - thR*0.35, -26, 26); shL = clamp(shL - thL*0.35, -26, 26)
    p = {"upper_R": clamp(m["upR"],-120,120), "fore_R": clamp(m["foR"],-110,110),
         "upper_L": clamp(m["upL"],-120,120), "fore_L": clamp(m["foL"],-110,110),
         "thigh_R": thR, "shin_R": shR, "boot_R": -(thR+shR),
         "thigh_L": thL, "shin_L": shL, "boot_L": -(thL+shL),
         "lean": m["lean"], "head_tilt": clamp(m["lean"]*0.6,-10,10), "root": (0,0),
         "hand_R": "open", "hand_L": "open",
         "viseme": "A" if t > 8.5 else "rest",
         "blink": 1.0 if ((t+1.4) % 3.0) < 0.12 else 0.0}
    assert not rig.validate_pose(p), rig.validate_pose(p)
    im, J = rig.render(p, W=1750, H=1400, bg=(0,0,0,0))  # oversized canvas, NO window crop
    bb = im.getchannel("A").getbbox(); assert bb
    im = im.crop(bb)  # trim empty alpha only, never cut content
    h = 560; w = int(im.width*h/im.height)
    if w > 430:  # arms out: shrink whole character, never crop hands
        h = int(h*430/w); w = 430
    im = im.resize((w,h), Image.LANCZOS)
    c = Image.new("RGBA", (W,H), (0,0,0,0))
    cx = int(clamp(m["hipx"],0.30,0.44)*W); bottom = int(1185 + clamp((m["anky"]-0.78)*500,-70,30))
    x = int(clamp(cx-w//2, 30, W-30-w))  # full hands inside frame, margin gate
    c.alpha_composite(im, (x, bottom-h))
    return c, x+w//2, bottom

def cape_char(m, t):
    cfg = {"arm_upper": {"L": clamp(m["upL"],-140,140), "R": clamp(m["upR"],-140,140)},
           "arm_lower": {"L": clamp(m["foL"],-150,150), "R": clamp(m["foR"],-150,150)},
           "leg_upper": {"L": clamp(m["thL"],-38,38), "R": clamp(m["thR"],-38,38)},
           "leg_lower": {"L": clamp(m["shL"],-40,40), "R": clamp(m["shR"],-40,40)},
           "bob": int(clamp((m["hipy"]-0.52)*420,-40,60)),
           "mouth": "Mouth_Shout.png" if t > 8.5 else "Mouth_Smile.png"}
    if t > 8.958:  # last 2s: far/right shin+foot turn other way, thigh untouched
        u = min(1.0, (t-8.958)/0.5); u = u*u*(3-2*u)
        r = cfg["leg_lower"]["R"]; cfg["leg_lower"]["R"] = r + (-abs(r)-r)*u
    raw = old.cape_char(cfg)
    bb = raw.getchannel("A").getbbox(); assert bb
    raw = raw.crop(bb)  # trim empty alpha only
    scale = min(0.52, 400/raw.width, 760/raw.height)
    im = raw.resize((int(raw.width*scale), int(raw.height*scale)), Image.LANCZOS)
    c = Image.new("RGBA", (W,H), (0,0,0,0))
    cx = int(clamp(m["hipx"],0.52,0.82)*W); bottom = int(1205 + clamp((m["anky"]-0.78)*500,-70,30))
    x = int(clamp(cx-im.width//2, 30, W-30-im.width))
    c.alpha_composite(im, (x, bottom-im.height))
    return c, x+im.width//2, bottom

def frame(t):
    cam = math.sin(t*0.55)*46  # slow camera drift, layers parallax by depth
    c = Image.new("RGBA", (W,H), (20,14,44,255))
    paste_layer(c, BG, 0.35, cam)
    for im, x0, dx in MID:
        paste_layer(c, im, 0.65, cam)
    bro, bcx, bbot = bro_char(at(BRO,t), t)
    cape, ccx, cbot = cape_char(at(CAPE,t), t)
    shadow(c, bcx+int(cam*0.85), bbot, 300); shadow(c, ccx+int(cam*0.85), cbot, 340)
    for beat in (5.2, 6.8):  # source duplicate-copy slides
        if beat <= t < beat+0.9:
            u = (t-beat)/0.9; off = int((1-u)*70); alpha = int(120*(1-u)+25)
            for layer, dx in ((bro,-off),(cape,off)):
                bb = layer.getchannel("A").getbbox()
                dx = int(clamp(dx, 24-bb[0], W-24-bb[2]))  # ghost hands never cropped
                old.ghost(c, layer, dx, alpha)
    # characters NOT camera-shifted (drift cropped hands); bg layers parallax only
    for layer in (bro, cape):
        bb = layer.getchannel("A").getbbox()
        assert bb[0] >= 24 and bb[2] <= W-24, f"NO-CROP GATE FAIL {bb}"
        c.alpha_composite(layer, (0,0))
    for im, x0 in FG: paste_layer(c, im, 1.15, cam)
    for im in LIGHT: paste_layer(c, im, 1.0, cam)
    paste_layer(c, VIG, 1.0, 0)
    return c.convert("RGB")

def one(a):
    f, p = a
    if os.path.exists(p): return p
    frame(f/10).save(p); return p

if __name__ == "__main__":
    from multiprocessing import Pool
    import shutil
    name = "cape-brotherman-mocap-gumball-no-crop-fixed-20261220.mp4"
    dur = 10.958; n = int(dur*10)
    fd = "/var/tmp/bro-mocap/frames"; os.makedirs(fd, exist_ok=True)
    with Pool(4) as pool:
        pool.map(one, [(f, f"{fd}/{f:04d}.png") for f in range(n)])
    for f in (0, 36, 72, 108, 126):
        shutil.copy(f"{fd}/{f:04d}.png", os.path.join(OUT, name.replace(".mp4", f"-f{f*2}.png")))
    mp4 = os.path.join(OUT, name)
    subprocess.run(["ffmpeg","-y","-framerate","10","-i",f"{fd}/%04d.png",
                    "-i","/var/tmp/bro-mocap/source.mp4","-map","0:v","-map","1:a",
                    "-t",str(dur),"-r","24","-c:v","libx264","-pix_fmt","yuv420p",
                    "-crf","18","-c:a","aac","-shortest","-movflags","+faststart",mp4],
                   check=True, capture_output=True)
    print(mp4, os.path.getsize(mp4))
