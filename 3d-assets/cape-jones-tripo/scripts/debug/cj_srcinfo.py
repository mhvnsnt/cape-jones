import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for o in bpy.data.objects: print(o.name,o.type,tuple(round(v,3) for v in o.matrix_world.to_euler()),tuple(round(v,3) for v in o.matrix_world.to_scale()))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('bones',len(arm.data.bones))
for b in ('Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightArm'):
    if b in arm.data.bones:
        bb=arm.data.bones[b]; print(b,(arm.matrix_world@bb.head_local).to_tuple(3),(arm.matrix_world@bb.tail_local).to_tuple(3), bb.parent.name if bb.parent else None)
    else: print('MISSING',b)
for a in bpy.data.actions: print('action',a.name,a.frame_range[:], len(a.layers) if hasattr(a,'layers') else '')
