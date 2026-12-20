#!/usr/bin/env python3
"""Cape Jones Applied Dance v1 — LOCKED movement (Mars approved the dance
2026-12-20, 'very good rig, almost perfect except mouth black outline oval').
v2: SAME pose()/timing/peg order as v1, clean mouths only (no black oval).
v3: v2 + eye substitution (Eye_White_L/R, blink squash) + SpongeBob
noodle-arm structure applied as cape stretch. Cape Jones pieces only,
donor structure/timing only, no donor art.
"""
from PIL import Image, ImageDraw, ImageFilter
import os, sys, math, json, subprocess, hashlib
sys.path.insert(0, os.path.expanduser("~/workspace/cape-jones-rig/apply-donor-to-rigs-20261220"))
import build_applied_clip as v1  # pose(), limb(), load(), constants — unchanged

ROOT = os.path.expanduser("~/workspace/cape-jones-rig")
OUT = os.path.join(ROOT, "apply-donor-to-rigs-v2-20261220")
CLEAN = os.path.join(OUT, "mouths-clean")
# clean-mouth target widths (same visual mouth size as v1 patch interior)
MWIDTH = {"Mouth_Closed.png": 42, "Mouth_Smile.png": 48, "Mouth_Open.png": 26,
          "Mouth_Teeth.png": 46, "Mouth_Shout.png": 34}

def skin_cover(c, bob):
    """Cover baked mouth line with feathered face-skin tone. No outline,
    no visible shape: colour sampled from Head_Front face (240,172,128)."""
    patch = Image.new("RGBA", (76, 44), (0, 0, 0, 0))
    mask = Image.new("L", (76, 44), 0)
    ImageDraw.Draw(mask).ellipse((2, 2, 74, 42), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(6))
    for y in range(44):
        t = y / 43
        col = (int(242 - 4*t), int(170 + 4*t), int(122 + 8*t), 255)
        for x in range(76):
            patch.putpixel((x, y), col[:3] + (mask.getpixel((x, y)),))
    c.alpha_composite(patch, (550 - 38, 352 + bob))

def clean_mouth(c, name, bob):
    m = Image.open(os.path.join(CLEAN, name.replace(".png", "_Clean.png"))).convert("RGBA")
    mw = MWIDTH[name]
    m = m.resize((mw, max(1, int(m.size[1] * mw / m.size[0]))), Image.LANCZOS)
    c.alpha_composite(m, (550 - mw // 2, 370 + bob - m.size[1] // 2))

def eyes(c, f, bob):
    blink = 0.15 if (f % 24) >= 21 else 1.0  # 3-frame blink each beat
    for name, cx in (("Eye_White_L.png", 526), ("Eye_White_R.png", 574)):
        e = Image.open(os.path.join(v1.BASE, name)).convert("RGBA")
        w = 34; h = max(2, int(e.size[1] * w / e.size[0] * blink))
        e = e.resize((w, h), Image.LANCZOS)
        c.alpha_composite(e, (cx - w // 2, 336 + bob - h // 2))

def frame(f, version):
    cfg = v1.pose(f); bob = cfg["bob"]
    c = Image.new("RGBA", (1100, 1500), (52, 58, 72, 255))
    d = ImageDraw.Draw(c); d.rectangle((0, 1280, 1100, 1500), fill=(34, 38, 48, 255))
    cape = v1.load(os.path.join(v1.BASE, "Cape_Back_Main.png"))
    if version == 3:  # noodle stretch: cape lengthens/shortens with beat
        stretch = 1.0 + 0.045 * math.sin((f % 24) / 24 * 2 * math.pi)
        cape = cape.resize((cape.size[0], int(cape.size[1] * stretch)), Image.LANCZOS)
    v1.paste_at(c, cape, 550, 410 + bob)
    for side in ("L", "R"):
        hip = (v1.HIP[side][0], v1.HIP[side][1] + bob); ball, anch = v1.LEG[side]
        vec = (ball[0]-anch[0], ball[1]-anch[1]); up, low, cap = v1.LEG_PIECES[side]
        v1.limb(c, os.path.join(v1.CUT, up), hip, cfg["leg_upper"][side], anch)
        rv = v1.rot(vec, cfg["leg_upper"][side]); knee = (hip[0]+rv[0]*v1.SCALE, hip[1]+rv[1]*v1.SCALE)
        v1.limb(c, os.path.join(v1.CUT, low), knee, cfg["leg_lower"][side], (ball[0], 0))
        v1.cap_at(c, os.path.join(v1.CUT, cap), knee)
    elbows = {}
    for side in ("L", "R"):
        ball, anch = v1.ARM[side]; vec = (ball[0]-anch[0], ball[1]-anch[1])
        up, _, _ = v1.ARM_PIECES[side]; sh = (v1.SHOULDER[side][0], v1.SHOULDER[side][1]+bob)
        v1.limb(c, os.path.join(v1.CUT, up), sh, cfg["arm_upper"][side], anch)
        rv = v1.rot(vec, cfg["arm_upper"][side]); elbows[side] = (sh[0]+rv[0]*v1.SCALE, sh[1]+rv[1]*v1.SCALE)
    v1.paste_at(c, v1.load(os.path.join(v1.BASE, "Pelvis.png")), 550, 680+bob)
    v1.paste_at(c, v1.load(os.path.join(v1.BASE, "Cape_Collar.png")), 550, 370+bob)
    v1.paste_at(c, v1.load(os.path.join(v1.BASE, "Torso_Chest.png")), 550, 400+bob)
    v1.paste_at(c, v1.load(os.path.join(v1.BASE, "Belt_Overlay.png")), 550, 670+bob)
    for side in ("L", "R"):
        _, low, cap = v1.ARM_PIECES[side]; ball, _ = v1.ARM[side]
        v1.limb(c, os.path.join(v1.CUT, low), elbows[side], cfg["arm_lower"][side], (ball[0], 0))
        v1.cap_at(c, os.path.join(v1.CUT, cap), elbows[side])
    v1.paste_at(c, v1.load(os.path.join(v1.BASE, "Neck.png"), scale=1.05), 550, 360+bob)
    v1.paste_at(c, v1.load(os.path.join(v1.BASE, "Head_Front.png")), 550, 250+bob)
    skin_cover(c, bob)
    clean_mouth(c, cfg["mouth"], bob)
    if version == 3:
        eyes(c, f, bob)
    d = ImageDraw.Draw(c)
    d.text((24, 24), f"CAPE JONES APPLIED DANCE v1 - clean mouth v{version}", fill=(255,255,255,255))
    d.text((24, 48), "mouth substitution, no outline + Gumball timing description" +
           (" + eye swap + cape stretch" if version == 3 else ""), fill=(200,210,225,255))
    return c.convert("RGB"), cfg

def build(version):
    fr = os.path.join(OUT, f"frames-v{version}"); os.makedirs(fr, exist_ok=True)
    log = []
    for f in range(96):
        im, cfg = frame(f, version); im.save(os.path.join(fr, f"f{f:03d}.png"))
        log.append({"frame": f, "mouth": cfg["mouth"], "bob": cfg["bob"]})
    json.dump(log, open(os.path.join(OUT, f"applied-clip-log-v{version}.json"), "w"), indent=1)
    mp4 = os.path.join(OUT, f"cape-jones-applied-dance-v1-clean-mouth-v{version}-20261220.mp4")
    subprocess.run(["ffmpeg","-y","-framerate","24","-i",os.path.join(fr,"f%03d.png"),
        "-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-movflags","+faststart",mp4],
        check=True, capture_output=True)
    sheet = Image.new("RGB", (1100, 1000), (20,20,20))
    for i, f in enumerate([0,12,24,36,48,72]):
        sheet.paste(Image.open(os.path.join(fr, f"f{f:03d}.png")).resize((366,500)),
                    ((i%3)*366, (i//3)*500))
    sheet.save(os.path.join(OUT, f"contact-sheet-v{version}-20261220.png"))
    # mouth zoom sheet: face crop x480-620 y290-430, 3x
    zoom = Image.new("RGB", (840, 840), (20,20,20))
    for i, f in enumerate([0,12,24,36,48,72]):
        crop = Image.open(os.path.join(fr, f"f{f:03d}.png")).crop((480,290,620,430)).resize((420,420), Image.NEAREST)
        zoom.paste(crop, ((i%2)*420, (i//2)*280))
    zoom = zoom.crop((0,0,840,840)); zoom.save(os.path.join(OUT, f"mouth-zoom-v{version}-20261220.png"))
    md5 = hashlib.md5(open(mp4,"rb").read()).hexdigest()
    print(mp4, os.path.getsize(mp4), md5)
    return mp4

if __name__ == "__main__":
    for v in (2, 3):
        build(v)
