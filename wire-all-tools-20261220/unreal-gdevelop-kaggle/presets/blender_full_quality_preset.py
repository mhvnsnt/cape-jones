#!/usr/bin/env python3
"""Cape Jones FULL-QUALITY Blender preset - Mars 2026-12-20 quality rule.
Optimized highest-quality route only. NEVER lower lighting / VFX /
occlusion / ambient / rig quality to go faster; if a machine cannot run
this, move the job (Kaggle GPU / capable machine), do not degrade it.
Run: blender -b scene.blend --python this.py -- --engine CYCLES|EEVEE
Importable: from blender_full_quality_preset import apply_full_quality
"""
import sys

def apply_full_quality(scene, engine="CYCLES"):
    r = scene.render
    r.resolution_x, r.resolution_y = 1920, 1080
    r.resolution_percentage = 100          # never render at % scale-down
    r.use_motion_blur = True               # VFX gate: stays ON
    r.motion_blur_shutter = 0.5
    r.image_settings.file_format = "PNG"
    r.image_settings.color_depth = "16"    # 16-bit master, no 8-bit shortcut
    r.image_settings.compression = 15
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - High Contrast"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.display_settings.display_device = "sRGB"
    if engine == "CYCLES":
        r.engine = "CYCLES"
        c = scene.cycles
        c.samples = 512                    # final-quality floor, not a draft
        c.use_denoising = True
        c.denoiser = "OPENIMAGEDENOISE"
        c.use_adaptive_sampling = True
        c.adaptive_threshold = 0.01        # tight threshold = quality kept
        c.max_bounces = 12
        c.diffuse_bounces = 8
        c.glossy_bounces = 8
        c.transmission_bounces = 12
        c.volume_bounces = 4
        c.transparent_max_bounces = 12
        c.caustics_reflective = True
        c.caustics_refractive = True
        c.use_fast_gi = False              # NO fast-GI shortcut
        c.ao_bounces_render = 8
        try:  # GPU if present (Kaggle T4), CPU otherwise - same settings
            import bpy
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "OPTIX"
            prefs.get_devices()
            gpu = [d for d in prefs.devices if d.type in ("OPTIX", "CUDA")]
            for d in prefs.devices:
                d.use = d in gpu
            c.device = "GPU" if gpu else "CPU"
        except Exception as e:
            print("Cycles device select fallback to CPU:", e)
            c.device = "CPU"
    else:  # EEVEE (Blender 4.2+/5.x)
        r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [i.identifier for i in r.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
        e = scene.eevee
        for attr, val in (("taa_render_samples",128),("use_shadows",True),("use_shadow",True),("shadow_ray_count",4),("shadow_step_count",16),("use_volumetric_shadows",True),("volumetric_tile_size","2"),("volumetric_samples",128)):
            if hasattr(e, attr): setattr(e, attr, val)
        for attr, val in (("use_bloom", True), ("use_ssr", True),
                          ("use_ssr_refraction", True), ("use_gtao", True),
                          ("gtao_distance", 0.5), ("gtao_factor", 1.0),
                          ("use_soft_shadows", True)):
            if hasattr(e, attr):
                setattr(e, attr, val)
    return scene

def apply_cape_jones_lighting(bpy):
    """Dual-light rig: warm gold key front + cool cyan back/rim (tertiary,
    god rays), ambient world fill. Rim hue follows key within +/-20 deg
    in single-light; cyan valid ONLY as named second source here."""
    import math
    scene = bpy.context.scene
    world = scene.world or bpy.data.worlds.new("CJ_World_Ambient")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:  # ambient deep blue-violet, never zeroed to save time
        bg.inputs[0].default_value = (0.05, 0.07, 0.14, 1.0)
        bg.inputs[1].default_value = 0.6
    def light(name, typ, loc, rot_deg, energy, color, size=2.0):
        old = bpy.data.objects.get(name)
        if old: bpy.data.objects.remove(old, do_unlink=True)
        data = bpy.data.lights.new(name, typ)
        data.energy, data.color = energy, color
        if typ == "AREA": data.shape, data.size = "DISK", size
        if typ == "SUN": data.angle = math.radians(2.0)
        if hasattr(data, "use_shadow"): data.use_shadow = True
        if hasattr(data, "shadow_soft_size"): data.shadow_soft_size = 0.5
        obj = bpy.data.objects.new(name, data)
        obj.location = loc
        obj.rotation_euler = [math.radians(a) for a in rot_deg]
        scene.collection.objects.link(obj)
    light("CJ_Key_WarmGold", "AREA", (3.0, -4.0, 4.0), (55, 0, 35), 1200, (1.0, 0.71, 0.31), 3.0)
    light("CJ_Back_CyanRim", "AREA", (-2.5, 4.0, 3.5), (60, 0, -140), 900, (0.25, 0.85, 1.0), 3.0)
    light("CJ_Fill_Soft", "AREA", (-3.5, -3.5, 2.0), (60, 0, -40), 250, (0.9, 0.92, 1.0), 4.0)
    light("CJ_Bounce_Ambient", "POINT", (0.0, -2.0, 0.3), (0, 0, 0), 60, (1.0, 0.85, 0.65))
    return scene

if __name__ == "__main__":
    import bpy
    engine = "CYCLES"
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if "--engine" in args:
            engine = args[args.index("--engine") + 1].upper()
    apply_full_quality(bpy.context.scene, engine)
    apply_cape_jones_lighting(bpy)
    print("FULL-QUALITY PRESET APPLIED engine=%s res=%dx%d" % (
        engine, bpy.context.scene.render.resolution_x,
        bpy.context.scene.render.resolution_y))
