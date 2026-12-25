import bpy, os, math
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, 'pantera_dnc_bank_proof_v2.glb'))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
print('ACTIONS', [a.name for a in bpy.data.actions])
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'; scene.display.shading.color_type = 'TEXTURE'
scene.render.resolution_x = 640; scene.render.resolution_y = 640
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
cam_data = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_data)
scene.collection.objects.link(cam)
# Pantera faces -Z glTF = +Y Blender; camera in front
cam.location = (1.0, -2.6, 1.35); cam_data.lens = 40
cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
sun_data = bpy.data.lights.new('sun', 'SUN'); sun = bpy.data.objects.new('sun', sun_data)
scene.collection.objects.link(sun); sun.rotation_euler = (math.radians(50), 0, math.radians(30))
arm.animation_data_clear(); arm.animation_data_create()
for label in ['dnc_kamae_stance', 'dnc_direct', 'dnc_intro']:
    act = bpy.data.actions[label+'_Character']
    arm.animation_data.action = act
    fr = act.frame_range
    print(label, list(fr))
    for f in [int(fr[0]), int(fr[0] + (fr[1]-fr[0])/3), int(fr[0] + 2*(fr[1]-fr[0])/3), int(fr[1])]:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(BASE, f'still_{label}_{f}.png')
        bpy.ops.render.render(write_still=True)
# video: combined via NLA strips
arm.animation_data_clear(); arm.animation_data_create()
track = arm.animation_data.nla_tracks.new()
start = 1
for label in ['dnc_kamae_stance', 'dnc_direct', 'dnc_intro']:
    act = bpy.data.actions[label+'_Character']
    strip = track.strips.new(label, start, act)
    start += int(act.frame_range[1] - act.frame_range[0]) + 1
scene.frame_start = 1; scene.frame_end = start - 1; scene.frame_step = 2
scene.render.fps = 30
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'; scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
scene.render.filepath = os.path.join(BASE, 'dnc_bank_on_pantera_proof_v2.mp4')
bpy.ops.render.render(animation=True)
print('VIDEO DONE', scene.frame_end)
