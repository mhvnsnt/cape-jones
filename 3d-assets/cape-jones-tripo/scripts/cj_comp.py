import bpy, bmesh, numpy as np, sys
bpy.ops.wm.open_mainfile(filepath='/home/user/work/out/step1.blend')
body=bpy.data.objects['CapeJones_Body']; cape=bpy.data.objects['CapeJones_Cape']
# rejoin
bpy.ops.object.select_all(action='DESELECT')
cape.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active=body; bpy.ops.object.join()
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode="OBJECT")
me=body.data; mw=body.matrix_world; print("verts after weld",len(me.vertices))
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
# vertex components
nv=len(bm.verts); comp=-np.ones(nv,int); k=0
for v0 in range(nv):
    if comp[v0]>=0: continue
    st=[v0]; comp[v0]=k
    while st:
        v=st.pop()
        for e in bm.verts[v].link_edges:
            o=e.other_vert(bm.verts[v]).index
            if comp[o]<0: comp[o]=k; st.append(o)
    k+=1
co=np.array([ (mw@v.co)[:] for v in bm.verts])
cnt=np.bincount(comp)
print('components',k)
for c in np.argsort(-cnt)[:12]:
    p=co[comp==c]; print(c,cnt[c],'x',p[:,0].min().round(2),p[:,0].max().round(2),'y',p[:,1].min().round(2),p[:,1].max().round(2),'z',p[:,2].min().round(2),p[:,2].max().round(2))
np.save('/home/user/work/out/vcomp.npy',comp); np.save('/home/user/work/out/vco.npy',co)
