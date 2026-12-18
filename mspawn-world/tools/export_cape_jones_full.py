"""Export Marq's Tripo Cape Jones on the FIXED full rig, with real retargeted motion and a cloth cape.

Run (pip `bpy` module or Blender 5):
  python3 mspawn-world/tools/export_cape_jones_full.py -- \
      3d-assets/cape-jones-rig/cape_jones_rigged_w5r_clean.blend \
      3d-assets/cape-jones-rig/cape_jones_rigged_w5r_idle_armsdown.blend \
      <clips.blend> <clips.json> (both from tools/retarget_cmu_clips.py; slimmed copies live in assets/source/) \
      mspawn-world/assets/cape-jones-full.glb mspawn-world/assets/cape-jones-cloth.json

What it does (the .blend files are opened read-only and never saved):
  - model: CapeJones_Body from the clean blend = Marq's Tripo 3D model (material tripo_material_*),
    skinned to the 85-bone CapeJones_Rig with the Nov 10 arm fix (cj_arm_fix=True, 52 deform bones).
    That is the full skeleton: pelvis, spine_1, spine_2, chest, neck_1/2, head, jaw, clavicles,
    upper arms, forearms, hands, fingers, thighs, shins, feet, toes.
  - cape: his own Tripo cape shell is cut out of the body mesh (the repo's island rule: dark texture,
    behind the body, >= 50 verts; same rule as production/guard-stance-v2-20261110/tools/precompute_cape_islands.py)
    and exported as its own mesh, so the game can drive it with cloth instead of thigh weights.
    His texture and shape are kept; nothing is redrawn.
  - the agent-made static lower cape panel (CapeJones_Cape, 82,213 verts) and BlenRigMdefCage are left out.
  - body and cape are decimated for real time (weights survive a collapse decimate); textures 1024.
  - remote: LED_Remote + LED_Button come from the idle_armsdown blend, placed in his right palm,
    parented to hand_R.
  - clips: only the retargeted CMU mocap actions (walk / idle / right-arm remote press).
  - writes the cloth spec JSON: proxy cloth grid fitted to his cape's outer surface, pinned rows at
    the collar, per-particle skin weights, and body collision capsules measured from his mesh.
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, kdtree

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, REMOTE_SRC, CLIPS_BLEND, CLIPS_JSON, OUT, OUT_SPEC = argv[:6]
BODY_VERTS = int(argv[6]) if len(argv) > 6 else 42000
CAPE_VERTS = int(argv[7]) if len(argv) > 7 else 22000

bpy.ops.wm.open_mainfile(filepath=SRC)
D = bpy.data
view = bpy.context.view_layer
for n in ('BlenRigMdefCage', 'CapeJones_Cape'):
    if n in D.objects: D.objects.remove(D.objects[n], do_unlink=True)
rig = D.objects['CapeJones_Rig']; body = D.objects['CapeJones_Body']
assert rig.data.get('cj_arm_fix') or rig.get('cj_arm_fix'), 'refusing: rig without the Nov 10 arm fix'
deform = [b.name for b in rig.data.bones if b.use_deform]
print('DEFORM_BONES', len(deform))

def only(o):
    if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    for x in view.objects: x.select_set(False)
    o.select_set(True); view.objects.active = o

for img in D.images:
    if img.size[0] > 1024: img.scale(1024, 1024)

# ---- cape islands (repo rule) -------------------------------------------------------
me = body.data
nv = len(me.vertices)
co = np.zeros(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
ed = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ncomp, lab = connected_components(coo_matrix((np.ones(len(ed)), (ed[:, 0], ed[:, 1])), shape=(nv, nv)), directed=False)
img = next(n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image
           and 'normal' not in n.image.name.lower() and 'orm' not in n.image.name.lower())
W, H = img.size
px = np.zeros(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
vuv = np.zeros((nv, 2), np.float32); vuv[lv] = uv
col = px[np.clip((vuv[:, 1] % 1 * H).astype(int), 0, H - 1), np.clip((vuv[:, 0] % 1 * W).astype(int), 0, W - 1), :3]
lum = col @ np.array([0.2126, 0.7152, 0.0722], np.float32)
cnt = np.bincount(lab, minlength=ncomp)
mlum = np.bincount(lab, lum, ncomp) / np.maximum(cnt, 1)
my = np.bincount(lab, co[:, 1], ncomp) / np.maximum(cnt, 1)
cape_isl = (mlum < 0.15) & (my > 0.02) & (cnt >= 50)
capev = cape_isl[lab]
print('CAPE_ISLANDS', int(cape_isl.sum()), 'CAPE_VERTS', int(capev.sum()))
cape_rest = co[capev].copy()

# keep the original weights of the cape verts for the proxy's collar pins
gnames = {g.index: g.name for g in body.vertex_groups}
cape_idx = np.nonzero(capev)[0]
cape_w = []
for i in cape_idx:
    ws = [(gnames[g.group], g.weight) for g in me.vertices[int(i)].groups if gnames[g.group] in deform and g.weight > 0.001]
    ws.sort(key=lambda t: -t[1]); cape_w.append(ws[:4])

# dominant bone per non-cape body vertex, for the collision capsules
dom = {}
for i in np.nonzero(~capev)[0][::7]:
    ws = [(g.weight, gnames[g.group]) for g in me.vertices[int(i)].groups if gnames[g.group] in deform]
    if ws: dom.setdefault(max(ws)[1], []).append(co[i])

# ---- separate the cape into its own mesh -------------------------------------------
only(body)
me.vertices.foreach_set('select', capev)
pv = np.zeros(len(me.polygons) * 0 + sum(len(p.vertices) for p in me.polygons), np.int32)
me.polygons.foreach_get('vertices', pv)
plen = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', plen)
psel = np.minimum.reduceat(capev[pv], np.r_[0, np.cumsum(plen)[:-1]]).astype(bool)
me.polygons.foreach_set('select', psel)
me.edges.foreach_set('select', capev[ed].all(1))
bpy.ops.object.mode_set(mode='EDIT'); bpy.context.tool_settings.mesh_select_mode = (True, False, False)
bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
cape = next(o for o in view.objects if o.type == 'MESH' and o.name.startswith('CapeJones_Body.'))
cape.name = 'CapeJones_CapeCloth'
print('SPLIT body', len(body.data.vertices), 'cape', len(cape.data.vertices))

def prep(o, target):
    only(o)
    for m in list(o.modifiers):
        if m.type in ('CORRECTIVE_SMOOTH', 'CLOTH'): o.modifiers.remove(m)
    if o.data.shape_keys: bpy.ops.object.shape_key_remove(all=True)
    dec = o.modifiers.new('rt_decimate', 'DECIMATE'); dec.ratio = min(1.0, target / len(o.data.vertices))
    while o.modifiers[0] != dec: bpy.ops.object.modifier_move_up(modifier=dec.name)
    bpy.ops.object.modifier_apply(modifier=dec.name)
    for p in o.data.polygons: p.use_smooth = True
    gi = {g.index: g for g in o.vertex_groups}
    good, bare = [], []
    for v in o.data.vertices:
        (good if any(gi[g.group].name in deform and g.weight > 0.01 for g in v.groups) else bare).append(v)
    kd = kdtree.KDTree(len(good))
    for i, v in enumerate(good): kd.insert(v.co, i)
    kd.balance()
    for v in bare:
        s = good[kd.find(v.co)[1]]
        for g in s.groups:
            if gi[g.group].name in deform: gi[g.group].add([v.index], g.weight, 'REPLACE')
    print('PREP', o.name, 'verts', len(o.data.vertices), 'weights_filled', len(bare))
prep(body, BODY_VERTS)
prep(cape, CAPE_VERTS)

# ---- remote in the right palm --------------------------------------------------------
with D.libraries.load(REMOTE_SRC, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in ('LED_Remote', 'LED_Button')]
for o in dst.objects: bpy.context.scene.collection.objects.link(o); o.parent = None
rem, btn = D.objects['LED_Remote'], D.objects['LED_Button']
def mat(name, rgb, emit=None):
    m = D.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*rgb, 1)
    p.inputs['Roughness'].default_value = 0.6
    if emit: p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = 2.0
    return m
rem.data.materials.clear(); rem.data.materials.append(mat('RemoteMat', (0.004, 0.004, 0.004)))
btn.data.materials.clear(); btn.data.materials.append(mat('LED_ButtonMat', (0.45, 0.10, 0.90), (0.45, 0.10, 0.90)))
rig.data.pose_position = 'REST'; view.update()
hb = rig.pose.bones['hand_R']
palm = rig.matrix_world @ (hb.head + (hb.tail - hb.head) * 0.55)
delta = palm - rem.matrix_world.translation
for o in (rem, btn): o.matrix_world.translation = o.matrix_world.translation + delta
view.update()
for o in (rem, btn):
    w = o.matrix_world.copy(); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'hand_R'; o.matrix_world = w
view.update()
rig.data.pose_position = 'POSE'   # back to pose, or every clip exports as the rest pose

# ---- clips ---------------------------------------------------------------------------
meta = json.load(open(CLIPS_JSON))
want = [m['action'] for m in meta.values()]
for a in list(D.actions): D.actions.remove(a)
with D.libraries.load(CLIPS_BLEND, link=False) as (src, dst):
    dst.actions = [n for n in src.actions if n in want]
for a in D.actions: a.use_fake_user = True
# Same prep as cj_retarget.prep_target: the clean blend drives its deform bones through
# COPY_TRANSFORMS constraints from control bones, in Euler mode. The clips key the deform
# bones directly in quaternions, so mute the constraints and bone drivers, use quaternions.
for pb in rig.pose.bones:
    for c in pb.constraints: c.mute = True
    pb.rotation_mode = 'QUATERNION'
if rig.animation_data:
    for d in list(rig.animation_data.drivers):
        if d.data_path.startswith('pose.bones'): rig.animation_data.drivers.remove(d)
rig.animation_data_create()
if D.actions:
    rig.animation_data.action = D.actions[want[0]]
    try: rig.animation_data.action_slot = rig.animation_data.action.slots[0]
    except Exception: pass
print('ACTIONS', [a.name for a in D.actions])

# ---- cloth spec (glTF space: X, Y=up=blender Z, Z=-blender Y) --------------------------
G = lambda p: [round(float(p[0]), 5), round(float(p[2]), 5), round(float(-p[1]), 5)]
ROWS, COLS = 28, 15
ZTOP, ZBOT = float(cape_rest[:, 2].max()) - 0.02, float(cape_rest[:, 2].min()) + 0.012
TORSO = {'pelvis', 'spine_1', 'spine_2', 'chest', 'neck_1', 'clavicle_L', 'clavicle_R'}
PIN_Z = 0.705     # rows at/above this ride the collar and shoulder blades (skinned to his body weights)
grid, skin, follow = [], [], []
ctree = kdtree.KDTree(len(cape_rest))
for i, p in enumerate(cape_rest): ctree.insert(Vector(p), i)
ctree.balance()
for r in range(ROWS):
    z = ZTOP + (ZBOT - ZTOP) * r / (ROWS - 1)
    band = cape_rest[np.abs(cape_rest[:, 2] - z) < 0.02]
    x0, x1 = np.percentile(band[:, 0], 1), np.percentile(band[:, 0], 99)
    for c in range(COLS):
        x = float(x0 + (x1 - x0) * c / (COLS - 1))
        near = band[np.abs(band[:, 0] - x) < max(0.012, (x1 - x0) / COLS)]
        y = float(np.percentile(near[:, 1], 95)) if len(near) else float(band[:, 1].max())
        grid.append((x, y, z))
        if z >= PIN_Z:
            # pins ride the chest, and toward the shoulders the clavicle too, smoothly across the
            # row (nearest-vertex weights were too noisy: neighbouring pins tore apart)
            u = min(1.0, max(0.0, (abs(x) - 0.04) / 0.12)); wc = 0.35 * u * u * (3 - 2 * u)
            ws = [('chest', 1 - wc), ('clavicle_L' if x > 0 else 'clavicle_R', wc)] if wc > 0 else [('chest', 1.0)]
        else:
            t = min(1.0, max(0.0, (z - 0.40) / (PIN_Z - 0.40)))
            ws = [('chest', t), ('pelvis', 1 - t)] if t > 0 else [('pelvis', 1.0)]
        s = sum(w for _, w in ws); skin.append([[b, round(w / s, 4)] for b, w in ws if w > 0])
        follow.append(1.0 if z >= PIN_Z else round(0.05 * (1 - (PIN_Z - z) / (PIN_Z - ZBOT)) + 0.004, 4))

def seg_r(a, b, pts, q=85):
    pts = np.array(pts); A, B = np.array(a), np.array(b); ab = B - A
    t = np.clip(((pts - A) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return float(np.percentile(np.linalg.norm(pts - (A + t[:, None] * ab), axis=1), q))
bone = lambda n: rig.data.bones[n]
caps = []
for nm, a, b, grp in [('torso', 'pelvis', 'neck_1', ['pelvis', 'spine_1', 'spine_2', 'chest']),
                      ('thigh_L', 'thigh_L', 'shin_L', ['thigh_L']), ('thigh_R', 'thigh_R', 'shin_R', ['thigh_R']),
                      ('shin_L', 'shin_L', 'foot_L', ['shin_L']), ('shin_R', 'shin_R', 'foot_R', ['shin_R']),
                      ('upperarm_L', 'upperarm_L', 'forearm_L', ['upperarm_L']), ('upperarm_R', 'upperarm_R', 'forearm_R', ['upperarm_R'])]:
    pts = sum((dom.get(g, []) for g in grp), [])
    r = seg_r(bone(a).head_local, bone(b).head_local, pts) if len(pts) > 20 else 0.04
    caps.append({'name': nm, 'a': a, 'b': b, 'r': round(r + 0.008, 4)})
spec = {
    'source': 'export_cape_jones_full.py: proxy cloth fitted to the outer surface of the Tripo cape shell',
    'rows': ROWS, 'cols': COLS, 'rest': [G(p) for p in grid], 'skin': skin, 'follow': follow,
    'pin_y': round(PIN_Z, 4), 'blend_y': round(PIN_Z - 0.06, 4), 'capsules': caps,
    'mesh': 'CapeJones_CapeCloth', 'gravity': -9.8, 'damping': 0.985, 'iterations': 12,
    'clips': meta,
}
json.dump(spec, open(OUT_SPEC, 'w'), indent=0)
print('SPEC', OUT_SPEC, 'capsules', [(c['name'], c['r']) for c in caps])

for o in list(D.objects):
    if o not in (rig, body, cape, rem, btn): D.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=85,
    export_animation_mode='ACTIONS', export_apply=False, export_skins=True, export_def_bones=True,
    export_yup=True, export_lights=False, export_cameras=False, export_morph=False)
print('EXPORTED', OUT)
