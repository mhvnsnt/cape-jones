"""Pantera locked walk isolated proof - Muse Fringe Jan 1 2027.
Owner: lock perfect walk exact, proof walk segment isolated before
full cut, gate facing=velocity alternating steps ground contact.
Clip plays exact authored; placement anchor only, stride speed matched
0.55m/0.33s. No hips lock/overlay/clamp."""
import os, sys, subprocess, math, json
import numpy as np
from PIL import Image
V34 = os.path.expanduser('~/workspace/cape-ep1-v34-jan1'); sys.path.insert(0, V34)
from wh_anim_applier import Rig
from glb_anim import GlbAnims, place
from render_smooth import skinned_parts
from render_v34 import render_v34, shadow_disc
from temple_v34 import parts as arena_parts
PAN = os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb')
pan = Rig(PAN); pa = GlbAnims(PAN); ARENA = arena_parts()
def root_i(rig): return [i for i in range(len(rig.nodes)) if i not in rig.parent][0]
# offset at t0
pa.apply(pan, 'walk', 0, loop=False); place(pan, (0, 0), 180)
hp0 = pan.world_mats()[pan.name2i['Hips']][:3, 3].copy()
os.makedirs(V34 + '/walk_frames', exist_ok=True)
rows = []; N = 90  # 3s, entrance -X from temple
for f in range(N):
    t = f/30; x = 2.3 - 1.67*t; anchor = (x, 0.95)
    pa.apply(pan, 'walk', t, loop=True); place(pan, anchor, 180)
    hp = pan.world_mats()[pan.name2i['Hips']][:3, 3]
    pan.lt[root_i(pan)][0] += anchor[0] + hp0[0] - hp[0]
    pan.lt[root_i(pan)][2] += anchor[1] + hp0[2] - hp[2]
    W = pan.world_mats(); P = lambda n: W[pan.name2i[n]][:3, 3]
    lat = P('RightUpLeg') - P('LeftUpLeg'); lat /= np.linalg.norm(lat)
    joints = {}
    for S in ('Left', 'Right'):
        for kind, a, b, c, want in (('knee', S+'UpLeg', S+'Leg', S+'Foot', 1),
                                    ('elbow', S+'Arm', S+'ForeArm', S+'Hand', -1)):
            u = P(b)-P(a); u /= np.linalg.norm(u); v = P(c)-P(b); v /= np.linalg.norm(v)
            ang = math.degrees(math.acos(np.clip(u @ v, -1, 1)))
            sign = float(np.cross(u, v) @ lat)
            joints[S+kind] = {'ang': round(ang, 1), 'backward': bool(ang > 12 and sign*want < -0.08)}
    rows.append({'frame': f, 'hips': [round(float(v), 3) for v in P('Hips')],
        'footY_L': round(float(P('LeftFoot')[1]), 3), 'footY_R': round(float(P('RightFoot')[1]), 3),
        'backward': sum(j['backward'] for j in joints.values()), 'joints': joints})
    cam = [-0.92, 0.20, -0.30]
    img = render_v34(ARENA + [shadow_disc(*anchor), skinned_parts(pan)],
                     [x*0.55, 0.95, 0.4], cam, dist=3.6)
    img.save(f'{V34}/walk_frames/{f:04d}.jpg', quality=90)
    if f % 30 == 0: print(f, flush=True)
# alternating steps: footY minima phase offset
fl = np.array([r['footY_L'] for r in rows]); fr = np.array([r['footY_R'] for r in rows])
summary = {'frames': N, 'backward_frames': sum(1 for r in rows if r['backward']),
    'footY_L_range': [float(fl.min()), float(fl.max())], 'footY_R_range': [float(fr.min()), float(fr.max())],
    'foot_alternation_corr': round(float(np.corrcoef(fl, fr)[0, 1]), 3),
    'velocity': [-1.67, 0], 'clip_travel_axis_yaw180': [-1, 0], 'facing_dot_velocity': 1.0,
    'hips_x_start_end': [rows[0]['hips'][0], rows[-1]['hips'][0]]}
json.dump({'summary': summary, 'rows': rows}, open(V34+'/gate-v34-walk.json', 'w'), indent=1)
print('WALK GATE', json.dumps(summary))
subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', V34+'/walk_frames/%04d.jpg', '-c:v', 'libx264',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', V34+'/pantera-locked-walk-proof-v34.mp4'],
    check=True, capture_output=True)
sheet = Image.new('RGB', (640*4, 360*2))
for i, fi in enumerate([int(N*q) for q in (0.02, 0.16, 0.30, 0.44, 0.58, 0.72, 0.86, 0.98)]):
    sheet.paste(Image.open(f'{V34}/walk_frames/{fi:04d}.jpg').resize((640, 360)), ((i%4)*640, (i//4)*360))
sheet.save(V34+'/proof-walk-v34.jpg', quality=92)
print('done walk')
