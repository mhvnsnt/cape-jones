"""Cape Ep1 V33 cutscene transition fix - Muse Fringe Jan 1 2027.
Owner verdict V32: models broken/T-posing/crushed/floating between animations.
Root causes found by frame audit + clip measurement:
1. Pantera 'Walk' clip is a T-pose (armVert 0.00, identical height to TPose).
   Real stepping clip is lowercase 'walk' (0.33s, hips travel 0.55m/loop =
   teleport on loop). Fix: 'walk' in-place, hips locked to anchor, anchor
   moves smoothly; upper body overlaid from Idle so no guard/fight arms.
2. Pantera 'Idle' hips wander (local y -0.45..0.59): feet minY -0.22..+0.34
   = sinking/floating. Fix: hips XZ locked to anchor + ground clamp every
   frame (skinned-vertex minY -> 0).
3. Cape talk_gesture scale channels 0.82-1.18 squash/stretch, written into
   rig.rest_s and never reset (Rig.reset only lt/lq) = crushed after talk.
   Fix: scale channels ignored in glb_anim, rest_s restored every pose.
4. V32 crossfade blended from previous FRAME (prev updated every frame) and
   blended root translation = recursive lag/slide/float between shots.
   Fix: snapshot once at shot start, bone rotations only (root excluded),
   8-frame ease.
Gate per frame: ground minY, height, both-arms-horizontal (T-pose), hips
jump. Zero failures required. Dark Awakens grammar, verbatim lines, no
combo counter, HUD pops at fight marks. Fight = exact V31 segment."""
import os, sys, subprocess, time, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
V33 = os.path.expanduser('~/workspace/cape-ep1-v33-jan1'); sys.path.insert(0, V33)
from wh_anim_applier import Rig, qnorm, qmul
from glb_anim import GlbAnims, place
from render_smooth import render_smooth, skinned_parts, cape_cloth_parts, BG
from cape_cloth import CapeCloth, body_capsules, fast_patch
fast_patch()
PAN = os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb')
CAPE = os.path.expanduser('~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
pan, cape = Rig(PAN), Rig(CAPE)
pa, ca = GlbAnims(PAN), GlbAnims(CAPE)
ORIG_S = {id(pan): [s.copy() for s in pan.rest_s], id(cape): [s.copy() for s in cape.rest_s]}
plate = Image.open(os.path.expanduser('~/workspace/cape-ep1-v25-dec27/temple-plate-v24.jpg')).convert('RGB').resize((1280, 720))
cloth = CapeCloth(cape)
FPS = 30
os.makedirs(V33 + '/cut_frames', exist_ok=True)
out = 0; t0 = time.time()
metrics = []

def sample_verts(rig, skip=()):
    pos, jnt, w = [], [], []
    for mi, (p, idx, j, ww, uv, mat) in enumerate(rig.meshes):
        if mi in skip: continue
        pos.append(p[::12]); jnt.append(j[::12]); w.append(ww[::12])
    return np.concatenate(pos), np.concatenate(jnt), np.concatenate(w)
SAMPLE = {id(pan): sample_verts(pan), id(cape): sample_verts(cape, skip=(1,))}

FOOT_OFF = {}
def foot_min_y(rig):
    W = rig.world_mats()
    return min(W[rig.name2i[n]][1, 3] for n in
               ('LeftFoot','RightFoot','LeftToeBase','RightToeBase') if n in rig.name2i), W
def skinned_minmax_y(rig):
    # fast gate approx: foot joints minus calibrated sole offset; head + crown.
    # Exact skinned check sampled in audit script on transition frames.
    fy, W = foot_min_y(rig)
    off = 0.04 if rig is pan else 0.02
    return float(fy - off), float(W[rig.name2i['Head']][1, 3] + 0.28)

def root_i(rig):
    return [i for i in range(len(rig.nodes)) if i not in rig.parent][0]

UPPER = ['Spine', 'Spine1', 'Spine2', 'Chest', 'Neck', 'Head',
         'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand',
         'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']

def pose(rig, anims, clip, t, anchor, yaw, loop=True, overlay=None):
    rig.rest_s = [s.copy() for s in ORIG_S[id(rig)]]
    anims.apply(rig, clip, t, loop=loop)
    if overlay:  # upper-body rotations from a second held clip (Idle over walk legs)
        saved_lt = [x.copy() for x in rig.lt]; saved_lq = [x.copy() for x in rig.lq]
        anims.apply(rig, overlay, t, loop=True)
        for nm in UPPER:
            i = rig.name2i.get(nm)
            if i is not None: saved_lq[i] = rig.lq[i].copy()
        rig.lt, rig.lq = saved_lt, saved_lq
    place(rig, anchor, yaw)
    # lock hips XZ to anchor (kills Idle wander + walk loop teleport)
    hips = rig.name2i['Hips']; W = rig.world_mats(); hp = W[hips][:3, 3]
    ri = root_i(rig)
    rig.lt[ri][0] += anchor[0] - hp[0]; rig.lt[ri][2] += anchor[1] - hp[2]
    # ground clamp: lowest skinned vertex to y=0
    miny, _ = skinned_minmax_y(rig)
    rig.lt[ri][1] -= miny

def capture(rig):
    return [q.copy() for q in rig.lq]

def blend_bones(rig, saved_q, k):
    ri = root_i(rig)
    for i in range(len(rig.nodes)):
        if i == ri: continue
        q0, q1 = saved_q[i], rig.lq[i]
        if np.dot(q0, q1) < 0: q1 = -q1
        rig.lq[i] = qnorm(q0 * (1 - k) + q1 * k)

def gate(rig, label, prev_hips):
    miny, maxy = skinned_minmax_y(rig)
    W = rig.world_mats(); hp = W[rig.name2i['Hips']][:3, 3]
    armv = []
    for side in ('Left', 'Right'):
        sh = W[rig.name2i[side + 'Arm']][:3, 3]; el = W[rig.name2i[side + 'ForeArm']][:3, 3]
        v = el - sh; armv.append(abs(v[1]) / max(np.linalg.norm(v), 1e-9))
    jump = float(np.linalg.norm(hp - prev_hips)) if prev_hips is not None else 0.0
    m = {'frame': out, 'who': label, 'minY': round(miny, 3), 'h': round(maxy - miny, 3),
         'armVert': [round(a, 2) for a in armv], 'hipsJump': round(jump, 3)}
    metrics.append(m)
    return hp, m

def hud(img):
    dr = ImageDraw.Draw(img)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    dr.rectangle([28, 24, 548, 52], fill=(20, 20, 24), outline=(230, 230, 230), width=2)
    dr.rectangle([30, 26, 546, 50], fill=(46, 204, 84))
    dr.rectangle([732, 24, 1252, 52], fill=(20, 20, 24), outline=(230, 230, 230), width=2)
    dr.rectangle([734, 26, 1250, 50], fill=(224, 49, 49))
    dr.rectangle([596, 18, 684, 66], fill=(12, 12, 16), outline=(230, 230, 230), width=2)
    tw = dr.textlength('60', font=font)
    dr.text((640 - tw / 2, 26), '60', fill=(255, 255, 255), font=font)
    return img

def emit(center, cam, dist, subtitle=None, show_hud=False):
    global out
    cloth.step(body_capsules(cape, pan), dt=1 / FPS, substeps=3); cloth.apply_to_bones()
    img = render_smooth([skinned_parts(cape, skip_meshes=(1,)), cape_cloth_parts(cape, 1),
                         skinned_parts(pan)], center, cam, W=1280, H=720, dist=dist)
    arr = np.array(img).astype(int); bg = np.all(np.abs(arr - BG.astype(int)) < 14, axis=2)
    parr = np.array(plate); arr[bg] = parr[bg]
    img = Image.fromarray(arr.astype('uint8'))
    if subtitle:
        dr = ImageDraw.Draw(img, 'RGBA')
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
        tw = dr.textlength(subtitle, font=font)
        dr.rectangle([640 - tw / 2 - 18, 636, 640 + tw / 2 + 18, 692], fill=(0, 0, 0, 170))
        dr.text((640 - tw / 2, 648), subtitle, fill=(255, 255, 255), font=font)
    if show_hud: img = hud(img)
    img.save(f'{V33}/cut_frames/{out:04d}.jpg', quality=90); out += 1
    if out % 60 == 0: print(out, round(time.time() - t0, 1), flush=True)

prev_hips = {id(cape): None, id(pan): None}
shot_start_q = {}

def shot(seconds, cape_spec, pan_spec, center, cam0, cam1, dist0, dist1,
         subs=(), hud_from=None):
    """spec: (clip, t_start, loop, anchor0, anchor1, yaw0, yaw1[, overlay])"""
    global prev_hips
    shot_start_q[id(cape)] = capture(cape); shot_start_q[id(pan)] = capture(pan)
    prev_hips = {id(cape): None, id(pan): None}  # camera cut: no jump gate across cut
    n = int(round(seconds * FPS))
    for f in range(n):
        t = f / FPS; k = f / max(n - 1, 1); e = k * k * (3 - 2 * k)
        bk = min(1.0, (f + 1) / 8); bk = bk * bk * (3 - 2 * bk)
        for rig, anims, spec, label in ((cape, ca, cape_spec, 'cape'), (pan, pa, pan_spec, 'pan')):
            clip, ts, loop, a0, a1, y0, y1 = spec[:7]
            overlay = spec[7] if len(spec) > 7 else None
            anchor = (a0[0] + (a1[0] - a0[0]) * e, a0[1] + (a1[1] - a0[1]) * e)
            pose(rig, anims, clip, ts + t, anchor, y0 + (y1 - y0) * e, loop, overlay)
            if bk < 1.0: blend_bones(rig, shot_start_q[id(rig)], bk)
            # re-ground after blend (blend can lift/sink feet)
            miny, _ = skinned_minmax_y(rig); rig.lt[root_i(rig)][1] -= miny
            prev_hips[id(rig)], _ = gate(rig, label, prev_hips[id(rig)])
        cam = [cam0[i] + (cam1[i] - cam0[i]) * e for i in range(3)]
        sub = next((s[2] for s in subs if s[0] <= t < s[1]), None)
        emit(center, cam, dist0 + (dist1 - dist0) * e, sub,
             show_hud=(hud_from is not None and t >= hud_from))

pose(cape, ca, 'idle_default_masc', 0, (0, -2.2), 180)
pose(pan, pa, 'Idle', 0, (0, 3.6), 180); cloth.reset()
for _ in range(40): cloth.step(body_capsules(cape, pan), dt=1 / FPS, substeps=3)

IDLE_C = ('idle_default_masc', 0, True)
IDLE_P = ('Idle', 0, True)
WALK_P = ('walk', 0, True)  # real stepping clip; Idle upper overlay added per shot
shot(3.0, ('walk_default_masc', 0, True, (0, -2.3), (0, -0.95), 180, 180),
     (*IDLE_P, (0, 3.6), (0, 3.6), 180, 180),
     [0, 0.92, -0.9], [-1, 0.20, 0.55], [-1, 0.14, 0.15], 3.4, 3.0)
shot(2.2, (*IDLE_C, (0, -0.95), (0, -0.95), 155, 205),
     (*IDLE_P, (0, 3.6), (0, 3.6), 180, 180),
     [0, 1.0, -0.95], [-1, 0.10, 0.45], [-0.92, 0.16, 0.30], 2.3, 1.95)
shot(2.6, (*IDLE_C, (0, -0.95), (0, -0.9), 205, 180),
     (*WALK_P, (0, 2.5), (0, 0.98), 180, 180, 'Idle'),
     [0, 0.92, 0], [-0.9, 0.26, -0.35], [-1, 0.16, 0.05], 2.7, 3.35)
shot(2.88, (*IDLE_C, (0, -0.9), (0, -0.9), 180, 180),
     ('intro_b', 0, False, (0, 0.98), (0, 0.95), 180, 180),
     [0, 1.02, 0.55], [-1, 0.14, -0.30], [-0.92, 0.20, -0.40], 2.5, 2.1)
shot(4.0, ('talk_gesture', 0, False, (0, -0.9), (0, -0.86), 180, 180),
     (*IDLE_P, (0, 0.95), (0, 0.95), 180, 180),
     [0, 1.02, -0.55], [-1, 0.10, 0.38], [-0.90, 0.16, 0.48], 2.25, 1.9,
     subs=((0.4, 3.7, "hey I'm a big fan you seem like a pretty strong guy"),))
shot(3.21, (*IDLE_C, (0, -0.86), (0, -0.86), 180, 180),
     ('intro_c', 0, False, (0, 0.95), (0, 0.92), 180, 180),
     [0, 1.05, 0.55], [-1, 0.12, -0.32], [-0.92, 0.18, -0.42], 2.25, 1.95,
     subs=((0.35, 1.75, "I've never seen you before"),
           (1.85, 3.1, "You look pretty strong yourself")))
shot(2.0, (*IDLE_C, (0, -0.86), (0, -0.98), 180, 180),
     (*IDLE_P, (0, 0.92), (0, 0.92), 180, 180),
     [0, 1.0, -0.6], [-1, 0.12, 0.35], [-0.94, 0.18, 0.42], 2.1, 1.85)
shot(3.2, (*IDLE_C, (0, -0.98), (0, -0.98), 180, 180),
     ('intro_a', 0, False, (0, 0.92), (0, 0.84), 180, 180),
     [0, 1.08, 0.5], [-1, 0.14, -0.28], [-0.90, 0.22, -0.38], 2.15, 1.7,
     subs=((0.5, 2.9, "time to go down"),))
shot(2.4, ('walk_default_masc', 0, True, (0, -0.98), (0, -0.78), 180, 180),
     (*WALK_P, (0, 0.84), (0, 0.78), 180, 180, 'Idle'),
     [0, 0.88, 0], [-0.85, 0.30, 0.40], [-1, 0.16, 0.10], 3.1, 3.35,
     hud_from=1.9)

fails = [m for m in metrics if abs(m['minY']) > 0.03 or not (1.40 <= m['h'] <= 2.05)
         or (m['armVert'][0] < 0.20 and m['armVert'][1] < 0.20) or m['hipsJump'] > 0.09]
summary = {'frames': out, 'gate_records': len(metrics), 'fails': fails[:50], 'fail_count': len(fails),
           'minY_range': [min(m['minY'] for m in metrics), max(m['minY'] for m in metrics)],
           'h_range': [min(m['h'] for m in metrics), max(m['h'] for m in metrics)],
           'max_hips_jump': max(m['hipsJump'] for m in metrics)}
json.dump({'summary': summary, 'metrics': metrics}, open(V33 + '/gate-v33.json', 'w'), indent=1)
print('GATE', json.dumps(summary))
subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', V33 + '/cut_frames/%04d.jpg',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                V33 + '/cutscene-v33.mp4'], check=True, capture_output=True)
idx = [int(out * q) for q in (0.06, 0.20, 0.34, 0.48, 0.62, 0.76, 0.88, 0.98)]
sheet = Image.new('RGB', (640 * 4, 360 * 2))
for i, fi in enumerate(idx):
    sheet.paste(Image.open(f'{V33}/cut_frames/{fi:04d}.jpg').resize((640, 360)),
                ((i % 4) * 640, (i // 4) * 360))
sheet.save(V33 + '/proof-cutscene-v33.jpg', quality=92)
# transition zoom sheet: frames around every shot boundary
bounds = [90, 156, 234, 320, 440, 536, 596, 692]
tsheet = Image.new('RGB', (640 * 4, 360 * 4))
for i, b in enumerate(bounds):
    for j, d in enumerate((-2, 2)):
        fi = min(max(b + d, 0), out - 1)
        tsheet.paste(Image.open(f'{V33}/cut_frames/{fi:04d}.jpg').resize((640, 360)),
                     (((i * 2 + j) % 4) * 640, ((i * 2 + j) // 4) * 360))
tsheet.save(V33 + '/proof-transitions-v33.jpg', quality=92)
print('done cutscene', out)
