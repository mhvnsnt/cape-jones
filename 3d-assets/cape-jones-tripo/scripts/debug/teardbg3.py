import bpy,numpy as np,sys,mathutils
from collections import Counter
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
sc=bpy.context.scene; arm=bpy.data.objects['Character']; body=bpy.data.objects['CapeJones_Body']
dg=bpy.context.evaluated_depsgraph_get(); me=body.data
E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
def coords():
    ev=body.evaluated_get(dg); m=ev.to_mesh(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',c); ev.to_mesh_clear(); return c.reshape(-1,3)
arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
sc.frame_set(1); dg.update(); rest=coords(); L0=np.linalg.norm(rest[E[:,0]]-rest[E[:,1]],axis=1)
a=bpy.data.actions['idle']; arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]; sc.frame_set(10); dg.update(); p=coords()
L=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1); bad=np.where((L/(L0+1e-7)>2.5))[0]
vg={g.index:g.name for g in body.vertex_groups}
def top(v): 
    g=sorted([(x.weight,vg[x.group]) for x in me.vertices[v].groups],reverse=True); return g[0][1] if g else '-'
c=Counter(); mw=body.matrix_world
for i in bad: c[tuple(sorted((top(E[i,0]),top(E[i,1]))))]+=1
print(c.most_common(12))
# are bad-edge verts in tiny disconnected islands / non-manifold?
import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
nm=sum(1 for i in bad if not bm.edges.get([bm.verts[E[i,0]],bm.verts[E[i,1]]]).is_manifold); print('bad nonmanifold',nm,'of',len(bad))
print('L0 bad median',np.median(L0[bad]),'L bad median',np.median(L[bad]))
pts=np.array([mw@mathutils.Vector(rest[E[i,0]]) for i in bad]); print('z hist',np.histogram(pts[:,2],bins=8,range=(0,1.8)))
gap=np.where((L-L0)>0.012)[0]; print('gaps',len(gap))
def w(v): return sorted([(round(x.weight,2),vg[x.group]) for x in me.vertices[v].groups],reverse=True)[:3]
for i in gap[np.argsort(-(L-L0)[gap])][:12]:
    a,b=E[i]; print(round(L0[i],4),round(L[i],4),np.round(np.array(mw@mathutils.Vector(rest[a])),3),w(a),'|',np.round(np.array(mw@mathutils.Vector(rest[b])),3),w(b))
c2=Counter()
for i in gap: c2[tuple(sorted((top(E[i,0]),top(E[i,1]))))]+=1
print(c2.most_common(10))
