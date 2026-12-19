"""Lane A pipeline: collider spec -> XPBD sim -> metrics -> idle-fixed GLB
-> proof video + contact sheet. Nothing pushed; parent lands."""
import os, sys, json, hashlib, subprocess, ctypes, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cape_core import *
from glb_lib import load_glb, save_glb, append_accessor
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont

t0 = time.time()
os.makedirs(LANE + '/proof', exist_ok=True); os.makedirs(LANE + '/reports', exist_ok=True)
m = prep(Fast(SRC))
spec = measure_colliders(m)
json.dump({'source_glb': SRC, 'method': 'capsule/sphere per bone; radius = percentile of '
           'distance from dominantly-weighted body verts to bind bone segment + margin; '
           'torso lower percentile so cape is not floated off the back',
           'colliders': spec}, open(LANE + '/collider_rig_spec.json', 'w'), indent=1)
print('colliders', [(c['name'], c['radius_x_m'], c['radius_z_m']) for c in spec], flush=True)

CLIPS = [  # key, clip, pose kwargs, frames
    ('idle_default_fixed', 'idle_default_r7', dict(idle_fix=True), 60),
    ('walk_default_fixed', 'walk_default_r7', dict(spine_fix=True), 33),
    ('talk_gesture_r7', 'talk_gesture_r7', {}, 60),
    ('wave_r7', 'wave_r7', {}, 60),
    ('run_r7', 'run_r7', {}, 46),
    ('walk_campy_OPTION', 'campy walk', {}, 33),
]
cloth = CapeCloth(m, spec)
print('cape verts', len(cloth.bind), 'edges', len(cloth.edges), 'bend', len(cloth.bend),
      'pinned', int((cloth.pin_w > 0.99).sum()), flush=True)
att = np.where(cloth.bind[:, 1] >= 1.25)[0]
collar = np.where(cloth.bind[:, 1] > 1.42)[0]
bsub = np.where(m.meshes[0]['pos'][:, 1] > 0.80)[0][::2]

def clip_frames(clip, kw, n):
    frames, worlds, shipped = [], [], []
    dur = float(m.clip(clip)[0][-1])
    for fi in range(n):
        t = (fi / 30.0) % dur
        world, mw = pose(m, clip, t, **kw)
        JM = m.joint_matrices(world).astype(np.float32)
        guide, _ = skin_fast(m, 1, JM, mw.get(cape_node(m)) if mw else None)
        frames.append({'guide': guide.astype(float), 'seg': collider_segments(m, spec, world)})
        worlds.append((world, mw, t))
        sw, smw = m.pose_at(clip, t)
        SJM = m.joint_matrices(sw).astype(np.float32)
        sg, _ = skin_fast(m, 1, SJM, smw.get(cape_node(m)) if smw else None)
        shipped.append(sg.astype(float))
    return frames, worlds, shipped

def pen_metrics(positions, frames):
    """Collider penetration, all / attachment / free cape."""
    rows = []
    for x, fr in zip(positions, frames):
        cl, _ = collider_clearance(x, fr['seg'])
        rows.append(cl)
    cl = np.array(rows)
    free = cloth.pin_w < 0.5
    f = lambda sel: {'pen_pct': round(float((cl[:, sel] < -0.002).mean() * 100), 3),
                     'pen_worst_frame_pct': round(float((cl[:, sel] < -0.002).mean(1).max() * 100), 3),
                     'max_depth_mm': round(float(max(0, -cl[:, sel].min()) * 1000), 1),
                     'mean_clearance_mm': round(float(cl[:, sel].mean() * 1000), 1)}
    return {'all_cape': f(np.ones(len(cloth.bind), bool)),
            'attachment_y>=1.25': f(np.isin(np.arange(len(cloth.bind)), att)),
            'free_cape': f(free)}

def body_sd_metrics(positions, worlds):
    """Round-8 method: signed distance attachment cape to nearest body vert."""
    sds = []
    for k in range(0, len(positions), 3):
        world, mw, t = worlds[k]
        JM = m.joint_matrices(world).astype(np.float32)
        bp, bn = skin_fast(m, 0, JM, mw.get(140) if mw else None)
        bp, bn = bp[bsub].astype(float), bn[bsub].astype(float)
        keep = (bp[:, 1] > 0.92) & (bp[:, 1] < 1.72) & (np.abs(bp[:, 0]) < 0.62)
        bp, bn = bp[keep], bn[keep]
        tree = cKDTree(bp)
        cp = positions[k][att]
        _, ii = tree.query(cp, workers=2)
        sds.append(np.einsum('ij,ij->i', cp - bp[ii], bn[ii]))
    sd = np.array(sds)
    col_mask = cloth.bind[att, 1] > 1.42
    return {'att_pen_pct': round(float((sd < -0.005).mean() * 100), 2),
            'att_max_depth_mm': round(float(max(0, -sd.min()) * 1000), 1),
            'collar_gap40_pct': round(float((sd[:, col_mask] > 0.04).mean() * 100), 2),
            'collar_mean_sd_mm': round(float(sd[:, col_mask].mean() * 1000), 1)}

results, sims, worlds_all = {}, {}, {}
for key, clip, kw, n in CLIPS:
    frames, worlds, shipped = clip_frames(clip, kw, n)
    before = [fr['guide'] for fr in frames]
    after, stats = cloth.simulate(frames)
    sims[key] = after; worlds_all[key] = worlds
    edge_l = np.linalg.norm(after[-1][cloth.edges[:, 0]] - after[-1][cloth.edges[:, 1]], axis=1)
    stretch = edge_l / np.maximum(cloth.rest, 1e-9)
    results[key] = {
        'clip': clip, 'pose_fix': str(kw), 'frames': n,
        'collider_penetration_shipped_drape': pen_metrics(shipped, frames),
        'collider_penetration_before': pen_metrics(before, frames),
        'collider_penetration_after': pen_metrics(after, frames),
        'body_signed_dist_attachment_before': body_sd_metrics(before, worlds),
        'body_signed_dist_attachment_after': body_sd_metrics(after, worlds),
        'edge_stretch_last_frame': {'p50': round(float(np.percentile(stretch, 50)), 3),
                                    'p95': round(float(np.percentile(stretch, 95)), 3),
                                    'p99': round(float(np.percentile(stretch, 99)), 3)},
        'self_collision_pairs_pushed_total': int(sum(s['self_collision_pairs_pushed'] for s in stats)),
        'contact_verts_mean': round(float(np.mean([s['contact_verts'] for s in stats])), 1),
    }
    r = results[key]
    print(key, 'collider pen free before->after',
          r['collider_penetration_shipped_drape']['free_cape']['pen_pct'], 'guide',
          r['collider_penetration_before']['free_cape']['pen_pct'], '->',
          r['collider_penetration_after']['free_cape']['pen_pct'],
          '| att body pen', r['body_signed_dist_attachment_before']['att_pen_pct'], '->',
          r['body_signed_dist_attachment_after']['att_pen_pct'],
          '| edge p95', r['edge_stretch_last_frame']['p95'], flush=True)
    np.savez_compressed(f'{LANE}/reports/sim_{key}.npz',
                        after=np.array(after, np.float32))

# idle pose metrics before/after + campy reference
idle_pm = {}
for label, clip, kw in [('idle_default_r7_BEFORE', 'idle_default_r7', {}),
                         ('idle_default_fixed_AFTER', 'idle_default_r7', dict(idle_fix=True)),
                         ('idle_r6_clothsim_round8_shown', 'idle_r6_clothsim', {}),
                         ('walk_campy_OPTION', 'campy walk', {}),
                         ('walk_default_r7_BEFORE', 'walk_default_r7', {}),
                         ('walk_default_fixed_AFTER', 'walk_default_r7', dict(spine_fix=True))]:
    rows = [pose_metrics(m, pose(m, clip, t, **kw)[0])
            for t in np.linspace(0, float(m.clip(clip)[0][-1]), 13)]
    idle_pm[label] = {k: round(float(np.mean([r[k] for r in rows])), 2) for k in rows[0]}
print(json.dumps(idle_pm, indent=1), flush=True)

# ---------------- bake GLB variant with labelled clips ----------------
def mat_to_quat(R):
    tr = np.trace(R)
    if tr > 0:
        s = np.sqrt(tr + 1) * 2; q = np.array([(R[2,1]-R[1,2])/s, (R[0,2]-R[2,0])/s, (R[1,0]-R[0,1])/s, s/4])
    elif R[0,0] > R[1,1] and R[0,0] > R[2,2]:
        s = np.sqrt(1+R[0,0]-R[1,1]-R[2,2])*2; q = np.array([s/4, (R[0,1]+R[1,0])/s, (R[0,2]+R[2,0])/s, (R[2,1]-R[1,2])/s])
    elif R[1,1] > R[2,2]:
        s = np.sqrt(1+R[1,1]-R[0,0]-R[2,2])*2; q = np.array([(R[0,1]+R[1,0])/s, s/4, (R[1,2]+R[2,1])/s, (R[0,2]-R[2,0])/s])
    else:
        s = np.sqrt(1+R[2,2]-R[0,0]-R[1,1])*2; q = np.array([(R[0,2]+R[2,0])/s, (R[1,2]+R[2,1])/s, s/4, (R[1,0]-R[0,1])/s])
    return q / np.linalg.norm(q)

js, binchunk = load_glb(SRC)
parent = {}
for i, nd in enumerate(js['nodes']):
    for c in nd.get('children', []): parent[c] = i

def bake_fixed(src_clip, new_name, kw):
    """Bake corrected world pose (spine donor + arm align) as local TRS keys
    for every Spine descendant; other channels shared; cape morph weights
    channel taken from donor clip."""
    src_anim = [a for a in js['animations'] if a['name'] == src_clip][0]
    donor_clip = CAPE_DONOR[src_clip]
    donor_anim = [a for a in js['animations'] if a['name'] == donor_clip][0]
    dur = float(m.clip(src_clip)[0][-1]); nkeys = int(round(dur * 30)) + 1
    times = (np.arange(nkeys) / 30.0).astype(np.float32)
    time_acc = append_accessor(js, binchunk, times.reshape(-1, 1), 'SCALAR', 5126, minmax=True)
    changed = set(descendants(m, m.rig.name2idx['Spine']))
    samplers, channels = [], []
    for ch in src_anim['channels']:
        if ch['target']['node'] in changed and ch['target']['path'] in ('rotation', 'translation'):
            continue
        if ch['target']['node'] == cape_node(m) and ch['target']['path'] == 'weights':
            continue
        samplers.append(dict(src_anim['samplers'][ch['sampler']]))
        channels.append({'sampler': len(samplers) - 1, 'target': dict(ch['target'])})
    for ch in donor_anim['channels']:
        if ch['target']['node'] == cape_node(m) and ch['target']['path'] == 'weights':
            samplers.append(dict(donor_anim['samplers'][ch['sampler']]))
            channels.append({'sampler': len(samplers) - 1, 'target': dict(ch['target'])})
    worlds = [pose(m, src_clip, float(t), **kw)[0] for t in times]
    for node in sorted(changed):
        quats, trans = [], []
        for world in worlds:
            local = np.linalg.inv(world[parent[node]]) @ world[node]
            quats.append(mat_to_quat(local[:3, :3])); trans.append(local[:3, 3])
        quats = np.array(quats)
        for i in range(1, len(quats)):
            if quats[i] @ quats[i-1] < 0: quats[i] = -quats[i]
        acc = append_accessor(js, binchunk, quats.astype(np.float32), 'VEC4', 5126)
        samplers.append({'input': time_acc, 'output': acc, 'interpolation': 'LINEAR'})
        channels.append({'sampler': len(samplers) - 1, 'target': {'node': node, 'path': 'rotation'}})
        acc = append_accessor(js, binchunk, np.array(trans, np.float32), 'VEC3', 5126)
        samplers.append({'input': time_acc, 'output': acc, 'interpolation': 'LINEAR'})
        channels.append({'sampler': len(samplers) - 1, 'target': {'node': node, 'path': 'translation'}})
    js['animations'].append({'name': new_name, 'samplers': samplers, 'channels': channels})

bake_fixed('idle_default_r7', 'idle_default_fixed_dec19', dict(idle_fix=True))
bake_fixed('walk_default_r7', 'walk_default_fixed_dec19', dict(spine_fix=True))
for src_name, new_name in [('campy walk', 'walk_campy_bent_arms_OPTION_dec19')]:
    a = [x for x in js['animations'] if x['name'] == src_name][0]
    js['animations'].append({'name': new_name, 'samplers': [dict(s) for s in a['samplers']],
                             'channels': [{'sampler': c['sampler'], 'target': dict(c['target'])}
                                          for c in a['channels']]})
glb_out = LANE + '/cape-jones-tripo-rigged-idlefix-collider-dec19.glb'
save_glb(glb_out, js, binchunk)
sha = hashlib.sha256(open(glb_out, 'rb').read()).hexdigest()
m2 = Fast(glb_out)
verify = {'animations': len(m2.js['animations']),
          'new_clips': [a['name'] for a in m2.js['animations'][-3:]],
          'idle_default_fixed_dec19_pose': pose_metrics(m2, m2.pose_at('idle_default_fixed_dec19', 1.0)[0]),
          'walk_default_fixed_dec19_pose': pose_metrics(m2, m2.pose_at('walk_default_fixed_dec19', 0.5)[0]),
          'bytes': os.path.getsize(glb_out), 'sha256': sha}
print('GLB', verify, flush=True)

metrics = {'source_glb': SRC, 'collider_count': len(spec),
           'xpbd': {'substeps': 2, 'iterations': 4, 'gravity': -9.8, 'friction': 0.55,
                    'thickness_m': cloth.thickness, 'edges': int(len(cloth.edges)),
                    'bend_pairs': int(len(cloth.bend)),
                    'attachment_pinned_verts': int((cloth.pin_w > 0.99).sum()),
                    'self_collision': 'spatial-hash pairs, bind-neighbour exempt, min dist 12mm'},
           'idle_pose_metrics_mean': idle_pm, 'clips': results, 'glb_variant': verify,
           'elapsed_s': round(time.time() - t0)}
json.dump(metrics, open(LANE + '/metrics.json', 'w'), indent=1)
np.save(LANE + '/reports/worlds_keys.npy', np.array(list(worlds_all.keys())))
import pickle
pickle.dump({k: [(w, mw, t) for w, mw, t in v] for k, v in worlds_all.items()},
            open(LANE + '/reports/worlds.pkl', 'wb'))
print('metrics written, elapsed', round(time.time() - t0), flush=True)
