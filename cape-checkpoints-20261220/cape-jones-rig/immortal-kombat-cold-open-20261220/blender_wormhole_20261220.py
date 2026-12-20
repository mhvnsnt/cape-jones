"""Blender wormhole tunnel for Immortal Kombat cold open.
Real 3D geometry + emission + lights + volume + glare compositor.
Eevee, 960x540, 48 frames loop. Run:
blender -b --python blender_wormhole_20261220.py
"""
import bpy, math, os
OUT = os.path.expanduser("~/workspace/cape-jones-rig/immortal-kombat-cold-open-20261220/work/tunnel")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.cycles.device = 'CPU'
scene.render.resolution_x, scene.render.resolution_y = 512, 288
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 16
scene.frame_step = 2
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(OUT, "tun_")
scene.world = bpy.data.worlds.new("W")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.0, 0.03, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def mat_emission(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m

# spiral tube: helix curve with bevel = wormhole wall ribs
curve = bpy.data.curves.new("helix", 'CURVE'); curve.dimensions = '3D'
curve.bevel_depth = 0.16; curve.bevel_resolution = 3
sp = curve.splines.new('POLY'); pts = []
for i in range(361):
    t = i / 360.0; ang = t * math.pi * 2 * 9
    pts.append((math.cos(ang) * 2.6, math.sin(ang) * 2.6, -t * 46))
sp.points.add(len(pts) - 1)
for p, co in zip(sp.points, pts): p.co = (*co, 1)
helix = bpy.data.objects.new("WormholeHelix", curve)
scene.collection.objects.link(helix)
helix.data.materials.append(mat_emission("magenta", (1.0, 0.08, 0.75), 2.4))

# second counter-helix, violet
curve2 = bpy.data.curves.new("helix2", 'CURVE'); curve2.dimensions = '3D'
curve2.bevel_depth = 0.09; curve2.bevel_resolution = 2
sp2 = curve2.splines.new('POLY'); pts2 = []
for i in range(361):
    t = i / 360.0; ang = -t * math.pi * 2 * 7 + 1.2
    pts2.append((math.cos(ang) * 3.1, math.sin(ang) * 3.1, -t * 46))
sp2.points.add(len(pts2) - 1)
for p, co in zip(sp2.points, pts2): p.co = (*co, 1)
helix2 = bpy.data.objects.new("WormholeHelix2", curve2)
scene.collection.objects.link(helix2)
helix2.data.materials.append(mat_emission("violet", (0.45, 0.1, 1.0), 2.0))

# tunnel wall cylinder, dark with fresnel-ish emission via noise texture
bpy.ops.mesh.primitive_cylinder_add(radius=3.6, depth=48, vertices=48, end_fill_type='NOTHING',
                                    location=(0, 0, -23))
wall = bpy.context.active_object; wall.name = "TunnelWall"
wm = bpy.data.materials.new("wall"); wm.use_nodes = True
nt = wm.node_tree; bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.05, 0.01, 0.12, 1)
bsdf.inputs["Roughness"].default_value = 0.35
bsdf.inputs["Emission Color"].default_value = (0.35, 0.02, 0.6, 1)
bsdf.inputs["Emission Strength"].default_value = 0.16
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs["Scale"].default_value = 6.0
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (0.02, 0, 0.08, 1)
ramp.color_ramp.elements[1].color = (0.55, 0.04, 0.5, 1)
nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
wall.data.materials.append(wm)
# flip normals inward
bpy.context.view_layer.objects.active = wall
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.flip_normals()
bpy.ops.object.mode_set(mode='OBJECT')

# glowing exit disc far end
bpy.ops.mesh.primitive_circle_add(radius=2.4, vertices=32, fill_type='NGON',
                                  location=(0, 0, -45.5))
exit_disc = bpy.context.active_object
exit_disc.data.materials.append(mat_emission("exit", (1.0, 0.85, 1.0), 4.0))

# lights down the tunnel
for i, z in enumerate((-4, -14, -26, -38)):
    ld = bpy.data.lights.new(f"L{i}", 'POINT')
    ld.energy = 320; ld.color = (1.0, 0.25, 0.9) if i % 2 == 0 else (0.5, 0.3, 1.0)
    lo = bpy.data.objects.new(f"L{i}", ld); lo.location = (0, 0, z)
    scene.collection.objects.link(lo)

cam_data = bpy.data.cameras.new("Cam"); cam_data.lens = 22
cam = bpy.data.objects.new("Cam", cam_data); scene.collection.objects.link(cam)
scene.camera = cam
# animate: camera pushes in + helix rotates (looping-ish over 48f)
for f in (1, 16):
    k = (f - 1) / 15.0
    cam.location = (math.sin(k * 6.28) * 0.35, math.cos(k * 6.28) * 0.25, 2.0 - k * 9.0)
    cam.rotation_euler = (0, 0, k * math.radians(50))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
    helix.rotation_euler = (0, 0, k * math.radians(140))
    helix.keyframe_insert("rotation_euler", frame=f)
    helix2.rotation_euler = (0, 0, -k * math.radians(110))
    helix2.keyframe_insert("rotation_euler", frame=f)

# compositor glare
scene.use_nodes = True
cnt = scene.node_tree; cnt.nodes.clear()
rl = cnt.nodes.new('CompositorNodeRLayers')
glare = cnt.nodes.new('CompositorNodeGlare')
glare.glare_type = 'FOG_GLOW'; glare.quality = 'HIGH'
glare.threshold = 0.35; glare.size = 7
comp = cnt.nodes.new('CompositorNodeComposite')
cnt.links.new(rl.outputs["Image"], glare.inputs["Image"])
cnt.links.new(glare.outputs["Image"], comp.inputs["Image"])

bpy.ops.render.render(animation=True)
print("TUNNEL DONE", OUT)
