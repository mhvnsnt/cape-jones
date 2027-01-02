"""Cape Ep1 V34 cutscene - Muse Fringe Jan 1 2027.
LOCK perfect walk/idle exact, never modify walk; transitions around
locked walk only. Root causes: Pantera GLB 'Idle' broken (feet
-0.10..+0.47, hips 0.77..1.33, bend sign opposite King clips) swapped
out for held King 'neutral' idle exact. V33 hips-lock/clamp/overlay
crushed root motion into limbs = backward knees/elbows. V34 clips play
EXACT authored; placement only (anchor+yaw+root-drift compensation).
Walk facing=velocity: Pantera travel -X entrance, Cape toe +Z.
Gate every frame knee/elbow flexion sign+limits, ground, height, jump.
Dark Awakens, verbatim only, no combo, HUD pop. Arena temple_v34."""
import os, sys, subprocess, time, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
V34 = os.path.expanduser('~/workspace/cape-ep1-v40-jan2'); sys.path.insert(0, V34)
from wh_anim_applier import Rig, qnorm
from glb_anim import GlbAnims, place
from render_smooth import skinned_parts, cape_cloth_parts
from render_v36 import render_v36, shadow_disc
from temple_v34 import parts as arena_parts
from collision_v35 import CollisionState, solve as collision_solve, ground_height, two_bone_ik
from cape_cloth import CapeCloth, body_capsules, fast_patch
fast_patch()
PAN = os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb')
CAPE = os.path.expanduser('~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
pan, cape = Rig(PAN), Rig(CAPE); pa, ca = GlbAnims(PAN), GlbAnims(CAPE)
ARENA = arena_parts(); cloth = CapeCloth(cape); FPS = 30
os.makedirs(V34 + '/cut_frames', exist_ok=True)
out = 0; t0 = time.time(); metrics = []
def root_i(rig): return [i for i in range(len(rig.nodes)) if i not in rig.parent][0]
_offset = {}
def pose(rig, anims, clip, t, anchor, yaw, loop=True):
    key = (id(rig), clip, yaw)
    if key not in _offset:
        anims.apply(rig, clip, 0, loop=False); place(rig, (0, 0), yaw)
        hp = rig.world_mats()[rig.name2i['Hips']][:3, 3]; _offset[key] = (hp[0], hp[2])
    anims.apply(rig, clip, t, loop=loop); place(rig, anchor, yaw)
    hp = rig.world_mats()[rig.name2i['Hips']][:3, 3]
    rig.lt[root_i(rig)][0] += anchor[0] + _offset[key][0] - hp[0]
    rig.lt[root_i(rig)][2] += anchor[1] + _offset[key][1] - hp[2]
def capture(rig): return [q.copy() for q in rig.lq]
def blend_bones(rig, saved_q, k):
    ri = root_i(rig)
    for i in range(len(rig.nodes)):
        if i == ri: continue
        q0, q1 = saved_q[i], rig.lq[i]
        if np.dot(q0, q1) < 0: q1 = -q1
        rig.lq[i] = qnorm(q0*(1-k) + q1*k)
SIGN = {'pan': {'knee': 1, 'elbow': -1}, 'cape': {'knee': -1, 'elbow': 1}}
def gate(rig, label, prev_hips):
    W = rig.world_mats(); P = lambda n: W[rig.name2i[n]][:3, 3]
    lat = P('RightUpLeg') - P('LeftUpLeg'); lat /= max(np.linalg.norm(lat), 1e-9)
    joints = {}
    for S in ('Left', 'Right'):
        for kind, a, b, c in (('knee', S+'UpLeg', S+'Leg', S+'Foot'),
                              ('elbow', S+'Arm', S+'ForeArm', S+'Hand')):
            u = P(b)-P(a); u /= max(np.linalg.norm(u), 1e-9)
            v = P(c)-P(b); v /= max(np.linalg.norm(v), 1e-9)
            ang = math.degrees(math.acos(np.clip(u @ v, -1, 1)))
            sign = float(np.cross(u, v) @ lat)
            joints[S+kind] = {'ang': round(ang, 1), 'sign': round(sign, 3),
                'backward': bool(ang > 12 and sign*SIGN[label][kind] < -0.08)}
    footy = min(P(n)[1] for n in ('LeftFoot', 'RightFoot')); hp = P('Hips')
    # V38 visual facing = -Head local Z (calibrated yaw sweep: frontal
    # chest/face at yaw270 facing -X; V37 yaw313/223 was ~43deg off)
    fwd = -W[rig.name2i['Head']][:3, 2].copy(); fwd[1] = 0
    fwd /= max(np.linalg.norm(fwd), 1e-9)
    m = {'frame': out, 'who': label, 'fwd': [round(float(fwd[0]), 4), round(float(fwd[2]), 4)],
         'dot_down_stairs_negX': round(float(-fwd[0]), 4),
         'dot_to_cape_negZ': round(float(-fwd[2]), 4),
         'footY': round(float(footy), 3),
         'h': round(float(P('Head')[1] + 0.28 - max(footy-0.12, 0)), 3),
         'hipsJump': round(float(np.linalg.norm(hp-prev_hips)) if prev_hips is not None else 0.0, 3),
         'joints': joints, 'backward_count': sum(j['backward'] for j in joints.values())}
    metrics.append(m); return hp, m
def hud(img):
    dr = ImageDraw.Draw(img)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
    dr.rectangle([28, 24, 548, 52], fill=(20, 20, 24), outline=(230, 230, 230), width=2)
    dr.rectangle([30, 26, 546, 50], fill=(46, 204, 84))
    dr.rectangle([732, 24, 1252, 52], fill=(20, 20, 24), outline=(230, 230, 230), width=2)
    dr.rectangle([734, 26, 1250, 50], fill=(224, 49, 49))
    dr.rectangle([596, 18, 684, 66], fill=(12, 12, 16), outline=(230, 230, 230), width=2)
    tw = dr.textlength('60', font=font); dr.text((640-tw/2, 26), '60', fill=(255, 255, 255), font=font)
    return img
ANCH = {}
def emit(center, cam, dist, subtitle=None, show_hud=False):
    global out
    cloth.step(body_capsules(cape, pan), dt=1/FPS, substeps=3); cloth.apply_to_bones()
    if os.environ.get('PARITY') and out % int(os.environ.get('PMOD','2')) != int(os.environ['PARITY']):
        out += 1; return
    if not (150 <= out < 300 or 746 <= out < 824):
        out += 1; return
    if os.path.exists(f'{V34}/cut_frames/{out:04d}.jpg'):
        out += 1; return
    img = render_v36(ARENA + [shadow_disc(*ANCH['cape'], y=ground_height(*ANCH['cape'])+0.012), shadow_disc(*ANCH['pan'], y=ground_height(*ANCH['pan'])+0.012),
        skinned_parts(cape, skip_meshes=(1,)), cape_cloth_parts(cape, 1), skinned_parts(pan)],
        center, cam, W=1280, H=720, dist=dist)
    if subtitle:
        dr = ImageDraw.Draw(img, 'RGBA')
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
        tw = dr.textlength(subtitle, font=font)
        dr.rectangle([640-tw/2-18, 636, 640+tw/2+18, 692], fill=(0, 0, 0, 170))
        dr.text((640-tw/2, 648), subtitle, fill=(255, 255, 255), font=font)
    if show_hud: img = hud(img)
    img.save(f'{V34}/cut_frames/{out:04d}.jpg', quality=90); out += 1
    if out % 60 == 0: print(out, round(time.time()-t0, 1), flush=True)
prev_hips = {id(cape): None, id(pan): None}; shot_start_q = {}
coll_state = {id(cape): CollisionState(), id(pan): CollisionState()}; coll_rows = []
def shot(seconds, cape_spec, pan_spec, center, cam0, cam1, dist0, dist1, subs=(), hud_from=None):
    global prev_hips
    shot_start_q[id(cape)] = capture(cape); shot_start_q[id(pan)] = capture(pan)
    prev_hips = {id(cape): None, id(pan): None}
    n = int(round(seconds*FPS))
    for f in range(n):
        t = f/FPS; k = f/max(n-1, 1); e = k*k*(3-2*k)
        bk = min(1.0, (f+1)/8); bk = bk*bk*(3-2*bk)
        for rig, anims, spec, label in ((cape, ca, cape_spec, 'cape'), (pan, pa, pan_spec, 'pan')):
            clip, ts, loop, a0, a1, yaw = spec
            if isinstance(yaw, tuple): yaw = yaw[0]+(yaw[1]-yaw[0])*e
            kk = k if 'walk' in clip else e
            anchor = (a0[0]+(a1[0]-a0[0])*kk, a0[1]+(a1[1]-a0[1])*kk)
            ANCH[label] = anchor
            pose(rig, anims, clip, ts+t, anchor, yaw, loop)
            if bk < 1.0: blend_bones(rig, shot_start_q[id(rig)], bk)
            ci = collision_solve(rig, anchor, coll_state[id(rig)])
            coll_rows.append({'frame': out, 'who': label, **ci})
            prev_hips[id(rig)], _ = gate(rig, label, prev_hips[id(rig)])
        cam = [cam0[i]+(cam1[i]-cam0[i])*e for i in range(3)]
        sub = next((s[2] for s in subs if s[0] <= t < s[1]), None)
        emit(center, cam, dist0+(dist1-dist0)*e, sub, show_hud=(hud_from is not None and t >= hud_from))

# V39 movement: held King 'walk' is ONE forward step (0.333s, hips
# +0.552m), not a cycle. Looping at full rate = rush/KBD look.
# Play as actual steps: slowed, step-to-step crossfade, planted
# foot XZ locked via IK, yaw changes only during swing step.
def pose_blend(rig, anims, clipA, tA, clipB, tB, k, anchor, yaw):
    pose(rig, anims, clipA, tA, anchor, yaw, loop=False)
    qa=[q.copy() for q in rig.lq]; ta=[x.copy() for x in rig.lt]
    pose(rig, anims, clipB, tB, anchor, yaw, loop=False)
    if k<=0:
        rig.lq=qa; rig.lt=ta; return
    for i in range(len(rig.nodes)):
        q0,q1=qa[i],rig.lq[i]
        if np.dot(q0,q1)<0: q1=-q1
        rig.lq[i]=qnorm(q0*(1-k)+q1*k)
        rig.lt[i]=ta[i]*(1-k)+rig.lt[i]*k

# V40 natural walk: approved walk_default_masc cycle (0.933s, arms
# swing at sides, legs alternate) retargeted by world-delta per bone
# onto Pantera. NOT King walk front-step, NOT neutral fighting pose.
from wh_anim_applier import qmul as _qmul, qinv as _qinv
_src=Rig(CAPE); _src.reset(); _SW=_src.world_mats()
_srest={n:_src.wrot_q(_src.name2i[n],_SW) for n in _src.name2i}
pan.reset(); _PW=pan.world_mats()
_prest={n:pan.wrot_q(pan.name2i[n],_PW) for n in pan.name2i}
_WBONES=['Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase']
def pose_natural(clip,t,anchor,yaw):
    ca.apply(_src,clip,t,loop=True); W=_src.world_mats(); pan.reset()
    # Pantera UNIQUE walk: heavier/wider than source cycle, arms
    # down low swing (0.5x), legs longer stride (1.12x), hips sway
    # + shoulder counter-roll, slower cadence handled by caller.
    import math as _m
    ph=2*_m.pi*(t/0.933)
    for n in _WBONES:
        if n in _src.name2i and n in pan.name2i:
            delta=_qmul(_src.wrot_q(_src.name2i[n],W),_qinv(_srest[n]))
            f=1.0 if ('Arm' in n or 'Hand' in n or 'Shoulder' in n) else (1.12 if ('Leg' in n or 'Foot' in n) else 0.85)
            if delta[3]<0: delta=-delta
            dq=qnorm(np.array([0,0,0,1.0])*(1-f)+delta*f)
            extra=np.array([0,0,0,1.0])
            if n=='Hips': extra=qnorm([0,0,_m.sin(ph)*0.045,1])
            if n in ('Spine2','LeftShoulder','RightShoulder'): extra=qnorm([0,0,-_m.sin(ph)*0.035,1])
            if n=='LeftUpLeg': extra=qnorm([0,0,0.05,1])
            if n=='RightUpLeg': extra=qnorm([0,0,-0.05,1])
            pan.set_world_rot(pan.name2i[n],_qmul(extra,_qmul(dq,_prest[n])))
    place(pan,anchor,yaw)
    hp=pan.world_mats()[pan.name2i['Hips']][:3,3]
    pan.lt[root_i(pan)][0]+=anchor[0]-hp[0]; pan.lt[root_i(pan)][2]+=anchor[1]-hp[2]
def blend_capture(qa,ta,k):
    for i in range(len(pan.nodes)):
        q0,q1=qa[i],pan.lq[i]
        if np.dot(q0,q1)<0: q1=-q1
        pan.lq[i]=qnorm(q0*(1-k)+q1*k); pan.lt[i]=ta[i]*(1-k)+pan.lt[i]*k
def pose_mix_neutral_walk(t,phase,anchor,yaw,k):
    # k=0 neutral standing/fighting, k=1 natural walk
    pose(pan,pa,'neutral',t,anchor,yaw,loop=False)
    qa=[q.copy() for q in pan.lq]; ta=[x.copy() for x in pan.lt]
    pose_natural('walk_default_masc',phase,anchor,yaw)
    if k<1: blend_capture(qa,ta,k)
plant_lock={}
def lock_planted(rig, label):
    W=rig.world_mats(); P=lambda n:W[rig.name2i[n]][:3,3].copy()
    lf,rf=P('LeftFoot'),P('RightFoot')
    side='Left' if lf[1]<=rf[1] else 'Right'
    foot=lf if side=='Left' else rf
    key=(label,side)
    if key not in plant_lock or plant_lock[key][1]!=side:
        # new plant when lower foot changes or lock stale
        if key not in plant_lock:
            plant_lock[key]=(foot.copy(),side)
    # release locks for other foot
    for k in list(plant_lock):
        if k[0]==label and k[1]!=side: del plant_lock[k]
    tgt=plant_lock[key][0].copy(); tgt[1]=foot[1]
    # only lock XZ if drift small (plant), else replant
    if np.linalg.norm(tgt[[0,2]]-foot[[0,2]])>0.22:
        plant_lock[key]=(foot.copy(),side); tgt=foot.copy()
    two_bone_ik(rig,side,tgt)
    return side
def move_shot(seconds, cape_spec, pan_fn, center, cam0, cam1, dist0, dist1, hud_from=None):
    global prev_hips
    shot_start_q[id(cape)]=capture(cape); shot_start_q[id(pan)]=capture(pan)
    prev_hips={id(cape):None,id(pan):None}; plant_lock.clear()
    n=int(round(seconds*FPS))
    for f in range(n):
        t=f/FPS; k=f/max(n-1,1); e=k*k*(3-2*k)
        bk=min(1.0,(f+1)/10); bk=bk*bk*(3-2*bk)
        clip,ts,loop,a0,a1,yaw=cape_spec
        anchor=(a0[0]+(a1[0]-a0[0])*e,a0[1]+(a1[1]-a0[1])*e); ANCH['cape']=anchor
        pose(cape,ca,clip,ts+t,anchor,yaw,loop)
        if bk<1: blend_bones(cape,shot_start_q[id(cape)],bk)
        ci=collision_solve(cape,anchor,coll_state[id(cape)]); coll_rows.append({'frame':out,'who':'cape',**ci})
        prev_hips[id(cape)],_=gate(cape,'cape',prev_hips[id(cape)])
        anchor2=pan_fn(t,k)
        ANCH['pan']=anchor2
        side=lock_planted(pan,'pan')
        ci=collision_solve(pan,anchor2,coll_state[id(pan)])
        # V39 ground planted sole exact (collision root follow used
        # highest foot tread = hovering on stairs)
        W=pan.world_mats(); foot=W[pan.name2i[side+'Foot']][:3,3]; toe=W[pan.name2i[side+'ToeBase']][:3,3]
        sole=min(foot[1]-0.148,toe[1]-0.055); gnd=ground_height(foot[0],foot[2])
        clear=sole-gnd
        if abs(clear)<0.35: pan.lt[root_i(pan)][1]-=max(-0.04,min(0.04,clear))
        ci['planted_clearance_before']=round(float(clear),3)
        coll_rows.append({'frame':out,'who':'pan','planted':side,**ci})
        prev_hips[id(pan)],_=gate(pan,'pan',prev_hips[id(pan)])
        cam=[cam0[i]+(cam1[i]-cam0[i])*e for i in range(3)]
        emit(center,cam,dist0+(dist1-dist0)*e,show_hud=(hud_from is not None and t>=hud_from))
pose(cape, ca, 'idle_default_masc', 0, (0, -2.2), 180)
pose(pan, pa, 'neutral', 0, (2.3, 0.95), 270); cloth.reset()
for _ in range(40): cloth.step(body_capsules(cape, pan), dt=1/FPS, substeps=3)
IDLE_C = ('idle_default_masc', 0, True); IDLE_P = ('neutral', 0, True); WALK_P = ('walk', 0, True)
shot(3.0, ('walk_default_masc', 0, True, (0, -2.3), (0, -0.95), 180),
     (*IDLE_P, (2.3, 0.95), (2.3, 0.95), 270), [0, 0.92, -0.9], [-1, 0.20, 0.55], [-1, 0.14, 0.15], 3.4, 3.0)
shot(2.2, (*IDLE_C, (0, -0.95), (0, -0.95), 155),
     (*IDLE_P, (2.3, 0.95), (2.3, 0.95), 270), [0, 1.0, -0.95], [-1, 0.10, 0.45], [-0.92, 0.16, 0.30], 2.3, 1.95)
# descent: fighting pose neutral blends into walk steps, 3.6s,
# anchor ease-in-out (avg 0.64m/s), clip phase from distance/stride
def pan_descent(t,k):
    e=k*k*(3-2*k); anchor=(2.3-2.3*e,0.95)
    blend=min(1.0,t/0.7); blend=blend*blend*(3-2*blend)
    pose_mix_neutral_walk(t,t*0.85,anchor,270,blend)
    return anchor
move_shot(2.8, (*IDLE_C, (0, -0.95), (0, -0.9), 180), pan_descent,
     [0.4, 0.92, 0], [-0.9, 0.26, -0.35], [-1, 0.16, 0.05], 3.2, 3.35)
# stepped turn: two actual walk steps, yaw 270->225->180 during
# swing, planted foot locked, blend walk->neutral at end
def pan_turn(t,k):
    anchor=(0.0,0.95-0.03*k)
    def inc(x):
        x=min(max(x,0.0),1.0); return x*x*(3-2*x)
    yaw=270-90*inc(k)
    end=inc((k-0.75)/0.25) if k>0.75 else 0.0
    pose_mix_neutral_walk(t,(2.8+t)*0.85,anchor,yaw,1.0-end)
    return anchor
move_shot(1.8, (*IDLE_C, (0, -0.9), (0, -0.9), 180), pan_turn,
     [0, 0.92, 0], [-1, 0.16, 0.05], [-0.95, 0.14, -0.2], 3.35, 2.9)
shot(2.88, (*IDLE_C, (0, -0.9), (0, -0.9), 180),
     ('intro_b', 0, False, (0, 0.95), (0, 0.95), 180), [0, 1.02, 0.55], [-1, 0.14, -0.30], [-0.92, 0.20, -0.40], 2.5, 2.1)
shot(4.0, ('talk_gesture', 0, False, (0, -0.9), (0, -0.86), 180),
     (*IDLE_P, (0, 0.95), (0, 0.95), 180), [0, 1.02, -0.55], [-1, 0.10, 0.38], [-0.90, 0.16, 0.48], 2.25, 1.9,
     subs=((0.4, 3.7, "hey I'm a big fan you seem like a pretty strong guy"),))
shot(3.21, (*IDLE_C, (0, -0.86), (0, -0.86), 180),
     ('intro_c', 0, False, (0, 0.95), (0, 0.92), 180), [0, 1.05, 0.55], [-1, 0.12, -0.32], [-0.92, 0.18, -0.42], 2.25, 1.95,
     subs=((0.35, 1.75, "I've never seen you before"), (1.85, 3.1, "You look pretty strong yourself")))
shot(2.0, (*IDLE_C, (0, -0.86), (0, -0.98), 180),
     (*IDLE_P, (0, 0.92), (0, 0.92), 180), [0, 1.0, -0.6], [-1, 0.12, 0.35], [-0.94, 0.18, 0.42], 2.1, 1.85)
shot(3.2, (*IDLE_C, (0, -0.98), (0, -0.98), 180),
     ('intro_a', 0, False, (0, 0.92), (0, 0.92), 180), [0, 1.08, 0.5], [-1, 0.14, -0.28], [-0.90, 0.22, -0.38], 2.15, 1.7,
     subs=((0.5, 2.9, "time to go down"),))
def pan_marks(t,k):
    e=k*k*(3-2*k); anchor=(0.55*e,0.92-0.14*e)
    def inc(x):
        x=min(max(x,0.0),1.0); return x*x*(3-2*x)
    yaw=180+90*inc(k*1.4); blend=inc(t/0.7)
    pose_mix_neutral_walk(t,t*0.85,anchor,yaw,blend)
    return anchor
move_shot(2.4, ('walk_default_masc', 0, True, (0, -0.98), (0, -0.78), 180), pan_marks,
     [0, 0.88, 0], [-0.85, 0.30, 0.40], [-1, 0.16, 0.10], 3.1, 3.35, hud_from=1.9)
fails = [m for m in metrics if m['backward_count'] > 0 or m['hipsJump'] > 0.09 or not (1.35 <= m['h'] <= 2.1)]
summary = {'frames': out, 'gate_records': len(metrics), 'fail_count': len(fails),
    'backward_frames': sum(1 for m in metrics if m['backward_count']),
    'footY_range': [min(m['footY'] for m in metrics), max(m['footY'] for m in metrics)],
    'h_range': [min(m['h'] for m in metrics), max(m['h'] for m in metrics)],
    'max_hips_jump': max(m['hipsJump'] for m in metrics),
    'max_knee_ang': max(j['ang'] for m in metrics for k, j in m['joints'].items() if 'knee' in k),
    'max_elbow_ang': max(j['ang'] for m in metrics for k, j in m['joints'].items() if 'elbow' in k)}
summary['collision_max_sole_penetration'] = max(r['max_penetration'] for r in coll_rows)
summary['collision_frames_pen_over_2cm'] = sum(1 for r in coll_rows if r['max_penetration'] > 0.02)
json.dump({'summary': summary, 'fails': fails[:40], 'metrics': metrics, 'collision': coll_rows}, open(V34+'/gate-v40-cutscene.json', 'w'), indent=1)
print('GATE', json.dumps(summary))
import os as _os
if _os.environ.get('FINAL'):
    subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', V34+'/cut_frames/%04d.jpg', '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', V34+'/cutscene-v40.mp4'], check=True, capture_output=True)
    idx = [int(out*q) for q in (0.06, 0.20, 0.34, 0.48, 0.62, 0.76, 0.88, 0.98)]
    sheet = Image.new('RGB', (640*4, 360*2))
    for i, fi in enumerate(idx):
        sheet.paste(Image.open(f'{V34}/cut_frames/{fi:04d}.jpg').resize((640, 360)), ((i%4)*640, (i//4)*360))
    sheet.save(V34+'/proof-cutscene-v40.jpg', quality=92)
    print('done cutscene', out)
