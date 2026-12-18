import sys; sys.path.insert(0,'/home/user/work/scripts')
import bpy, numpy as np, math
from mathutils import Quaternion, Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
arm=bpy.data.objects['Character']; body=bpy.data.objects['CapeJones_Body']
print('arm mw',[tuple(round(x,3) for x in r) for r in arm.matrix_world])
print('body parent',body.parent.name if body.parent else None,[ (m.type,getattr(m,'object',None) and m.object.name) for m in body.modifiers])
print('body mw',[tuple(round(x,3) for x in r) for r in body.matrix_world])
# weight sanity on arm verts
me=body.data; gi={g.index:g.name for g in body.vertex_groups}
bad=0; tot=0; mx=0
for v in me.vertices:
    s=sum(g.weight for g in v.groups); tot+=1
    if abs(s-1)>0.05: bad+=1
print('verts',tot,'unnormalized',bad)
arm.animation_data.action=None
for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0); pb.location=(0,0,0)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg)
P0=np.array([v.co[:] for v in me.vertices]); P1=np.array([v.co[:] for v in ev.data.vertices])
print('identity pose max vert move',np.abs(P1-P0).max())
