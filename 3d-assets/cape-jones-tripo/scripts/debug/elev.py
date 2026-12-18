import bpy,sys,math,numpy as np
bpy.ops.wm.open_mainfile(filepath='/home/user/work/out/step5.blend')
arm=bpy.data.objects['Character']; sc=bpy.context.scene
for c in ('wave','react_laugh'):
    a=bpy.data.actions[c]; arm.animation_data.action=a
    best=(-99,0,'')
    for f in range(1,121):
        sc.frame_set(f)
        for s in ('Left','Right'):
            pb=arm.pose.bones[s+'Arm']; d=np.array(arm.matrix_world@pb.tail)-np.array(arm.matrix_world@pb.head); el=math.degrees(math.asin(d[2]/np.linalg.norm(d)))
            if el>best[0]: best=(el,f,s)
    print('ELEV',c,best)
