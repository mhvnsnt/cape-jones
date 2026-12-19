"""Before/after metrics for round-4 Cape Tripo clips. Samples the GLB directly."""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk import *

OUT = '/home/hatch/workspace/cape-pantera-round4/cape-tripo'
rig = Rig(OUT + '/cape-jones-tripo-rigged-round4.glb')
js, binchunk = rig.js, rig.bin
FPS = 30; TARGET = 0.016
CAPE_IDX = [i for i, n in enumerate(js['nodes']) if n.get('name', '').startswith('cape_')]
JAW = rig.name2idx['Jaw']
# closed jaw from idle static channel
_, d0 = rig.clip_frames('idle'); JAW_CLOSED = rig.sample(d0, JAW, 'rotation', 0)

PAIRS = [('idle', 'idle_r4'), ('talk_gesture', 'talk_gesture_r4'), ('wave', 'wave_r4'),
         ('react_laugh', 'react_laugh_r4'), ('run', 'run_r4'), ('walk_clean', 'walk_clean_r4'),
         ('bended up comedic arms and walk - fixed campy', 'bended up comedic arms and walk - fixed campy_r4'),
         ('bended up comedic arms and walk', 'bended up comedic arms and walk_r4')]

def frames_of(clip):
    times, data = rig.clip_frames(clip)
    # r4/walk clips carry an appended loop-duplicate key; originals cycle over all keys
    if clip.endswith('_r4') or clip == 'walk_clean' or clip.endswith(('walk', 'campy')):
        N = len(times) - 1
    else:
        N = len(times)
    frames = []
    for fi in range(N):
        t = fi / FPS
        frames.append({i: (rig.sample(data, i, 'translation', t),
                           qnorm(rig.sample(data, i, 'rotation', t)),
                           rig.sample(data, i, 'scale', t)) for i in range(len(rig.nodes))})
    return N, frames, data

def clip_metrics(clip):
    a = rig.clip(clip); N, frames, data = frames_of(clip)
    # loop gap from file keys
    gaps, tgaps = [], []
    for ch in a['channels']:
        v = accessor(js, binchunk, a['samplers'][ch['sampler']]['output']).astype(float)
        if len(v) < 2: continue
        if ch['target']['path'] == 'rotation': gaps.append(qangle(v[0], v[-1]))
        if ch['target']['path'] == 'translation': tgaps.append(np.linalg.norm(v[0] - v[-1]) * 100)
    toe = {s: [] for s in ('Left', 'Right')}; hips = []; lean = []
    cape_bot, cape_top = [], []
    for local in frames:
        w = rig.pose_local(local); m = metrics(rig, w)
        for s in toe: toe[s].append(rig.pos(w, s + 'ToeBase')[1])
        hips.append(rig.pos(w, 'Hips')[1]); lean.append(m['torso_fwd_lean_deg'])
        cape_bot.append(np.mean([rig.pos(w, f'cape_{r:02d}_7') for r in range(11)], axis=0))
        cape_top.append(np.mean([rig.pos(w, f'cape_{r:02d}_0') for r in range(11)], axis=0))
    out = {'cycle_frames': N, 'duration_s': round(N / FPS, 3),
           'loop_gap_rot_deg_max': round(float(max(gaps)), 3),
           'loop_gap_rot_deg_mean': round(float(np.mean(gaps)), 3),
           'loop_gap_trans_cm_max': round(float(max(tgaps)), 3),
           'hips_y_mean_m': round(float(np.mean(hips)), 4),
           'torso_fwd_lean_deg_mean': round(float(np.mean(lean)), 2)}
    for s in toe:
        t = np.array(toe[s]); stance = t < 0.055
        out[s + '_toe_min_m'] = round(float(t.min()), 4)
        out[s + '_stance_frames'] = int(stance.sum())
        out[s + '_stance_abs_err_cm_mean'] = round(float(np.mean(np.abs(t[stance] - TARGET)) * 100), 2) if stance.any() else None
        out[s + '_penetration_frames_toe_lt_8mm'] = int((t < 0.008).sum())
    min_toe = np.minimum(toe['Left'], toe['Right'])
    out['min_toe_mean_m'] = round(float(min_toe.mean()), 4)
    out['min_toe_max_m'] = round(float(min_toe.max()), 4)
    jaw = np.array([qangle(f[JAW][1], JAW_CLOSED) for f in frames])
    out['jaw_open_deg_max'] = round(float(jaw.max()), 2)
    out['jaw_open_deg_mean'] = round(float(jaw.mean()), 2)
    # blink weights
    bw = None
    for ch in a['channels']:
        if ch['target']['path'] == 'weights':
            v = accessor(js, binchunk, a['samplers'][ch['sampler']]['output']).astype(float).flatten()
            bw = v[::2]
    out['blink_weight_max'] = round(float(bw.max()), 3) if bw is not None else 0.0
    out['blink_peaks_gt_0.9'] = int(sum(1 for i in range(len(bw)) if bw[i] > 0.9 and (i == 0 or bw[i-1] <= 0.9))) if bw is not None else 0
    # cape scale
    scales = []
    for ch in a['channels']:
        if ch['target']['path'] == 'scale' and ch['target']['node'] in CAPE_IDX:
            scales.append(accessor(js, binchunk, a['samplers'][ch['sampler']]['output']).astype(float))
    S = np.concatenate(scales, axis=0); dev = np.abs(S - 1)
    out['cape_scale_dev_max_pct'] = round(float(dev.max() * 100), 1)
    out['cape_scale_dev_p99_pct'] = round(float(np.percentile(dev, 99) * 100), 1)
    out['cape_scale_frac_gt20pct'] = round(float(np.mean(dev > 0.20)), 5)
    cb = np.mean(cape_bot, axis=0); ct = np.mean(cape_top, axis=0)
    out['cape_bottom_row_mean_pos_m'] = [round(float(x), 3) for x in cb]
    out['cape_top_row_mean_pos_m'] = [round(float(x), 3) for x in ct]
    return out

# distortion (skinned edge stretch), subset of frames
skin = js['skins'][0]; joints = skin['joints']
IBM = accessor(js, binchunk, skin['inverseBindMatrices']).astype(np.float64).reshape(-1, 4, 4)
IBM = np.transpose(IBM, (0, 2, 1))
def mesh_data(name):
    mi = [i for i, m in enumerate(js['meshes']) if m['name'] == name][0]
    p = js['meshes'][mi]['primitives'][0]
    pos = accessor(js, binchunk, p['attributes']['POSITION']).astype(np.float64)
    J = accessor(js, binchunk, p['attributes']['JOINTS_0']).astype(int)
    W = accessor(js, binchunk, p['attributes']['WEIGHTS_0']).astype(np.float64)
    idx = accessor(js, binchunk, p['indices']).flatten().astype(int).reshape(-1, 3)
    edges = np.unique(np.sort(np.vstack([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]]), axis=1), axis=0)
    L0 = np.linalg.norm(pos[edges[:, 0]] - pos[edges[:, 1]], axis=1) + 1e-9
    return pos, J, W, edges, L0
MESHES = {n: mesh_data(n) for n in ('CapeJones_Body', 'CapeJones_Cape')}
def deform(pos, J, W, jm):
    out = np.zeros_like(pos)
    for c in range(0, len(pos), 8192):
        pc, Jc, Wc = pos[c:c+8192], J[c:c+8192], W[c:c+8192]
        M = jm[Jc]
        ph = np.concatenate([pc, np.ones((len(pc), 1))], axis=1)
        tp = np.einsum('nkij,nj->nki', M, ph)[:, :, :3]
        out[c:c+8192] = np.sum(tp * Wc[:, :, None], axis=1)
    return out
def distortion(clip, step):
    N, frames, _ = frames_of(clip)
    stats = {n: {'tear_frac_max': 0, 'stretch_gt1.5_frac_max': 0} for n in MESHES}
    used = 0
    for fi in range(0, N, step):
        used += 1
        w = rig.pose_local(frames[fi])
        jm = np.array([w[joints[k]][2] @ IBM[k] for k in range(len(joints))])
        for n, (pos, J, W, edges, L0) in MESHES.items():
            d = deform(pos, J, W, jm)
            L = np.linalg.norm(d[edges[:, 0]] - d[edges[:, 1]], axis=1); ratio = L / L0
            stats[n]['tear_frac_max'] = max(stats[n]['tear_frac_max'], float(np.mean((ratio > 2.5) & ((L - L0) > 0.012))))
            stats[n]['stretch_gt1.5_frac_max'] = max(stats[n]['stretch_gt1.5_frac_max'], float(np.mean(ratio > 1.5)))
    return {'frames_sampled': used,
            **{n: {k: round(v, 5) for k, v in s.items()} for n, s in stats.items()}}

report = {'target_toe_y_m': TARGET, 'pairs': {}, 'distortion': {}}
for before, after in PAIRS:
    report['pairs'][after] = {'before_clip': before, 'before': clip_metrics(before), 'after': clip_metrics(after)}
    b, a_ = report['pairs'][after]['before'], report['pairs'][after]['after']
    print(after, '| loopgap', b['loop_gap_rot_deg_max'], '->', a_['loop_gap_rot_deg_max'],
          '| toeLmin', b['Left_toe_min_m'], '->', a_['Left_toe_min_m'],
          'toeRmin', b['Right_toe_min_m'], '->', a_['Right_toe_min_m'],
          '| stanceErrL cm', b['Left_stance_abs_err_cm_mean'], '->', a_['Left_stance_abs_err_cm_mean'],
          '| jawmax', b['jaw_open_deg_max'], '->', a_['jaw_open_deg_max'],
          '| blink', b['blink_weight_max'], '->', a_['blink_weight_max'], a_['blink_peaks_gt_0.9'],
          '| capeScaleDevMax%', b['cape_scale_dev_max_pct'], '->', a_['cape_scale_dev_max_pct'],
          '| capeBot z', b['cape_bottom_row_mean_pos_m'][2], '->', a_['cape_bottom_row_mean_pos_m'][2],
          'y', b['cape_bottom_row_mean_pos_m'][1], '->', a_['cape_bottom_row_mean_pos_m'][1], flush=True)
for clip, step in [('idle', 6), ('idle_r4', 6), ('walk_clean', 1), ('walk_clean_r4', 1),
                   ('bended up comedic arms and walk', 1), ('bended up comedic arms and walk_r4', 1),
                   ('run', 1), ('run_r4', 1)]:
    report['distortion'][clip] = distortion(clip, step)
    print('distortion', clip, report['distortion'][clip], flush=True)
json.dump(report, open(OUT + '/reports/metrics.json', 'w'), indent=1)
print('saved metrics.json')
