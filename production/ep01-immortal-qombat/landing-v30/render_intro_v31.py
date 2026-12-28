"""Cape Ep1 V31 intro preview (cutscene before V30 fight) — Muse Fringe Dec 27 2026.
Cape LEFT / Pantera RIGHT facing each other; Pantera mesh-facing fix
(swapLR + no yaw, WH analyzeRig route); Cape = approved frontfix-capecloth
GLB (V18-V22 model); smooth vertex-color presentation (V18-V22 look,
glTF UV origin correct); cape cloth integrated; temple plate, no golden
circle; HUD Cape left / Pantera right; ending King chain grapple, Pantera wins.
No burned production labels."""
import json, os, sys, subprocess, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
V30 = os.path.expanduser('~/workspace/cape-ep1-v30-dec28'); sys.path.insert(0, V30)
from wh_anim_applier import *
from render_smooth import render_smooth, skinned_parts, cape_cloth_parts, BG
from cape_cloth import CapeCloth, body_capsules, fast_patch
fast_patch()
PAN = os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb') # V22 perfect warpfix sha 4ed2503f
CAPE = os.path.expanduser('~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
WH = os.path.expanduser('~/workspace/wh-lane1-dec26/repo/game/assets/anim/t7')
V23 = os.path.expanduser('~/workspace/cape-ep1-v23-dec27')
skel = load_skeleton(V30 + '/king_skeleton.json')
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
 **{n: lars[n] for n in ('amla_lp_DVD','amla_rp_DVD','amla_rk_mawasi_seed_DVD','kola_9rack_DVD','amla_6rp_DVD','layt_elbowfookcmb1_DVD','amla_body_force_DVD','nala_jrot2kiri_DVD','amla_step_mid_DVD','amla_back_sasi_mid_DVD')},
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


# V31 intro preview: immersed 3D, NO HUD until final face-off where bars pop.
# Cape searching -> sees Pantera -> fan/strong-guy talk -> Pantera growls
# (subtitles) -> threat push-in -> HUD pop. Throat-slice/thumbs-down gesture
# clip is owed (not in held King pack); preview uses stance + push-in, honest.
import math
os.makedirs(V30 + '/intro_frames', exist_ok=True)
out = 0; t0 = time.time()
def emit2(center, cam, dist, subtitle=None, show_hud=False):
    global out
    cloth.step(body_capsules(cape, pan), dt=1/30, substeps=3); cloth.apply_to_bones()
    img = render_smooth([skinned_parts(cape, skip_meshes=(1,)), cape_cloth_parts(cape, 1), skinned_parts(pan)],
                        center, cam, W=1280, H=720, dist=dist)
    arr = np.array(img).astype(int); bg = np.all(np.abs(arr - BG.astype(int)) < 14, axis=2)
    parr = np.array(plate); arr[bg] = parr[bg]
    img = Image.fromarray(arr.astype('uint8'))
    if subtitle:
        dr = ImageDraw.Draw(img, 'RGBA')
        try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
        except Exception: font = ImageFont.load_default()
        tw = dr.textlength(subtitle, font=font)
        dr.rectangle([640-tw/2-18, 636, 640+tw/2+18, 692], fill=(0,0,0,170))
        dr.text((640-tw/2, 648), subtitle, fill=(255,255,255), font=font)
    if show_hud: img = hud(img, 100, 100, 60)
    img.save(f'{V30}/intro_frames/{out:04d}.jpg', quality=90); out += 1
    if out % 60 == 0: print(out, round(time.time()-t0,1), flush=True)

solo(cape, CLIPS['lars_stance'], 0, (0,-0.78), False, CAPE_CFG)
solo(pan, stance, 0, (0,0.78), True, PANTERA_CFG); cloth.reset()
for _ in range(40): cloth.step(body_capsules(cape, pan), dt=1/30, substeps=3)
# 1 searching: Cape alone in frame (Pantera off-frame), tracking pan + push-in, side profile
for f in range(60):
    k=f/59; cz=-1.25+0.47*k
    solo(cape, CLIPS['lars_stance'], f*2 % 60, (0,cz), False, CAPE_CFG)
    solo(pan, stance, f % 60, (0,4.5), True, PANTERA_CFG)
    emit2([0,0.9,cz*0.75], [-1,0.18,0.12], 3.05-0.35*k,
          "Pantera... I came all this way. I know you're here." if f>=20 else None)
# 2 reveal: Pantera standing across temple, zoom out to two-shot
for f in range(45):
    k=f/44
    solo(cape, CLIPS['lars_stance'], f*2 % 60, (0,-0.78), False, CAPE_CFG)
    solo(pan, stance, f*2 % 60, (0,0.78), True, PANTERA_CFG)
    emit2([0,0.9,-0.3+0.3*k], [-1,0.2,0.1], 2.8+0.55*k,
          "There you are. I've watched you fight \u2014 now I stand across from you." if f>=10 else None)
# 3 Cape close: fan + strong guy (side profile, proven cloth angle)
for f in range(45):
    k=f/44
    solo(cape, CLIPS['lars_stance'], f*2 % 60, (0,-0.78), False, CAPE_CFG)
    solo(pan, stance, f*2 % 60, (0,0.78), True, PANTERA_CFG)
    emit2([0,1.0,-0.52], [-1,0.12,0.22], 2.25-0.3*k,
          "I'm not here to run. I'm strong too \u2014 show me everything you've got.")
# 4-6 Pantera growls + threat push-in
for sub, n, d0, d1 in [("(Never seen you before.)",45,2.25,2.0),
                        ("(You're strong yourself.)",30,2.0,1.9),
                        ("(Time for you to go down.)",45,1.9,1.65)]:
    for f in range(n):
        k=f/max(n-1,1)
        solo(cape, CLIPS['lars_stance'], f*2 % 60, (0,-0.78), False, CAPE_CFG)
        solo(pan, stance, f*2 % 60, (0,0.78), True, PANTERA_CFG)
        emit2([0,1.05,0.52], [-1,0.15,-0.08], d0+(d1-d0)*k, sub)
# 7 face-off, HUD pops, fight about to start
for f in range(30):
    k=f/29
    solo(cape, CLIPS['lars_stance'], f*2 % 60, (0,-0.78), False, CAPE_CFG)
    solo(pan, stance, f*2 % 60, (0,0.78), True, PANTERA_CFG)
    emit2([0,0.85,0], [-1,0.16,0.10], 3.6-0.25*k, None, show_hud=(f>=8))
print('intro frames', out, round(time.time()-t0,1))
subprocess.run(['ffmpeg','-y','-framerate','30','-i',V30+'/intro_frames/%04d.jpg','-c:v','libx264',
                '-pix_fmt','yuv420p','-movflags','+faststart',V30+'/intro-v31-preview.mp4'],
               check=True, capture_output=True)
idx=[int(out*q) for q in (0.08,0.28,0.45,0.62,0.80,0.97)]
sheet=Image.new('RGB',(640*3,360*2))
for i,fi in enumerate(idx):
    sheet.paste(Image.open(f'{V30}/intro_frames/{fi:04d}.jpg').resize((640,360)),((i%3)*640,(i//3)*360))
sheet.save(V30+'/proof-intro-v31.jpg',quality=92)
print('done intro', out)
