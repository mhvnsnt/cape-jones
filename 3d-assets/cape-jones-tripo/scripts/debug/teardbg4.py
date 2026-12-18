import bpy,numpy as np,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
sc=bpy.context.scene; arm=bpy.data.objects['Character']; body=bpy.data.objects['CapeJones_Body']
dg=bpy.context.evaluated_depsgraph_get(); me=body.data
E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
def coords():
    ev=body.evaluated_get(dg); m=ev.to_mesh(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); ev.to_mesh_clear(); return c.reshape(-1,3)
arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
sc.frame_set(1); dg.update(); rest=coords(); L0=np.linalg.norm(rest[E[:,0]]-rest[E[:,1]],axis=1)
for clip in ('idle','walk','run','wave','talk_gesture','react_laugh'):
    a=bpy.data.actions[clip]; arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]; n=int(a['cj_frames']); r=[]
    for f in np.linspace(1,n,6).astype(int):
        sc.frame_set(int(f)); dg.update(); p=coords(); L=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)
        gap=(L/(L0+1e-7)>2.5)&(L-L0>0.012); r.append((int(gap.sum()),round(float((L-L0).max()),3)))
    print(clip,r)
