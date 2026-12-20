#!/usr/bin/env python3
"""Immortal Kombat cold open 2026-12-20.
2D Cape Jones -> TV wormhole (corner-pinned, mask-clipped, no spill)
-> wormhole tumble -> 2D-to-3D turn (actual 3D model renders on disc)
-> game arena -> Pantera fight opening beats.
Existing assets only. Pantera = labelled placeholder built from existing
v7c fighting-pose pieces (no Pantera art/rig still found on disc;
roster text: black panther head, yellow eyes, tail, wrestling gear).
1920x1080, 24fps, faststart MP4. Workspace only.
"""
import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

ROOT = os.path.expanduser("~/workspace/cape-jones-rig")
OUT = os.path.join(ROOT, "immortal-kombat-cold-open-20261220")
W, H, FPS, N = 1920, 1080, 24, 384  # 16.0 s
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
QUAD_PLATE = [(332, 674), (486, 654), (490, 756), (340, 786)]  # TL TR BR BL, angle-01 plate px
SX, SY = W / 2096.0, H / 1184.0
QUAD = [(x * SX, y * SY) for x, y in QUAD_PLATE]
TV_C = (sum(p[0] for p in QUAD) / 4, sum(p[1] for p in QUAD) / 4)

def font(sz): return ImageFont.truetype(FONT, sz)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

def key_out(im, bg_colors, tol):
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    near = np.zeros(a.shape[:2], bool)
    for c in bg_colors:
        near |= np.abs(a - np.array(c, np.int16)).max(axis=2) < tol
    lab, _ = ndimage.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    alpha = ndimage.binary_erosion(~bg, iterations=1).astype(np.uint8) * 255
    out = im.convert("RGBA")
    out.putalpha(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.6)))
    return out

def trim(im):
    bbox = im.getchannel("A").getbbox()
    return im.crop(bbox) if bbox else im

def shrink(im, h=900):
    return im.resize((max(2,int(im.width*h/im.height)), h), Image.LANCZOS) if im.height>h else im
def load_clean(rel):
    return shrink(trim(key_out(Image.open(os.path.join(ROOT, rel)), [(128, 128, 128)], 26)))

def load_dance(i):  # Motorcycle Version 1 frames-v2, clean mouth, two eyes
    p = os.path.join(ROOT, f"apply-donor-to-rigs-v2-20261220/frames-v2/f{i:03d}.png")
    im = Image.open(p).crop((0, 110, 1100, 1310))
    return shrink(trim(key_out(im, [(52, 58, 72), (34, 38, 48), (44, 50, 62)], 30)))

print("loading assets...", flush=True)
plate = Image.open(os.path.join(ROOT, "canonical-main-room-10-angles-20261101/angles/angle-01-tv-facing-front-20261101.webp")).convert("RGB").resize((W, H), Image.LANCZOS)
arena = Image.open(os.path.join(ROOT, "art-owed-backgrounds-20261031/masters/"
    "media-generation-bg-stage-magenta-painted-new-2-0-0083de41-4d57-40bd-9cdf-04fd8a56d4a1.png")).convert("RGB")
arena = arena.crop((0, 100, 1920, 1180)).resize((W, H), Image.LANCZOS)
fly = [load_clean(f"clips-v7c-clean-20261031/flying/flying-{n}-v7c-clean.png")
       for n in ("01-hover", "13-soar", "25-dive", "37-hover")]
punch = load_clean("clips-v7c-clean-20261031/punch/punch-09-impact-hold-v7c-clean.png")
fight = load_clean("clips-v7c-clean-20261031/flex/fighting-pose-forward-bicep-curl-v7c-clean.png")
jump = [load_clean(f"clips-v7c-clean-20261031/jump/jump-{n}-v7c-clean.png")
        for n in ("01-crouch", "07-takeoff", "13-tuck", "25-land")]
dance = [load_dance(i) for i in range(0, 96, 8)]
model3d = [trim(Image.open(os.path.join(ROOT,
    f"mixed-media-2d-3d-bridge-actual-model-20261031/frames_3d/final_f{i:02d}_{d}deg.png")).convert("RGBA"))
    for i, d in [(1,0),(2,12),(3,24),(4,32),(5,32),(6,24),(7,12),(8,0)]]

def make_pantera():
    im = fight.copy(); a = np.asarray(im).astype(np.int16)
    r, g, b = a[...,0], a[...,1], a[...,2]
    white = (r > 170) & (g > 170) & (b > 170)
    a[white] = [74, 74, 88, 255]
    shade = (r > 110) & (r <= 170) & (np.abs(r-g) < 18) & (np.abs(g-b) < 18)
    a[shade] = [46, 46, 58, 255]
    purple = (b > 70) & (r > 40) & (r < 150) & (g < 90)
    a[purple] = [16, 16, 20, 255]
    skin = (r > 150) & (g > 90) & (g < 180) & (b < 130)
    a[skin] = [20, 18, 22, 255]
    out = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(out); w, h = out.size
    hx, hy = w * 0.50, h * 0.045
    for s in (-1, 1):
        d.polygon([(hx + s*w*0.045, hy + h*0.035), (hx + s*w*0.085, hy - h*0.01),
                   (hx + s*w*0.10, hy + h*0.045)], fill=(14,14,18,255))
        ex = hx + s * w * 0.032
        d.ellipse([ex-w*0.016, hy+h*0.062, ex+w*0.016, hy+h*0.078], fill=(255, 205, 40, 255))
    pad = int(w * 0.28)
    canvas = Image.new("RGBA", (w + pad, h), (0,0,0,0)); cd = ImageDraw.Draw(canvas)
    pts = [(pad + w*0.72, h*0.58), (pad + w*0.95, h*0.66), (pad + w*1.02, h*0.50),
           (pad + w*0.94, h*0.34)]
    cd.line(pts, fill=(14,14,18,255), width=max(8, int(w*0.028)), joint="curve")
    canvas.alpha_composite(out, (0, 0))
    return trim(canvas)
for _m in model3d:  # feather hard bottom crop of bust renders
    _a = np.asarray(_m.getchannel("A")).astype(np.float32)
    _a[int(_a.shape[0]*0.88):] *= np.linspace(1, 0, _a.shape[0]-int(_a.shape[0]*0.88))[:, None]
    _m.putalpha(Image.fromarray(_a.astype(np.uint8)))
pantera = make_pantera()
pantera_flip = pantera.transpose(Image.FLIP_LEFT_RIGHT)

mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask).polygon(QUAD, fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(0.8))
mask.save(os.path.join(OUT, "tv-screen-mask-alpha-20261220.png"))
with open(os.path.join(OUT, "tv-screen-corners-20261220.json"), "w") as fh:
    json.dump({"plate": "canonical-main-room-10-angles-20261101/angles/angle-01-tv-facing-front-20261101.webp", "plate_size": [2096, 1184], "alt_plate_measured": {"file":"canonical-room-20261101.jpg","size":[2048,1152],"quad_TL_TR_BR_BL":[[342,662],[486,640],[488,738],[348,768]]},
               "screen_quad_plate_px_TL_TR_BR_BL": QUAD_PLATE,
               "output_size": [W, H],
               "screen_quad_output_px": [[round(x,2), round(y,2)] for x,y in QUAD],
               "screen_centre_output_px": [round(TV_C[0],2), round(TV_C[1],2)],
               "mask_file": "tv-screen-mask-alpha-20261220.png",
               "method": "grid overlay + scanline glass-edge measurement, 2px inset, 0.8px feather"},
              fh, indent=2)

def find_coeffs(target, source):
    m = []
    for (x, y), (u, v) in zip(target, source):
        m.append([x, y, 1, 0, 0, 0, -u*x, -u*y])
        m.append([0, 0, 0, x, y, 1, -v*x, -v*y])
    return np.linalg.solve(np.array(m, float), np.array(source, float).reshape(8))

TV_BBOX = (300, 560, 520, 800)
def warp_to_tv(content):
    cw, ch = content.size
    quad_local = [(x-TV_BBOX[0], y-TV_BBOX[1]) for x, y in QUAD]
    coeffs = find_coeffs(quad_local, [(0,0),(cw,0),(cw,ch),(0,ch)])
    warped = content.transform((TV_BBOX[2]-TV_BBOX[0], TV_BBOX[3]-TV_BBOX[1]),
                               Image.PERSPECTIVE, coeffs, Image.BILINEAR)
    m = mask.crop(TV_BBOX)
    a = np.minimum(np.asarray(warped.getchannel("A")), np.asarray(m))
    warped.putalpha(Image.fromarray(a))
    layer = Image.new("RGBA", (W, H), (0,0,0,0))
    layer.alpha_composite(warped, (TV_BBOX[0], TV_BBOX[1]))
    return layer

import glob as _glob
_tunnel = [Image.open(p).convert("RGBA") for p in sorted(_glob.glob(os.path.join(OUT, "work/tunnel/tun_*.png")))]
print("blender tunnel frames:", len(_tunnel), flush=True)
def wormhole_plane(t, size=(640, 400), strength=1.0):
    # Blender Cycles wormhole tunnel (blender_wormhole_20261220.py), ping-pong loop
    idx = int(t * 24) % (2 * len(_tunnel) - 2)
    if idx >= len(_tunnel): idx = 2 * len(_tunnel) - 2 - idx
    img = _tunnel[idx].resize((int(size[0]*1.45), int(size[1]*1.45)), Image.LANCZOS)
    img = img.rotate((t*36) % 360, resample=Image.BILINEAR, expand=False)
    x = (img.width-size[0])//2; y = (img.height-size[1])//2
    img = img.crop((x, y, x+size[0], y+size[1]))
    if strength < 1.0:
        img = Image.blend(Image.new("RGBA", size, (8, 4, 24, 255)), img, strength)
    return img

def paste_h(base, fig, cx, cy, hgt, angle=0.0, alpha=1.0, flip=False, squash=1.0):
    if hgt < 4 or alpha <= 0: return
    f = fig.transpose(Image.FLIP_LEFT_RIGHT) if flip else fig
    f = f.resize((max(2, int(f.width * hgt / f.height * squash)), int(hgt)), Image.BILINEAR)
    if angle: f = f.rotate(angle, expand=True, resample=Image.BICUBIC)
    if alpha < 1.0:
        f.putalpha(f.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(f, (int(cx - f.width/2), int(cy - f.height/2)))

def shadow(base, cx, cy, wdt, alpha=110):
    s = Image.new("RGBA", (int(wdt), int(wdt*0.16)), (0,0,0,0))
    ImageDraw.Draw(s).ellipse([0,0,s.width,s.height], fill=(10,0,20,alpha))
    base.alpha_composite(s.filter(ImageFilter.GaussianBlur(8)), (int(cx-wdt/2), int(cy)))

def text_c(base, txt, cx, cy, sz, fill, stroke=3):
    ImageDraw.Draw(base).text((cx, cy), txt, font=font(sz), fill=fill, anchor="mm",
                              stroke_width=stroke, stroke_fill=(10,0,20,255))

def impact(base, cx, cy, r, t):
    d = ImageDraw.Draw(base, "RGBA")
    for i in range(12):
        ang = i * math.pi/6 + t
        d.line([cx+math.cos(ang)*r*0.3, cy+math.sin(ang)*r*0.3,
                cx+math.cos(ang)*r, cy+math.sin(ang)*r], fill=(255,225,120,255), width=7)
    d.ellipse([cx-r*0.32, cy-r*0.32, cx+r*0.32, cy+r*0.32], fill=(255,250,220,255))

proc = subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
    "-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","21",
    "-preset","ultrafast","-movflags","+faststart",
    os.path.join(OUT,"immortal-kombat-cold-open-v4-20261220.mp4")],
    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
thumbs, spill_inside = [], None
for n in range(N):
    t = n / FPS
    if n < 120:
        fr = plate.convert("RGBA")
        fr.alpha_composite(warp_to_tv(wormhole_plane(t, strength=0.25 + 0.75*clamp(n/40.0))))
        if n < 96:
            k = ease(n / 95.0)
            paste_h(fr, fly[(n//6) % 4] if n < 72 else fly[2],
                    lerp(1520, TV_C[0], k), lerp(600, TV_C[1], k) + math.sin(t*5)*14*(1-k),
                    lerp(880, 215, k), angle=lerp(0, -10, k))
        else:
            k = (n - 96) / 23.0
            layer = Image.new("RGBA", (W, H), (0,0,0,0))
            paste_h(layer, fly[2], TV_C[0], TV_C[1], lerp(215, 60, ease(k)), angle=-10)
            a = np.minimum(np.asarray(layer.getchannel("A")), np.asarray(mask))
            layer.putalpha(Image.fromarray(a)); fr.alpha_composite(layer)
            fr.alpha_composite(warp_to_tv(wormhole_plane(t, strength=0.55*k)))
            if n == 110: spill_inside = int((a > 0).sum())
        if n >= 114:
            fr = Image.blend(fr, Image.new("RGBA",(W,H),(245,240,255,255)), (n-113)/6*0.9)
    elif n < 192:
        fr = wormhole_plane(t, size=(960, 540)).resize((W, H), Image.BILINEAR).convert("RGBA")
        if n < 156:
            k = (n - 120) / 71.0
            paste_h(fr, dance[(n*2) % len(dance)], W/2 + math.sin(t*2.2)*60,
                    H/2 + math.cos(t*3.1)*36, 760 - 120*k, angle=math.sin(t*1.8)*16)
        else:
            kk = (n - 156) / 35.0; turn = abs(math.cos(kk * math.pi))
            if kk < 0.5:
                paste_h(fr, dance[(n*2) % len(dance)], W/2, H/2, 700, squash=max(0.06, turn))
            else:
                idx = min(7, int((kk-0.5)*2*8))
                paste_h(fr, model3d[idx], W/2, H/2 + 40,
                        lerp(560, 980, ease((kk-0.5)*2)), squash=max(0.06, turn))
            if 0.42 < kk < 0.62: impact(fr, W/2, H/2, 150, t*3)
    else:
        fr = arena.convert("RGBA"); floor = 940; bob = abs(math.sin(t*7)) * 16
        d = ImageDraw.Draw(fr, "RGBA")
        hp_c = 1.0 - (0.18 if n >= 292 else 0.0); hp_p = 1.0 - (0.26 if n >= 262 else 0.0)
        for x0, hp, col, name, right in [(70, hp_c, (80,220,120), "CAPE JONES", False),
                                         (W-70, hp_p, (230,70,90), "PANTERA", True)]:
            bw = 700; x1 = x0 - bw if right else x0 + bw
            d.rectangle([min(x0,x1), 46, max(x0,x1), 78], fill=(15,10,25,220),
                        outline=(240,230,255,255), width=3)
            fx = x0 - bw*hp if right else x0 + bw*hp
            d.rectangle([min(x0,fx), 50, max(x0,fx), 74], fill=col+(255,))
            d.text((x0, 104), name, font=font(34), fill=(255,255,255,255),
                   anchor="ra" if right else "la", stroke_width=2, stroke_fill=(10,0,20,255))
        if n < 216:
            k = (n-192)/23.0
            paste_h(fr, model3d[7], lerp(W/2, 560, ease(k)), lerp(H/2, 560, ease(k)),
                    lerp(980, 620, ease(k)), alpha=1-k)
            shadow(fr, 560, floor, 340, int(120*k))
            paste_h(fr, jump[3] if k < 0.7 else fight, 560, floor-310+bob*0.3, 620, alpha=k)
            paste_h(fr, pantera_flip, 1380, floor-640+lerp(-420,320,ease(k)), 640, alpha=clamp(k*1.6))
            if k > 0.55: impact(fr, 560, floor-30, 150*(k-0.55)*2, t*2)
        elif n < 240:
            shadow(fr, 560, floor, 340); shadow(fr, 1380, floor, 360)
            paste_h(fr, fight, 560, floor-310-bob, 620, flip=True)
            paste_h(fr, pantera_flip, 1380, floor-320-abs(math.sin(t*7+1.4))*14, 640)
            if n >= 222: text_c(fr, "VS", W/2, 430, 150, (255,215,90,255), 6)
        elif n < 336:
            beat = (n - 240) // 24; bt = ((n - 240) % 24) / 23.0
            cx, px, cfig = 560, 1380, fight
            if beat == 0:
                cx = lerp(560, 1080, ease(clamp(bt*1.7))) if bt < 0.72 else lerp(1080, 620, ease((bt-0.72)/0.28))
                cfig = punch if 0.3 < bt < 0.8 else fight
                if bt > 0.55: px = 1380 + 90*math.sin((bt-0.55)*14)*(1-bt)
            elif beat == 1:
                px = lerp(1380, 920, ease(clamp(bt*1.7))) if bt < 0.72 else lerp(920, 1340, ease((bt-0.72)/0.28))
                cx = 620
                if bt > 0.55: cx = 620 - 80*math.sin((bt-0.55)*14)*(1-bt)
            elif beat == 2:
                cx = lerp(620, 1080, ease(bt)); cfig = jump[2] if bt < 0.8 else jump[3]
                shadow(fr, cx, floor, 300); shadow(fr, px, floor, 360)
                paste_h(fr, pantera_flip, px, floor-320-bob*0.6, 640)
                paste_h(fr, cfig, cx, floor-310-math.sin(bt*math.pi)*330, 600, flip=True)
            else:
                cx, px = lerp(1080, 620, ease(bt)), 1380
            if beat != 2:
                shadow(fr, cx, floor, 340); shadow(fr, px, floor, 360)
                paste_h(fr, pantera_flip, px, floor-320-bob*0.6, 640)
                paste_h(fr, cfig, cx, floor-310-bob, 620, flip=True)
            if beat == 0 and 0.52 < bt < 0.85: impact(fr, 1240, 560, 170, t*4)
            if beat == 1 and 0.52 < bt < 0.85: impact(fr, 760, 560, 170, t*4)
        else:
            shadow(fr, 620, floor, 340); shadow(fr, 1380, floor, 360)
            paste_h(fr, fight, 620, floor-310-bob*0.5, 620, flip=True)
            paste_h(fr, pantera_flip, 1380, floor-320-bob*0.5, 640)
            k = clamp((n-336)/10.0); sc = 1.6 - 0.6*ease(k)
            text_c(fr, "IMMORTAL", W/2, 330, int(118*sc), (255,225,140,255), 6)
            text_c(fr, "KOMBAT", W/2, 470, int(150*sc), (255,90,90,255), 7)
        ImageDraw.Draw(fr, "RGBA").text(
            (W-24, H-20), "PANTERA: placeholder from existing pieces - no canon art on disc",
            font=font(21), fill=(255,255,255,190), anchor="rd",
            stroke_width=2, stroke_fill=(0,0,0,255))
    proc.stdin.write(fr.convert("RGB").tobytes())
    if n in (12, 60, 108, 140, 175, 205, 230, 255, 280, 305, 360, 382):
        thumbs.append((n, fr.convert("RGB").resize((480, 270), Image.LANCZOS)))
proc.stdin.close(); proc.wait()
print("ffmpeg rc", proc.returncode, "entry figure px inside mask @f110:", spill_inside)
sheet = Image.new("RGB", (480*4, 270*3), (18, 14, 28))
for i, (n, th) in enumerate(thumbs):
    x, y = (i % 4)*480, (i//4)*270
    sheet.paste(th, (x, y))
    ImageDraw.Draw(sheet).text((x+8, y+6), f"f{n} {n/FPS:.1f}s", font=font(20), fill=(255,255,120))
sheet.save(os.path.join(OUT, "contact-sheet-v4-20261220.png"))
print("done", sorted(os.listdir(OUT)))
