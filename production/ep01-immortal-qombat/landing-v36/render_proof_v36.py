"""V35 proof: stair descent IK + fight near stairs collision.
Muse Fringe Jan 1 2027. Locked V34 models/clips/arena; collision_v35
layer only. Part A Pantera descends 4 treads to floor (locked walk).
Part B fight at stair base: Pantera King t3 dash/light/heavy/block,
Cape idle/talk, capsule vs riser/columns, foot IK planted.
Gate every frame sole penetration + backward joints."""
import os, sys, subprocess, math, json, time
import numpy as np
from PIL import Image
V = os.path.expanduser('~/workspace/cape-ep1-v36-jan1'); sys.path.insert(0, V)
from wh_anim_applier import Rig
from glb_anim import GlbAnims, place
from render_smooth import skinned_parts, cape_cloth_parts
from render_v36 import render_v36, shadow_disc
from temple_v34 import parts as arena_parts
from cape_cloth import CapeCloth, body_capsules, fast_patch
from collision_v35 import CollisionState, solve, ground_height, export_collision_json
fast_patch()
PAN = os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb')
CAPE = os.path.expanduser('~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
pan, cape = Rig(PAN), Rig(CAPE); pa, ca = GlbAnims(PAN), GlbAnims(CAPE)
ARENA = arena_parts(); cloth = CapeCloth(cape); FPS = 30
os.makedirs(V + '/proof_frames', exist_ok=True)
def root_i(rig): return [i for i in range(len(rig.nodes)) if i not in rig.parent][0]
_off = {}
def pose(rig, anims, clip, t, anchor, yaw, loop=True):
    key = (id(rig), clip, yaw)
    if key not in _off:
        anims.apply(rig, clip, 0, loop=False); place(rig, (0, 0), yaw)
        hp = rig.world_mats()[rig.name2i['Hips']][:3, 3]; _off[key] = (hp[0], hp[2])
    anims.apply(rig, clip, t, loop=loop); place(rig, anchor, yaw)
    hp = rig.world_mats()[rig.name2i['Hips']][:3, 3]
    rig.lt[root_i(rig)][0] += anchor[0] + _off[key][0] - hp[0]
    rig.lt[root_i(rig)][2] += anchor[1] + _off[key][1] - hp[2]
SIGN = {'pan': {'knee': 1, 'elbow': -1}, 'cape': {'knee': -1, 'elbow': 1}}
def backward(rig, label):
    W = rig.world_mats(); P = lambda n: W[rig.name2i[n]][:3, 3]
    lat = P('RightUpLeg') - P('LeftUpLeg'); lat /= max(np.linalg.norm(lat), 1e-9); n = 0
    for S in ('Left', 'Right'):
        for kind, a, b, c in (('knee', S+'UpLeg', S+'Leg', S+'Foot'), ('elbow', S+'Arm', S+'ForeArm', S+'Hand')):
            u = P(b)-P(a); u /= max(np.linalg.norm(u), 1e-9)
            v = P(c)-P(b); v /= max(np.linalg.norm(v), 1e-9)
            ang = math.degrees(math.acos(np.clip(u @ v, -1, 1)))
            if ang > 12 and float(np.cross(u, v) @ lat) * SIGN[label][kind] < -0.08: n += 1
    return n
rows = []; out = 0; t0 = time.time()
st_pan, st_cape = CollisionState(), CollisionState()
def emit(center, cam, dist, anchors):
    global out
    cloth.step(body_capsules(cape, pan), dt=1/FPS, substeps=3); cloth.apply_to_bones()
    if os.environ.get('PARITY') and out % 2 != int(os.environ['PARITY']):
        out += 1; return
    if os.path.exists(f'{V}/proof_frames/{out:04d}.jpg'):
        out += 1; return
    parts = ARENA + [shadow_disc(anchors[0][0], anchors[0][1]), shadow_disc(anchors[1][0], anchors[1][1]),
                     skinned_parts(cape, skip_meshes=(1,)), cape_cloth_parts(cape, 1), skinned_parts(pan)]
    img = render_v36(parts, center, cam, W=1280, H=720, dist=dist)
    img.save(f'{V}/proof_frames/{out:04d}.jpg', quality=90); out += 1
    if out % 60 == 0: print(out, round(time.time()-t0, 1), flush=True)
def frame(pan_spec, cape_spec, center, cam, dist, part):
    (pc, pt, pl, p_anchor, pyaw), (cc, ct, cl, c_anchor, cyaw) = pan_spec, cape_spec
    pose(pan, pa, pc, pt, p_anchor, pyaw, pl)
    pose(cape, ca, cc, ct, c_anchor, cyaw, cl)
    ip = solve(pan, p_anchor, st_pan); ic = solve(cape, c_anchor, st_cape)
    rows.append({'frame': out, 'part': part, 'pan_anchor': p_anchor, 'cape_anchor': c_anchor,
                 'pan': ip, 'cape': ic, 'backward_pan': backward(pan, 'pan'),
                 'backward_cape': backward(cape, 'cape')})
    emit(center, cam, dist, (c_anchor, p_anchor))
# init cloth
pose(cape, ca, 'idle_default_masc', 0, (0, -0.9), 180)
pose(pan, pa, 'neutral', 0, (3.35, 0.55), 313); cloth.reset()
for _ in range(30): cloth.step(body_capsules(cape, pan), dt=1/FPS, substeps=3)
def facing(rig):
    W=rig.world_mats(); P=lambda n:W[rig.name2i[n]][:3,3]
    lat=P('RightUpLeg')-P('LeftUpLeg'); f=np.array([lat[2],-lat[0]])*-1
    # facing perpendicular to R-L lateral: toe-verified sign
    toe=(P('LeftToeBase')+P('RightToeBase'))/2; foot=(P('LeftFoot')+P('RightFoot'))/2
    if np.dot(f, (toe-foot)[[0,2]])<0: f=-f
    return f/max(np.linalg.norm(f),1e-9)
# A: facing-forward stair descent, yaw313 facing -x down stairs
N=135
for f in range(N):
    t=f/FPS; x=3.35-0.55*t
    frame(('walk',t,True,(x,0.55),313),('idle_default_masc',t,True,(0,-0.9),180),
          [x*0.55,0.95,-0.1],[-0.88,0.24,-0.42],3.9,'stair-descent-facing')
    rows[-1]['facing_dot_velocity']=float(facing(pan)@np.array([-1.,0]))
# B: turn to face Cape (yaw313->223 smoothstep), neutral, no attacks
for f in range(42):
    t=f/FPS; k=f/41; k=k*k*(3-2*k); yaw=313+(223-313)*k
    frame(('neutral',t,True,(0.85,0.55),yaw),('idle_default_masc',t,True,(0,-0.9),180),
          [0.42,0.95,-0.18],[-0.92,0.20,-0.38],3.6,'turn-face-cape')
    d=np.array([0-0.85,-0.9-0.55]); d/=np.linalg.norm(d)
    rows[-1]['facing_dot_cape']=float(facing(pan)@d)
# C: PROOF ONLY attacks facing Cape (episode: talk first, fight after HUD)
seq=[('t3_dash_fwd',0.5),('t3_light',0.62),('t3_block',1.0),('t3_medium',1.04),('t3_heavy',0.79),('neutral',1.0)]
tt=0.0; d=np.array([-0.51,-0.86])
for clip,dur in seq:
    n=int(dur*FPS)
    for f in range(n):
        t=f/FPS; adv=0.35*min(1,(tt+t)/0.5) if clip!='neutral' else 0.35
        pa_=(0.85+d[0]*adv,0.55+d[1]*adv)
        frame((clip,t,clip=='neutral',pa_,223),('idle_default_masc',tt+t,True,(0,-0.9),180),
              [0.3,0.92,-0.3],[-0.94,0.18,-0.30],3.4,'proof-attacks-facing-cape')
        dd=np.array([0-pa_[0],-0.9-pa_[1]]); dd/=np.linalg.norm(dd)
        rows[-1]['facing_dot_cape']=float(facing(pan)@dd)
    tt+=dur
summary = {'frames': out,
  'max_sole_penetration_pan': max(r['pan']['max_penetration'] for r in rows),
  'max_sole_penetration_cape': max(r['cape']['max_penetration'] for r in rows),
  'frames_pen_over_1cm': sum(1 for r in rows if max(r['pan']['max_penetration'], r['cape']['max_penetration']) > 0.01),
  'backward_frames': sum(1 for r in rows if r['backward_pan'] or r['backward_cape']),
  'capsule_hits': [r['frame'] for r in rows if r['pan']['capsule_hit'] or r['cape']['capsule_hit']],
  'pan_ground_range': [min(r['pan']['ground_anchor'] for r in rows), max(r['pan']['ground_anchor'] for r in rows)],
  'ik_weight_frames_pan': sum(1 for r in rows for ft in r['pan']['feet'].values() if ft['weight'] > 0),'descent_facing_dot_velocity_min': min(r.get('facing_dot_velocity',9) for r in rows if r['part']=='stair-descent-facing'),'turn_end_facing_dot_cape': [r.get('facing_dot_cape') for r in rows if r['part']=='turn-face-cape'][-1],'attack_facing_dot_cape_min': min(r.get('facing_dot_cape',9) for r in rows if r['part']=='proof-attacks-facing-cape')}
json.dump({'summary': summary, 'rows': rows}, open(V+'/gate-v36-proof.json', 'w'), indent=1)
export_collision_json(V+'/temple-arena-collision-v35.json')
print('GATE', json.dumps(summary))
subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', V+'/proof_frames/%04d.jpg', '-c:v', 'libx264',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', V+'/stair-facing-shadow-proof-v36.mp4'], check=True, capture_output=True)
sheet = Image.new('RGB', (640*4, 360*2))
for i, fi in enumerate([int(out*q) for q in (0.03, 0.14, 0.26, 0.38, 0.50, 0.64, 0.80, 0.97)]):
    sheet.paste(Image.open(f'{V}/proof_frames/{fi:04d}.jpg').resize((640, 360)), ((i%4)*640, (i//4)*360))
sheet.save(V+'/proof-stair-facing-shadow-v36.jpg', quality=92)
print('done proof', out)
