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

def face_forward(src, frame, travel=None, span=None):
    """Rotate the source about Z so it faces the rig's forward (-Y). travel: use the walking direction.
    span (f0, f1): use the hips' mean facing over the span, so an idle that sways its hips faces straight on average."""
    if travel is None and span is not None:
        fwd = np.zeros(3)
        for f in range(span[0], span[1] + 1, 10):
            j = joints(src, f, ['LeftUpLeg', 'RightUpLeg']); v = np.cross(j['LeftUpLeg'] - j['RightUpLeg'], [0, 0, 1.0])
            fwd += v / np.linalg.norm(v)
    elif travel is None:
        j = joints(src, frame, ['LeftUpLeg', 'RightUpLeg'])
        left = j['LeftUpLeg'] - j['RightUpLeg']; fwd = np.cross(left, [0, 0, 1.0])
    else:
        fwd = travel
    ang = math.atan2(fwd[0], -fwd[1])        # angle from -Y
    src.rotation_mode = 'XYZ'; src.rotation_euler.z -= ang
    bpy.context.view_layer.update()

KEYJ = ['Hips', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot', 'LeftArm', 'LeftForeArm',
        'LeftHand', 'RightArm', 'RightForeArm', 'RightHand', 'Head']
def pose_feats(src, frames, head=False):
    out = []
    for f in frames:
        j = joints(src, f, KEYJ); h = j['Hips']
        v = [j[n] - h for n in KEYJ[1:]]
        if head:   # where he's looking counts too (an idle that looks around must loop to the same gaze)
            m = src.matrix_world.to_3x3() @ src.pose.bones['Head'].matrix.to_3x3()
            v.append(np.array(m.col[2]) * 0.4)
        out.append(np.concatenate(v))
    return np.array(out)

def best_loop(src, a0, a1, lmin, lmax, head=False):
    fr = list(range(a0, a1, 2)); F = pose_feats(src, fr, head); best = (1e9, None)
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
    # FACING FIX (Dec 18, Marq: "both his feet facing to the right ... and his head facing to the left ... like a
    # hieroglyphic"). Torso, head and hands copy the source's rotation FROM ITS REST POSE; limbs copy bone directions.
    # CMU subjects often stand turned away from the way their own T-pose faced (140_06 stands ~87 deg off it), so the
    # rest-relative bones carried that turn while the direction-copied legs did not: hips, chest and head ended up
    # 90 deg off his feet. Fix: put the difference between the source's rest facing and his rest facing into the
    # rest-relative mapping, so every bone agrees on which way he faces. check_3d (F) fails any twist that comes back.
    def rest_yaw(o, l, r):
        w = o.matrix_world; d = (w @ o.data.bones[l].head_local) - (w @ o.data.bones[r].head_local)
        f = d.cross(Vector((0, 0, 1))); return math.atan2(f.x, -f.y)
    dyaw = rest_yaw(src, 'LeftUpLeg', 'RightUpLeg') - rest_yaw(tgt, 'thigh_L', 'thigh_R')
    RZ = Matrix.Rotation(dyaw, 3, 'Z')
    print('REST FACING OFFSET', src.name, round(math.degrees(dyaw), 1))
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
                sr = (sw @ spb.bone.matrix_local).to_3x3(); sp = (sw @ spb.matrix).to_3x3(); Rm = (sp @ sr.inverted()) @ RZ @ rest_w.to_3x3()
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
def bake_clip(name, src, f0, f1, act_name, inplace=False, loop=False, face=True, ref_frames=None, seam=8):
    if face:   # face the rig's forward at the clip's own first frame (people turn during long takes);
        # face='mean': the hips' average facing over the clip (idles that sway their hips)
        src.rotation_euler.z = 0.0; bpy.context.view_layer.update(); face_forward(src, f0, span=(f0, f1) if face == 'mean' else None)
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
            blend = min(seam, n // 3)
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

# ---------- LOOK source: 40_10 "wait for bus" (Dec 18, Marq: "a clean, realistic, standing there, idle stance, movement,
# breathing, looking around, blinking"). A man standing and waiting, hands down, feet planted, who looks one way down
# the street and then the other (the head turns ~50 deg each way off his chest) while his weight settles.
# The standing span is f4660-f5228 (hands down, neither foot moves more than 6 cm). The loop is the seam-cleanest
# 3.5-4.7 s cut, judged on pose AND gaze, closed with a 1 s turn back so the look doesn't snap.
# In the game only its neck/head motion is used (the look layer): its body slouches with the head hung and the
# elbows back, which pushed the cape's collar edge 5 cm off its pins (check_3d over-stretch 2.0x). His body idle
# is 137_41 below (upright, arms relaxed, cape 1.07x).
src = import_bvh('40_10')
d, (ia, ib) = best_loop(src, 4660, 5228, 420, 566, head=True)
print('IDLE loop 40_10', ia, ib, 'pose+gaze error', round(float(d), 4))
bake_clip('40_10', src, ia, ib, 'idle_cmu_40_10', inplace=True, loop=True, seam=30)
src.hide_viewport = True
# The game splits this take in two layers (the standard idle + "look" layering): his BODY idles on every track
# except neck and head, and the neck/head tracks play as an additive LOOK layer now and then, so he isn't
# whipping his head every 4 s. The additive reference is the frame where his gaze lines up with his chest.
def gaze_offsets(act_name):
    tgt.animation_data.action = bpy.data.actions[act_name]; tw = tgt.matrix_world; out = []
    for f in range(1, clips[act_name]['frames'] + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        h = (tw @ tgt.pose.bones['head'].matrix).to_3x3() @ Vector((0, 0, 1))
        c = (tw @ tgt.pose.bones['chest'].matrix).to_3x3() @ Vector((0, 0, 1))
        d = math.degrees(math.atan2(h.x, -h.y) - math.atan2(c.x, -c.y)); out.append((d + 180) % 360 - 180)
    return out
g = gaze_offsets('idle_cmu_40_10')
clips['idle_cmu_40_10']['look_ref_frame'] = int(np.argmin(np.abs(g)))          # 0-based clip frame
clips['idle_cmu_40_10']['look_layer_bones'] = ['neck_1', 'neck_2', 'head']
clips['idle_cmu_40_10']['gaze_deg'] = [round(x, 1) for x in g]
print('LOOK ref frame', clips['idle_cmu_40_10']['look_ref_frame'], 'gaze range', round(min(g)), round(max(g)))

# ---------- IDLE (the world's body idle): 137_41 "Strong Man Wait", an upright hero stance, weight on both feet,
# arms relaxed at his sides. The span f2745-f2895: hands down, feet planted in the same stance as the first cut,
# hips steady (within 3 deg), chest over the hips (lean 0-4 deg). A short body loop; the breathing and look layers
# and the blinks ride on top of it, so it doesn't read as a loop. Spans tried and why they lost:
#   f2320-f2900 (first cut): a 2 s forward bend at f2470-f2740 (chest 20 deg, head 24 deg) read as a hunch;
#   f2740-f3135: the hips swing 30 deg through a weight shift (chest 21.7 deg off his facing);
#   f840-f1150: right foot set back, the cape hem wraps around that shin (cloth stretch 2.06x);
#   f200-f840: the whole body turns 56 deg in place; f1150-f1800: the left hand comes up; f4150+: hands on hips
#   (bad with the remote in his hand). check_3d F gates the facing and, now, the chest lean.
# Faced by the hips' mean over the span. The game strips its neck/head tracks and plays 40_10's look layer over it.
src = import_bvh('137_41')
d, (ia, ib) = best_loop(src, 2745, 2895, 110, 150, head=True)
print('IDLE loop 137_41', ia, ib, 'pose+gaze error', round(float(d), 4))
bake_clip('137_41', src, ia, ib, 'idle_cmu_137_41', inplace=True, loop=True, seam=30, face='mean')
src.hide_viewport = True

# ---------- IDLE (old): 140_06, the upright opening (f1-197). The subject crouches from ~f200 on and never stands
# back up (anims/show/cape-jones/SOURCES.md, docs/research/CAPE-IDLE-RECUT-2026-10-24.md). Kept (facing fixed) as
# a still "hold" idle.
src = import_bvh('140_06')
d, (ia, ib) = best_loop(src, 1, 197, 120, 196)
print('IDLE loop 140_06', ia, ib, 'pose error', round(float(d), 4))
bake_clip('140_06', src, ia, ib, 'idle_cmu_140_06', inplace=True, loop=True)
src.hide_viewport = True

# ---------- BREATHE: an additive layer the game plays over every clip (THREE.AnimationUtils.makeClipAdditive).
# Mocap markers don't catch breathing, so it's keyed here like an animator keys it: one breath every 4.4 s
# (about 14 a minute, a calm man standing), chest and upper spine rise back a degree on the inhale, the
# collarbones lift, the neck gives the chest's rise back so the head stays level. Frame 1 is the rest pose,
# so the layer adds nothing at the bottom of the exhale.
def breathe_layer():
    tgt.animation_data_create(); act = bpy.data.actions.new('breathe_layer'); act.use_fake_user = True
    tgt.animation_data.action = act
    for pb in tgt.pose.bones: pb.matrix_basis.identity()
    tw = tgt.matrix_world
    def local_axis(bn, axis_w):
        return ((tw @ tgt.data.bones[bn].matrix_local).to_3x3().inverted() @ axis_w).normalized()
    def tilt(bn, toward, deg):   # axis that swings the bone's tail toward a world direction
        b = tgt.data.bones[bn]; d = (tw.to_3x3() @ (b.tail_local - b.head_local)).normalized()
        return local_axis(bn, d.cross(toward).normalized()), math.radians(deg)
    back, up = Vector((0, 1, 0)), Vector((0, 0, 1))      # his forward is -Y
    parts = [tilt('spine_2', back, 0.6), tilt('chest', back, 1.1), tilt('neck_1', -back, 1.2),
             tilt('clavicle_L', up, 1.8), tilt('clavicle_R', up, 1.8)]
    names = ['spine_2', 'chest', 'neck_1', 'clavicle_L', 'clavicle_R']
    N = 132
    for f in range(0, N + 1, 3):
        b = 0.5 - 0.5 * math.cos(2 * math.pi * f / N)
        b = b ** 0.8 if f < N * 0.45 else b              # inhale a touch quicker than the exhale
        for nm, (ax, ang) in zip(names, parts):
            pb = tgt.pose.bones[nm]; pb.rotation_quaternion = Quaternion(ax, ang * b)
            pb.keyframe_insert('rotation_quaternion', frame=f + 1)
    for pb in tgt.pose.bones: pb.matrix_basis.identity()
    clips['breathe_layer'] = {'action': 'breathe_layer', 'source': 'keyed (retarget_cmu_clips.py breathe_layer)',
                              'frames': N + 1, 'fps': 30, 'additive': True, 'period_s': N / 30,
                              'layer_bones': names}
breathe_layer()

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
tgt.animation_data.action = bpy.data.actions['idle_cmu_40_10']   # which action is active in the .blend only (the game picks clips by name)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=False)
json.dump(clips, open(OUT_JSON, 'w'), indent=1)
print('CLIPS', json.dumps(clips))
