import bpy
bpy.ops.wm.open_mainfile(filepath='/home/user/work/out/step3b.blend')
a=bpy.data.objects['Character']
for n in ('LeftShoulder','LeftArm','LeftForeArm','Spine2'):
    b=a.data.bones[n]; print('HB',n,b.parent.name if b.parent else None,tuple(round(x,3) for x in b.head_local),tuple(round(x,3) for x in b.tail_local),a.pose.bones[n].rotation_mode)
print('HB acts',[ (x.name,tuple(x.frame_range)) for x in bpy.data.actions])
print('HB objs',[o.name for o in bpy.data.objects])
