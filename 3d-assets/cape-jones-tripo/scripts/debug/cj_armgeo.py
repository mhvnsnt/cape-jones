import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
arm=bpy.data.objects['Character']; body=bpy.data.objects['CapeJones_Body']; mw=arm.matrix_world
for b in arm.data.bones:
    if b.name.startswith('Right') and ('Arm' in b.name or 'Hand' in b.name or 'Shoulder' in b.name):
        print(b.name,(mw@b.head_local).to_tuple(3),(mw@b.tail_local).to_tuple(3))
P=np.array([tuple(body.matrix_world@v.co) for v in body.data.vertices])
m=(P[:,0]>0.2)
for x in np.arange(0.2,1.0,0.05):
    q=P[(P[:,0]>=x)&(P[:,0]<x+0.05)]
    if len(q): print(f'x{x:.2f} n{len(q):5d} z[{q[:,2].min():.2f},{q[:,2].max():.2f}] y[{q[:,1].min():.2f},{q[:,1].max():.2f}]')
