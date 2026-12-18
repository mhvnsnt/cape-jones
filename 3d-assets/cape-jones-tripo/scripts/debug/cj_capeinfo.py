import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
c=bpy.data.objects['CapeJones_Cape']; mw=c.matrix_world
P=np.array([tuple(mw@v.co) for v in c.data.vertices])
print('verts',len(P),'min',P.min(0).round(3),'max',P.max(0).round(3))
for z in np.arange(0.3,1.7,0.1):
    m=(P[:,2]>=z)&(P[:,2]<z+0.1)
    if m.sum(): q=P[m]; print(f'z{z:.1f} n{m.sum():6d} x[{q[:,0].min():+.2f},{q[:,0].max():+.2f}] y[{q[:,1].min():+.2f},{q[:,1].max():+.2f}]')
arm=bpy.data.objects['Character']
for b in ('Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','RightArm','LeftUpLeg','LeftLeg','LeftFoot'):
    bb=arm.data.bones[b]; print(b,(arm.matrix_world@bb.head_local).to_tuple(3),(arm.matrix_world@bb.tail_local).to_tuple(3))
print([m.type for m in c.modifiers],[g.name for g in c.vertex_groups][:10],len(c.vertex_groups))
