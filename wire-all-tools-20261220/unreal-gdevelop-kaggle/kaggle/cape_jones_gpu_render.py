#!/usr/bin/env python3
"""Cape Jones GPU render - runs INSIDE Blender on Kaggle (T4 x2).
Full quality only (see presets/blender_full_quality_preset.py, inlined
fallback below so this file is self-contained in a notebook).
Usage: blender -b --factory-startup --python cape_jones_gpu_render.py -- \
         --assets /kaggle/input/cape-jones-sliced --out /kaggle/working \
         --engine CYCLES --frames 1
If --assets has the sliced PNGs, they are placed as image planes in the
assembly layout; otherwise a labelled material test scene renders so the
GPU/lighting/VFX path is still proven end-to-end (never a fake claim).
"""
import bpy, math, os, sys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default
ASSETS, OUT = arg("--assets", "/kaggle/input/cape-jones-sliced"), arg("--out", "/kaggle/working")
ENGINE, FRAMES = arg("--engine", "CYCLES").upper(), int(arg("--frames", "1"))
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
# --- full-quality preset (inlined; keep in sync with presets/ file) ---
r = scene.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
r.use_motion_blur, r.motion_blur_shutter = True, 0.5
r.image_settings.file_format, r.image_settings.color_depth = "PNG", "16"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - High Contrast"
if ENGINE == "CYCLES":
    r.engine = "CYCLES"; c = scene.cycles
    c.samples, c.use_denoising, c.denoiser = 512, True, "OPENIMAGEDENOISE"
    c.use_adaptive_sampling, c.adaptive_threshold = True, 0.01
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 12, 8, 8
    c.transmission_bounces, c.volume_bounces = 12, 4
    c.caustics_reflective = c.caustics_refractive = True
    c.use_fast_gi, c.ao_bounces_render = False, 8
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dev_type; prefs.get_devices()
            gpu = [d for d in prefs.devices if d.type in ("OPTIX", "CUDA")]
            if gpu:
                for d in prefs.devices: d.use = d in gpu
                c.device = "GPU"
                print("CYCLES GPU:", [d.name for d in gpu]); break
        except Exception as e:
            print("device", dev_type, "failed:", e)
    else:
        c.device = "CPU"; print("WARNING: no GPU found - check Kaggle accelerator = GPU T4 x2")
else:
    r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [i.identifier for i in r.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"; e = scene.eevee
    for a, v in (("taa_render_samples",128),("use_shadows",True),("use_shadow",True),("shadow_ray_count",4),("shadow_step_count",16),("use_volumetric_shadows",True),("volumetric_samples",128)):
        if hasattr(e, a): setattr(e, a, v)
    for a, v in (("use_bloom", True), ("use_ssr", True), ("use_gtao", True),
                 ("use_soft_shadows", True)):
        if hasattr(e, a): setattr(e, a, v)

# --- dual-light rig + ambient (warm key / cyan back rim / fill / bounce) ---
world = bpy.data.worlds.new("CJ_World"); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value, bg.inputs[1].default_value = (0.05, 0.07, 0.14, 1), 0.6
def light(name, typ, loc, rot, energy, color, size=3.0):
    d = bpy.data.lights.new(name, typ); d.energy, d.color = energy, color
    if typ == "AREA": d.shape, d.size = "DISK", size
    d.use_shadow = True
    o = bpy.data.objects.new(name, d); o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    scene.collection.objects.link(o)
light("CJ_Key_WarmGold", "AREA", (3, -4, 4), (55, 0, 35), 1200, (1.0, 0.71, 0.31))
light("CJ_Back_CyanRim", "AREA", (-2.5, 4, 3.5), (60, 0, -140), 900, (0.25, 0.85, 1.0))
light("CJ_Fill_Soft", "AREA", (-3.5, -3.5, 2), (60, 0, -40), 250, (0.9, 0.92, 1.0), 4.0)
light("CJ_Bounce_Ambient", "POINT", (0, -2, 0.3), (0, 0, 0), 60, (1.0, 0.85, 0.65))
# Volumetric atmosphere cube (god rays) - VFX gate, never dropped
bpy.ops.mesh.primitive_cube_add(size=8, location=(0, 0, 2))
vol = bpy.context.object; vol.name = "CJ_Atmosphere_Volumetric"
vm = bpy.data.materials.new("CJ_Volume"); vm.use_nodes = True
nt = vm.node_tree; nt.nodes.clear()
out_n = nt.nodes.new("ShaderNodeOutputMaterial")
vol_n = nt.nodes.new("ShaderNodeVolumePrincipled")
vol_n.inputs["Density"].default_value = 0.015
vol_n.inputs["Anisotropy"].default_value = 0.6
nt.links.new(vol_n.outputs[0], out_n.inputs["Volume"])
vol.data.materials.append(vm)

# --- subject: sliced Cape Jones planes, else material test spheres ---
POS = {"Cape_Back_Main": (-0.1, 0.30, 1.55), "Leg_Back": (0.05, 0.18, 0.75),
       "Leg_Front": (0.28, 0.10, 0.75), "Torso_Chest": (0.05, 0.05, 1.75),
       "Pelvis": (0.12, 0.02, 1.25), "Head_Front": (0.12, 0.0, 2.35),
       "Cape_Collar": (0.05, 0.02, 2.12), "Arm_Back": (-0.35, 0.12, 1.55),
       "Arm_Front": (0.55, 0.0, 1.55), "Belt_Overlay": (0.12, -0.02, 1.35)}
placed = 0
if os.path.isdir(ASSETS):
    for fname, (x, y, z) in POS.items():
        path = os.path.join(ASSETS, fname + ".png")
        if not os.path.exists(path): continue
        img = bpy.data.images.load(path)
        h = 1.1 if "Leg" in fname or "Cape_Back" in fname else 0.62
        w = h * img.size[0] / max(img.size[1], 1)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z),
                                         rotation=(math.radians(90), 0, 0))
        plane = bpy.context.object; plane.name = fname; plane.scale = (w, h, 1)
        mat = bpy.data.materials.new(fname); mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = img
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        mat.node_tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        bsdf.inputs["Roughness"].default_value = 0.55
        plane.data.materials.append(mat); placed += 1
print("SLICED PLANES PLACED:", placed)
if placed == 0:
    print("No sliced assets found - rendering material/lighting test scene")
    for i, (rough, metal) in enumerate([(0.15, 0.0), (0.4, 0.9), (0.7, 0.0)]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=(-1.3 + i * 1.3, 0, 1.2))
        m = bpy.data.materials.new(f"Test{i}"); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
        bpy.context.object.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
ground = bpy.context.object
gm = bpy.data.materials.new("Ground"); gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.08, 0.09, 0.13, 1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
ground.data.materials.append(gm)
cam = bpy.data.cameras.new("Cam"); cam.lens = 50
cam_obj = bpy.data.objects.new("Cam", cam)
cam_obj.location, cam_obj.rotation_euler = (0, -6.2, 1.7), (math.radians(86), 0, 0)
scene.collection.objects.link(cam_obj); scene.camera = cam_obj

scene.frame_start, scene.frame_end = 1, FRAMES
r.filepath = os.path.join(OUT, "cape-jones-gpu-")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "cape-jones-gpu-scene.blend"))
bpy.ops.render.render(animation=FRAMES > 1, write_still=FRAMES == 1)
print("RENDER DONE ->", r.filepath, "engine", ENGINE)
