"""Retarget real CMU mocap onto Cape Jones's FIXED full skeleton (arm fix, cj_arm_fix) for the M Spawn world.

Run:  python3 mspawn-world/tools/retarget_cmu_clips.py -- <rig.blend> <out.blend> <clips.json>   (bpy module)
      blender -b -P mspawn-world/tools/retarget_cmu_clips.py -- <rig.blend> <out.blend> <clips.json>

- Rig: 3d-assets/cape-jones-rig/cape_jones_rigged_w5r_clean.blend (52 deform bones: pelvis, spine_1, spine_2,
  chest, neck_1, neck_2, head, jaw, clavicles, upper arms, forearms, hands, 3-joint fingers, thighs, shins, feet, toes).
  Its arm chain is the repaired one (W5R-ARM-JOINTS-DEFECT-READ-FIRST.md); the shared guard refuses the raw chain.
- Retarget math: the repo's own retarget, production/guard-stance-v2-20261110/tools/cj_retarget.py
  (limb chains by bone direction incl. clavicles, torso/hips/head by world rotation), Tekken-style Alisa naming.
- Motion: 3d-assets/animation/mocap-cmu/ (CMU, free for commercial use): 140_06 idle, 02_01 walk,
  and an arm-raise found automatically in 13_26 / 18_08 for the remote press.
- Loops: walk = one full stride cut where the pose repeats; idle = a quiet span cross-faded end to start.
- Root: walk is made in place (the game moves him at the clip's own measured speed, so feet don't slide);
  vertical bob is kept.
The .blend inputs are opened read-only; nothing in the repo blend is changed.
"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Vector, Quaternion

argv = sys.argv[sys.argv.index('--') + 1:]
RIG_BLEND, OUT_BLEND, OUT_JSON = argv[:3]
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'production/guard-stance-v2-20261110/tools'))
MOCAP = os.path.join(REPO, '3d-assets/animation/mocap-cmu')
bpy.ops.wm.open_mainfile(filepath=RIG_BLEND)
import cj_retarget as R

tgt = bpy.data.objects['CapeJones_Rig']
R.prep_target(tgt)                       # refuses the raw (H-arm) chain; this rig carries cj_arm_fix
assert 'cj_arm_fix' in tgt.data.keys()
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_viewport = True   # armature-only evaluation (fast)
sc = bpy.context.scene
RENAME = {'LowerBack': 'Spine', 'Spine': 'Spine1', 'Spine1': 'Spine2'}   # CMU -> the Alisa names cj_retarget maps
FPS_IN, STEP = 120, 4                    # 120 fps mocap -> 30 fps clips

def import_bvh(name):
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=os.path.join(MOCAP, name + '.bvh'), global_scale=0.056444,
                            axis_forward='-Z', axis_up='Y', rotate_mode='NATIVE', update_scene_fps=False,
                            update_scene_duration=False, use_fps_scale=False)
    src = [o for o in bpy.data.objects if o not in before][0]
    bpy.context.view_layer.objects.active = src
    bpy.ops.object.mode_set(mode='EDIT')
    for eb in src.data.edit_bones:
        if eb.name in RENAME: eb.name = RENAME[eb.name] + '__tmp'
    for eb in src.data.edit_bones:
        if eb.name.endswith('__tmp'): eb.name = eb.name[:-5]
    bpy.ops.object.mode_set(mode='OBJECT')
    return src

def joints(src, f, names):
    sc.frame_set(f); bpy.context.view_layer.update()
    sw = src.matrix_world
    return {n: np.array(sw @ src.pose.bones[n].head) for n in names}

def face_forward(src, frame, travel=None):
    """Rotate the source about Z so it faces the rig's forward (-Y). travel: use the walking direction."""
    if travel is None:
        j = joints(src, frame, ['LeftUpLeg', 'RightUpLeg'])
        left = j['LeftUpLeg'] - j['RightUpLeg']; fwd = np.cross(left, [0, 0, 1.0])
    else:
        fwd = travel
    ang = math.atan2(fwd[0], -fwd[1])        # angle from -Y
    src.rotation_mode = 'XYZ'; src.rotation_euler.z -= ang
    bpy.context.view_layer.update()

KEYJ = ['Hips', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot', 'LeftArm', 'LeftForeArm',
        'LeftHand', 'RightArm', 'RightForeArm', 'RightHand', 'Head']
def pose_feats(src, frames):
    out = []
    for f in frames:
        j = joints(src, f, KEYJ); h = j['Hips']
        out.append(np.concatenate([j[n] - h for n in KEYJ[1:]]))
    return np.array(out)

def best_loop(src, a0, a1, lmin, lmax):
    fr = list(range(a0, a1, 2)); F = pose_feats(src, fr); best = (1e9, None)
    for i, fa in enumerate(fr):
        for k in range(i + 1, len(fr)):
            L = fr[k] - fa
            if L < lmin: continue
            if L > lmax: break
            d = np.linalg.norm(F[i] - F[k])
            if d < best[0]: best = (d, (fa, fr[k]))
    return best

DELTA_DIR = {'LeftShoulder', 'RightShoulder'}
def bake(tgt, src, src_frames, dst_frames, ref_frames=None):
    """cj_retarget.bake (same math, same bone map), with one change for CMU sources: each clavicle follows the
    source clavicle's MOTION (shrug, reach), measured in the source chest's frame against that clip's own neutral
    (ref_frames), and applied to his level clavicle in his chest's frame. CMU's shoulder bone sits at a very
    different angle from his (and differs per subject), so copying its absolute direction hunches or drops his
    shoulders. Arms, legs and torso are unchanged from the repo retarget."""
    sc = bpy.context.scene; sw = src.matrix_world; tw = tgt.matrix_world
    hs = (sw @ src.data.bones["Head"].head_local).z; ht = (tw @ tgt.data.bones["head"].head_local).z; ratio = ht / hs
    src_h0 = sw @ src.data.bones["Hips"].head_local; tgt_h0 = tw @ tgt.data.bones["pelvis"].head_local
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_viewport]
    for o in meshes: o.hide_viewport = True
    def clav_local(s_):
        spb = src.pose.bones[s_]; c = src.pose.bones[R.CH[s_]]
        d = ((sw @ c.head) - (sw @ spb.head)).normalized()
        return (sw.to_3x3() @ src.pose.bones['Spine2'].matrix.to_3x3()).inverted() @ d
    ref = {}
    for s_ in DELTA_DIR:
        acc = Vector((0, 0, 0))
        for f in (ref_frames or src_frames):
            sc.frame_set(int(f)); bpy.context.view_layer.update(); acc += clav_local(s_)
        ref[s_] = acc.normalized()
    for sf, df in zip(src_frames, dst_frames):
        sc.frame_set(int(sf)); bpy.context.view_layer.update()
        for s_, t in R.M:
            spb = src.pose.bones[s_]; tpb = tgt.pose.bones[t]; rest_w = tw @ tpb.bone.matrix_local
            trest = (tw.to_3x3() @ (tpb.bone.tail_local - tpb.bone.head_local)).normalized()
            if s_ in R.CH:
                c = src.pose.bones[R.CH[s_]]; sd = ((sw @ c.head) - (sw @ spb.head)).normalized()
                if s_ in DELTA_DIR:
                    q = ref[s_].rotation_difference(clav_local(s_))
                    tch = tgt.pose.bones['chest']
                    rc_rest = (tw @ tch.bone.matrix_local).to_3x3(); rc = (tw @ tch.matrix).to_3x3()
                    sd = rc @ (q @ (rc_rest.inverted() @ trest))
                Rm = trest.rotation_difference(sd).to_matrix() @ rest_w.to_3x3()
            else:
                sr = (sw @ spb.bone.matrix_local).to_3x3(); sp = (sw @ spb.matrix).to_3x3(); Rm = (sp @ sr.inverted()) @ rest_w.to_3x3()
            pos = tw @ tpb.head
            if t == "pelvis": pos = tgt_h0 + ((sw @ spb.head) - src_h0) * ratio
            tpb.matrix = tw.inverted() @ (Matrix.Translation(pos) @ Rm.to_4x4()); bpy.context.view_layer.update()
            tpb.keyframe_insert("rotation_quaternion", frame=df)
            if t == "pelvis": tpb.keyframe_insert("location", frame=df)
    for o in meshes: o.hide_viewport = False
    src.hide_viewport = True; src.hide_render = True
    return ratio

clips = {}
def fcurves(act):
    if hasattr(act, 'fcurves'): return list(act.fcurves)          # Blender 4.x
    out = []                                                        # Blender 5: layered actions
    for l in act.layers:
        for st in l.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
def bake_clip(name, src, f0, f1, act_name, inplace=False, loop=False, face=True, ref_frames=None):
    if face:   # face the rig's forward at the clip's own first frame (people turn during long takes)
        src.rotation_euler.z = 0.0; bpy.context.view_layer.update(); face_forward(src, f0)
    tgt.animation_data_create(); act = bpy.data.actions.new(act_name); act.use_fake_user = True
    tgt.animation_data.action = act
    sf = list(range(f0, f1 + 1, STEP)); df = list(range(1, len(sf) + 1))
    # measured before baking (bake hides the source): travel speed and leg-length scale
    def legsum(o):
        b = o.data.bones
        return sum((b[n].tail_local - b[n].head_local).length for n in ('LeftUpLeg', 'LeftLeg'))
    tb = tgt.data.bones
    legratio = sum((tb[n].tail_local - tb[n].head_local).length for n in ('thigh_L', 'shin_L')) / legsum(src)
    sc.frame_set(f0); bpy.context.view_layer.update(); a = np.array(src.matrix_world @ src.pose.bones['Hips'].head)
    sc.frame_set(f1); bpy.context.view_layer.update(); b = np.array(src.matrix_world @ src.pose.bones['Hips'].head)
    speed = float(np.linalg.norm((b - a)[:2]) * legratio / ((f1 - f0) / FPS_IN))
    ratio = bake(tgt, src, sf, df, ref_frames=ref_frames)
    meta = {'action': act_name, 'source': name + '.bvh', 'src_frames': [f0, f1], 'frames': len(df), 'fps': 30,
            'leg_scale': legratio, 'speed_rig_units_per_s': speed}
    # root: cj_retarget places the pelvis with a head-height ratio (built for a floor-rooted glTF source).
    # Re-scale the root motion by leg length, keep the bob, and remove the straight-line travel (in place).
    curves = [fc for fc in fcurves(act) if fc.data_path == 'pose.bones["pelvis"].location']
    n = len(df)
    for fc in curves:
        ks = fc.keyframe_points
        vals = np.array([k.co[1] for k in ks]) / ratio * legratio
        if fc.array_index == 1:                  # bone Y = world up: keep the bob around rest height
            vals = vals - vals.mean()
        elif inplace:                            # travel: take out the line from first to last frame
            vals = vals - (vals[0] + (vals[-1] - vals[0]) * np.arange(n) / max(1, n - 1))
        else:
            vals = vals - vals[0]
        for k, v in zip(ks, vals):
            k.co[1] = float(v); k.handle_left[1] = k.handle_right[1] = float(v)
    if loop:   # make the last frame exactly equal the first so the loop has no pop
        for fc in fcurves(act):
            ks = fc.keyframe_points; n = len(ks)
            if n < 6: continue
            first = ks[0].co[1]; last = ks[n - 1].co[1]; d = first - last
            blend = min(8, n // 3)
            for i in range(blend):
                w = (i + 1) / blend; k = ks[n - blend + i]
                k.co[1] += d * w; k.handle_left[1] = k.handle_right[1] = k.co[1]
    for fc in fcurves(act):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    clips[act_name] = meta
    src.animation_data.action = src.animation_data.action  # keep
    return act

# ---------- WALK: 02_01, one stride that repeats
src = import_bvh('02_01')
nf = int(src.animation_data.action.frame_range[1])
ja = joints(src, 1, ['Hips']); jb = joints(src, nf, ['Hips'])
face_forward(src, 1, travel=(jb['Hips'] - ja['Hips']))
d, (wa, wb) = best_loop(src, 40, nf - 10, 100, 170)
print('WALK loop', wa, wb, 'pose error', round(float(d), 4))
bake_clip('02_01', src, wa, wb, 'walk_cmu_02_01', inplace=True, loop=True, face=False)
src.hide_viewport = True

# ---------- IDLE: 140_06, the upright opening (f1-197). The subject crouches from ~f200 on and never stands
# back up (anims/show/cape-jones/SOURCES.md, docs/research/CAPE-IDLE-RECUT-2026-10-24.md), so only this span is an idle.
src = import_bvh('140_06')
d, (ia, ib) = best_loop(src, 1, 197, 120, 196)
print('IDLE loop 140_06', ia, ib, 'pose error', round(float(d), 4))
bake_clip('140_06', src, ia, ib, 'idle_cmu_140_06', inplace=True, loop=True)
src.hide_viewport = True

# ---------- PRESS: a real right-arm raise to point the remote: hand forward at shoulder height,
# arm reaching out (not a salute over the head), searched in every CMU take here.
# Baked whole, then kept as an ARM LAYER (clavicle_R, upperarm_R, forearm_R, hand_R): the game plays it over
# the idle, the standard partial-body layer, so his body keeps its idle while the arm points the remote.
ARM_R = ('clavicle_R', 'upperarm_R', 'forearm_R', 'hand_R')
best = None
for name in ('18_08', '13_26', '13_09', '18_10', '13_14', '13_01', '13_05', '13_29', '15_04', '07_01', '02_03'):
    s = import_bvh(name); face_forward(s, 1)
    n = int(s.animation_data.action.frame_range[1]); rows = []
    for f in range(1, n, 4):
        j = joints(s, f, ['RightHand', 'RightArm', 'Hips', 'LeftUpLeg', 'RightUpLeg'])
        left = j['LeftUpLeg'] - j['RightUpLeg']; fwd = np.cross(left, [0, 0, 1.0]); fwd /= np.linalg.norm(fwd)
        rel = j['RightHand'] - j['RightArm']
        rows.append((f, rel[2], rel @ fwd, j['RightHand'][2] - j['Hips'][2]))
    rows = np.array(rows)
    for i in range(len(rows)):
        f, up, fw, hh = rows[i]
        if -0.10 < up < 0.07 and fw > 0.34:
            a = i
            while a > 0 and rows[a, 3] > 0.05: a -= 1
            b = i
            while b < len(rows) - 1 and rows[b, 3] > 0.05: b += 1
            L = (rows[b, 0] - rows[a, 0]) / FPS_IN
            rise, fall = (f - rows[a, 0]) / FPS_IN, (rows[b, 0] - f) / FPS_IN
            if 0.9 < L < 3.2 and rows[a, 3] < 0.05 and rows[b, 3] < 0.05 and rise > 0.4 and fall > 0.4:
                score = fw - 0.8 * abs(up + 0.02) - abs(L - 1.8) * 0.15
                if best is None or score > best[0]: best = (score, name, int(rows[a, 0]), int(rows[b, 0]), int(f))
    s.hide_viewport = True
print('PRESS pick', best)
_, pname, pa, pb, peak = best
src = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith(pname)][0]
src.hide_viewport = False
act = bake_clip(pname, src, pa, pb, 'press_arm_cmu_' + pname, inplace=True, face=False, ref_frames=[pa, pa + 4, pa + 8])
# keep only the right-arm layer tracks
for l in act.layers:
    for st in l.strips:
        for cb in st.channelbags:
            for fc in list(cb.fcurves):
                if not any(f'"{b}"' in fc.data_path for b in ARM_R): cb.fcurves.remove(fc)
clips['press_arm_cmu_' + pname]['click_frame'] = 1 + (peak - pa) // STEP
clips['press_arm_cmu_' + pname]['layer_bones'] = list(ARM_R)

# ---------- clean up: keep rig + meshes, drop the mocap armatures
for o in list(bpy.data.objects):
    if o.type == 'ARMATURE' and o is not tgt: bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_viewport = False
tgt.animation_data.action = [a for a in bpy.data.actions if a.name.startswith('idle_cmu')][0]
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=False)
json.dump(clips, open(OUT_JSON, 'w'), indent=1)
print('CLIPS', json.dumps(clips))
