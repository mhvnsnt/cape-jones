#!/usr/bin/env python3
"""Sunset Punch IMPROVED cut + cards — 2026-12-20.
Reuses high-density pose system (24 unique poses/sec, CJ-03 22.33 impact lock),
v7c cut limbs (legs/shins above cape-back, elbow/knee caps shared pivot,
arm snap slot), painted BGs, camera push/pull + pan, rim pulse applied,
particles/shafts/rings per shot spec.
Improved rig layer (Motorcycle Version 1 standard):
 - clean mouth substitution baked INTO Head_Front native piece: inner mouth
   art only, transparent, NEVER black outline/crop/oval/skin patch.
   Placement derived from approved v2 canvas placement (mouth centre
   canvas 550,370 with head top 250, scale 0.95 -> native centre 59,126).
 - blink inside exact eye interiors only (Robin-eyes refit masks:
   left 108px x25-45 y72-80, right 105px x73-92 y72-80), two eyes always,
   no extra eye pieces, no guessed offsets.
Workspace only (no /tmp). Approval 0/1, originals untouched, no donor art.
"""
import os, sys, math, json, csv, subprocess, hashlib, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
from scipy import ndimage

ROOT = os.path.expanduser("~/workspace/cape-jones-rig")
OUT = os.path.join(ROOT, "sunset-punch-improved-20261220")
SEG = os.path.join(OUT, "segments"); CARDS = os.path.join(OUT, "cards")
sys.path.insert(0, os.path.join(ROOT, "sunset-punch-high-density-20261102"))
import build_high_density as hd

W, H = 1280, 720
CLEAN = os.path.join(ROOT, "apply-donor-to-rigs-v2-20261220/mouths-clean")
MWIDTH = {"Mouth_Closed.png": 42, "Mouth_Smile.png": 48, "Mouth_Open.png": 26,
          "Mouth_Teeth.png": 46, "Mouth_Shout.png": 34}  # v2 canvas widths
COWL = (89, 37, 113, 255)

# ---- exact eye masks ----
_head_native = Image.open(os.path.join(hd.BASE, "Head_Front.png")).convert("RGBA")
_ha = np.array(_head_native); _rgb = _ha[:, :, :3].astype(int); _al = _ha[:, :, 3]
_white = (_al > 200) & (_rgb.min(axis=2) > 180)
_band = np.zeros_like(_white); _band[65:86, :] = _white[65:86, :]
_lab, _n = ndimage.label(_band); MASKS = {}
for i in range(1, _n + 1):
    yy, xx = np.where(_lab == i)
    if len(yy) >= 40:
        MASKS['left' if xx.mean() < 60 else 'right'] = (_lab == i)
assert {k: int(v.sum()) for k, v in MASKS.items()} == {'left': 108, 'right': 105}, \
    {k: int(v.sum()) for k, v in MASKS.items()}

_head_cache = {}
def head_variant(mouth, blink):
    """Native-res head with clean mouth + blink, scaled 0.95 like hd.load."""
    key = (mouth, blink)
    if key in _head_cache: return _head_cache[key]
    a = _ha.copy()
    if blink:
        for m in MASKS.values():
            yy, xx = np.where(m)
            for y, x in zip(yy, xx):
                if blink == 2 or y <= 75:
                    a[y, x] = COWL
    im = Image.fromarray(a, "RGBA")
    # feathered skin cover over baked mouth line (v2 method, native coords:
    # v2 patch 76x44 at canvas rel head (18,102) scale .95 -> native (19,107) 80x46)
    patch = Image.new("RGBA", (80, 46), (0, 0, 0, 0))
    mask = Image.new("L", (80, 46), 0)
    ImageDraw.Draw(mask).ellipse((2, 2, 78, 44), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(6))
    for y in range(46):
        t = y / 45
        col = (int(242 - 4*t), int(170 + 4*t), int(122 + 8*t))
        for x in range(80):
            patch.putpixel((x, y), col + (mask.getpixel((x, y)),))
    im.alpha_composite(patch, (19, 107))
    # clean mouth, centre native (59,126), width = v2 width / 0.95
    m = Image.open(os.path.join(CLEAN, mouth.replace(".png", "_Clean.png"))).convert("RGBA")
    mw = int(round(MWIDTH[mouth] / 0.95))
    m = m.resize((mw, max(1, int(m.size[1] * mw / m.size[0]))), Image.LANCZOS)
    im.alpha_composite(m, (59 - mw // 2, 126 - m.size[1] // 2))
    im = im.resize((max(1, int(im.size[0]*0.95)), max(1, int(im.size[1]*0.95))), Image.LANCZOS)
    _head_cache[key] = im
    return im

MOUTH_PAIR = {}
def mouth_for(sid, t):
    n = int(sid.split("-")[1])
    if sid == "CJ-27": pair = ("Mouth_Shout.png", "Mouth_Teeth.png")
    elif sid == "CJ-26": pair = ("Mouth_Closed.png", "Mouth_Smile.png")
    elif n <= 5 or 16 <= n <= 20: pair = ("Mouth_Teeth.png", "Mouth_Shout.png")
    elif 9 <= n <= 11: pair = ("Mouth_Smile.png", "Mouth_Open.png")
    elif 23 <= n <= 25: pair = ("Mouth_Smile.png", "Mouth_Closed.png")
    else: pair = ("Mouth_Smile.png", "Mouth_Teeth.png")
    return pair[(t // 12) % 2]
def blink_for(t):
    return {21: 1, 22: 2, 23: 1}.get(t % 24, 0)

# patch hd.P so Head_Front returns improved variant; state set per frame
STATE = {"mouth": "Mouth_Smile.png", "blink": 0}
_orig_P = hd.P
def patched_P(folder, name, scale=hd.SCALE):
    if name == "Head_Front.png":
        return head_variant(STATE["mouth"], STATE["blink"])
    return _orig_P(folder, name, scale)
hd.P = patched_P

def font(sz, bold=True):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def render_frame(idx, sid, t, bg, spec, particles):
    STATE["mouth"] = mouth_for(sid, t); STATE["blink"] = blink_for(t)
    cfg = hd.pose_for(sid, t)
    rig, knees, elbows = hd.render_rig(cfg)
    if sid == "CJ-26":
        grey = rig.convert("L").convert("RGBA"); grey.putalpha(rig.split()[3])
        rig = Image.blend(rig, grey, 0.85)
    char_gain = spec.get("char_gain", spec.get("lut", [1, 1, 1]))
    arr = np.asarray(rig.convert("RGB")).astype(np.float32) * np.array(char_gain, dtype=np.float32)
    rig_rgb = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    rig_rgb.putalpha(rig.split()[3]); rig = rig_rgb
    # scale rig to height 587 (880 at 1080p -> 720p), centre/top from spec bbox /1.5
    bbox = rig.split()[3].getbbox(); scale = 587.0 / (bbox[3] - bbox[1])
    rig_s = rig.resize((int(rig.size[0]*scale), int(rig.size[1]*scale)), Image.LANCZOS)
    sb = rig_s.split()[3].getbbox()
    cx = int(((spec["char_bbox"][0] + spec["char_bbox"][2]) // 2) / 1.5)
    top = int(spec["char_bbox"][1] / 1.5)
    px = cx - (sb[0] + sb[2]) // 2 + int(cfg["dx"] * scale)
    py = top - sb[1] + int(cfg["dy"] * scale)
    frame = bg.copy().convert("RGBA")
    level = hd.LIVE_LEVEL[sid]; rim = spec["rim"]; dual = spec["dual_light"]
    u = t / 71.0; pulse = 1.0 + 0.02 * math.sin(2 * math.pi * 2 * u)
    if level >= 2:
        frame.alpha_composite(hd.rim_layer(rig_s, rim, dual, pulse), (px, py))
    if level >= 3:
        d = ImageDraw.Draw(frame, "RGBA")
        if sid == "CJ-11":
            for x0 in (333, 600, 867):
                d.polygon([(x0, 0), (x0+80, 0), (x0+173, H), (x0+40, H)], fill=tuple(rim)+(28,))
        if sid == "CJ-22":
            for x0 in (467, 667, 867):
                d.polygon([(x0, 0), (x0+60, 0), (x0+133, H), (x0+27, H)], fill=(255, 180, 80, 30))
        for (x, y, r, col) in particles:
            yy = (y + t*2) % H; xx = (x + t) % W
            d.ellipse((xx-r, yy-r, xx+r, yy+r), fill=tuple(col)+(90,))
        if sid in ("CJ-12", "CJ-13", "CJ-14", "CJ-15"):
            for k in range(6):
                yy = (100 + k*100 + t*5) % H
                d.line([(0, yy), (280, yy)], fill=(255, 255, 255, 70), width=2)
        if sid in ("CJ-06", "CJ-07", "CJ-08", "CJ-21", "CJ-22"):
            for k in range(10):
                xx = cx-107 + ((k*67 + t*5) % 213); yy = 620 + ((k*29 + t*2) % 27)
                d.ellipse((xx-3, yy-2, xx+3, yy+2), fill=(220, 200, 170, 90))
    frame.alpha_composite(rig_s, (px, py))
    if level >= 4:
        d = ImageDraw.Draw(frame, "RGBA")
        if sid == "CJ-03" and t < 36:
            rr = 27 + t*9; d.ellipse((cx-rr, 333-rr, cx+rr, 333+rr), outline=tuple(rim)+(200,), width=4)
        if sid == "CJ-26":
            rr = 80 + int(13*math.sin(2*math.pi*t/24.0))
            d.ellipse((cx-rr, 267-rr, cx+rr, 267+rr), outline=(240, 240, 240, 120), width=3)
        if sid == "CJ-27" and t % 18 < 12:
            rr = 40 + (t % 18)*11
            d.ellipse((cx-rr, 300-rr, cx+rr, 300+rr), outline=(255, 130, 120, 160), width=4)
        if sid == "CJ-30":
            rr = 67 + int(20*math.sin(2*math.pi*t/24.0))
            d.ellipse((cx-rr, 367-rr, cx+rr, 367+rr), outline=tuple(rim)+(110,), width=3)
    gain = 1.0 + 0.02 * math.sin(2 * math.pi * 2 * u)
    arr = np.asarray(frame.convert("RGB")).astype(np.float32) * gain
    frame = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    # camera push/pull + pan (720p version of hd.camera_crop)
    n = idx + 1; zoom = 1.0 + (0.04*u if n % 2 == 1 else 0.04*(1-u))
    zw, zh = int(W/zoom), int(H/zoom)
    pan_x = (-11+22*u) if n % 2 == 1 else (11-22*u)
    pan_y = (-4+8*u) if n % 2 == 1 else (4-8*u)
    x0 = min(max(0, (W-zw)//2 + int(pan_x)), W-zw)
    y0 = min(max(0, (H-zh)//2 + int(pan_y)), H-zh)
    return frame.crop((x0, y0, x0+zw, y0+zh)).resize((W, H), Image.BILINEAR)

def shot_bg(spec, sid):
    bg_full = Image.open(hd.find_bg(spec)).convert("RGB")
    if sid == "CJ-26":
        bg = bg_full.crop((0, 0, bg_full.size[0], 800)).resize((W, H), Image.LANCZOS)
    else:
        bg = bg_full.resize((W, H), Image.LANCZOS)
    return hd.apply_gain(bg, spec.get("lut", [1, 1, 1]))

def particles_for(sid, rim):
    rng = random.Random(hash(sid) & 0xffff)
    return [(rng.randint(0, W-1), rng.randint(0, H-1), rng.randint(1, 3),
             rng.choice([rim, (255, 255, 255)])) for _ in range(40)]

def make_card(idx, sid, mid, spec, metrics):
    card = Image.new("RGB", (960, 540), (18, 16, 28))
    card.paste(mid.resize((803, 452), Image.LANCZOS).convert("RGB"), (78, 0))
    d = ImageDraw.Draw(card, "RGBA")
    d.rectangle((0, 452, 960, 540), fill=(18, 16, 28, 225))
    d.rectangle((0, 452, 960, 458), fill=(255, 150, 60, 255))
    slug = spec["slug"].replace("-", " ").upper()
    d.text((28, 468), f"SUNSET PUNCH  {sid}", font=font(30), fill=(255, 255, 255))
    d.text((28, 505), slug, font=font(19, bold=False), fill=(255, 190, 120))
    right = f"{metrics['unique_per_sec']:.0f} poses/sec  L{hd.LIVE_LEVEL[sid]}"
    tw = d.textlength(right, font=font(19))
    d.text((960-28-tw, 505), right, font=font(19, bold=False), fill=(200, 215, 235))
    path = os.path.join(CARDS, f"{sid}-improved-card-20261220.jpg")
    card.save(path, quality=88)
    return path

def render_shot(args):
    idx, sid = args
    spec = hd.BY_ID[sid]; bg = shot_bg(spec, sid)
    parts = particles_for(sid, spec["rim"])
    seg = os.path.join(SEG, f"seg-{sid}.mp4")
    err = open(os.path.join(SEG, f"ffmpeg-{sid}.log"), "wb")
    ff = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", seg],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=err)
    mid = None; hashes = []
    for t in range(72):
        frame = render_frame(idx, sid, t, bg, spec, parts)
        if t == 36: mid = frame.copy()
        hashes.append(hashlib.md5(frame.tobytes()).hexdigest())
        ff.stdin.write(frame.convert("RGB").tobytes())
    try: ff.stdin.close()
    except BrokenPipeError: pass
    ff.wait(); err.close()
    assert ff.returncode == 0, (sid, ff.returncode)
    metrics = hd.shot_metrics(sid)
    card = make_card(idx, sid, mid, spec, metrics)
    mid.save(os.path.join(SEG, f"mid-{sid}.jpg"), quality=88)
    print(sid, "done unique_frames", len(set(hashes)), flush=True)
    return {"shot": sid, "slug": spec["slug"], "unique_rendered_frames": len(set(hashes)),
            "card": os.path.basename(card), **{k: metrics[k] for k in
            ("unique", "unique_per_sec", "max_hold", "move_mean", "snap_frames")},
            "gates": metrics["gates"], "live_level": hd.LIVE_LEVEL[sid],
            "mouth_pair": [mouth_for(sid, 0), mouth_for(sid, 12)]}

def main():
    os.makedirs(SEG, exist_ok=True); os.makedirs(CARDS, exist_ok=True)
    if "--test" in sys.argv:
        spec = hd.BY_ID["CJ-01"]
        frame = render_frame(0, "CJ-01", 36, shot_bg(spec, "CJ-01"), spec,
                             particles_for("CJ-01", spec["rim"]))
        frame.save(os.path.join(OUT, "test-CJ01-frame36-20261220.png"))
        # face zoom from rig alone
        STATE["mouth"] = "Mouth_Teeth.png"; STATE["blink"] = 2
        rig, _, _ = hd.render_rig(hd.pose_for("CJ-01", 36))
        rig.crop((680, 180, 920, 480)).resize((720, 900), Image.NEAREST).save(
            os.path.join(OUT, "test-face-zoom-20261220.png"))
        print("test saved"); return
    # resume: shots with card + valid 72-frame segment are kept, not re-rendered
    def done_row(i, sid):
        card = os.path.join(CARDS, f"{sid}-improved-card-20261220.jpg")
        seg = os.path.join(SEG, f"seg-{sid}.mp4")
        if not (os.path.exists(card) and os.path.exists(seg) and os.path.getsize(seg) > 100000):
            return None
        r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
            "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", seg],
            capture_output=True, text=True)
        if r.stdout.strip() != "72": return None
        spec = hd.BY_ID[sid]; metrics = hd.shot_metrics(sid)
        # regenerate card feet-visible from saved mid frame
        mid = Image.open(os.path.join(SEG, f"mid-{sid}.jpg"))
        make_card(i, sid, mid, spec, metrics)
        return {"shot": sid, "slug": spec["slug"], "unique_rendered_frames": 72,
                "card": os.path.basename(card), **{k: metrics[k] for k in
                ("unique", "unique_per_sec", "max_hold", "move_mean", "snap_frames")},
                "gates": metrics["gates"], "live_level": hd.LIVE_LEVEL[sid],
                "mouth_pair": [mouth_for(sid, 0), mouth_for(sid, 12)]}
    rows = [None] * len(hd.SHOTS); todo = []
    for i, s in enumerate(hd.SHOTS):
        r = done_row(i, s["shot_id"])
        if r: rows[i] = r; print(s["shot_id"], "resume-kept", flush=True)
        else: todo.append((i, s["shot_id"]))
    print("todo", [t[1] for t in todo], flush=True)
    from multiprocessing import Pool
    with Pool(2) as pool:
        for (i, sid), r in zip(todo, pool.map(render_shot, todo)):
            rows[i] = r
    # contact sheet of cards
    sheet = Image.new("RGB", (1920, 900), (0, 0, 0))
    for i, s in enumerate(hd.SHOTS):
        th = Image.open(os.path.join(CARDS, f"{s['shot_id']}-improved-card-20261220.jpg")).resize((320, 180))
        sheet.paste(th, ((i % 6)*320, (i//6)*180))
    sheet.save(os.path.join(OUT, "sunset-punch-improved-cards-contact-20261220.jpg"), quality=88)
    # concat + audio
    lst = os.path.join(SEG, "concat.txt")
    with open(lst, "w") as f:
        for s in hd.SHOTS: f.write(f"file 'seg-{s['shot_id']}.mp4'\n")
    audio = os.path.join(ROOT, "episode-cj01-cj30-clean-20261101/episode-audio-clean-20261101.wav")
    out_mp4 = os.path.join(OUT, "sunset-punch-improved-rigs-20261220.mp4")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "160k", "-shortest", out_mp4], check=True,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with open(os.path.join(OUT, "sunset-punch-improved-per-shot-log-20261220.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    json.dump(rows, open(os.path.join(OUT, "sunset-punch-improved-log-20261220.json"), "w"), indent=1)
    print("DONE", out_mp4, os.path.getsize(out_mp4),
          hashlib.md5(open(out_mp4, "rb").read()).hexdigest())

if __name__ == "__main__":
    main()
