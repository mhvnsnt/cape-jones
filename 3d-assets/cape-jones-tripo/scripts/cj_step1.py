# Step 1: decimate the Tripo mesh for real-time, weld seams, find the cape by texture colour + smoothing + connectivity, split it out.
import sys; sys.path.insert(0,'/home/user/work/scripts')
from cj_common import *
import bpy, bmesh, numpy as np
src, outblend = sys.argv[-2], sys.argv[-1]
reset(); arm, mesh = load(src)
mesh.name='CapeJones_Body'
bpy.context.view_layer.objects.active=mesh; mesh.select_set(True)
mwi=mesh.matrix_world
vg=mesh.vertex_groups.new(name='keep_head'); vg.add([v.index for v in mesh.data.vertices if (mwi@v.co).z>1.47],1.0,'REPLACE')
# pass 1: decimate the body hard, keep the head (face detail for eyes/mouth)
d=mesh.modifiers.new('dec','DECIMATE'); d.ratio=0.12; d.vertex_group='keep_head'; d.invert_vertex_group=True
while mesh.modifiers[0].name!='dec': bpy.ops.object.modifier_move_up(modifier='dec')
bpy.ops.object.modifier_apply(modifier='dec')
# pass 2: bring the head from ~99k to ~30k faces
d=mesh.modifiers.new('dec','DECIMATE'); d.ratio=0.70; d.vertex_group='keep_head'
while mesh.modifiers[0].name!='dec': bpy.ops.object.modifier_move_up(modifier='dec')
bpy.ops.object.modifier_apply(modifier='dec')
mesh.vertex_groups.remove(mesh.vertex_groups['keep_head'])
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode="OBJECT")
me=mesh.data; mw=mesh.matrix_world
print('faces',len(me.polygons),'verts',len(me.vertices))
mat=mesh.material_slots[0].material
img=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'Color' in n.image.name][0]
W,H=img.size; px=np.array(img.pixels[:],dtype=np.float32).reshape(H,W,4)
nf=len(me.polygons)
uvd=me.uv_layers.active.data; luv=np.zeros(len(uvd)*2,np.float32); uvd.foreach_get('uv',luv); luv=luv.reshape(-1,2)
ls=np.zeros(nf,np.int32); me.polygons.foreach_get('loop_start',ls)
fuv=(luv[ls]+luv[ls+1]+luv[ls+2])/3
col=px[np.clip((fuv[:,1]%1)*H,0,H-1).astype(int),np.clip((fuv[:,0]%1)*W,0,W-1).astype(int),:3]
lum=col.mean(1); sat=col.max(1)-col.min(1)
cent=np.zeros(nf*3,np.float32); me.polygons.foreach_get('center',cent); cent=cent.reshape(-1,3)
cent=np.array([ (mw@__import__('mathutils').Vector(c))[:] for c in cent])
np.save('/home/user/work/out/face_col.npy',col); np.save('/home/user/work/out/face_cent.npy',cent)
dark=(lum<0.30)&(sat<0.14)
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
nbr=[[g.index for e in f.edges for g in e.link_faces if g.index!=f.index] for f in bm.faces]
lab=dark.copy()
for it in range(4):
    new=lab.copy()
    for i in range(nf):
        n=nbr[i]
        if not n: continue
        s=sum(lab[j] for j in n)
        new[i]= s*2>len(n) if s*2!=len(n) else lab[i]
    lab=new
seen=np.zeros(nf,bool); comps=[]
for f0 in range(nf):
    if not lab[f0] or seen[f0]: continue
    st=[f0]; seen[f0]=True; comp=[]
    while st:
        f=st.pop(); comp.append(f)
        for j in nbr[f]:
            if lab[j] and not seen[j]: seen[j]=True; st.append(j)
    comps.append(comp)
comps.sort(key=len,reverse=True)
for c in comps[:6]:
    cc=cent[c]; print(len(c),'x',cc[:,0].min().round(2),cc[:,0].max().round(2),'y',cc[:,1].min().round(2),cc[:,1].max().round(2),'z',cc[:,2].min().round(2),cc[:,2].max().round(2))
cape=set(comps[0])
# fill small non-cape holes inside the cape (unlabelled components fully surrounded)
nonc=[i for i in range(nf) if i not in cape]
seen=np.zeros(nf,bool); 
for i in cape: seen[i]=True
holes=[]
for f0 in nonc:
    if seen[f0]: continue
    st=[f0]; seen[f0]=True; comp=[]
    while st:
        f=st.pop(); comp.append(f)
        for j in nbr[f]:
            if not seen[j]: seen[j]=True; st.append(j)
    holes.append(comp)
holes.sort(key=len,reverse=True)
print('non-cape regions',[len(h) for h in holes[:6]])
for h in holes[1:]:
    if len(h)<4000: cape.update(h)
print('cape faces',len(cape))
for f in bm.faces: f.select = f.index in cape
bm.to_mesh(me); bm.free()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
capeobj=[o for o in bpy.context.scene.objects if o.type=='MESH' and o!=mesh][0]; capeobj.name='CapeJones_Cape'
print('body faces',len(mesh.data.polygons),'cape faces',len(capeobj.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=outblend)
