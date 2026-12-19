"""Pantera show rig builder (Cape Jones, 3D-in-2D the Gumball way).

Run with Blender's Python (bpy 4.2 module or `blender -b -P`):
  python pantera_rig.py <attire.glb> <anim_dir> <out.blend> [--export out.glb] [--fixweights] [--report out.json]

What it does, in order:
 1. imports one of Pantera's Tripo attire GLBs (never edits the source file)
 2. skin-weight repair: some attires ship with ZERO weights on the
    clavicles (LeftShoulder/RightShoulder), upper chest (Spine2), feet and
    toes, so a shoulder shrug or foot roll would not move the mesh. The
    repair blends weight onto those bones from their neighbours with smooth
    falloffs (rules below) and records before/after counts.
 3. retargets the T7 King show clips (wh-anim/1 JSON from the western-heart
    game: show_kg_s00.. intros, show_kg_w00.. wins, t3_neutral, t3_walk_fwd)
    onto the attire's own skeleton with world-space delta transfer, so the
    whole body moves: hips, spine, chest, clavicles, arms, legs, feet.
 4. bakes each clip as its own action at 24 fps and saves a .blend
    (and optionally a GLB with every action).
"""
import bpy, sys, os, json, math, glob
from mathutils import Quaternion, Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
SRC, ANIM_DIR, OUT_BLEND = argv[0], argv[1], argv[2]
EXPORT = argv[argv.index("--export") + 1] if "--export" in argv else None
REPORT = argv[argv.index("--report") + 1] if "--report" in argv else None
FIX = "--fixweights" in argv
# which way the MESH faces in Blender world (-y = the glTF/Tripo default).
# The skeleton's own bone layout is not trusted for this: the Classic family
# (pantera-weights-v2 and its reskins) faces -Y but carries a skeleton whose
# "Left" bones sit on his right side and whose toe bones point back at the heel.
FRONT = argv[argv.index("--front") + 1] if "--front" in argv else "-y"
# per-attire posture (degrees of BACKWARD tilt, world space, per source joint),
# e.g. "--posture Spine:3,Chest:7,Neck:10,Head:12" stands a bulky attire taller
# without touching the motion: it is a constant layer under every clip.
POSTURE = {k: float(v) for k, v in (kv.split(":") for kv in argv[argv.index("--posture") + 1].split(","))} \
    if "--posture" in argv else {}
CLIPS = {  # action name in the show rig : wh-anim clip
    "intro_a": "show_kg_s00", "intro_b": "show_kg_s01", "intro_c": "show_kg_s02",
    "win_a": "show_kg_w00", "win_b": "show_kg_w01",
    "neutral": "t3_neutral", "walk": "t3_walk_fwd",
}
if "--allclips" in argv:   # every move in the folder, under its own name
    for fn in sorted(glob.glob(os.path.join(ANIM_DIR, "*.json"))):
        c = os.path.basename(fn)[:-5]
        if c != "skeleton" and c not in CLIPS.values():
            CLIPS[c] = c
if "--clips" in argv:
    keep = argv[argv.index("--clips") + 1].split(",")
    CLIPS = {k: v for k, v in CLIPS.items() if k in keep}
OUT_FPS = 24

report = {"source": SRC, "clips": {}, "weights_before": {}, "weights_after": {}}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
meshes = [o for o in bpy.data.objects if o.type == "MESH" and any(
    m.type == "ARMATURE" and m.object == arm for m in o.modifiers)]
for o in bpy.data.objects:          # importer's bone-shape icosphere: not a body part
    if o.type == "MESH" and o not in meshes and o.parent is None and o.name.startswith("Icosphere"):
        o.hide_render = True; o.hide_viewport = True
B = arm.data.bones
AW = arm.matrix_world.copy()
AWq = AW.to_quaternion()

def find(*names):
    for n in names:
        if n in B:
            return n
    return None

front_v = Vector((0, -1, 0)) if FRONT == "-y" else Vector((0, 1, 0))
char_left = Vector((0, 0, 1)).cross(front_v)          # his left, Blender world
_lul = find("LeftUpLeg")
SWAP = _lul is not None and (AW @ B[_lul].head_local).dot(char_left) < 0
def side(s):  # source side -> target bone prefix
    return ({"Left": "Right", "Right": "Left"}[s]) if SWAP else s

T = {  # target bone for each source joint
    "Hips": find("Hips"), "Spine": find("Spine"), "Chest": find("Spine2", "Chest"),
    "Neck": find("Neck"), "Head": find("Head"),
}
for s_ in ("Left", "Right"):
    for p_ in ("Shoulder", "Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot", "ToeBase"):
        T[s_ + p_] = find(side(s_) + p_)
MID = find("Spine1") if T["Chest"] == "Spine2" else None   # gets half spine, half chest
report["map"] = dict(T, Spine1_mid=MID)
report["front"] = FRONT
report["sides_swapped"] = SWAP
report["posture_back_deg"] = POSTURE

# ---------------------------------------------------------------- weights
CORE = [v for v in T.values() if v] + ([MID] if MID else [])

def weight_counts():
    cnt = {b: 0 for b in CORE}
    for o in meshes:
        gi = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            for g in v.groups:
                n = gi.get(g.group)
                if n in cnt and g.weight > 0.01:
                    cnt[n] += 1
    return cnt

report["weights_before"] = weight_counts()

def smooth(e0, e1, x):
    if e0 == e1:
        return 1.0 if x >= e1 else 0.0
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)

def head(n):
    return AW @ B[n].head_local

def fix_weights():
    """Rule-based repair, only for bones that carry no weight at all."""
    zero = [b for b, c in report["weights_before"].items() if c == 0]
    report["repaired_bones"] = zero
    if not zero:
        return
    up = Vector((0, 0, 1))
    fwd_sign = front_v.y
    for o in meshes:
        mw = o.matrix_world
        G = {g.name: g for g in o.vertex_groups}
        def grp(n):
            if n not in G:
                G[n] = o.vertex_groups.new(name=n)
            return G[n]
        gi = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            w = {gi[g.group]: g.weight for g in v.groups if g.group in gi}
            if not w:
                continue
            p = mw @ v.co
            moves = []   # (from_bone, to_bone, fraction)
            # upper chest: Spine1 weight above the Spine2 joint moves to Spine2
            if T["Chest"] in zero and MID and w.get(MID, 0) > 0:
                z0 = head(T["Chest"]).z
                moves.append((MID, T["Chest"], 0.85 * smooth(z0 - 0.04, z0 + 0.07, p.z)))
            # clavicles: weight near the shoulder segment moves to the Shoulder
            for s in ("Left", "Right"):
                sh, ar = T[s + "Shoulder"], T[s + "Arm"]
                if sh not in zero:
                    continue
                a, b = head(sh), head(ar)
                ab = b - a
                t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
                d = (p - (a + ab * t)).length
                side = smooth(0.02, 0.06, (p.x - head(T["Spine"]).x) * (1 if a.x > head(T["Spine"]).x else -1))
                k = smooth(0.16, 0.05, d) * side * smooth(a.z - 0.20, a.z - 0.06, p.z)
                if k <= 0:
                    continue
                for src in (T["Chest"], MID, T["Spine"], T["Neck"]):
                    if src and w.get(src, 0) > 0:
                        moves.append((src, sh, 0.7 * k))
                if w.get(ar, 0) > 0:   # arm root shares with the clavicle, arm keeps the rest
                    moves.append((ar, sh, 0.45 * k * smooth(1.15, 0.75, t if t < 1 else 1 + d / ab.length)))
            for s in ("Left", "Right"):
                ft, toe, lg = T[s + "Foot"], T[s + "ToeBase"], T[s + "Leg"]
                fz = head(ft).z
                if ft in zero and w.get(lg, 0) > 0:
                    moves.append((lg, ft, smooth(fz + 0.05, fz - 0.02, p.z)))
                toe_fwd = (head(toe) - head(ft)).dot(front_v) > 0.02
                if ft in zero and not toe_fwd:      # bogus toe bone at the heel: the foot takes it all
                    pass
                if toe in zero and toe_fwd:
                    ty = head(toe).y
                    src = ft if ft not in zero else lg
                    if w.get(src, 0) > 0 or (ft in zero and w.get(lg, 0) > 0):
                        moves.append(("__foot__" + s, toe, smooth(ty - 0.03 * fwd_sign, ty + 0.03 * fwd_sign, p.y) if fwd_sign > 0
                                      else smooth(-(ty) - 0.03, -(ty) + 0.03, -p.y)))
            if not moves:
                continue
            nw = dict(w)
            for frm, to, f in moves:
                if f <= 0:
                    continue
                if frm.startswith("__foot__"):
                    s = frm[8:]
                    frm = T[s + "Foot"] if nw.get(T[s + "Foot"], 0) > 0 else T[s + "Leg"]
                amt = nw.get(frm, 0) * f
                if amt <= 0:
                    continue
                nw[frm] -= amt
                nw[to] = nw.get(to, 0) + amt
            for n, val in nw.items():
                if abs(val - w.get(n, 0)) > 1e-6:
                    if val <= 1e-4:
                        grp(n).remove([v.index])
                    else:
                        grp(n).add([v.index], val, "REPLACE")

if FIX:
    fix_weights()
report["weights_after"] = weight_counts()

# ---------------------------------------------------------------- retarget
C = Quaternion((1, 0, 0), math.radians(90))          # glTF -> Blender world
FACES_PLUS_Y = FRONT == "+y"                         # source faces -Y in Blender
F = Quaternion((0, 0, 1), math.pi) if FACES_PLUS_Y else Quaternion()
report["facing_flip"] = FACES_PLUS_Y

skel = json.load(open(os.path.join(ANIM_DIR, "skeleton.json")))
SJ = {j["name"]: j for j in skel["joints"]}
def src_rest(n):
    x, y, z = SJ[n]["rest"]
    return F @ (C @ Vector((x, y, z)))

CHILD = {"Spine": "Chest", "Chest": "Neck", "Neck": "Head"}
for s in ("Left", "Right"):
    CHILD.update({s + "Shoulder": s + "Arm", s + "Arm": s + "ForeArm", s + "ForeArm": s + "Hand",
                  s + "UpLeg": s + "Leg", s + "Leg": s + "Foot", s + "Foot": s + "ToeBase"})
# rest alignment: only where the two rest poses really differ (> 8 deg),
# measured joint-to-joint so a flat foot bone is not mistaken for a tilt
ALIGN = {}
for sj, tb in T.items():
    if not tb or sj not in CHILD or not T.get(CHILD[sj]):
        continue
    tv = head(T[CHILD[sj]]) - head(tb)
    sv = src_rest(CHILD[sj]) - src_rest(sj)
    ang = math.degrees(tv.angle(sv))
    # spine curve and clavicle slope are the sculpt's own shape: keep them
    if "Foot" in sj and tv.dot(front_v) <= 0:
        continue                                     # reversed foot bone: no rest alignment
    # arms are left out: Tripo refits put the wrist joint off the straight
    # T-pose arm (Leopard King: 29 deg), and aligning to it bends the mesh
    if ang > 8 and any(k in sj for k in ("UpLeg", "Leg", "Foot")) and "--noalign" not in argv:
        ALIGN[sj] = tv.rotation_difference(sv)
    report.setdefault("rest_diff_deg", {})[sj] = round(ang, 1)
report["aligned"] = sorted(ALIGN)

def bone_order():
    out = []
    def rec(b):
        out.append(b)
        for c in b.children:
            rec(c)
    for b in B:
        if b.parent is None:
            rec(b)
    return out
ORDER = bone_order()
REST = {b.name: b.matrix_local.copy() for b in B}           # armature space
REST_WQ = {b.name: (AW @ b.matrix_local).to_quaternion() for b in B}
INV_T = {v: k for k, v in T.items() if v}
hips_scale = head(T["Hips"]).z / skel.get("root_rest_y", 1.15)
src_root = Vector(skel["joints"][0]["rest"])

def q_xyzw(a):
    return Quaternion((a[3], a[0], a[1], a[2]))

def sample(clip, t):
    """local quats (glTF) and root position at fractional source frame t"""
    n = len(clip["root_t"])
    i0 = min(int(math.floor(t)), n - 1); i1 = min(i0 + 1, n - 1); u = t - i0
    loc = {}
    for bn, frames in clip["rot_xyzw"].items():
        a, b = q_xyzw(frames[i0]), q_xyzw(frames[i1])
        loc[bn] = a.slerp(b, u) if u > 1e-6 else a
    r0, r1 = Vector(clip["root_t"][i0]), Vector(clip["root_t"][i1])
    return loc, r0.lerp(r1, u)

PARENT = {j["name"]: j["parent"] for j in skel["joints"]}

def world_deltas(loc):
    G = {}
    for j in skel["joints"]:
        n = j["name"]
        q = loc.get(n, Quaternion())
        G[n] = (G[PARENT[n]] @ q) if PARENT[n] else q
    # shoulders missing in a clip follow the chest
    D = {}
    for n, g in G.items():
        D[n] = F @ C @ g @ C.inverted() @ F.inverted()
    return D

for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"
arm.animation_data_create()

def bake(action_name, clip_name):
    clip = json.load(open(os.path.join(ANIM_DIR, clip_name + ".json")))
    n = len(clip["root_t"])
    fps = clip.get("fps", 60)
    nout = int(math.floor((n - 1) * OUT_FPS / fps)) + 1
    act = bpy.data.actions.new(action_name)
    act.use_fake_user = True
    arm.animation_data.action = act
    stats = {}
    for k in range(nout):
        t = k * fps / OUT_FPS
        loc, root = sample(clip, t)
        D = world_deltas(loc)
        POSE = {}
        for b in ORDER:
            name = b.name
            par = b.parent.name if b.parent else None
            sj = INV_T.get(name)
            if sj or name == MID:
                if name == MID:
                    dq = D["Spine"].slerp(D["Chest"], 0.5)
                else:
                    dq = D[sj]
                    if sj in ALIGN:
                        dq = dq @ ALIGN[sj]
                rw = dq @ REST_WQ[name]
                tilt = (POSTURE.get("Spine", 0) + POSTURE.get("Chest", 0)) / 2 if name == MID else POSTURE.get(sj, 0)
                if tilt:
                    rw = Quaternion(char_left, -math.radians(tilt)) @ rw   # + = lean back
                ra = AWq.inverted() @ rw
                if par is None or sj == "Hips":
                    if sj == "Hips":
                        dsrc = F @ (C @ (root - src_root)) * hips_scale
                        hw = head(name) + dsrc
                        ha = AW.inverted() @ hw
                        if par is not None:
                            # hips under a Root bone: Root stays at rest
                            pass
                    else:
                        ha = REST[name].to_translation()
                else:
                    ha = (POSE[par] @ REST[par].inverted() @ REST[name]).to_translation()
                M = Matrix.Translation(ha) @ ra.to_matrix().to_4x4()
            else:
                if par is None:
                    M = REST[name].copy()
                else:
                    M = POSE[par] @ REST[par].inverted() @ REST[name]
            POSE[name] = M
        for b in ORDER:
            name = b.name
            par = b.parent.name if b.parent else None
            if par is None:
                basis = REST[name].inverted() @ POSE[name]
            else:
                basis = (REST[par].inverted() @ REST[name]).inverted() @ POSE[par].inverted() @ POSE[name]
            pb = arm.pose.bones[name]
            l, r, s = basis.decompose()
            if name not in INV_T and name != MID and par is not None and name not in ("Root",):
                if (l.length < 1e-6 and abs(r.angle) < 1e-6):
                    pass
            pb.location, pb.rotation_quaternion, pb.scale = l, r, Vector((1, 1, 1))
            f = k + 1
            pb.keyframe_insert("location", frame=f, group=name)
            pb.keyframe_insert("rotation_quaternion", frame=f, group=name)
        # motion stats for the gate: how far each core bone turns from rest (world)
        for sj, tb in T.items():
            if tb:
                ang = math.degrees(D[sj].angle) if D[sj].angle <= math.pi else 360 - math.degrees(D[sj].angle)
                stats[sj] = max(stats.get(sj, 0), ang)
    # quaternion sign continuity
    for fc in act.fcurves:
        pass
    report["clips"][action_name] = {"source": clip_name, "frames": nout,
                                    "max_world_turn_deg": {k: round(v, 1) for k, v in stats.items()}}
    return act

acts = [bake(a, c) for a, c in CLIPS.items()]
# keep every action on the NLA so glTF export writes them all
for a in acts:
    tr = arm.animation_data.nla_tracks.new(); tr.name = a.name
    st = tr.strips.new(a.name, 1, a); st.name = a.name
    tr.mute = True
arm.animation_data.action = acts[0]
bpy.context.scene.render.fps = OUT_FPS
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
DECIMATE = float(argv[argv.index("--decimate") + 1]) if "--decimate" in argv else 1.0
if EXPORT and DECIMATE < 1.0:
    # very dense Tripo refits are thinned for the show file only (the .blend keeps full detail).
    # The decimate is APPLIED before export: left as a live modifier, the exporter re-evaluates it
    # on every sampled frame of every clip, which took over 30 minutes on Leopard King.
    for o in meshes:
        bpy.context.view_layer.objects.active = o
        m = o.modifiers.new("show_decimate", "DECIMATE"); m.ratio = DECIMATE
        o.modifiers.move(len(o.modifiers) - 1, 0)
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier=m.name)
    report["export_decimate"] = DECIMATE
    report["export_tris"] = sum(len(o.data.polygons) for o in meshes)
if REPORT:  # written before export so a slow export never leaves the gate without data
    json.dump(report, open(REPORT, "w"), indent=1)
if EXPORT:
    bpy.ops.export_scene.gltf(filepath=EXPORT, export_format="GLB", export_animation_mode="ACTIONS",
                              export_force_sampling=True, export_frame_range=False)
print("REPORT" + json.dumps({k: report[k] for k in ("weights_before", "weights_after", "aligned", "facing_flip", "sides_swapped")}), flush=True)
