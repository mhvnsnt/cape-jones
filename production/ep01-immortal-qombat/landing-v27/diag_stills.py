"""V27 diagnosis stills: Cape candidates eye-compare + Pantera before/after
mesh-facing fix, numeric facing angles. Muse Fringe Dec 27 2026."""
import json, os, sys
import numpy as np
from PIL import Image
V27 = os.path.expanduser('~/workspace/cape-ep1-v27-dec27'); sys.path.insert(0, V27)
from wh_anim_applier import *
from render_lib import render
PAN = os.path.expanduser('~/workspace/wh-lane1-dec26/repo/game/assets/models/pantera.glb')
CANDS = [('frontfix-capecloth', '~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb'),
         ('round8', '~/workspace/cape-pantera-round8/cape/cape-jones-tripo-rigged-round8.glb'),
         ('idlefix-v26used', '~/workspace/cape-fight-v2-dec19/cape/cape-jones-tripo-rigged-idlefix-collider-dec19.glb')]
WH = os.path.expanduser('~/workspace/wh-lane1-dec26/repo/game/assets/anim/t7')
skel = load_skeleton(V27 + '/king_skeleton.json')
stance = json.load(open(WH + '/king/stance.json'))

# --- Cape candidates rest: front (-Z cam, mesh faces -Z), back, side; cape mesh included
tiles = []
for name, path in CANDS:
    rig = Rig(os.path.expanduser(path)); rig.reset()
    for cam in ([0, 0.12, -1], [0, 0.12, 1], [1, 0.12, 0]):
        tiles.append(render([rig.skinned_tris()], [0, 0.85, 0], cam, W=480, H=640, dist=3.0))
    print(name, 'hips_y', round(rig.hips_rest_y, 3), 'meshes', len(rig.meshes))
sheet = Image.new('RGB', (480 * 3, 640 * 3))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 3) * 480, (i // 3) * 640))
sheet.save(V27 + '/cape-candidates-eyecompare.jpg', quality=90)
print('candidates sheet: rows frontfix-capecloth / round8 / idlefix; cols front/back/side')

# --- Pantera stance before (v26 cfg) vs after (v27 cfg), Cape stance for reference
def ang(v): return round(float(np.degrees(np.arctan2(v[2], v[0]))), 1)
def mesh_front_posed(rig, cfg):
    # rest mesh-front dir carried by Hips bone world delta from rest
    i = rig.bone('Hips')
    rq = mat2q(rig.rest_world[i][:3, :3] / np.linalg.norm(rig.rest_world[i][:3, :3], axis=0))
    pq = rig.wrot_q(i)
    return qrot(qmul(pq, qinv(rq)), cfg['mesh_front_rest'])
def solo(rig, clip, f, anchor, flip, cfg):
    scale = rig.hips_rest_y / float(skel.get('root_rest_y', 1.15))
    w, G, p = t7_pair_world(skel, clip, f, clip['root_t'][0], scale, anchor=anchor)
    if flip:
        w = {k: np.array([2 * anchor[0] - v[0], v[1], 2 * anchor[1] - v[2]]) for k, v in w.items()}
        G = {k: qmul(YAW180, v) for k, v in G.items()}
    cfg_pose(rig, G, w, cfg)
    return w
pan = Rig(PAN); cape = Rig(os.path.expanduser(CANDS[0][1]))
metrics = {}
# opponent direction for Pantera at z=+0.62 facing Cape at z=-0.62 is -Z (ang -90)
for label, cfg in [('pantera_BEFORE_v26cfg', CAPE_CFG), ('pantera_AFTER_v27cfg', PANTERA_CFG)]:
    solo(pan, stance, 10, (0, 0.62), True, cfg)
    mf = mesh_front_posed(pan, PANTERA_CFG)
    W = pan.world_mats()
    def P(b): return W[pan.bone(b)][:3, 3]
    toeL = P('LeftToeBase') - P('LeftFoot'); toeR = P('RightToeBase') - P('RightFoot')
    metrics[label] = {'mesh_front_ang_deg_XZ': ang(mf), 'opponent_ang': -90,
                      'mesh_front_vs_opponent_deg': round(abs((ang(mf) + 90 + 180) % 360 - 180), 1),
                      'namedLeftToe_ang': ang(toeL), 'namedRightToe_ang': ang(toeR),
                      'pelvis_namedL_to_R_ang': ang(P('RightUpLeg') - P('LeftUpLeg'))}
    img = render([pan.skinned_tris()], [0, 0.85, 0.62], [-1, 0.18, 0.12], W=640, H=640, dist=3.0, grid=True)
    img.save(V27 + f'/diag-{label}.jpg', quality=90)
    print(label, metrics[label])
# both facing, V27 sides: Cape LEFT (z=-0.62) Pantera RIGHT (z=+0.62), camera -X (screen right=+Z)
solo(cape, stance, 10, (0, -0.62), False, CAPE_CFG)
solo(pan, stance, 10, (0, 0.62), True, PANTERA_CFG)
from cape_cloth import CapeCloth, body_capsules, cape_tris_subdivided, fast_patch
fast_patch(); cloth = CapeCloth(cape); cloth.reset()
for _ in range(40): cloth.step(body_capsules(cape, pan), substeps=2)
cloth.apply_to_bones()
img = render([cape.skinned_tris(skip_meshes=(1,)), cape_tris_subdivided(cape, 2), pan.skinned_tris()],
             [0, 0.85, 0], [-1, 0.18, 0.12], W=1280, H=720, dist=3.1, grid=True)
img.save(V27 + '/diag-facing-capeLEFT-panteraRIGHT.jpg', quality=92)
metrics['cloth_rest'] = cloth.metrics()
# grapple still after-fix, both camera sides
V23 = os.path.expanduser('~/workspace/cape-ep1-v23-dec27')
def pair(a, b, f):
    ca = json.load(open(f'{V23}/rotsm_{a}.json')); cb = json.load(open(f'{V23}/rotsm_{b}.json'))
    scale = pan.hips_rest_y / float(skel.get('root_rest_y', 1.15))
    wA, GA, _ = t7_pair_world(skel, ca, f, cb['root_t'][0], scale)
    wB, GB, _ = t7_pair_world(skel, cb, f, cb['root_t'][0], scale)
    cfg_pose(pan, GA, wA, PANTERA_CFG); cfg_pose(cape, GB, wB, CAPE_CFG)
    return (wA['Hips'] + wB['Hips']) / 2
for a, b, f in [(741, 742, 32), (747, 748, 95), (751, 752, 2)]:
    c = pair(a, b, f); c[1] = 0.85
    for side, cam in [('camMinusX', [-1, 0.18, 0.12]), ('camPlusX', [1, 0.18, 0.12])]:
        render([pan.skinned_tris(), cape.skinned_tris(skip_meshes=(1,))], c, cam,
               W=900, H=640, dist=3.0, grid=True).save(V27 + f'/diag-grapple{a}-{side}.jpg', quality=90)
json.dump(metrics, open(V27 + '/diag-metrics.json', 'w'), indent=1)
print(json.dumps(metrics, indent=1))
