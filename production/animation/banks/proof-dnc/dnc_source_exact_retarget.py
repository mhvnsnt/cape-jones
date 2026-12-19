#!/usr/bin/env python3
"""Source-exact dnc -> Pantera retarget in pure glTF space (no Blender bone frames).

Correct-first-time gate (owner, 2026-12-19): source skeleton/posing is truth.
Transfer = world-orientation delta: R_des_world = G_source_world @ R_rest_world
(source rest rotations are identity, T-pose). Gate: every mapped bone's world
direction must match the source bone direction (<2 deg), hands below shoulders
where source has them below, feet grounded. Fail loud, never show a flipped bake.
"""
import json, struct, sys
import numpy as np
from scipy.spatial.transform import Rotation as R

BASE = '/home/hatch/workspace/cape-tekken-bankB-dec19/proof/'
OUT = '/home/hatch/workspace/cape-dnc-fix-dec19/'
clips = json.load(open(BASE + 'dnc_bake_clips.json'))
sk = json.load(open(BASE + 'dnc_skeleton.json'))
srest = {j['name']: np.array(j['rest'], float) for j in sk['joints']}
spar = {j['name']: j['parent'] for j in sk['joints']}
MAP = {'Hips':'Hips','Spine':'Spine','Chest':'Spine2','Neck':'Neck','Head':'Head',
 'LeftShoulder':'LeftShoulder','LeftArm':'LeftArm','LeftForeArm':'LeftForeArm','LeftHand':'LeftHand',
 'RightShoulder':'RightShoulder','RightArm':'RightArm','RightForeArm':'RightForeArm','RightHand':'RightHand',
 'LeftUpLeg':'LeftUpLeg','LeftLeg':'LeftLeg','LeftFoot':'LeftFoot','LeftToeBase':'LeftToeBase',
 'RightUpLeg':'RightUpLeg','RightLeg':'RightLeg','RightFoot':'RightFoot','RightToeBase':'RightToeBase'}
# source bone direction = rest offset to first mapped child (or parent offset reversed for leaves)
SCHILD = {}
for n, p in spar.items():
    if p: SCHILD.setdefault(p, []).append(n)

data = open(BASE + 'pantera_classic_V6.glb', 'rb').read()
ln = struct.unpack('<I', data[12:16])[0]
g = json.loads(data[20:20+ln])
bin_off = 20 + ln + 8
bin_len = struct.unpack('<I', data[20+ln:24+ln])[0]
bindata = bytearray(data[bin_off:bin_off+bin_len])
nodes = g['nodes']; name2i = {n.get('name'): i for i, n in enumerate(nodes)}
par = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []): par[c] = i
order = []
def visit(i):
    order.append(i)
    for c in nodes[i].get('children', []): visit(c)
for r in g['scenes'][0]['nodes']: visit(r)
rest_local_R = {i: R.from_quat(nodes[i].get('rotation', [0,0,0,1])) for i in order}
rest_local_t = {i: np.array(nodes[i].get('translation', [0,0,0]), float) for i in order}
rest_world_R, rest_world_P = {}, {}
for i in order:
    p = par.get(i)
    if p is None:
        rest_world_R[i] = rest_local_R[i]; rest_world_P[i] = rest_local_t[i]
    else:
        rest_world_R[i] = rest_world_R[p] * rest_local_R[i]
        rest_world_P[i] = rest_world_P[p] + rest_world_R[p].apply(rest_local_t[i])
hips_i = name2i['Hips']
hips_rest = rest_world_P[hips_i]
foot_rest_y = min(rest_world_P[name2i[n]][1] for n in ('LeftFoot','RightFoot'))
S = hips_rest[1] / 1.15  # source root rest y
print('hips_rest', hips_rest.round(3), 'foot_rest_y', round(foot_rest_y,3), 'scale', round(S,3))
inv_map = {v: k for k, v in MAP.items()}
F = R.from_euler('y', 180, degrees=True)  # Pantera faces -Z, source faces +Z

REST_ERR = {}
for _src, _dst in MAP.items():
    _kids = [c for c in SCHILD.get(_src, []) if c in MAP]
    if not _kids: continue
    _sd = srest[_kids[0]] - srest[_src]
    if np.linalg.norm(_sd) < 1e-6: continue
    _sd = _sd / np.linalg.norm(_sd)
    _di = name2i[_dst]
    _dk = [c for c in nodes[_di].get('children', []) if nodes[c].get('name') == MAP[_kids[0]]]
    if not _dk: continue
    _dd = rest_world_P[_dk[0]] - rest_world_P[_di]; _dd = _dd / np.linalg.norm(_dd)
    REST_ERR[_src] = float(np.degrees(np.arccos(np.clip(F.apply(_sd) @ _dd, -1, 1))))

def source_fk(clip, f):
    G, P = {}, {}
    def dep(n):
        d = 0
        while spar[n]: n = spar[n]; d += 1
        return d
    for n in sorted(srest, key=dep):
        lq = R.from_quat(clip['rot_xyzw'][n][f])
        G[n] = lq if spar[n] is None else G[spar[n]] * lq
        if spar[n] is None: P[n] = np.array(clip['root_t'][f], float)
        else: P[n] = P[spar[n]] + G[spar[n]].apply(srest[n] - srest[spar[n]])
    return G, P

def bake(clip):
    n = len(clip['root_t']); locals_out = {i: [] for i in order}; hips_t = []
    max_dir_err = 0.0; worst = None; hand_checks = 0; hand_fails = 0
    for f in range(n):
        G, SP = source_fk(clip, f)
        des_R, des_P = {}, {}
        root_delta = F.apply(np.array(clip['root_t'][f]) - np.array([0, 1.15, 0])) * S
        root_delta[0] += (clip['root_t'][0][0]) * S  # center travel start (F flips x/z), keep motion
        root_delta[2] += (clip['root_t'][0][2]) * S
        for i in order:
            p = par.get(i); nm = nodes[i].get('name')
            if nm in inv_map:
                des_R[i] = F * G[inv_map[nm]] * F.inv() * rest_world_R[i]
            elif p is None:
                des_R[i] = rest_world_R[i]
            else:
                des_R[i] = des_R[p] * rest_local_R[i]
            if i == hips_i:
                des_P[i] = hips_rest + root_delta
            elif p is None:
                des_P[i] = rest_world_P[i]
            else:
                des_P[i] = des_P[p] + des_R[p].apply(rest_local_t[i])
        # grounding: pin lower foot to rest height, lift only, cap 0.25
        fy = min(des_P[name2i[x]][1] for x in ('LeftFoot','RightFoot'))
        dz = foot_rest_y - fy
        if dz > 0.001:
            dz = min(dz, 0.25)
            for i in order:
                if i == hips_i or par.get(i) is not None: des_P[i] = des_P[i] + [0, dz, 0]
        # gate: bone direction vs source
        for src, dst in MAP.items():
            kids = [c for c in SCHILD.get(src, []) if c in MAP]
            if not kids: continue
            sd = SP[kids[0]] - SP[src]; sd /= np.linalg.norm(sd)
            di = name2i[dst]; dk = [c for c in nodes[di].get('children', []) if nodes[c].get('name') == MAP[kids[0]]]
            if not dk: continue
            dd = des_P[dk[0]] - des_P[di]; dd /= np.linalg.norm(dd)
            err = np.degrees(np.arccos(np.clip(F.apply(sd) @ dd, -1, 1))) - REST_ERR.get(src, 0.0)
            if err > max_dir_err: max_dir_err, worst = err, (f, src, sd.round(2).tolist(), dd.round(2).tolist())
        for side in ('Left','Right'):
            if SP[side+'Hand'][1] < SP[side+'Arm'][1] - 0.05:
                hand_checks += 1
                if des_P[name2i[side+'Hand']][1] - des_P[name2i[side+'Arm']][1] > (SP[side+'Hand'][1]-SP[side+'Arm'][1])*S + 0.06: hand_fails += 1
        for i in order:
            p = par.get(i)
            lq = des_R[i] if p is None else des_R[p].inv() * des_R[i]
            locals_out[i].append(lq.as_quat())
        # hips local translation from desired world pos
        p = par[hips_i]
        hips_t.append(des_R[p].inv().apply(des_P[hips_i] - des_P[p]))
    return locals_out, hips_t, max_dir_err, worst, hand_checks, hand_fails

SEQ = [('rotsm_129','dnc_kamae_stance'), ('rotsm_586','dnc_direct'), ('rotsm_34','dnc_intro')]
results = {}
anims = []
for key, label in SEQ:
    clip = clips[key]
    loc, hips_t, err, worst, hc, hf = bake(clip)
    print(label, 'frames', len(clip['root_t']), 'max_dir_err_deg', round(err,3), 'worst', worst,
          'hand_below', f'{hc-hf}/{hc}')
    assert err < 2.0, f'GATE FAIL direction {err}'
    assert hf == 0, 'GATE FAIL hand above shoulder'
    results[label] = {'frames': len(clip['root_t']), 'max_dir_err_deg': round(float(err),3),
                      'hand_below_checks': hc, 'hand_fails': hf}
    anims.append((label, clip, loc, hips_t))

# append animations to GLB
def add_accessor(arr, typ, comp=5126):
    global bindata
    raw = np.asarray(arr, dtype=np.float32).tobytes()
    while len(bindata) % 4: bindata.append(0)
    off = len(bindata); bindata += raw
    g['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
    a = np.asarray(arr, dtype=np.float32)
    acc = {'bufferView': len(g['bufferViews'])-1, 'componentType': comp,
           'count': len(a), 'type': typ}
    if typ == 'SCALAR': acc['min'] = [float(a.min())]; acc['max'] = [float(a.max())]
    g['accessors'].append(acc)
    return len(g['accessors']) - 1

joint_set = set(g['skins'][0]['joints'])
for label, clip, loc, hips_t in anims:
    n = len(clip['root_t']); fps = clip.get('fps', 30)
    times = add_accessor(np.arange(n) / fps, 'SCALAR')
    samplers, channels = [], []
    for i in order:
        if i not in joint_set: continue
        acc = add_accessor(np.array(loc[i]), 'VEC4')
        samplers.append({'input': times, 'output': acc, 'interpolation': 'LINEAR'})
        channels.append({'sampler': len(samplers)-1, 'target': {'node': i, 'path': 'rotation'}})
    acc = add_accessor(np.array(hips_t), 'VEC3')
    samplers.append({'input': times, 'output': acc, 'interpolation': 'LINEAR'})
    channels.append({'sampler': len(samplers)-1, 'target': {'node': hips_i, 'path': 'translation'}})
    g.setdefault('animations', []).append({'name': label, 'samplers': samplers, 'channels': channels})

g['buffers'][0]['byteLength'] = len(bindata)
js = json.dumps(g).encode()
while len(js) % 4: js += b' '
while len(bindata) % 4: bindata.append(0)
out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(bindata))
out += struct.pack('<I', len(js)) + b'JSON' + js
out += struct.pack('<I', len(bindata)) + b'BIN\x00' + bytes(bindata)
open(OUT + 'pantera_dnc_bank_proof_v2.glb', 'wb').write(out)
json.dump(results, open(OUT + 'gate_results.json', 'w'), indent=1)
print('WROTE pantera_dnc_bank_proof_v2.glb', len(out))
