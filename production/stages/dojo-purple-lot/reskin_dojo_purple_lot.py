#!/usr/bin/env python3
"""Wave 3: reskin the held dojo stage to Cape Jones purple-lot night grade
and render a proof video with the existing Cape Jones Tripo character
performing his baked wave action inside it. Existing material only.

Run (full proof, 10 s / 240 f @ 24 fps, 1280x720):
  blender -b --python reskin_dojo_purple_lot.py
Test single frame:
  WAVE3_TEST=1 blender -b --python reskin_dojo_purple_lot.py

Inputs (read-only):
  stage     ../landing/production/stages/dojo/stage.glb   (wave-1 landing)
  character ~/workspace/cape-pantera-round5/cape-tripo/cape-jones-tripo-rigged-round5.glb
Outputs (this dir): frames/, proof mp4 via ffmpeg outside, frame png,
  stage-purple-lot.glb (reskinned stage only, for repo landing)
"""
import bpy, os, math, colorsys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.join(HERE, "..", "landing", "production", "stages", "dojo", "stage.glb")
CHAR = os.path.expanduser("~/workspace/cape-pantera-round5/cape-tripo/cape-jones-tripo-rigged-round5.glb")
TEST = os.environ.get("WAVE3_TEST") == "1"
FPS, SECONDS = 24, 8
FRAMES = FPS * SECONDS

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- stage ----------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=STAGE)
stage_objs = [o for o in bpy.data.objects if o not in before]
# stage is authored in centimetre-like units (bbox ~1618 x 1619 x 482);
# 0.01 puts it at ~16 m across, character is 1.72 m.
root = bpy.data.objects.new("DojoPurpleLot", None)
scene.collection.objects.link(root)
for o in stage_objs:
    if o.parent is None:
        o.parent = root
root.scale = (0.01, 0.01, 0.01)
bpy.context.view_layer.update()

# floor height at centre (before character import)
dg = bpy.context.evaluated_depsgraph_get()
floor_z = 0.0
hits = []
for dx, dy in [(0, 0), (0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.5), (1.5, 1.5), (-1.5, -1.5)]:
    # start below the roof (bbox top z=4.19) so the first hit is the floor
    hit, loc, *_ = scene.ray_cast(dg, Vector((dx, dy, 2.6)), Vector((0, 0, -1)))
    print(f"RAY {dx} {dy} hit={hit} z={loc.z if hit else None}")
    if hit:
        hits.append(round(loc.z, 3))
if hits:
    hits.sort(); floor_z = hits[len(hits)//2]  # median floor height
print("FLOOR_Z", floor_z)

# ---------- purple-lot reskin ----------
# Palette from the dancers purple-lot proof: deep indigo sky, purple lot,
# magenta horizon glow. Every stage material's base colour is remapped:
# keep 30% of the original hue identity, pull the rest onto an
# indigo -> purple -> magenta ramp by luminance, darken for night.
# Flat colours + roughness 0.95 = ink/toon feel; bright materials get a
# magenta emission so lanterns/windows glow like lot lights.
RAMP = [(0.0, (0.05, 0.02, 0.13)), (0.35, (0.16, 0.05, 0.34)),
        (0.65, (0.30, 0.08, 0.52)), (0.88, (0.56, 0.15, 0.72)),
        (1.0, (0.88, 0.42, 0.84))]

def ramp_color(t):
    for (t0, c0), (t1, c1) in zip(RAMP, RAMP[1:]):
        if t <= t1:
            f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return tuple(a + (b - a) * f for a, b in zip(c0, c1))
    return RAMP[-1][1]

stats = {"mats": 0, "linked_base": 0, "emissive": 0}
for mat in bpy.data.materials:
    if not mat.use_nodes:
        continue
    princ = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if princ is None:
        continue
    stats["mats"] += 1
    base_in = princ.inputs["Base Color"]
    orig = tuple(base_in.default_value)[:3]
    if base_in.links:
        stats["linked_base"] += 1
        # vertex-colour / texture driven: multiply a purple night tint in
        src = base_in.links[0].from_socket
        mix = mat.node_tree.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 0.85
        mix.inputs[2].default_value = (0.45, 0.22, 0.85, 1.0)
        mat.node_tree.links.new(src, mix.inputs[1])
        mat.node_tree.links.new(mix.outputs[0], base_in)
        lum = 0.5
    else:
        lum = 0.2126 * orig[0] + 0.7152 * orig[1] + 0.0722 * orig[2]
        rc = ramp_color(min(1.0, lum ** 0.8))
        new = tuple(0.30 * o + 0.70 * r for o, r in zip(orig, rc))
        base_in.default_value = (*new, 1.0)
    if "Roughness" in princ.inputs:
        princ.inputs["Roughness"].default_value = 0.95
    if "Specular IOR Level" in princ.inputs:
        princ.inputs["Specular IOR Level"].default_value = 0.15
    elif "Specular" in princ.inputs:
        princ.inputs["Specular"].default_value = 0.15
    # glow for originally-bright / emissive materials (lanterns, screens)
    em_in = princ.inputs.get("Emission Color") or princ.inputs.get("Emission")
    em_str = princ.inputs.get("Emission Strength")
    orig_em = sum(tuple(em_in.default_value)[:3]) if em_in else 0
    if em_in and lum > 0.92:
        em_in.default_value = (1.0, 0.25, 0.85, 1.0)
        if em_str:
            em_str.default_value = 0.9
        stats["emissive"] += 1
print("RESKIN", stats)

# export reskinned stage only (flat base colours carry into glTF)
if not TEST:
    bpy.ops.object.select_all(action="DESELECT")
    for o in stage_objs + [root]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(HERE, "stage-purple-lot.glb"),
        export_format="GLB", use_selection=True, export_apply=True)
    print("EXPORTED stage-purple-lot.glb")

# ---------- render-speed collapse (render copy only) ----------
# 545 unique materials = 545 shader compiles on software GL (minutes/frame).
# Bucket stage materials into 24 purple-lot palette materials by remapped
# colour, then join the 285 stage meshes into one object. The exported
# stage-purple-lot.glb above keeps all 545 reskinned materials.
buckets = {}
def bucket_mat(color, emissive):
    key = (tuple(round(c * 5) / 5 for c in color), emissive)
    if key not in buckets:
        m = bpy.data.materials.new(f"PurpleLot_{len(buckets):02d}")
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (*color, 1.0)
        m.diffuse_color = (*color, 1.0)  # Workbench viewport colour
        p.inputs["Roughness"].default_value = 0.95
        if emissive:
            em = p.inputs.get("Emission Color") or p.inputs.get("Emission")
            em.default_value = (1.0, 0.25, 0.85, 1.0)
            p.inputs["Emission Strength"].default_value = 0.9
        buckets[key] = m
    return buckets[key]

for o in stage_objs:
    if o.type != "MESH":
        continue
    for slot in o.material_slots:
        m = slot.material
        if m is None or not m.use_nodes:
            continue
        princ = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if princ is None:
            continue
        col = tuple(princ.inputs["Base Color"].default_value)[:3]
        em_str = princ.inputs.get("Emission Strength")
        slot.material = bucket_mat(col, bool(em_str and em_str.default_value > 0.1))
print("BUCKETS", len(buckets))
bpy.ops.object.select_all(action="DESELECT")
meshes = [o for o in stage_objs if o.type == "MESH"]
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.join()
joined = bpy.context.view_layer.objects.active
print("JOINED stage meshes into", joined.name, "slots", len(joined.material_slots))
bucket_list = list(buckets.values())
remap = {}
for i, slot in enumerate(joined.material_slots):
    remap[i] = bucket_list.index(slot.material) if slot.material in bucket_list else 0
for poly in joined.data.polygons:
    poly.material_index = remap.get(poly.material_index, 0)
joined.data.materials.clear()
for m in bucket_list:
    joined.data.materials.append(m)
print("SLOTS collapsed to", len(joined.material_slots), "polys", len(joined.data.polygons))
dec = joined.modifiers.new("Decimate", "DECIMATE")
dec.ratio = 1.0 if os.environ.get('WAVE3_BAKE')=='1' else 0.35
bpy.context.view_layer.objects.active = joined
bpy.ops.object.modifier_apply(modifier=dec.name)
print("DECIMATED polys", len(joined.data.polygons))

# ---------- character (existing Cape Tripo, read-only) ----------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=CHAR)
char_objs = [o for o in bpy.data.objects if o not in before]
char_objs = [o for o in char_objs if not o.name.startswith("Icosphere")]
for o in bpy.data.objects:
    if o.name.startswith("Icosphere"):  # placeholder blob, not part of him
        bpy.data.objects.remove(o, do_unlink=True)
        break
arm = next(o for o in char_objs if o.type == "ARMATURE")
# baked wave action (round-5 capepush variant), looped; NOT the campy walk
wave = bpy.data.actions.get("wave_r5_capepush_Character")
arm.animation_data.action = wave
for fc in wave.fcurves:
    fc.modifiers.new("CYCLES")
eyes = bpy.data.objects.get("CapeJones_Eyes.001")
eye_act = bpy.data.actions.get("wave_r5_capepush_CapeJones_Eyes.001")
if eyes and eye_act:
    try:
        if not eyes.animation_data:
            eyes.animation_data_create()
        eyes.animation_data.action = eye_act
        for fc in eye_act.fcurves:
            fc.modifiers.new("CYCLES")
    except Exception as e:
        print("EYES action skipped:", e)
# stand him at stage centre on the floor, facing -Y (toward camera arc)
char_root = bpy.data.objects.new("CapeInDojo", None)
scene.collection.objects.link(char_root)
for o in char_objs:
    if o.parent is None:
        o.parent = char_root
char_root.location = (0.0, 0.0, floor_z)
char_root.rotation_euler = (0, 0, math.radians(180))
print("CHAR placed floor_z", floor_z, "action", wave.name, wave.frame_range[:])

# soft contact shadow (shadow maps off for render speed)
bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.55, fill_type="NGON",
                                  location=(0, 0, floor_z + 0.012))
disc = bpy.context.object
disc.name = "ContactShadow"
dm = bpy.data.materials.new("ContactShadowMat")
dm.use_nodes = True
dm.blend_method = "BLEND"
dp = dm.node_tree.nodes["Principled BSDF"]
dp.inputs["Base Color"].default_value = (0.02, 0.0, 0.05, 1.0)
dp.inputs["Alpha"].default_value = 0.55
disc.data.materials.append(dm)

# ---------- purple-lot night lighting ----------
world = bpy.data.worlds.new("PurpleLotNight")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.06, 0.02, 0.16, 1.0)
bg.inputs[1].default_value = 0.55

def light(name, typ, loc, color, energy, rot=(0, 0, 0), size=1.0):
    d = bpy.data.lights.new(name, typ)
    d.color = color; d.energy = energy; d.use_shadow = False
    if typ == "AREA":
        d.shape = "DISK"; d.size = size
    if typ == "SPOT":
        d.spot_size = math.radians(50); d.spot_blend = 0.6
    o = bpy.data.objects.new(name, d)
    o.location = loc; o.rotation_euler = rot
    scene.collection.objects.link(o)
    return o

light("MoonPurple", "SUN", (0, 0, 8), (0.55, 0.35, 1.0), 1.1,
      rot=(math.radians(55), 0, math.radians(30)))
light("MagentaBack", "AREA", (0, 5.5, floor_z + 3.2), (1.0, 0.15, 0.8), 900,
      rot=(math.radians(90), 0, math.radians(180)), size=6)
light("LotPinkKey", "SPOT", (-3.2, -4.5, floor_z + 4.2), (1.0, 0.55, 0.85), 650,
      rot=(math.radians(58), 0, math.radians(-32)))
light("VioletFill", "POINT", (3.6, -2.6, floor_z + 2.4), (0.45, 0.2, 1.0), 260)
light("HeroSpot", "SPOT", (0.6, -3.4, floor_z + 3.6), (1.0, 0.85, 0.95), 420,
      rot=(math.radians(52), 0, math.radians(8)))

# purge the ~700 stage empties + orphan materials/actions (sync cost)
for o in list(bpy.data.objects):
    if o.type == "EMPTY" and o.name not in ("DojoPurpleLot", "CapeInDojo",
                                           "CapeJones_Body", "CapeJones_Eyes"):
        bpy.data.objects.remove(o, do_unlink=True)
for _ in range(3):
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
print("OBJECTS after purge", len(bpy.data.objects), "mats", len(bpy.data.materials))

# ---------- camera: slow arc + push-in ----------
cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 38
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = Vector((0, 0, floor_z + 0.95))
for f in range(1, FRAMES + 1):
    t = (f - 1) / max(1, FRAMES - 1)
    ang = math.radians(-34 + 62 * t)          # arc across the front
    radius = 6.9 - 1.7 * t                     # push-in
    cam.location = (radius * math.sin(ang), -radius * math.cos(ang),
                    floor_z + 2.7 - 0.7 * t)
    direction = target - Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)


# ---------- bake evaluated geometry for the fast rasterizer ----------
if os.environ.get("WAVE3_BAKE") == "1":
    import struct, json
    out = os.environ.get("WAVE3_BAKE_DIR", "/tmp/wave3bake")
    os.makedirs(out, exist_ok=True)
    dg = bpy.context.evaluated_depsgraph_get()
    # stage: static tris with bucket colour + emissive flag
    joined = bpy.data.objects["Cube"] if "Cube" in bpy.data.objects else None
    stage_mesh_obj = max((o for o in bpy.data.objects if o.type == "MESH"),
                         key=lambda o: len(o.data.polygons))
    me = stage_mesh_obj.data
    me.calc_loop_triangles()
    cols = []
    for slot in stage_mesh_obj.material_slots:
        m = slot.material
        p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        em = p.inputs.get("Emission Strength")
        cols.append((tuple(p.inputs["Base Color"].default_value)[:3],
                     1.0 if em and em.default_value > 0.1 else 0.0))
    mw = stage_mesh_obj.matrix_world
    with open(os.path.join(out, "stage.bin"), "wb") as fh:
        fh.write(struct.pack("<I", len(me.loop_triangles)))
        for tri in me.loop_triangles:
            c, e = cols[tri.material_index]
            for vi in tri.vertices:
                w = mw @ me.vertices[vi].co
                fh.write(struct.pack("<3f", w.x, w.y, w.z))
            fh.write(struct.pack("<4f", c[0], c[1], c[2], e))
    print("BAKE stage tris", len(me.loop_triangles), "cols", cols)
    # character textures + material map
    texmap = {}
    char_meshes = [o for o in char_objs if o.type == "MESH"]
    for o in char_meshes:
        for slot in o.material_slots:
            m = slot.material
            if m is None or m.name in texmap:
                continue
            img = None; flat = (0.8, 0.8, 0.8)
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        flat = tuple(n.inputs["Base Color"].default_value)[:3]
                        links = n.inputs["Base Color"].links
                        if links and links[0].from_node.type == "TEX_IMAGE":
                            img = links[0].from_node.image
            if img:
                path = os.path.join(out, f"tex_{len(texmap)}.png")
                img.filepath_raw = path; img.file_format = "PNG"; img.save()
                texmap[m.name] = {"tex": path, "flat": flat}
            else:
                texmap[m.name] = {"tex": None, "flat": flat}
    print("BAKE texmap", texmap)
    # character static topology (indices/uv/texid) + per-frame positions
    topo = []   # (mesh_idx, v0,v1,v2, uv0..2, texid, flat rgb)
    offsets = {}; total_v = 0
    for o in char_meshes:
        offsets[o.name] = total_v
        total_v += len(o.data.vertices)
    tex_list = list(texmap.values())
    def texid_of(mat):
        if mat is None: return -1
        info = texmap.get(mat.name)
        return tex_list.index(info) if info and info["tex"] else -1
    def flat_of(mat):
        info = texmap.get(mat.name) if mat else None
        return info["flat"] if info else (0.8, 0.8, 0.8)
    for o in char_meshes:
        me = o.data; me.calc_loop_triangles()
        uv = me.uv_layers.active.data if me.uv_layers.active else None
        for tri in me.loop_triangles:
            mat = o.material_slots[tri.material_index].material if o.material_slots else None
            uvs = []
            for li in tri.loops:
                uvs.append(tuple(uv[li].uv) if uv else (0.0, 0.0))
            topo.append((offsets[o.name] + tri.vertices[0],
                         offsets[o.name] + tri.vertices[1],
                         offsets[o.name] + tri.vertices[2],
                         uvs, texid_of(mat), flat_of(mat)))
    with open(os.path.join(out, "char_topo.bin"), "wb") as fh:
        fh.write(struct.pack("<II", len(topo), total_v))
        for a, b, c, uvs, tid, flat in topo:
            fh.write(struct.pack("<3i", a, b, c))
            for u, v in uvs:
                fh.write(struct.pack("<2f", u, v))
            fh.write(struct.pack("<i3f", tid, *flat))
    print("BAKE char tris", len(topo), "verts", total_v)
    with open(os.path.join(out, "char_frames.bin"), "wb") as fh:
        for f in range(1, FRAMES + 1):
            scene.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            import numpy as np
            for o in char_meshes:
                ev = o.evaluated_get(dg)
                em = ev.to_mesh()
                arr = np.empty(len(em.vertices) * 3, dtype=np.float32)
                em.vertices.foreach_get("co", arr)
                arr = arr.reshape(-1, 3)
                mw = np.array(ev.matrix_world, dtype=np.float64)
                arr = (arr @ mw[:3, :3].T + mw[:3, 3]).astype(np.float32)
                fh.write(arr.tobytes())
                ev.to_mesh_clear()
            if f % 48 == 0:
                print("BAKE frame", f)
    json.dump({"floor_z": floor_z, "frames": FRAMES, "fps": FPS,
               "textures": [t["tex"] for t in tex_list]},
              open(os.path.join(out, "meta.json"), "w"))
    print("BAKE DONE", out)
    raise SystemExit(0)

# ---------- render ----------
if os.environ.get("WAVE3_EEVEE") == "1":
    scene.render.engine = "BLENDER_EEVEE"
else:
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "TEXTURE"
    sh.show_cavity = False
    sh.cavity_type = "BOTH"
    sh.show_shadows = False
    sh.shadow_intensity = 0.45
    sh.show_object_outline = False
    sh.object_outline_color = (0.05, 0.0, 0.10)
    sh.background_type = "WORLD"
    scene.display.render_aa = "OFF"
scene.eevee.taa_render_samples = 2
scene.eevee.use_bloom = False
scene.eevee.bloom_threshold = 0.55
scene.eevee.bloom_intensity = 0.55
scene.eevee.use_gtao = False
scene.eevee.use_shadow_high_bitdepth = False
scene.view_settings.view_transform = "Standard"   # keep purples saturated
scene.view_settings.look = "Medium High Contrast"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, FRAMES
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.compression = 0
if TEST:
    scene.render.resolution_percentage = 75
    scene.frame_set(60)
    scene.render.filepath = os.path.join(HERE, "test-frame.png")
    bpy.ops.render.render(write_still=True)
    print("TEST FRAME DONE")
else:
    os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
    scene.render.filepath = os.path.join(HERE, "frames", "f")
    bpy.ops.render.render(animation=True)
    print("ANIMATION DONE", FRAMES)
