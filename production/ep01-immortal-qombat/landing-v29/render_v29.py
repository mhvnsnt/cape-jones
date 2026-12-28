"""Cape Ep1 V29 full fight — Muse Fringe Dec 27 2026.
Cape LEFT / Pantera RIGHT facing each other; Pantera mesh-facing fix
(swapLR + no yaw, WH analyzeRig route); Cape = approved frontfix-capecloth
GLB (V18-V22 model); smooth vertex-color presentation (V18-V22 look,
glTF UV origin correct); cape cloth integrated; temple plate, no golden
circle; HUD Cape left / Pantera right; ending King chain grapple, Pantera wins.
No burned production labels."""
import json, os, sys, subprocess, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
V29 = os.path.expanduser('~/workspace/cape-ep1-v29-dec28'); sys.path.insert(0, V29)
from wh_anim_applier import *
from render_smooth import render_smooth, skinned_parts, cape_cloth_parts, BG
from cape_cloth import CapeCloth, body_capsules, fast_patch
fast_patch()
PAN = os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb') # V22 perfect warpfix sha 4ed2503f
CAPE = os.path.expanduser('~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
WH = os.path.expanduser('~/workspace/wh-lane1-dec26/repo/game/assets/anim/t7')
V23 = os.path.expanduser('~/workspace/cape-ep1-v23-dec27')
skel = load_skeleton(V29 + '/king_skeleton.json')
pan, cape = Rig(PAN), Rig(CAPE)
moves = json.load(open(WH + '/king/moves.pack.json')); king = moves.get('clips') or moves
stance = json.load(open(WH + '/king/stance.json'))
hit = json.load(open(os.path.expanduser('~/workspace/cape-fight-v2-dec19/tekken2d/src/hit_clips.01.json')))
hit = hit.get('clips', hit)
graph = {}
for shard in range(12):
    p = f'{WH}/king/graph-clips/clips.{shard:02d}.json'
    if not os.path.exists(p): break
    d = json.load(open(p))['clips']
    for n in ('common_257', 'rotsm_2'):
        if n in d: graph[n] = d[n]
    if len(graph) == 2: break
lars_moves=json.load(open(WH+'/lars/moves.pack.json')); lars=lars_moves.get('clips') or lars_moves
lars_stance=json.load(open(WH+'/lars/stance.json'))
CLIPS = {'stance': stance, 'lars_stance': lars_stance,
 **{n: king[n] for n in ('kgkb_s3_lp00','ygkg_lprp_DVD','ygkg_lprplp_DVD','ygvt_lk00_DVD','sukg_dhook_DVD','Gkg_elbowR_DVD','sukg_chop_DVD','kgss_bomaknee_DVD','mokg_flwrk_DVD','kgss_66lp_DVD')},
 **{n: lars[n] for n in ('amla_lp_DVD','amla_rp_DVD','amla_rk_mawasi_seed_DVD','kola_9rack_DVD','amla_6rp_DVD','layt_elbowfookcmb1_DVD','amla_body_force_DVD','nala_jrot2kiri_DVD')},
 **hit, **graph}
for n, c in CLIPS.items(): print(n, len(c['root_t']))
plate = Image.open(os.path.expanduser('~/workspace/cape-ep1-v25-dec27/temple-plate-v24.jpg')).convert('RGB').resize((1280, 720))
cloth = CapeCloth(cape)

def solo(rig, clip, f, anchor, flip, cfg):
    scale = rig.hips_rest_y / float(skel.get('root_rest_y', 1.15))
    w, G, p = t7_pair_world(skel, clip, f, clip['root_t'][0], scale, anchor=anchor)
    if flip:
        w = {k: np.array([2 * anchor[0] - v[0], v[1], 2 * anchor[1] - v[2]]) for k, v in w.items()}
        G = {k: qmul(YAW180, v) for k, v in G.items()}
    cfg_pose(rig, G, w, cfg)
    return w
def pair(a, b, f):
    ca = json.load(open(f'{V23}/rotsm_{a}.json')); cb = json.load(open(f'{V23}/rotsm_{b}.json'))
    scale = pan.hips_rest_y / float(skel.get('root_rest_y', 1.15))
    wA, GA, _ = t7_pair_world(skel, ca, f, cb['root_t'][0], scale)
    wB, GB, _ = t7_pair_world(skel, cb, f, cb['root_t'][0], scale)
    cfg_pose(pan, GA, wA, PANTERA_CFG); cfg_pose(cape, GB, wB, CAPE_CFG)
    return (wA['Hips'] + wB['Hips']) / 2

def hud(img, hp_cape, hp_pan, timer):
    dr = ImageDraw.Draw(img)
    try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    except Exception: font = ImageFont.load_default()
    try: font_s = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 19)
    except Exception: font_s = font
    # Cape left bar (green, drains toward center), Pantera right bar (red)
    dr.rectangle([28, 24, 548, 52], fill=(20, 20, 24), outline=(230, 230, 230), width=2)
    dr.rectangle([732, 24, 1252, 52], fill=(20, 20, 24), outline=(230, 230, 230), width=2)
    w = int(516 * max(hp_cape, 0) / 100); dr.rectangle([30 + 516 - w, 26, 546, 50], fill=(46, 204, 84))
    w = int(516 * max(hp_pan, 0) / 100); dr.rectangle([734, 26, 734 + w, 50], fill=(224, 49, 49))
    dr.rectangle([596, 18, 684, 66], fill=(12, 12, 16), outline=(230, 230, 230), width=2)
    t = str(max(timer, 0)); tw = dr.textlength(t, font=font)
    dr.text((640 - tw / 2, 26), t, fill=(255, 255, 255), font=font)
    dr.text((30, 56), 'CAPE JONES', fill=(255, 255, 255), font=font_s)
    tw = dr.textlength('PANTERA', font=font_s); dr.text((1250 - tw, 56), 'PANTERA', fill=(255, 255, 255), font=font_s)
    dr.text((560,86),'3 HITS' if hp_pan<90 else '',fill=(255,220,80),font=font)
    return img

# timeline: (kind, cape_clip, pan_clip, frames60, hp_cape_end, hp_pan_end)
# fight anchors: Cape z=-0.78 LEFT, Pantera z=+0.78 RIGHT, camera -X
# (kind, cape, pan, frames60, hp_c, hp_p, cam, dist, impact60, fx, push)
# defender holds stance until impact, then matching reaction; fx hit/block/whiff/counter/launch
SEG = [
    ('fight','lars_stance','stance',60,100,100,[-1,0.16,0.10],3.35,999,'none',0),
    ('fight','amla_lp_DVD','common_396',45,100,97,[-1,0.10,0.28],2.9,18,'hit',0.06),
    ('fight','amla_rp_DVD','common_750',40,100,88,[-0.92,0.28,-0.25],2.75,16,'hit',0.10),
    ('fight','lars_stance','stance',30,100,88,[-1,0.16,0.10],3.2,999,'none',0),
    ('fight','common_753','ygkg_lprplp_DVD',55,80,88,[-1,0.08,0.35],2.8,22,'hit',0.12),
    ('fight','amla_rk_mawasi_seed_DVD','common_748',59,80,84,[-0.85,-0.05,0.45],2.7,28,'block',0.08),
    ('fight','common_751','Gkg_elbowR_DVD',50,62,84,[-1,0.35,-0.35],2.65,20,'counter',0.14),
    ('fight','kola_9rack_DVD','common_752',65,62,70,[-0.9,0.12,0.55],2.6,30,'hit',0.12),
    ('fight','common_754','sukg_chop_DVD',50,48,70,[-1,0.22,-0.45],2.7,24,'hit',0.10),
    ('fight','layt_elbowfookcmb1_DVD','common_396',54,48,66,[-0.95,0.05,0.2],2.75,26,'block',0.07),
    ('fight','common_755','kgss_bomaknee_DVD',55,34,66,[-1,0.4,0.3],2.6,24,'hit',0.16),
    ('fight','common_324','mokg_flwrk_DVD',61,34,66,[-1,0.16,0.10],3.1,34,'launch',0.18),
    ('fight','common_324','stance',40,34,66,[-1,0.25,0.15],3.0,999,'none',0),
    ('fight','common_257','stance',25,34,66,[-1,0.16,0.10],3.2,999,'none',0),
    ('fight','lars_stance','stance',40,34,66,[-1,0.16,0.10],3.2,999,'none',0),
]
GRAPPLE = [(741, 742, 64, 28), (743, 744, 165, 20), (745, 746, 130, 13),
           (747, 748, 190, 7), (749, 750, 96, 3), (751, 752, 96, 0)]
os.makedirs(V29 + '/frames', exist_ok=True)
out = 0; t0 = time.time(); proof_idx = []
total60 = sum(s[3] for s in SEG) + sum(g[2] for g in GRAPPLE) + 60
def emit(center, cam, dist, hp_c, hp_p, fx=None, fx_age=99):
    global out
    cloth.step(body_capsules(cape, pan), dt=1 / 30, substeps=3)
    cloth.apply_to_bones()
    img = render_smooth([skinned_parts(cape, skip_meshes=(1,)), cape_cloth_parts(cape, 1), skinned_parts(pan)],
                        center, cam, W=1280, H=720, dist=dist)
    arr = np.array(img).astype(int); bg = np.all(np.abs(arr - BG.astype(int)) < 14, axis=2)
    parr = np.array(plate); arr[bg] = parr[bg]
    img = Image.fromarray(arr.astype('uint8'))
    timer = 60 - int(out * 2 / total60 * 18)
    if fx and 0 <= fx_age < 4:
        dr = ImageDraw.Draw(img, 'RGBA'); cx, cy = 640, 330
        col = {'hit':(255,210,60),'block':(90,200,255),'counter':(255,90,60),'launch':(255,160,40)}.get(fx,(255,255,255))
        r = 26 + fx_age * 22
        for a in range(0, 360, 30):
            import math; x2 = cx + r * 1.7 * math.cos(math.radians(a)); y2 = cy + r * math.sin(math.radians(a))
            dr.line([cx, cy, x2, y2], fill=col + (230 - fx_age * 50,), width=5)
        dr.ellipse([cx-r//2, cy-r//2, cx+r//2, cy+r//2], outline=col + (255 - fx_age * 55,), width=6)
    img = hud(img, hp_c, hp_p, timer)
    img.save(f'{V29}/frames/{out:04d}.jpg', quality=90)
    out += 1
    if out % 60 == 0: print(out, 't', round(time.time() - t0, 1), flush=True)

# cloth settle on opening stance
solo(cape, stance, 0, (0, -0.78), False, CAPE_CFG); solo(pan, stance, 0, (0, 0.78), True, PANTERA_CFG)
cloth.reset()
for _ in range(30): cloth.step(body_capsules(cape, pan), dt=1 / 30, substeps=3)
hp_c0, hp_p0 = 100, 100
for kind, cc, pc, n, hp_c1, hp_p1, cam, dist, impact, fx, push in SEG:
    for f in range(0, n, 2):
        # attacker clip as-is; defender stance until impact then reaction clip from 0
        cape_attacking = cc not in ('lars_stance',) and not cc.startswith('common_')
        if f < impact:
            cclip, cf = (cc, f) if cape_attacking else ('lars_stance', f % 60)
            pclip, pf = (pc, f) if not cape_attacking else ('stance', f % 60)
            if cc == 'lars_stance': cclip, cf = cc, f
            if pc == 'stance': pclip, pf = pc, f
        else:
            cclip, cf = cc, (f if cape_attacking else f - impact)
            pclip, pf = pc, (f - impact if cape_attacking else f)
        push_k = max(0.0, min(1.0, (f - impact) / 12.0)) if impact < 900 else 0
        cz = -0.78 - (push * push_k if not cape_attacking else 0)
        pz = 0.78 + (push * push_k if cape_attacking else 0)
        solo(cape, CLIPS[cclip], min(cf, len(CLIPS[cclip]['root_t']) - 1), (0, cz), False, CAPE_CFG)
        solo(pan, CLIPS[pclip], min(pf, len(CLIPS[pclip]['root_t']) - 1), (0, pz), True, PANTERA_CFG)
        k = f / max(n - 1, 1)
        fx_age = (f - impact) // 2 if impact < 900 else 99
        emit([0,0.85,0], cam, dist, hp_c0+(hp_c1-hp_c0)*k, hp_p0+(hp_p1-hp_p0)*k,
             fx=fx if fx != 'none' else None, fx_age=fx_age)
        if f == impact:  # hitstop: freeze 2 frames on contact
            for _ in range(2):
                emit([0,0.85,0], cam, dist, hp_c0+(hp_c1-hp_c0)*k, hp_p0+(hp_p1-hp_p0)*k,
                     fx=fx if fx != 'none' else None, fx_age=1)
    hp_c0, hp_p0 = hp_c1, hp_p1
# grapple: cloth reset at cut, settle
c = pair(741, 742, 0); cloth.reset()
for _ in range(20): cloth.step(body_capsules(cape, pan), dt=1 / 30, substeps=3)
smooth = None
for a, b, n, hp_c1 in GRAPPLE:
    for f in range(0, n, 2):
        c = pair(a, b, f); c[1] = 0.85
        smooth = c if smooth is None else smooth * 0.75 + c * 0.25
        k = f / max(n - 1, 1)
        emit(smooth, [-1,0.20+0.18*k,0.14+0.35*k], 3.05-0.35*k, hp_c0+(hp_c1-hp_c0)*k, hp_p0)
    hp_c0 = hp_c1
# ending hold: Pantera stance wins, Cape down
for f in range(0, 60, 2):
    solo(cape, CLIPS['common_324'], min(30 + f, 49), (0, -0.85), False, CAPE_CFG)
    solo(pan, stance, f % 60, (0, 0.72), True, PANTERA_CFG)
    emit([0, 0.85, 0], [-1, 0.16, 0.10], 3.35, 0, hp_p0)
print('frames', out, 'cloth', cloth.metrics(), 'total t', round(time.time() - t0, 1))
subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', V29 + '/frames/%04d.jpg', '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', V29 + '/ep01-v29-full-fight-temple.mp4'],
               check=True, capture_output=True)
# proof sheet 8 tiles across the fight
idx = [int(out * q) for q in (0.03, 0.14, 0.26, 0.38, 0.50, 0.64, 0.80, 0.97)]
sheet = Image.new('RGB', (640 * 4, 360 * 2))
for i, fi in enumerate(idx):
    sheet.paste(Image.open(f'{V29}/frames/{fi:04d}.jpg').resize((640, 360)), ((i % 4) * 640, (i // 4) * 360))
sheet.save(V29 + '/proof-v29.jpg', quality=92)
json.dump({'frames': out, 'seconds': out / 30, 'cloth': cloth.metrics(), 'proof_frames': idx},
          open(V29 + '/metrics-v29.json', 'w'), indent=1)
print('done', out)
