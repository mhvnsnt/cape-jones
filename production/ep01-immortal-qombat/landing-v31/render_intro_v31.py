"""Cape Ep1 V31 intro preview (cutscene before V31 fight) — Muse Fringe Dec 27 2026.
Cape LEFT / Pantera RIGHT facing each other; Pantera mesh-facing fix
(swapLR + no yaw, WH analyzeRig route); Cape = approved frontfix-capecloth
GLB (V18-V22 model); smooth vertex-color presentation (V18-V22 look,
glTF UV origin correct); cape cloth integrated; temple plate, no golden
circle; HUD Cape left / Pantera right; ending King chain grapple, Pantera wins.
No burned production labels."""
import json, os, sys, subprocess, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
V31 = os.path.expanduser('~/workspace/cape-ep1-v31-dec28'); sys.path.insert(0, V31)
from wh_anim_applier import *
from render_smooth import render_smooth, skinned_parts, cape_cloth_parts, BG
from cape_cloth import CapeCloth, body_capsules, fast_patch
fast_patch()
PAN = os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb') # V22 perfect warpfix sha 4ed2503f
CAPE = os.path.expanduser('~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
WH = os.path.expanduser('~/workspace/wh-lane1-dec26/repo/game/assets/anim/t7')
V23 = os.path.expanduser('~/workspace/cape-ep1-v23-dec27')
skel = load_skeleton(V31 + '/king_skeleton.json')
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
 **{n: king[n] for n in ('kgkb_s3_lp00','ygkg_lprp_DVD','ygkg_lprplp_DVD','ygvt_lk00_DVD','sukg_dhook_DVD','Gkg_elbowR_DVD','sukg_chop_DVD','kgss_bomaknee_DVD','mokg_flwrk_DVD','kgss_66lp_DVD','Mkg_hijiupA_DVD','ikkg_hijiup_kawada_DVD','kgss_s4_666wk')},
 **{n: lars[n] for n in ('amla_lp_DVD','amla_rp_DVD','amla_rk_mawasi_seed_DVD','kola_9rack_DVD','amla_6rp_DVD','layt_elbowfookcmb1_DVD','amla_body_force_DVD','nala_jrot2kiri_DVD','amla_step_mid_DVD','amla_back_sasi_mid_DVD','amla_lp_DVD','amla_step_mid_DVD')},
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
    return img


# V31 intro preview: immersed 3D, NO HUD until final face-off where bars pop.
# Cape searching -> sees Pantera -> fan/strong-guy talk -> Pantera growls
# (subtitles) -> threat push-in -> HUD pop. Throat-slice/thumbs-down gesture
# clip is owed (not in held King pack); preview uses stance + push-in, honest.
import math
os.makedirs(V31 + '/intro_frames', exist_ok=True)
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
    img.save(f'{V31}/intro_frames/{out:04d}.jpg', quality=90); out += 1
    if out % 60 == 0: print(out, round(time.time()-t0,1), flush=True)

solo(cape, CLIPS['lars_stance'], 0, (0,-0.78), False, CAPE_CFG)
solo(pan, stance, 0, (0,0.78), True, PANTERA_CFG); cloth.reset()
for _ in range(40): cloth.step(body_capsules(cape, pan), dt=1/30, substeps=3)
# ANIMATED CUTSCENE V31: movement/gestures/camera/dialogue timing.
# Source clips only (Lars/King held banks); throat-slice beat = King chop
# played slow across neck line then elbow-up hold (no T8 taunt clip held).
def seg(n, cape_clip, pan_clip, cz0, cz1, pz0, pz1, center, cam0, cam1, d0, d1, sub, hud_from=999, rate=2):
    for f in range(n):
        k=f/max(n-1,1); e=k*k*(3-2*k)
        solo(cape, CLIPS[cape_clip], (f*rate)%len(CLIPS[cape_clip]['root_t']), (0,cz0+(cz1-cz0)*e), False, CAPE_CFG)
        solo(pan, CLIPS[pan_clip], (f*rate)%len(CLIPS[pan_clip]['root_t']), (0,pz0+(pz1-pz0)*e), True, PANTERA_CFG)
        cam=[cam0[i]+(cam1[i]-cam0[i])*e for i in range(3)]
        c=[center[0],center[1],center[2]+((cz0+(cz1-cz0)*e)+(pz0+(pz1-pz0)*e))/2*center[3]] if len(center)>3 else center
        emit2(c, cam, d0+(d1-d0)*e, sub if (sub and f>=8) else None, show_hud=(f>=hud_from))
# 1 Cape walks in searching, tracking camera
seg(75,'amla_step_mid_DVD','stance',-1.45,-0.9,4.5,4.5,[0,0.9,-0.55],[-1,0.22,0.35],[-1,0.14,0.05],3.0,2.7,"")
# 2 Pantera strides in, reveal pull-back, Cape points
seg(60,'amla_lp_DVD','stance',-0.9,-0.82,1.9,0.85,[0,0.9,0],[-0.85,0.3,-0.3],[-1,0.16,0.1],2.5,3.35,"")
# 3 Cape fan gesture, OTS close push
seg(60,'amla_lp_DVD','stance',-0.82,-0.75,0.85,0.82,[0,1.0,-0.45],[-1,0.1,0.3],[-0.9,0.18,0.42],2.4,2.05,"hey I'm a big fan you seem like a pretty strong guy")
# 4 Pantera roar/chest gesture, close
seg(60,'lars_stance','ikkg_hijiup_kawada_DVD',-0.75,-0.72,0.82,0.75,[0,1.05,0.45],[-1,0.12,-0.25],[-0.92,0.22,-0.38],2.3,1.95,"I've never seen you before")
# 5 both step in, Cape answers
seg(50,'amla_step_mid_DVD','stance',-0.72,-0.68,0.75,0.72,[0,0.95,0],[-1,0.2,0.25],[-1,0.12,-0.15],2.9,2.6,"")
# 6 threat: slow chop across throat line, elbow-up thumbs-down hold, push-in
seg(45,'lars_stance','sukg_chop_DVD',-0.62,-0.62,0.65,0.62,[0,1.1,0.4],[-1,0.15,-0.1],[-0.95,0.25,-0.2],2.1,1.75,"You look pretty strong yourself",rate=1)
seg(40,'lars_stance','Mkg_hijiupA_DVD',-0.62,-0.68,0.62,0.7,[0,1.1,0.42],[-0.95,0.25,-0.2],[-1,0.18,0.05],1.75,2.2,"time to go down",rate=1)
# 7 announcer, orbit to fight framing, HUD pops, fight starts next cut
seg(60,'lars_stance','stance',-0.68,-0.78,0.7,0.78,[0,0.85,0],[-0.8,0.35,0.45],[-1,0.16,0.1],3.7,3.35,"",hud_from=38)
print('intro frames', out, round(time.time()-t0,1))
subprocess.run(['ffmpeg','-y','-framerate','30','-i',V31+'/intro_frames/%04d.jpg','-c:v','libx264',
                '-pix_fmt','yuv420p','-movflags','+faststart',V31+'/intro-v31-preview.mp4'],
               check=True, capture_output=True)
idx=[int(out*q) for q in (0.08,0.28,0.45,0.62,0.80,0.97)]
sheet=Image.new('RGB',(640*3,360*2))
for i,fi in enumerate(idx):
    sheet.paste(Image.open(f'{V31}/intro_frames/{fi:04d}.jpg').resize((640,360)),((i%3)*640,(i//3)*360))
sheet.save(V31+'/proof-intro-v31.jpg',quality=92)
print('done intro', out)
