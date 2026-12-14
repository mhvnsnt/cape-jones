"""Export Marq's rigged Cape Jones (.blend) to a game-ready GLB for the M Spawn world.

Run (either works):
  blender -b -P mspawn-world/tools/export_cape_jones_glb.py -- <in.blend> <out.glb>
  python3 mspawn-world/tools/export_cape_jones_glb.py -- <in.blend> <out.glb>   # with the `bpy` pip module

Add, don't replace: the .blend is opened read-only and never saved.
What it does:
  - keeps CapeJones_Rig (85 bones), CapeJones_Body, CapeJones_Cape, LED_Remote + LED_Button
  - body: decimated for real-time (Decimate COLLAPSE), weights kept; textures downsized to 1024 JPEG
  - cape: cloth sim swapped for 3 cape bones (cape_1..3, children of chest) so the game can
    billow it ("the cape billows in rooms with no wind" - SHOW-BIBLE 2/7)
  - remote: moved into the right palm and parented to hand_R so it travels with the hand
  - fills bone weights on 2,834 fingertip verts the source leaves unweighted (they spike otherwise)
  - animations exported: idle_heroic_breathe, led_press_R (Marq's own actions in the blend)
"""
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
RATIO = float(argv[2]) if len(argv) > 2 else 0.04
bpy.ops.wm.open_mainfile(filepath=SRC)
D = bpy.data
for n in ('CapeJones_Cape_FRAGMENTS_OLD', 'BlenRigMdefCage'):
    if n in D.objects: D.objects.remove(D.objects[n], do_unlink=True)
rig = D.objects['CapeJones_Rig']; body = D.objects['CapeJones_Body']; cape = D.objects['CapeJones_Cape']
view = bpy.context.view_layer
def only(o):
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.object and bpy.context.object.mode != 'OBJECT' else None
    for x in view.objects: x.select_set(False)
    o.select_set(True); view.objects.active = o

# ---- body: drop corrective smooth, decimate (weights survive a collapse decimate)
for m in list(body.modifiers):
    if m.type == 'CORRECTIVE_SMOOTH': body.modifiers.remove(m)
only(body)
dec = body.modifiers.new('rt_decimate', 'DECIMATE'); dec.ratio = RATIO
while body.modifiers[0] != dec: bpy.ops.object.modifier_move_up(modifier=dec.name)
bpy.ops.object.modifier_apply(modifier=dec.name)
print('BODY_VERTS', len(body.data.vertices))

# ---- body: 2,834 fingertip verts in the source have no bone weights at all (found Dec 14),
# so they stay at the T-pose and stretch into spikes whenever the arms move. Give each one
# the weights of its nearest weighted vertex (export copy only; the .blend is not changed).
from mathutils import kdtree
deform = {b.name for b in rig.data.bones if b.use_deform}
gidx = {g.index: g for g in body.vertex_groups}
weighted, bare = [], []
for v in body.data.vertices:
    (weighted if any(gidx[g.group].name in deform and g.weight > 0.01 for g in v.groups) else bare).append(v)
kd = kdtree.KDTree(len(weighted))
for i, v in enumerate(weighted): kd.insert(v.co, i)
kd.balance()
for v in bare:
    src = weighted[kd.find(v.co)[1]]
    for g in src.groups:
        if gidx[g.group].name in deform: gidx[g.group].add([v.index], g.weight, 'REPLACE')
print('FILLED_WEIGHTS', len(bare))

# ---- cape: cloth -> 3 hanging cape bones under chest
for m in list(cape.modifiers):
    if m.type == 'CLOTH': cape.modifiers.remove(m)
arm_mod = next(m for m in cape.modifiers if m.type == 'ARMATURE'); arm_mod.object = rig
mw = cape.matrix_world
cos = [mw @ v.co for v in cape.data.vertices]
zmax = max(c.z for c in cos); zmin = min(c.z for c in cos)
cx = sum(c.x for c in cos) / len(cos); cy = max(c.y for c in cos)  # cape hangs at the back (+y in Blender for this rig)
only(rig); bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones; parent = eb['chest']
names = ['cape_1', 'cape_2', 'cape_3']; seg = (zmax - zmin) / 3.0
rim = rig.matrix_world.inverted()
cy = sum(c.y for c in cos) / len(cos)
prev = parent
for i, n in enumerate(names):
    b = eb.new(n); top = zmax - seg * i; bot = top - seg
    b.head = rim @ Vector((cx, cy, top)); b.tail = rim @ Vector((cx, cy, bot))
    b.parent = prev; b.use_connect = (i > 0); b.use_deform = True; prev = b
bpy.ops.object.mode_set(mode='OBJECT')
for g in list(cape.vertex_groups):
    if g.name in ('chest', 'spine_2'): cape.vertex_groups.remove(g)
groups = {n: cape.vertex_groups.new(name=n) for n in names}
gch = cape.vertex_groups.new(name='chest')
for v, c in zip(cape.data.vertices, cos):
    t = (zmax - c.z) / max(seg * 3, 1e-6)  # 0 top .. 1 hem
    if t < 0.06: gch.add([v.index], 1.0, 'REPLACE'); continue
    f = t * 3.0 - 0.5
    for i, n in enumerate(names):
        w = max(0.0, 1.0 - abs(f - i))
        if w > 0: groups[n].add([v.index], w, 'REPLACE')
for g in list(cape.vertex_groups):
    if g.name == 'cape_pin': cape.vertex_groups.remove(g)

# ---- remote: one mesh, parented to hand_R, canon materials
rem = D.objects['LED_Remote']; btn = D.objects['LED_Button']
def mat(name, rgb, emit=None):
    m = D.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*rgb, 1)
    p.inputs['Roughness'].default_value = 0.6
    if emit:
        p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = 2.0
    return m
rem.data.materials.clear(); rem.data.materials.append(mat('RemoteMat', (0.004, 0.004, 0.004)))
btn.data.materials.clear(); btn.data.materials.append(mat('RemoteBtnMat', (0.45, 0.10, 0.90), (0.45, 0.10, 0.90)))
# Put it in his right hand: move remote + button together so the remote sits in the palm
# (at the hand bone's midpoint, in rest pose), then bone-parent both keeping that placement.
rig.data.pose_position = 'REST'; view.update()
hb = rig.pose.bones['hand_R']
palm = rig.matrix_world @ (hb.head + (hb.tail - hb.head) * 0.55)
delta = palm - rem.matrix_world.translation
for o in (rem, btn):
    o.matrix_world.translation = o.matrix_world.translation + delta
view.update()
for o in (rem, btn):
    w = o.matrix_world.copy(); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'hand_R'
    o.matrix_world = w
view.update()
rig.data.pose_position = 'POSE'

# ---- textures: 1024 for real time
for img in D.images:
    if img.size[0] > 1024: img.scale(1024, 1024)

# ---- actions to export
keep = {'idle_heroic_breathe', 'led_press_R'}
for a in list(D.actions):
    if a.name in keep: a.use_fake_user = True
    else: D.actions.remove(a)
for o in list(D.objects):
    if o not in (rig, body, cape, rem, btn): D.objects.remove(o, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='JPEG',
    export_jpeg_quality=85, export_animation_mode='ACTIONS', export_apply=False,
    export_skins=True, export_def_bones=True, export_yup=True, export_lights=False, export_cameras=False,
    export_morph=False)  # body shape keys: most likely the driver-run correctives (elbow/jaw/neck, TEAM-CONVERSATION 2026-10-18);
                        # glTF can't carry the drivers, and they were ~6.5 MB of the file. Known loss: no correctives in game.
print('EXPORTED', OUT)
