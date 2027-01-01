"""Cape Ep1 V32 cutscene - Muse Fringe Jan 1 2027.
Tekken 8 The Dark Awakens grammar: movie cutscene between fights.
Establish -> enter/search -> reveal -> shot/reverse-shot talk ->
reaction beat -> threat hold -> walk to marks -> HUD pop -> fight.
NO fight animations in cutscene: only GLB-native interaction clips
(Cape walk_default_masc/idle_default_masc/talk_gesture, Pantera
Walk/Idle/intro_a/intro_b/intro_c). No jab/chop/elbow/step clips.
Subtitles owner verbatim only. No combo counter anywhere."""
import os, sys, subprocess, time, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
V32 = os.path.expanduser('~/workspace/cape-ep1-v32-jan1'); sys.path.insert(0, V32)
from wh_anim_applier import Rig, qnorm, qmul
from glb_anim import GlbAnims, place
from render_smooth import render_smooth, skinned_parts, cape_cloth_parts, BG
from cape_cloth import CapeCloth, body_capsules, fast_patch
fast_patch()
PAN = os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb')
CAPE = os.path.expanduser('~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
pan, cape = Rig(PAN), Rig(CAPE)
pa, ca = GlbAnims(PAN), GlbAnims(CAPE)
plate = Image.open(os.path.expanduser('~/workspace/cape-ep1-v25-dec27/temple-plate-v24.jpg')).convert('RGB').resize((1280, 720))
cloth = CapeCloth(cape)
FPS = 30
os.makedirs(V32 + '/cut_frames', exist_ok=True)
out = 0; t0 = time.time()
prev = {}  # rig id -> (lt list, lq list) last pose for crossfade

def capture(rig):
    return ([t.copy() for t in rig.lt], [q.copy() for q in rig.lq])

def blend_from(rig, saved, k):
    lt, lq = saved
    for i in range(len(rig.nodes)):
        rig.lt[i] = lt[i] * (1-k) + rig.lt[i] * k
        q0, q1 = lq[i], rig.lq[i]
        if np.dot(q0, q1) < 0: q1 = -q1
        rig.lq[i] = qnorm(q0 * (1-k) + q1 * k)

def hud(img):
    dr = ImageDraw.Draw(img)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    dr.rectangle([28, 24, 548, 52], fill=(20, 20, 24), outline=(230, 230, 230), width=2)
    dr.rectangle([30, 26, 546, 50], fill=(46, 204, 84))
    dr.rectangle([732, 24, 1252, 52], fill=(20, 20, 24), outline=(230, 230, 230), width=2)
    dr.rectangle([734, 26, 1250, 50], fill=(224, 49, 49))
    dr.rectangle([596, 18, 684, 66], fill=(12, 12, 16), outline=(230, 230, 230), width=2)
    tw = dr.textlength('60', font=font)
    dr.text((640 - tw/2, 26), '60', fill=(255, 255, 255), font=font)
    return img

def emit(center, cam, dist, subtitle=None, show_hud=False):
    global out
    cloth.step(body_capsules(cape, pan), dt=1/FPS, substeps=3); cloth.apply_to_bones()
    img = render_smooth([skinned_parts(cape, skip_meshes=(1,)), cape_cloth_parts(cape, 1),
                         skinned_parts(pan)], center, cam, W=1280, H=720, dist=dist)
    arr = np.array(img).astype(int); bg = np.all(np.abs(arr - BG.astype(int)) < 14, axis=2)
    parr = np.array(plate); arr[bg] = parr[bg]
    img = Image.fromarray(arr.astype('uint8'))
    if subtitle:
        dr = ImageDraw.Draw(img, 'RGBA')
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
        tw = dr.textlength(subtitle, font=font)
        dr.rectangle([640-tw/2-18, 636, 640+tw/2+18, 692], fill=(0, 0, 0, 170))
        dr.text((640-tw/2, 648), subtitle, fill=(255, 255, 255), font=font)
    if show_hud: img = hud(img)
    img.save(f'{V32}/cut_frames/{out:04d}.jpg', quality=90); out += 1
    if out % 60 == 0: print(out, round(time.time()-t0, 1), flush=True)

def pose(rig, anims, clip, t, anchor, yaw, loop=True, blend_k=1.0):
    saved = prev.get(id(rig))
    anims.apply(rig, clip, t, loop=loop)
    place(rig, anchor, yaw)
    if saved is not None and blend_k < 1.0:
        blend_from(rig, saved, blend_k)

def shot(seconds, cape_spec, pan_spec, center, cam0, cam1, dist0, dist1,
         subs=(), hud_from=None):
    """spec: (clip, t_start, loop, anchor0, anchor1, yaw0, yaw1)
    subs: ((t0, t1, text), ...) seconds within shot."""
    n = int(round(seconds * FPS))
    for f in range(n):
        t = f / FPS; k = f / max(n-1, 1); e = k*k*(3-2*k)
        bk = min(1.0, (f+1) / 9)  # 0.3s crossfade from previous shot pose
        for rig, anims, spec in ((cape, ca, cape_spec), (pan, pa, pan_spec)):
            clip, ts, loop, a0, a1, y0, y1 = spec
            anchor = (a0[0] + (a1[0]-a0[0])*e, a0[1] + (a1[1]-a0[1])*e)
            pose(rig, anims, clip, ts + t, anchor, y0 + (y1-y0)*e, loop, bk)
        cam = [cam0[i] + (cam1[i]-cam0[i])*e for i in range(3)]
        sub = next((s[2] for s in subs if s[0] <= t < s[1]), None)
        emit(center, cam, dist0 + (dist1-dist0)*e, sub,
             show_hud=(hud_from is not None and t >= hud_from))
        prev[id(cape)] = capture(cape); prev[id(pan)] = capture(pan)

# warm cloth in idle
ca.apply(cape, 'idle_default_masc', 0); place(cape, (0, -2.2), 180)
pa.apply(pan, 'Idle', 0); place(pan, (0, 3.6), 180); cloth.reset()
for _ in range(40): cloth.step(body_capsules(cape, pan), dt=1/FPS, substeps=3)

IDLE_C = ('idle_default_masc', 0, True)
IDLE_P = ('Idle', 0, True)
# 1 establish wide, Cape walks in searching (approved walk), camera tracks
shot(3.0, ('walk_default_masc', 0, True, (0, -2.3), (0, -0.95), 180, 180),
     (*IDLE_P, (0, 3.6), (0, 3.6), 180, 180),
     [0, 0.92, -0.9], [-1, 0.20, 0.55], [-1, 0.14, 0.15], 3.4, 3.0)
# 2 Cape stops, looks around (idle, slow body turn), push-in. Pantera offscreen.
shot(2.2, (*IDLE_C, (0, -0.95), (0, -0.95), 155, 205),
     (*IDLE_P, (0, 3.6), (0, 3.6), 180, 180),
     [0, 1.0, -0.95], [-1, 0.10, 0.45], [-0.92, 0.16, 0.30], 2.3, 1.95)
# 3 reveal: Pantera walks in opposite, Cape turns to face him, pull back
shot(2.6, (*IDLE_C, (0, -0.95), (0, -0.9), 205, 180),
     ('Walk', 0, True, (0, 2.5), (0, 0.98), 180, 180),
     [0, 0.92, 0], [-0.9, 0.26, -0.35], [-1, 0.16, 0.05], 2.7, 3.35)
# 4 Pantera intro arms-up reveal/roar, Cape watches, push-in
shot(2.88, (*IDLE_C, (0, -0.9), (0, -0.9), 180, 180),
     ('intro_b', 0, False, (0, 0.98), (0, 0.95), 180, 180),
     [0, 1.02, 0.55], [-1, 0.14, -0.30], [-0.92, 0.20, -0.40], 2.5, 2.1)
# 5 shot: Cape talks (talk gesture), Pantera listens idle. Verbatim line.
shot(4.0, ('talk_gesture', 0, False, (0, -0.9), (0, -0.86), 180, 180),
     (*IDLE_P, (0, 0.95), (0, 0.95), 180, 180),
     [0, 1.02, -0.55], [-1, 0.10, 0.38], [-0.90, 0.16, 0.48], 2.25, 1.9,
     subs=((0.4, 3.7, "hey I'm a big fan you seem like a pretty strong guy"),))
# 6 reverse shot: Pantera points/answers (intro_c), Cape listens. Verbatim.
shot(3.21, (*IDLE_C, (0, -0.86), (0, -0.86), 180, 180),
     ('intro_c', 0, False, (0, 0.95), (0, 0.92), 180, 180),
     [0, 1.05, 0.55], [-1, 0.12, -0.32], [-0.92, 0.18, -0.42], 2.25, 1.95,
     subs=((0.35, 1.75, "I've never seen you before"),
           (1.85, 3.1, "You look pretty strong yourself")))
# 7 reaction beat: Cape steps back a pace, idle, no line, slow push
shot(2.0, (*IDLE_C, (0, -0.86), (0, -0.98), 180, 180),
     (*IDLE_P, (0, 0.92), (0, 0.92), 180, 180),
     [0, 1.0, -0.6], [-1, 0.12, 0.35], [-0.94, 0.18, 0.42], 2.1, 1.85)
# 8 threat: Pantera steps in pointing (intro_a), hold, push-in. Verbatim.
# Throat-slice/thumbs-down clip NOT held; not faked with a fight chop.
shot(3.2, (*IDLE_C, (0, -0.98), (0, -0.98), 180, 180),
     ('intro_a', 0, False, (0, 0.92), (0, 0.84), 180, 180),
     [0, 1.08, 0.5], [-1, 0.14, -0.28], [-0.90, 0.22, -0.38], 2.15, 1.7,
     subs=((0.5, 2.9, "time to go down"),))
# 9 both walk to fight marks, camera pulls to fight framing, HUD pops
shot(2.4, ('walk_default_masc', 0, True, (0, -0.98), (0, -0.78), 180, 180),
     ('Walk', 0, True, (0, 0.84), (0, 0.78), 180, 180),
     [0, 0.88, 0], [-0.85, 0.30, 0.40], [-1, 0.16, 0.10], 3.1, 3.35,
     hud_from=1.9)
print('cutscene frames', out, round(time.time()-t0, 1))
subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', V32 + '/cut_frames/%04d.jpg',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                V32 + '/cutscene-v32.mp4'], check=True, capture_output=True)
idx = [int(out*q) for q in (0.06, 0.20, 0.34, 0.48, 0.62, 0.76, 0.88, 0.98)]
sheet = Image.new('RGB', (640*4, 360*2))
for i, fi in enumerate(idx):
    sheet.paste(Image.open(f'{V32}/cut_frames/{fi:04d}.jpg').resize((640, 360)),
                ((i % 4)*640, (i//4)*360))
sheet.save(V32 + '/proof-cutscene-v32.jpg', quality=92)
print('done cutscene', out)
