"""Round 4 Cape Jones Tripo upgrades. Existing material only: channel edits on a copy
of the round-3 GLB (all 10 existing clips preserved untouched, *_r4 clips added).

1) blink weights + jaw baked into idle/talk (+wave/laugh); procedural jaw-only visemes
   (measured: only morphs in the GLB are blink_L/blink_R on Eyes; no lip/viseme morphs,
   mouth = Jaw bone + cavity/teeth/tongue meshes, no eye bones).
2) baked foot planting: hips-height share + analytic two-bone leg IK per stance foot,
   foot orientation preserved; loop-close blend for run/wave/laugh/talk/idle.
3) cape: soft scale-stretch cap + procedural secondary motion (gravity counter-pitch,
   lag, sway by cape column) on the walks/run. Not a cloth re-simulation.
"""
import sys, os, json, math, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk import *

BASE = '/home/hatch/workspace/cape-pantera-100-dec18/laneB'
OUT = '/home/hatch/workspace/cape-pantera-round4/cape-tripo'
SRC = BASE + '/work/cape-jones-tripo-rigged-walks.glb'
DST = OUT + '/cape-jones-tripo-rigged-round4.glb'
rig = Rig(SRC)
js, binchunk = load_glb(SRC)
FPS = 30
TARGET_TOE_Y = 0.016          # rest ToeBase joint height is 0.014 m (sole at 0)
CAPE_IDX = [i for i, n in enumerate(js['nodes']) if n.get('name', '').startswith('cape_')]
EYES_NODE = rig.name2idx['CapeJones_Eyes']
JAW = rig.name2idx['Jaw']
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
IDENT = np.array([0, 0, 0, 1.], float)

# ---------- helpers ----------
def extract(clip):
    """Sample every node TRS at frame times. Returns N (cycle frames), frames, orig_static set."""
    times, data = rig.clip_frames(clip)
    N = len(times)
    # walks carry an appended loop-duplicate key: cycle is N-1
    a = rig.clip(clip)
    hips_ch = [c for c in a['channels'] if c['target']['node'] == rig.name2idx['Hips']
               and c['target']['path'] == 'rotation'][0]
    v = accessor(js, binchunk, a['samplers'][hips_ch['sampler']]['output']).astype(float)
    if N > 2 and qangle(v[0], v[-1]) < 1e-3 and clip.endswith(('walk', 'campy')) or clip == 'walk_clean':
        N -= 1
    frames = []
    for fi in range(N):
        t = fi / FPS
        frames.append({i: (rig.sample(data, i, 'translation', t),
                           qnorm(rig.sample(data, i, 'rotation', t)),
                           rig.sample(data, i, 'scale', t)) for i in range(len(rig.nodes))})
    static = set()
    for ch in a['channels']:
        tt = accessor(js, binchunk, a['samplers'][ch['sampler']]['input']).flatten()
        if len(tt) <= 2:
            static.add((ch['target']['node'], ch['target']['path']))
    return N, frames, static

def clone_frames(frames):
    return [{i: (f[i][0].copy(), f[i][1].copy(), f[i][2].copy()) for i in f} for f in frames]

def loop_blend(frames, K):
    """Blend last K frames toward frame 0 (smoothstep) so appending frame0 has no pop."""
    N = len(frames); f0 = frames[0]
    for j in range(K):
        fi = N - K + j
        w = (j + 1) / (K + 1); w = w * w * (3 - 2 * w)
        for i in frames[fi]:
            t, q, s = frames[fi][i]; t0, q0, s0 = f0[i]
            frames[fi][i] = (t * (1 - w) + t0 * w, qslerp(q, q0, w), s * (1 - w) + s0 * w)
    return frames

def smooth_circ(arr, passes=2):
    a = np.asarray(arr, float).copy()
    for _ in range(passes):
        a = 0.25 * np.roll(a, 1) + 0.5 * a + 0.25 * np.roll(a, -1)
    return a

def world_q_of(local, idx):
    chain = []; j = idx
    while j is not None:
        chain.append(j); j = rig.parent.get(j)
    q = IDENT.copy()
    for j in chain[::-1]:
        q = qnorm(qmul(q, local[j][1]))
    return q

def apply_world_delta(local, idx, delta_q):
    p = rig.parent.get(idx)
    pw = world_q_of(local, p) if p is not None else IDENT
    w = world_q_of(local, idx)
    desired = qnorm(qmul(delta_q, w))
    t, oq, s = local[idx]
    local[idx] = (t, qnorm(qmul(qconj(pw), desired)), s)

def aim_delta(a_dir, b_dir):
    a = a_dir / np.linalg.norm(a_dir); b = b_dir / np.linalg.norm(b_dir)
    d = float(np.clip(np.dot(a, b), -1, 1))
    if d > 0.999999: return IDENT.copy()
    axis = np.cross(a, b); n = np.linalg.norm(axis)
    if n < 1e-9: return qaxis([1, 0, 0], 180)
    return qaxis(axis / n, math.degrees(math.acos(d)))

# ---------- foot planting ----------
def foot_plant(frames, kind):
    """kind: stand|walk|run|laugh. Returns info dict. Edits frames in place."""
    N = len(frames)
    toe = {s: np.zeros(N) for s in ('Left', 'Right')}
    for fi, local in enumerate(frames):
        w = rig.pose_local(local)
        for s in toe: toe[s][fi] = rig.pos(w, s + 'ToeBase')[1]
    min_toe = np.minimum(toe['Left'], toe['Right'])
    corr_low = min_toe - TARGET_TOE_Y                     # >0 = floating
    if kind == 'stand':
        hips_drop = np.clip(0.55 * corr_low, -0.006, 0.020)
    elif kind == 'walk':
        hips_drop = np.clip(0.50 * corr_low, 0, 0.016)
    elif kind == 'run':
        gate = np.clip((0.10 - min_toe) / 0.05, 0, 1)    # no drop in flight
        hips_drop = np.clip(0.40 * corr_low, 0, 0.010) * gate
    else:  # laugh: one foot may lift/kick; only correct the planted side, allow raise on penetration
        gate = np.clip((0.09 - min_toe) / 0.05, 0, 1)
        hips_drop = np.clip(0.45 * corr_low, -0.008, 0.014) * gate
    hips_drop = smooth_circ(hips_drop, 2)
    # per-foot IK delta (positive = extend leg downward)
    ik = {}
    for s in ('Left', 'Right'):
        resid = toe[s] - TARGET_TOE_Y - hips_drop
        above_own_min = toe[s] - toe[s].min()
        if kind == 'stand':
            wgt = np.clip(1 - above_own_min / 0.06, 0.25, 1)
        elif kind == 'run':
            wgt = np.clip(1 - above_own_min / 0.04, 0, 1)
        else:
            wgt = np.clip(1 - above_own_min / 0.055, 0, 1)
        d = np.clip(resid, -0.010, 0.024) * wgt
        ik[s] = smooth_circ(d, 1)
    hips_i = rig.name2idx['Hips']
    shortfall = 0.0; ik_applied = {s: [] for s in ik}
    for fi, local in enumerate(frames):
        # hips drop (world -Y) converted into parent space
        if abs(hips_drop[fi]) > 1e-6:
            p = rig.parent.get(hips_i)
            pw = world_q_of(local, p) if p is not None else IDENT
            d_local = qrot(qconj(pw), np.array([0, -hips_drop[fi], 0.]))
            t, q, s_ = local[hips_i]; local[hips_i] = (t + d_local, q, s_)
        for s in ('Left', 'Right'):
            d = ik[s][fi]
            if abs(d) < 0.0005:
                ik_applied[s].append(0.0); continue
            w = rig.pose_local(local)
            H = rig.pos(w, s + 'UpLeg'); K = rig.pos(w, s + 'Leg'); A = rig.pos(w, s + 'Foot')
            foot_wq_orig = w[rig.name2idx[s + 'Foot']][1]
            L1 = np.linalg.norm(K - H); L2 = np.linalg.norm(A - K)
            A_des = A + np.array([0, -d, 0.])
            dist = np.linalg.norm(A_des - H); maxd = (L1 + L2) * 0.999
            if dist > maxd:
                shortfall = max(shortfall, dist - maxd)
                A_des = H + (A_des - H) * (maxd / dist); dist = maxd
            u = (A_des - H) / dist
            a_ = (L1**2 - L2**2 + dist**2) / (2 * dist)
            h = math.sqrt(max(L1**2 - a_**2, 0.0))
            pole = (K - H) - u * np.dot(K - H, u); pn = np.linalg.norm(pole)
            pole = pole / pn if pn > 1e-6 else np.array([0, 0, -1.])
            K_des = H + a_ * u + h * pole
            apply_world_delta(local, rig.name2idx[s + 'UpLeg'], aim_delta(K - H, K_des - H))
            w = rig.pose_local(local)
            K2 = rig.pos(w, s + 'Leg'); A2 = rig.pos(w, s + 'Foot')
            apply_world_delta(local, rig.name2idx[s + 'Leg'], aim_delta(A2 - K2, A_des - K_des))
            # restore authored foot orientation
            w = rig.pose_local(local)
            foot_wq_now = w[rig.name2idx[s + 'Foot']][1]
            apply_world_delta(local, rig.name2idx[s + 'Foot'],
                              qnorm(qmul(foot_wq_orig, qconj(foot_wq_now))))
            ik_applied[s].append(float(d))
    return {'hips_drop_m_mean': round(float(np.mean(hips_drop)), 4),
            'hips_drop_m_max': round(float(np.max(hips_drop)), 4),
            'ik_delta_m_max': round(float(max(np.max(np.abs(ik[s])) for s in ik)), 4),
            'ik_reach_shortfall_m_max': round(float(shortfall), 4)}

# ---------- cape ----------
def cape_scale_cap(frames):
    """Soft cap: untouched within +-12%, asymptote +-18%."""
    for local in frames:
        for i in CAPE_IDX:
            t, q, s = local[i]; dev = s - 1.0; ad = np.abs(dev)
            capped = np.where(ad <= 0.12, ad, 0.12 + 0.06 * np.tanh((ad - 0.12) / 0.06))
            local[i] = (t, q, 1.0 + np.sign(dev) * capped)

def cape_secondary(frames, counter_deg, sway_deg, bounce_deg, lag_gain=0.6):
    """Procedural secondary: gravity counter-pitch (bottom of cape hangs back when the
    torso hunches), lag behind Spine2 pitch, side sway. Column = down-cape distance."""
    N = len(frames)
    spine_i = rig.name2idx['Spine2']
    pitch = []
    for local in frames:
        w = rig.pose_local(local)
        fwd = qrot(w[spine_i][1], np.array([0, 0, -1.]))
        pitch.append(math.degrees(math.atan2(fwd[1], -fwd[2])))
    pitch = np.array(pitch)
    for fi, local in enumerate(frames):
        phase = fi / N
        lag = float(np.clip(pitch[(fi - 3) % N] - pitch[fi], -6, 6)) * lag_gain
        w = rig.pose_local(local)
        spine_pos, spine_wq = w[spine_i][0], w[spine_i][1]
        for i in CAPE_IDX:
            name = js['nodes'][i]['name']
            col = int(name.split('_')[2]); f = col / 7.0
            g = 0.15 + 0.85 * f ** 1.2
            ang_x = (counter_deg + lag + bounce_deg * math.sin(4 * math.pi * phase)) * g
            ang_z = sway_deg * math.sin(2 * math.pi * phase) * g
            ang_y = 0.4 * sway_deg * math.sin(2 * math.pi * phase + 1.2) * g
            dq = qnorm(qmul(qaxis(Z, ang_z), qmul(qaxis(Y, ang_y), qaxis(X, ang_x))))
            # move patch origin around Spine2 origin, then rotate orientation
            pos = w[i][0]
            pos_new = spine_pos + qrot(dq, pos - spine_pos)
            t, q, s = local[i]
            local[i] = (qrot(qconj(spine_wq), pos_new - spine_pos), q, s)
            apply_world_delta(local, i, dq)

# ---------- jaw / blink ----------
def jaw_closed_q(frames):
    return frames[0][JAW][1].copy() if False else None

def set_jaw_open(frames, open_deg_array, base_q):
    """base_q = closed jaw local rotation; local -X opens (verified round 3)."""
    for fi, local in enumerate(frames):
        t, q, s = local[JAW]
        local[JAW] = (t, qnorm(qmul(base_q, qaxis(X, -float(open_deg_array[fi])))), s)

def jaw_open_deg(frames, base_q):
    return np.array([qangle(f[JAW][1], base_q) for f in frames])

def blink_weights(N, blink_times, strength=1.0):
    """Per-frame [blink_L, blink_R]; 90ms close, hold, release by 300ms; 0 at loop ends."""
    w = np.zeros(N)
    for bt in blink_times:
        for fi in range(N):
            t = fi / FPS - bt
            if 0 <= t < 0.09: v = t / 0.09
            elif 0.09 <= t < 0.16: v = 1.0
            elif 0.16 <= t < 0.30: v = 1 - (t - 0.16) / 0.14
            else: v = 0.0
            w[fi] = max(w[fi], v * strength)
    w[0] = 0.0
    return np.stack([w, w], axis=1)

# ---------- writer ----------
_time_cache = {}
def append_times(tt):
    key = tt.astype('<f4').tobytes()
    if key not in _time_cache:
        _time_cache[key] = append_accessor(js, binchunk, tt, 'SCALAR', 5126, minmax=True)
    return _time_cache[key]

def write_clip(name, frames, static, weights=None, extras=None):
    N = len(frames); dur = N / FPS
    times_full = np.array([[i / FPS] for i in range(N + 1)])
    anim = {'name': name, 'channels': [], 'samplers': [], 'extras': extras or {}}
    # original channel list: 140 skin joints x TRS (root/mesh nodes not animated)
    for i in js['skins'][0]['joints']:
        for pi, path in enumerate(('translation', 'rotation', 'scale')):
            vals = np.array([f[i][pi] for f in frames])
            is_static = (i, path) in static and np.max(np.abs(vals - vals[0])) < 1e-7
            if is_static:
                tt = np.array([[0.], [dur]]); vv = np.stack([vals[0], vals[0]])
            else:
                tt = times_full; vv = np.vstack([vals, vals[0:1]])
            typ = 'VEC3' if vv.shape[1] == 3 else 'VEC4'
            in_acc = append_times(tt)
            out_acc = append_accessor(js, binchunk, vv, typ, 5126)
            anim['samplers'].append({'input': in_acc, 'output': out_acc, 'interpolation': 'LINEAR'})
            anim['channels'].append({'sampler': len(anim['samplers']) - 1,
                                     'target': {'node': i, 'path': path}})
    if weights is not None:
        vv = np.vstack([weights, weights[0:1]]).reshape(-1, 1)
        in_acc = append_times(times_full)
        out_acc = append_accessor(js, binchunk, vv, 'SCALAR', 5126)
        anim['samplers'].append({'input': in_acc, 'output': out_acc, 'interpolation': 'LINEAR'})
        anim['channels'].append({'sampler': len(anim['samplers']) - 1,
                                 'target': {'node': EYES_NODE, 'path': 'weights'}})
    js['animations'].append(anim)
    print('added', name, 'channels', len(anim['channels']), 'dur', round(dur, 3))
    return anim

# ---------- build ----------
report = {'source': SRC, 'target_toe_y_m': TARGET_TOE_Y, 'clips': {}}
# closed jaw reference from idle (static closed)
_, idle_frames0, _ = extract('idle')
JAW_CLOSED = idle_frames0[0][JAW][1].copy()
print('jaw closed angle vs rest', round(qangle(JAW_CLOSED, rig.rest_q[JAW]), 2))

def process(src_clip, new_name, kind, loop_K, blink_times, jaw_fn, cape_counter=0.0,
            cape_sway=0.0, cape_bounce=0.0, blink_strength=1.0, desc=''):
    N, frames, static = extract(src_clip)
    before = clone_frames(frames)
    if loop_K: loop_blend(frames, loop_K)
    fp = foot_plant(frames, kind)
    cape_scale_cap(frames)
    if cape_counter or cape_sway or cape_bounce:
        cape_secondary(frames, cape_counter, cape_sway, cape_bounce)
    jaw_before = jaw_open_deg(before, JAW_CLOSED)
    if jaw_fn is not None:
        jaw_fn(frames, N)
    weights = blink_weights(N, blink_times, blink_strength) if blink_times else None
    extras = {'frames': N + 1, 'fps': FPS, 'loop': True, 'derived_from': src_clip,
              'round': 'cape-pantera-round4 lane2', 'description': desc,
              'foot_plant': fp}
    write_clip(new_name, frames, static, weights, extras)
    report['clips'][new_name] = {'derived_from': src_clip, 'frames_cycle': N,
                                 'foot_plant': fp, 'jaw_open_deg_before_max': round(float(jaw_before.max()), 2),
                                 'jaw_open_deg_after_max': round(float(jaw_open_deg(frames, JAW_CLOSED).max()), 2),
                                 'jaw_open_deg_after_mean': round(float(jaw_open_deg(frames, JAW_CLOSED).mean()), 2),
                                 'blinks_baked': len(blink_times or [])}
    return frames

# 1) idle / talk with blink + jaw
def jaw_idle(frames, N):
    t = np.arange(N) / FPS
    open_deg = 0.6 + 1.1 * (0.5 + 0.5 * np.sin(2 * math.pi * t / 4.0 - 1.0)) \
               + 0.5 * (0.5 + 0.5 * np.sin(2 * math.pi * t / 1.33))
    set_jaw_open(frames, open_deg, JAW_CLOSED)

def jaw_talk(frames, N):
    cur = jaw_open_deg(frames, JAW_CLOSED)
    # sign: existing talk jaw rotates about local -X from closed; keep direction, scale amp
    base = [f[JAW][1].copy() for f in frames]
    amp = np.clip(cur * 1.25, 0, 13.0)
    amp = 0.75 * amp + 0.25 * smooth_circ(amp, 1)
    # rebuild from closed along -X (same axis the source flaps use)
    set_jaw_open(frames, amp, JAW_CLOSED)

process('idle', 'idle_r4', 'stand', 12, [0.7, 2.0, 3.2], jaw_idle,
        desc='Round4: blink weights baked (3 blinks), procedural jaw micro-motion, foot planting (hips+leg IK), cape scale cap, loop-closed. Original idle preserved.')
process('talk_gesture', 'talk_gesture_r4', 'stand', 12, [0.5, 1.7, 2.9], jaw_talk,
        desc='Round4: blink weights baked (3 blinks), existing procedural jaw flaps amplified x1.25 capped 13deg, foot planting, cape scale cap, loop-closed. Original preserved.')
process('wave', 'wave_r4', 'stand', 12, [1.0, 2.6],
        lambda fr, N: set_jaw_open(fr, 1.5 + 0.8 * np.sin(2 * math.pi * np.arange(N) / N), JAW_CLOSED),
        desc='Round4: loop-closed (was 5.0deg gap), blink baked, slight jaw, foot planting, cape scale cap. Original preserved.')
process('react_laugh', 'react_laugh_r4', 'laugh', 12, [0.9, 2.4], None, blink_strength=0.75,
        desc='Round4: loop-closed (was 3.2deg gap), partial blink squeeze baked, jaw laugh kept, foot planting on planted foot, cape scale cap. Original preserved.')
# 2) run loop-close + foot plant + cape secondary
process('run', 'run_r4', 'run', 5, [], None, cape_counter=2.0, cape_sway=2.0, cape_bounce=2.5,
        desc='Round4: loop-closed (was 14.95deg gap), stance foot planting (flight preserved), cape secondary + scale cap. Original preserved.')
# walks: foot plant + cape secondary; jaw finally baked (round-3 jaw edit never landed: 2-key static channel)
process('walk_clean', 'walk_clean_r4', 'walk', 0, [], None,
        cape_counter=0.0, cape_sway=1.5, cape_bounce=1.0,
        desc='Round4: foot planting, mild cape secondary (lag/sway) + scale cap. Round-3 walk_clean preserved.')
process('bended up comedic arms and walk - fixed campy',
        'bended up comedic arms and walk - fixed campy_r4', 'walk', 0, [],
        lambda fr, N: set_jaw_open(fr, 3.5 + 1.0 * np.sin(4 * math.pi * np.arange(N) / N), JAW_CLOSED),
        cape_counter=6.5, cape_sway=3.0, cape_bounce=1.5,
        desc='Round4: jaw baked 3.5deg (round-3 jaw edit was lost on a 2-key static channel), foot planting, cape gravity counter-pitch 6.5deg bottom + lag/sway, scale cap. Round-3 clip preserved.')
process('bended up comedic arms and walk', 'bended up comedic arms and walk_r4', 'walk', 0, [],
        lambda fr, N: set_jaw_open(fr, 10.0 + 2.0 * np.sin(4 * math.pi * np.arange(N) / N), JAW_CLOSED),
        cape_counter=17.0, cape_sway=4.0, cape_bounce=2.0,
        desc='Round4: jaw agape 10deg finally baked (round-3 jaw edit was lost on a 2-key static channel), foot planting, cape gravity counter-pitch 17deg bottom + lag/sway, scale cap. Round-3 named clip preserved.')

# viseme set (procedural, jaw-only: no lip morphs exist in this GLB)
VISEMES = {'A': 14.0, 'E': 6.0, 'I': 4.0, 'O': 10.0, 'U': 7.0, 'MBP': 0.0, 'FV': 2.0, 'S': 3.0}
for name, deg in VISEMES.items():
    N = 21  # 0.7 s
    env = np.array([min(1.0, max(0.0, (fi / FPS) / 0.18)) if fi / FPS < 0.42
                    else max(0.0, 1 - (fi / FPS - 0.42) / 0.28) for fi in range(N)])
    prof = deg * env * env * (3 - 2 * env)
    times_full = np.array([[i / FPS] for i in range(N)])
    vals = np.array([qnorm(qmul(JAW_CLOSED, qaxis(X, -float(d)))) for d in prof])
    in_acc = append_times(times_full)
    out_acc = append_accessor(js, binchunk, vals, 'VEC4', 5126)
    js['animations'].append({'name': f'viseme_{name}_procedural_jawonly',
        'channels': [{'sampler': 0, 'target': {'node': JAW, 'path': 'rotation'}}],
        'samplers': [{'input': in_acc, 'output': out_acc, 'interpolation': 'LINEAR'}],
        'extras': {'frames': N, 'fps': FPS, 'loop': False, 'jaw_open_deg': deg,
                   'description': 'Procedural jaw-only viseme. No lip/viseme morphs exist in this GLB (only blink_L/blink_R on Eyes); mouth shape beyond jaw opening is not represented.'}})
    print('added viseme', name, deg)

# viseme sequence demo on idle_r4 body
N, frames, static = extract('idle')
loop_blend(frames, 12); foot_plant(frames, 'stand'); cape_scale_cap(frames)
seq = ['A', 'E', 'I', 'O', 'U', 'MBP', 'FV', 'S']
prof = np.zeros(N)
for si, name in enumerate(seq):
    deg = VISEMES[name]; start = int(si * 0.45 * FPS)
    for fi in range(N):
        t = fi / FPS - si * 0.45
        if 0 <= t < 0.45:
            env = min(1.0, t / 0.12) if t < 0.30 else max(0.0, 1 - (t - 0.30) / 0.15)
            prof[fi] = deg * env * env * (3 - 2 * env) if deg else 0.0
set_jaw_open(frames, prof, JAW_CLOSED)
write_clip('viseme_sequence_procedural', frames, static, blink_weights(N, [0.2, 3.7]),
           {'frames': N + 1, 'fps': FPS, 'loop': True, 'derived_from': 'idle_r4 body',
            'description': 'Procedural jaw-only viseme sequence A E I O U MBP FV S, 0.45s each, on idle_r4 body with blinks. No lip morphs exist; jaw opening only.'})
report['clips']['viseme_sequence_procedural'] = {'sequence': seq, 'jaw_deg': VISEMES}

save_glb(DST, js, binchunk)
json.dump(report, open(OUT + '/reports/build_report.json', 'w'), indent=1)
print('saved', DST, os.path.getsize(DST), 'anims', [a['name'] for a in js['animations']])
