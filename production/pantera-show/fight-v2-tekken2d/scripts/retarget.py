#!/usr/bin/env python3
"""Retarget baked Tekken 7 clips (western-heart wh-anim/1: per-joint local
quaternions + root_t, 60fps, canonical skeleton faces +Z, left = +X) onto
Cape Jones's clean 2D rig pose params (duet-rig figure()).

Method: FK the 21-joint canonical skeleton (rest from held dnc_skeleton.json,
same skeleton the packs declare), project joint positions to side view
(screen-right = character forward = +Z, up = +Y), and read each limb segment's
angle from straight-down toward forward. Jones rig: hanging limb = 0deg,
raising toward screen-right/up = + (PIL CCW). Tekken LEFT (lead) -> Jones R
(screen/front piece), Tekken RIGHT (rear) -> Jones L. Forearm/shin param =
segment total angle minus upper segment angle (rig chain inherits upper).
Root: forward travel from root_motion_fwd_m when present else root_t z delta
(note in t7_move_bake: root_t carries travel 90deg off; root_motion_fwd_m is
the raw channel), hips height -> breath/root_y offset, chest/head forward
offset -> head_x/nod. No square crops, no stretch: only the rig's own
rotation params are driven; pieces are the approved clean-alpha slices.
"""
import json, math, os
import numpy as np

LANE = os.path.expanduser('~/workspace/cape-fight-v2-dec19/tekken2d')
SKEL = json.load(open(os.path.expanduser(
    '~/workspace/cape-tekken-bankB-dec19/proof/dnc_skeleton.json')))
JOINTS = SKEL['joints']
REST = {j['name']: np.array(j['rest'], float) for j in JOINTS}
PAR = {j['name']: j['parent'] for j in JOINTS}

def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1*x2 + x1*w2 + y1*z2 - z1*y2,
                     w1*y2 - x1*z2 + y1*w2 + z1*x2,
                     w1*z2 + x1*y2 - y1*x2 + z1*w2,
                     w1*w2 - x1*x2 - y1*y2 - z1*z2])

def qrot(q, v):
    x, y, z, w = q
    t = 2 * np.cross([x, y, z], v)
    return v + w * t + np.cross([x, y, z], t)

def fk(clip, f):
    """World joint positions at frame f (canonical meters)."""
    G, X = {}, {}
    for j in JOINTS:
        n, p = j['name'], j['parent']
        q = np.array(clip['rot_xyzw'][n][f], float)
        q = q / max(np.linalg.norm(q), 1e-9)
        if p is None:
            G[n], X[n] = q, np.array(clip['root_t'][f], float)
        else:
            G[n] = qmul(G[p], q)
            X[n] = X[p] + qrot(G[p], REST[n] - REST[p])
    return X

def seg_angle(X, a, b):
    """Angle (deg) of segment a->b from straight down, + toward forward(+Z).
    Screen: forward is right, up is up; Jones hanging limb = 0, raised
    forward/up = +."""
    d = X[b] - X[a]
    return math.degrees(math.atan2(d[2], -d[1]))

def unwrap(vals):
    out = [vals[0]]
    for v in vals[1:]:
        while v - out[-1] > 180: v -= 360
        while v - out[-1] < -180: v += 360
        out.append(v)
    return out

# Jones figure-canvas scale: body ~1090px tall for ~1.83m mannequin head top;
# root_x px per meter measured against round8 punch (root_x 26 ~ lean).
PX_PER_M = 330.0

def clip_poses(clip, mouth='closed'):
    """-> list of Jones pose-param dicts (one per 60fps source frame)."""
    n = len(clip['root_t'])
    raw = []
    for f in range(n):
        X = fk(clip, f)
        p = {}
        # lead (Tekken Left) -> Jones R, rear (Tekken Right) -> Jones L
        for tside, jside in (('Left', 'R'), ('Right', 'L')):
            ua = seg_angle(X, tside + 'Arm', tside + 'ForeArm')
            fa = seg_angle(X, tside + 'ForeArm', tside + 'Hand')
            p['upper_' + jside] = ua
            p['fore_' + jside] = fa - ua
            p['wrist_' + jside] = 0.0
            ta = seg_angle(X, tside + 'UpLeg', tside + 'Leg')
            sa = seg_angle(X, tside + 'Leg', tside + 'Foot')
            p['thigh_' + jside] = ta
            p['shin_' + jside] = sa - ta
        hips, chest, head = X['Hips'], X['Chest'], X['Head']
        p['_hips'] = hips; p['_chest_fwd'] = float(chest[2] - hips[2])
        p['_head_fwd'] = float(head[2] - chest[2])
        p['_head_dy'] = float(head[1] - chest[1])
        raw.append(p)
    # unwrap angle channels so interpolation/blends never spin the long way
    for k in list(raw[0]):
        if k.startswith('_'): continue
        vals = unwrap([p[k] for p in raw])
        for p, v in zip(raw, vals): p[k] = v
    fwd = clip.get('root_motion_fwd_m')
    hips0 = raw[0]['_hips'].copy()
    poses = []
    for f, p in enumerate(raw):
        travel = fwd[f] if fwd else float(p['_hips'][2] - hips0[2])
        q = {k: v for k, v in p.items() if not k.startswith('_')}
        # torso lean: chest forward of hips drives root_x (upper body shift;
        # rig moves hips at 0.3x root_x, matching a lean over planted feet)
        q['root_x'] = float(np.clip(p['_chest_fwd'] * PX_PER_M * 0.55, -70, 80))
        q['travel_m'] = float(travel)
        # crouch/jump: hips height vs clip start -> breath (px down +)
        q['breath'] = float(np.clip(-(p['_hips'][1] - hips0[1]) * PX_PER_M * 0.8, -60, 90))
        q['head_x'] = float(np.clip(12 + p['_head_fwd'] * PX_PER_M * 0.5, -25, 40))
        q['nod'] = float(np.clip((0.42 - p['_head_dy']) * 60, -8, 16))
        q['head_y'] = 0.0
        q['cape_sweep'] = float(np.clip(-travel * 0.25 - q['root_x'] / 400.0, -0.25, 0.25))
        q['cape_flare'] = 0.05; q['cape_lift'] = 0.0
        q['eyes'] = 'pupil'; q['pupil_roll'] = 0.15; q['mouth'] = mouth
        poses.append(q)
    return poses

def load_pack(name):
    return json.load(open(os.path.join(LANE, 'src', name)))

def get_clip(spec):
    """spec: (source_file, clip_key or None for stance-style single clip)"""
    d = load_pack(spec[0])
    return d['clips'][spec[1]] if spec[1] else d

if __name__ == '__main__':
    # candidate analysis: lead-hand forward reach / height over time
    cands = {
        'jin_stance': ('jin_stance.json', None),
        'asa_stance': ('asa_stance.json', None),
        'jin_jab1': ('jin_moves.rin.pack.json', 'rotsm_302'),
        'jin_cross2': ('jin_moves.rin.pack.json', 'rotsm_334'),
        'ste_cross2': ('ste_moves.pack.json', 'rotsm_358'),
        'pau_body_f12': ('pau_moves.tou.pack.json', 'rotsm_321'),
        'law_kick4': ('law_moves.pack.json', 'rotsm_335'),
        'jin_kick4': ('jin_moves.rin.pack.json', 'rotsm_344'),
        'law_kick3': ('law_moves.pack.json', 'rotsm_332'),
    }
    hit = load_pack('hit_clips.01.json')
    print('hit shard keys sample', list(hit.keys())[:3], type(hit))
    for name in ('common_188', 'common_312', 'common_396', 'common_702',
                 'common_310', 'common_750', 'common_344'):
        cands[name] = ('hit_clips.01.json', name)
    for name, spec in cands.items():
        try:
            clip = get_clip(spec)
        except Exception as e:
            print(name, 'ERR', e); continue
        poses = clip_poses(clip)
        n = len(poses)
        lead = [p['upper_R'] + p['fore_R'] for p in poses]
        rear = [p['upper_L'] + p['fore_L'] for p in poses]
        legR = [p['thigh_R'] for p in poses]; legL = [p['thigh_L'] for p in poses]
        print(f"{name:14s} frames={n:4d} leadArmTotal[min {min(lead):7.1f} max {max(lead):7.1f}] "
              f"rearArm[min {min(rear):7.1f} max {max(rear):7.1f}] "
              f"thighR[{min(legR):6.1f},{max(legR):6.1f}] thighL[{min(legL):6.1f},{max(legL):6.1f}] "
              f"travel[{poses[0]['travel_m']:.2f}..{max(p['travel_m'] for p in poses):.2f}] "
              f"rootx[{min(p['root_x'] for p in poses):.0f},{max(p['root_x'] for p in poses):.0f}]")
