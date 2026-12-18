import sys; sys.path.insert(0,'/home/user/work/scripts')
import bpy
from cj_common import reset,setup_render,camera,still
reset(); bpy.ops.import_scene.gltf(filepath='/home/user/work/out/cape-jones-tripo-rigged.glb')
for o in list(bpy.context.scene.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]; a=bpy.data.actions['idle']; arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]
setup_render(600,600,24); camera((0.2,1.1,1.62),(0,0,1.585),85); bpy.context.scene.frame_set(1); still('/home/user/work/out/face_idle_closed.png')
