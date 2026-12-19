#!/usr/bin/env python3
"""Round 6 lane D: save current Cape Jones walk as "campy walk" and append a
pose-corrected default walk ("walk_default_r6") + corrected idle
("idle_default_r6") to a GLB.

Coordinator / lane A usage (apply to the final round-6 GLB, after brow/cape
work, without clobbering it):

    python3 apply_fix.py --in <round6.glb> --out <round6_walkfix.glb> \
        --report walk_fix_report.json

What it does, exactly:
  * APPEND-ONLY. Existing animations/meshes/morphs/materials/nodes and the
    original binary chunk are never modified (new accessors are appended).
    Talk/viseme/blink/mouth clips therefore cannot regress.
  * "campy walk" = deep copy of the source walk clip's channels/samplers
    (same accessors => byte-equivalent values, identical joint trajectories).
    The pre-existing "bended up comedic arms and walk" clips are untouched.
  * "walk_default_r6" / "idle_default_r6" = copies of the source walk/idle
    clips with ONLY these rotation channels rewritten per keyframe:
    Spine1, Spine2, Neck, and per side Shoulder, Arm, ShoulderHelper,
    ForeArm, Hand. Hips/legs/feet/root motion, cape bones, fingers, jaw,
    head, morph weights and all timing are the original channels verbatim.
  * Correction is a deterministic per-frame pose remap into humanoid/gait
    target ranges (see PARAMS + REPORT.md): arm swing re-centred so it
    swings forward AND back, abduction off the torso, elbow flex damped to
    a slight forward bend, forearm twist so the palm faces the thigh,
    wrist brought from a constant 90 deg sideways deviation to neutral,
    shoulder girdle retracted/levelled, small trunk-lean correction with
    neck counter-rotation so head orientation is preserved.
    Phase/timing come from the source clip (monotonic remaps), so the fix
    is safe to re-run on a newer GLB whose walk timing changed; re-running
    replaces clips named campy walk / walk_default_r6 / idle_default_r6
    only if --replace-existing is given (default: refuse to overwrite a
    *different* pre-existing clip with those names).
"""
import argparse, copy, hashlib, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from walk_pose import (Rig, load_glb, save_glb, append_accessor, accessor,
                       qmul, qconj, qnorm, qaxis, qrot, q_from_to, qangle,
                       unit, ang_between, pose_metrics, summarize,
                       swing_deg, abduct_deg, dir_from_swing_abduct,
                       palm_normal, palm_normal_local, world_of, FWD, UP)

PARAMS = {
    'walk': dict(
        swing_center_deg=0.0,          # re-centre arm swing about straight down
        swing_scale={'Left': 1.55, 'Right': 1.05},  # L swing was stunted/back-only
        swing_clamp_deg=(-24.0, 24.0),
        abduct_center_deg=10.0, abduct_damp=0.35, abduct_clamp_deg=(5.0, 16.0),
        elbow_center_deg=22.0, elbow_damp=0.35, elbow_clamp_deg=(13.0, 40.0),
        fore_abduct_offset_deg=-2.0,   # hand drifts slightly toward thigh
        wrist_dev_base_deg=2.0,        # slight natural flexion, not extension
        wrist_dev_per_elbow_deg=0.15,  # coupled to existing elbow phase
        hand_abduct_offset_deg=-1.0,
        palm_inward_target=0.95,       # palm faces thigh (anatomical neutral)
        shoulder_fwd_target_m=0.005, shoulder_above_target_m=0.035,
        shoulder_variation_damp=0.30,
        trunk_lean_delta_deg=3.1,      # -0.6 mean -> ~+2.5 athletic walk lean
    ),
    'idle': dict(
        swing_center_deg=-1.0,
        swing_scale={'Left': 1.0, 'Right': 1.0},
        swing_clamp_deg=(-14.0, 14.0),
        abduct_center_deg=8.0, abduct_damp=0.35, abduct_clamp_deg=(4.0, 13.0),
        elbow_center_deg=18.0, elbow_damp=0.50, elbow_clamp_deg=(11.0, 28.0),
        fore_abduct_offset_deg=-2.0,
        wrist_dev_base_deg=3.0,
        wrist_dev_per_elbow_deg=0.15,
        hand_abduct_offset_deg=-1.0,
        palm_inward_target=0.95,
        shoulder_fwd_target_m=0.0, shoulder_above_target_m=0.030,
        shoulder_variation_damp=0.30,
        trunk_lean_delta_deg=-1.1,     # 2.6 mean -> ~+1.5 upright idle
    ),
}

MODIFIED_NODES = ['Spine1', 'Spine2', 'Neck',
                  'LeftShoulder', 'LeftArm', 'LeftShoulderHelper',
                  'LeftForeArm', 'LeftHand',
                  'RightShoulder', 'RightArm', 'RightShoulderHelper',
                  'RightForeArm', 'RightHand']

def clamp(v, lo, hi): return float(min(hi, max(lo, v)))

def twist_delta(axis, current_vec, desired_vec):
    """Quaternion rotating about `axis` taking current_vec toward desired_vec
    (both projected perpendicular to axis)."""
    a = unit(axis)
    c = current_vec - a*np.dot(current_vec, a)
    d = desired_vec - a*np.dot(desired_vec, a)
    if np.linalg.norm(c) < 1e-9 or np.linalg.norm(d) < 1e-9:
        return np.array([0., 0., 0., 1.]), 0.0
    c, d = unit(c), unit(d)
    ang = float(np.degrees(np.arctan2(np.dot(np.cross(c, d), a), np.dot(c, d))))
    return qaxis(a, ang), ang

def correct_frame(rig, local_in, stats, par):
    """Return corrected local dict for one frame. `stats` holds source-clip
    means used for re-centring (so the remap preserves phase)."""
    local = {i: (t.copy(), q.copy(), s.copy()) for i, (t, q, s) in local_in.items()}
    world0 = rig.pose_local(local)
    head_wq0 = rig.wq(world0, 'Head').copy()

    # 1) trunk lean: pitch Spine1+Spine2 forward by delta/2 each (world X axis;
    #    +rotation about +X tips +Y toward +Z = backward, so use -delta)
    d = par['trunk_lean_delta_deg']
    for name in ('Spine1', 'Spine2'):
        from walk_pose import apply_world_delta_fast as apply_world_delta
        apply_world_delta(rig, local, name, qaxis([1, 0, 0], -d/2.0))
    # neck counter-rotation: restore original head world orientation exactly
    from walk_pose import apply_world_delta_fast as apply_world_delta
    delta = qnorm(qmul(head_wq0, qconj(world_of(rig, local, 'Head')[1])))
    apply_world_delta(rig, local, 'Neck', delta)

    applied = {}
    m0 = pose_metrics(rig, world0, local_in)
    for side in ('Left', 'Right'):
        sgn = -1.0 if side == 'Left' else 1.0
        st = stats[side]
        # --- target angles from source pose (monotonic remap = phase kept)
        swing = clamp(par['swing_center_deg'] +
                      (m0[side+'_upper_swing_deg'] - st['swing_mean']) *
                      par['swing_scale'][side], *par['swing_clamp_deg'])
        abduct = clamp(par['abduct_center_deg'] +
                       (m0[side+'_upper_abduct_deg'] - st['abduct_mean']) *
                       par['abduct_damp'], *par['abduct_clamp_deg'])
        elbow = clamp(par['elbow_center_deg'] +
                      (m0[side+'_elbow_flex_deg'] - st['elbow_mean']) *
                      par['elbow_damp'], *par['elbow_clamp_deg'])
        fore_swing = swing + elbow
        fore_abduct = abduct + par['fore_abduct_offset_deg']
        wrist_dev = par['wrist_dev_base_deg'] + \
            (elbow - par['elbow_center_deg']) * par['wrist_dev_per_elbow_deg']
        hand_swing = fore_swing + wrist_dev
        hand_abduct = fore_abduct + par['hand_abduct_offset_deg']

        # 2) shoulder girdle: retract + level the Arm joint about Shoulder origin
        chest = world_of(rig, local, 'Spine2')[0]
        sh_origin = world_of(rig, local, side+'Shoulder')[0]
        arm_joint = world_of(rig, local, side+'Arm')[0]
        fwd_t = par['shoulder_fwd_target_m'] + \
            (m0[side+'_arm_joint_fwd_of_chest_m'] - st['sh_fwd_mean']) * \
            par['shoulder_variation_damp']
        above_t = par['shoulder_above_target_m'] + \
            (m0[side+'_arm_joint_above_chest_m'] - st['sh_above_mean']) * \
            par['shoulder_variation_damp']
        desired = np.array([arm_joint[0], chest[1] + above_t, chest[2] - fwd_t])
        off_cur = arm_joint - sh_origin
        off_des = desired - sh_origin
        off_des = unit(off_des) * np.linalg.norm(off_cur)  # rigid clavicle
        apply_world_delta(rig, local, side+'Shoulder',
                          q_from_to(off_cur, off_des))

        # 3) upper arm direction (swing + abduction); helper gets same delta
        upper_cur = unit(world_of(rig, local, side+'ForeArm')[0] -
                         world_of(rig, local, side+'Arm')[0])
        upper_tgt = dir_from_swing_abduct(swing, abduct, side)
        delta = q_from_to(upper_cur, upper_tgt)
        apply_world_delta(rig, local, side+'Arm', delta)
        apply_world_delta(rig, local, side+'ShoulderHelper', delta)

        # 4) forearm direction (elbow flex forward, slight inward drift)
        fore_cur = unit(world_of(rig, local, side+'Hand')[0] -
                        world_of(rig, local, side+'ForeArm')[0])
        fore_tgt = dir_from_swing_abduct(fore_swing, fore_abduct, side)
        apply_world_delta(rig, local, side+'ForeArm',
                          q_from_to(fore_cur, fore_tgt))

        # 5) forearm twist (pronation correction): palm -> facing thigh.
        #    Desired palm normal: inward (-sgn X) blended with slight forward.
        pn, _ = palm_normal_local(rig, local, side)
        fore_dir = unit(world_of(rig, local, side+'Hand')[0] -
                        world_of(rig, local, side+'ForeArm')[0])
        inward = np.array([-sgn, 0., 0.])
        desired_palm = unit(inward * par['palm_inward_target'] +
                            FWD * np.sqrt(max(0.0, 1-par['palm_inward_target']**2)))
        delta, twist_ang = twist_delta(fore_dir, pn, desired_palm)
        apply_world_delta(rig, local, side+'ForeArm', delta)
        applied[side+'_forearm_twist_deg'] = twist_ang

        # 6) wrist: hand direction neutral continuation of forearm
        _, hand_cur = palm_normal_local(rig, local, side)
        hand_tgt = dir_from_swing_abduct(hand_swing, hand_abduct, side)
        apply_world_delta(rig, local, side+'Hand',
                          q_from_to(hand_cur, hand_tgt))
        # 7) residual hand twist so palm stays facing thigh
        pn, hand_dir = palm_normal_local(rig, local, side)
        delta, tw = twist_delta(hand_dir, pn, desired_palm)
        apply_world_delta(rig, local, side+'Hand', delta)
        applied[side+'_hand_residual_twist_deg'] = tw
        applied[side+'_target'] = dict(swing=swing, abduct=abduct, elbow=elbow,
                                       fore_swing=fore_swing, wrist_dev=wrist_dev)
    return local, applied

def clip_stats(rig, frames):
    rows = [pose_metrics(rig, rig.pose_local(fr), fr) for fr in frames]
    stats = {}
    for side in ('Left', 'Right'):
        stats[side] = {
            'swing_mean': float(np.mean([r[side+'_upper_swing_deg'] for r in rows])),
            'abduct_mean': float(np.mean([r[side+'_upper_abduct_deg'] for r in rows])),
            'elbow_mean': float(np.mean([r[side+'_elbow_flex_deg'] for r in rows])),
            'sh_fwd_mean': float(np.mean([r[side+'_arm_joint_fwd_of_chest_m'] for r in rows])),
            'sh_above_mean': float(np.mean([r[side+'_arm_joint_above_chest_m'] for r in rows])),
        }
    return stats, rows

def build_corrected_clip(rig, js, binchunk, source_name, new_name, kind):
    """Append corrected copy of source clip. Returns (report dict, frames)."""
    src = rig.clip(source_name)
    assert src is not None, f'source clip {source_name!r} missing'
    times, frames = rig.clip_frames(source_name)
    stats, rows_before = clip_stats(rig, frames)
    par = PARAMS[kind]
    corrected, applied = [], []
    for fr in frames:
        loc, app = correct_frame(rig, fr, stats, par)
        corrected.append(loc); applied.append(app)
    rows_after = [pose_metrics(rig, rig.pose_local(fr), fr) for fr in corrected]

    new_anim = copy.deepcopy(src)
    new_anim['name'] = new_name
    # rewrite rotation samplers for modified nodes with appended accessors;
    # every other channel keeps the original sampler/accessors verbatim.
    mod_idx = {rig.name2idx[n]: n for n in MODIFIED_NODES}
    for ch in new_anim['channels']:
        node = ch['target']['node']
        if ch['target']['path'] == 'rotation' and node in mod_idx:
            qs = np.array([fr[node][1] for fr in corrected])
            # sign continuity for interpolation
            for k in range(1, len(qs)):
                if np.dot(qs[k], qs[k-1]) < 0: qs[k] = -qs[k]
            acc = append_accessor(js, binchunk, qs.astype(np.float32), 'VEC4')
            samp = new_anim['samplers'][ch['sampler']]
            assert len(qs) == accessor(js, binchunk, samp['input']).shape[0], \
                f'{mod_idx[node]} key count != frame count'
            samp['output'] = acc
    js.setdefault('animations', []).append(new_anim)
    rep = {
        'source': source_name, 'new_clip': new_name, 'frames': len(frames),
        'duration_s': float(times[-1]), 'params': {k: v for k, v in par.items()},
        'source_means': stats,
        'forearm_twist_deg': {s: summarize([{ 'v': a[s+'_forearm_twist_deg']}
                                           for a in applied])['v']
                              for s in ('Left', 'Right')},
        'before': summarize(rows_before), 'after': summarize(rows_after),
    }
    return rep, corrected

def duplicate_clip(rig, js, source_name, new_name):
    src = rig.clip(source_name)
    assert src is not None, f'source clip {source_name!r} missing'
    dup = copy.deepcopy(src); dup['name'] = new_name
    js.setdefault('animations', []).append(dup)
    return dup

def pick_source(rig, preferred, fallbacks):
    for name in [preferred] + fallbacks:
        if rig.clip(name) is not None: return name
    raise SystemExit(f'none of {[preferred]+fallbacks} found; clips present: '
                     f'{[a["name"] for a in rig.js.get("animations", [])]}')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='inp', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--report', default=None)
    ap.add_argument('--source-walk', default='walk_clean_r5_capepush')
    ap.add_argument('--source-idle', default='idle_r5_capepush')
    ap.add_argument('--replace-existing', action='store_true',
                    help='replace pre-existing campy walk / walk_default_r6 / '
                         'idle_default_r6 clips instead of refusing')
    args = ap.parse_args()

    js, binchunk = load_glb(args.inp)
    orig_bin_len = len(binchunk)
    orig_anims = copy.deepcopy(js.get('animations', []))
    rig = Rig(js, binchunk)
    walk_src = pick_source(rig, args.source_walk,
                           ['walk_clean_r4', 'walk_clean', 'walk'])
    idle_src = pick_source(rig, args.source_idle, ['idle_r4', 'idle'])

    new_names = ['campy walk', 'walk_default_r6', 'idle_default_r6']
    existing = [n for n in new_names if rig.clip(n) is not None]
    if existing and not args.replace_existing:
        raise SystemExit(f'clips already exist {existing}; pass '
                         f'--replace-existing to rebuild them')
    if existing:
        js['animations'] = [a for a in js['animations']
                            if a['name'] not in new_names]
        rig = Rig(js, binchunk)

    duplicate_clip(rig, js, walk_src, 'campy walk')
    walk_rep, _ = build_corrected_clip(rig, js, binchunk, walk_src,
                                       'walk_default_r6', 'walk')
    idle_rep, _ = build_corrected_clip(rig, js, binchunk, idle_src,
                                       'idle_default_r6', 'idle')

    # append-only guarantee
    assert bytes(binchunk[:orig_bin_len]) == bytes(load_glb(args.inp)[1][:orig_bin_len])
    kept = [a for a in js['animations'] if a['name'] not in new_names]
    assert kept == [a for a in orig_anims if a['name'] not in new_names], \
        'pre-existing animation JSON changed!'
    save_glb(args.out, js, binchunk)
    report = {
        'input': args.inp, 'output': args.out,
        'input_sha256': hashlib.sha256(open(args.inp, 'rb').read()).hexdigest(),
        'output_sha256': hashlib.sha256(open(args.out, 'rb').read()).hexdigest(),
        'output_bytes': os.path.getsize(args.out),
        'walk_source': walk_src, 'idle_source': idle_src,
        'clips_added': new_names,
        'pre_existing_clips_unchanged': len(kept),
        'original_binary_prefix_preserved_bytes': orig_bin_len,
        'walk': walk_rep, 'idle': idle_rep,
    }
    if args.report:
        json.dump(report, open(args.report, 'w'), indent=1)
    print(f"campy walk  <- {walk_src} (exact duplicate)")
    print(f"walk_default_r6 <- {walk_src} corrected, {walk_rep['frames']} frames")
    print(f"idle_default_r6 <- {idle_src} corrected, {idle_rep['frames']} frames")
    print(f"wrote {args.out} ({report['output_bytes']} B) sha256 {report['output_sha256']}")

if __name__ == '__main__':
    main()
