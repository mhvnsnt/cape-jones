import bpy, sys, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
arm=bpy.data.objects['Character']; sc=bpy.context.scene
a=bpy.data.actions['walk']; arm.animation_data.action=a
ad=arm.animation_data
print('slot', getattr(ad,'action_slot',None), [s.identifier for s in a.slots] if hasattr(a,'slots') else '')
sc.frame_set(20)
mw=arm.matrix_world
for b in ('Hips','LeftArm','LeftForeArm','LeftHand','LeftUpLeg','LeftLeg'):
    pb=arm.pose.bones[b]
    print(b, [round(x,3) for x in pb.rotation_quaternion], 'head', (mw@pb.head).to_tuple(3), 'tail',(mw@pb.tail).to_tuple(3))
fc=[f for f in (a.layers[0].strips[0].channelbags[0].fcurves) if 'LeftArm"].rotation_quaternion' in f.data_path][:1]
k=fc[0].keyframe_points; print('nkeys',len(k), k[19].co[:], k[19].handle_left[:], k[19].handle_right[:], k[19].interpolation)
