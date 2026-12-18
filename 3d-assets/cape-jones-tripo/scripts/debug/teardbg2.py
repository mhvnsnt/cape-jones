import bpy,numpy as np,sys
bpy.ops.wm.open_mainfile(filepath='/home/user/work/out/step4b.blend')
sc=bpy.context.scene; arm=bpy.data.objects['Character']; body=bpy.data.objects['CapeJones_Body']
dg=bpy.context.evaluated_depsgraph_get(); me=body.data
E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
def coords():
    ev=body.evaluated_get(dg); m=ev.to_mesh(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); ev.to_mesh_clear(); return c.reshape(-1,3)
arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
sc.frame_set(1); dg.update(); rest=coords(); L0=np.linalg.norm(rest[E[:,0]]-rest[E[:,1]],axis=1)
for clip in ('idle','walk','wave'):
    a=bpy.data.actions[clip]; arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]
    for f in (10,40):
        sc.frame_set(f); dg.update(); p=coords(); L=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1); s=L/(L0+1e-7)
        print(clip,f,'bad',round((s>2.5).mean()*100,3),'% max',round(s.max(),1),'edges>1cm stretch',((L-L0)>0.01).sum())
# weight jumps
W=np.zeros((len(me.vertices),len(body.vertex_groups)))
for v in me.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
jump=np.abs(W[E[:,0]]-W[E[:,1]]).sum(1)
print('edges with weight jump>1.0:',(jump>1.0).sum(),'>0.5:',(jump>0.5).sum(),'of',len(E))
