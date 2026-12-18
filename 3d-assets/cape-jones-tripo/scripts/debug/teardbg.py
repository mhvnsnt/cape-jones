import bpy,numpy as np,sys
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/user/work/out/cape-jones-tripo-rigged.glb')
sc=bpy.context.scene; arm=[o for o in sc.objects if o.type=='ARMATURE'][0]; body=bpy.data.objects['CapeJones_Body']
dg=bpy.context.evaluated_depsgraph_get(); me=body.data
E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
def coords():
    ev=body.evaluated_get(dg); m=ev.to_mesh(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); ev.to_mesh_clear(); return c.reshape(-1,3)
raw=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',raw); raw=raw.reshape(-1,3)
arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
sc.frame_set(1); dg.update(); rest=coords()
print('rest vs raw max diff',np.abs(rest-raw).max())
L0=np.linalg.norm(rest[E[:,0]]-rest[E[:,1]],axis=1)
print('L0 percentiles',np.percentile(L0,[0,1,5,50,99]))
a=bpy.data.actions['idle']; arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]; sc.frame_set(10); dg.update(); p=coords()
L=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1); s=L/(L0+1e-7); bad=s>2.5
print('bad',bad.sum(),'of',len(s),'L0 of bad pct',np.percentile(L0[bad],[0,50,90,100]),'L of bad',np.percentile(L[bad],[0,50,90,100]))
mw=body.matrix_world; c=rest[E[bad,0]]; print('bad edge loc mean (local)',c.mean(0),c.min(0),c.max(0))
print('obj matrix',body.matrix_world, body.parent, [m.type for m in body.modifiers])
idx=np.argsort(-L)[:1]
vg={g.index:g.name for g in body.vertex_groups}
def w(v): return sorted([(round(g.weight,2),vg[g.group]) for g in me.vertices[v].groups],reverse=True)[:3]
order=np.argsort(-(s*(L>0.01)))[:15]
for i in order:
    a,b=E[i]; print(round(L0[i],4),round(L[i],4),np.round(mw@__import__('mathutils').Vector(rest[a]),3)[:], w(a), w(b))
# bad edges by bone of max weight
from collections import Counter
cnt=Counter()
for i in np.where(bad)[0][:3000]:
    a,b=E[i]; wa=w(a); wb=w(b); cnt[(wa[0][1] if wa else '-',wb[0][1] if wb else '-')]+=1
print(cnt.most_common(15))
