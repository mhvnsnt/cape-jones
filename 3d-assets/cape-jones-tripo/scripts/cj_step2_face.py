# Step 2: face. Eye patches (own mesh, blink shape keys) over a repainted cowl, a mouth slit with a cavity,
# teeth and tongue, and a Jaw bone (child of Head) with weights for the lower face.
import sys; sys.path.insert(0,'/home/user/work/scripts')
import bpy, bmesh, numpy as np, mathutils
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); outblend=sys.argv[-1]
arm=bpy.data.objects['Character']; body=bpy.data.objects['CapeJones_Body']
mw=body.matrix_world; mwi=mw.inverted()
me=body.data
mat=body.material_slots[0].material
img=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'Color' in n.image.name][0]
W,H=img.size; px=np.array(img.pixels[:],dtype=np.float32).reshape(H,W,4)
def zline(x): return 1.5668-4.0*x*x   # upper-lip line of the painted mouth (lower lip shadow sits at 1.551)
MHW=0.031
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
uvl=bm.loops.layers.uv.active
def fcol(f):
    u=sum((l[uvl].uv for l in f.loops),Vector((0,0)))/len(f.loops)
    return px[int(np.clip((u.y%1)*H,0,H-1)),int(np.clip((u.x%1)*W,0,W-1)),:3]
def wc(f): return mw@f.calc_center_median()
def wn(f): return (mw.to_3x3()@f.normal).normalized()
# ---- eyes
eyes={}
for side,(x0,x1) in {'R':(0.022,0.059),'L':(-0.061,-0.024)}.items():  # character's left is -X on this rig
    sel=[]
    for f in bm.faces:
        c=wc(f)
        if not (x0-0.005<c.x<x1+0.005 and 1.624<c.z<1.650 and c.y>0.15 and wn(f).y>0.15): continue
        col=fcol(f); lum=col.mean(); sat=col.max()-col.min()
        if (lum>0.50 and sat<0.20) or lum<0.30: sel.append(f.index)
    # keep only what is connected to the white
    s=set(sel); white=[i for i in sel if fcol(bm.faces[i]).mean()>0.68]
    keep=set(); st=list(white)
    while st:
        i=st.pop()
        if i in keep: continue
        keep.add(i)
        for e in bm.faces[i].edges:
            for g in e.link_faces:
                if g.index in s and g.index not in keep: st.append(g.index)
    eyes[side]=sorted(keep); print('eye',side,len(keep),'white',len(white))
# cowl purple near the eyes
pur=[fcol(f) for f in bm.faces if 1.62<wc(f).z<1.67 and abs(wc(f).x)<0.09 and wc(f).y>0.12 and (fcol(f)[2]>fcol(f)[0]>fcol(f)[1]) and (fcol(f).max()-fcol(f).min())>0.2]
purple=np.median(np.array(pur),0); print('cowl purple',purple.round(3),len(pur))
# repaint a copy of the colour texture under the eye patches
body_px=px.copy(); mask=np.zeros((H,W),bool)
yy,xx=np.mgrid[0:H,0:W]
for side,ids in eyes.items():
    for i in ids:
        f=bm.faces[i]; uv=[l[uvl].uv.copy() for l in f.loops]
        P=np.array([[ (u.x%1)*W,(u.y%1)*H] for u in uv])
        x0,y0=np.floor(P.min(0)).astype(int)-2; x1,y1=np.ceil(P.max(0)).astype(int)+2
        x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W-1),min(y1,H-1)
        X,Y=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5)
        a,b,c=P[0],P[1],P[2]
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        l1=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; l2=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; l3=1-l1-l2
        e=-0.08
        mask[y0:y1+1,x0:x1+1]|=(l1>=e)&(l2>=e)&(l3>=e)
# dilate 2px
for _ in range(4):
    m2=mask.copy(); m2[1:]|=mask[:-1]; m2[:-1]|=mask[1:]; m2[:,1:]|=mask[:,:-1]; m2[:,:-1]|=mask[:,1:]; mask=m2
body_px[mask,:3]=purple
print('repainted px',mask.sum())
bimg=bpy.data.images.new('CJ_Color_body',W,H,alpha=True); bimg.pixels.foreach_set(body_px.ravel()); bimg.filepath_raw='/home/user/work/out/CJ_Color_body.png'; bimg.file_format='PNG'; bimg.save(); bimg.pack()
# ---- mouth slit faces
def side(v):
    w=mw@v.co; return w.z-zline(w.x)
slit=[]
for f in bm.faces:
    c=wc(f)
    if abs(c.x)>=MHW or c.y<0.15 or wn(f).y<0.25 or abs(c.z-zline(c.x))>0.004: continue
    sd=[side(v) for v in f.verts]
    if min(sd)<0<max(sd): slit.append(f.index)   # faces that straddle the lip line
print('slit faces',len(slit))
# front surface y at mouth centre
ys=max(wc(f).y for f in bm.faces if abs(wc(f).x)<0.006 and abs(wc(f).z-zline(0))<0.003 and wc(f).y<0.20)
print('mouth surface y',round(ys,4))
bm.to_mesh(me); bm.free()
# duplicate eye patches into their own object
bpy.context.view_layer.objects.active=body; bpy.ops.object.select_all(action='DESELECT'); body.select_set(True)
for p in me.polygons: p.select = p.index in set(eyes['L']+eyes['R'])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE')
bpy.ops.mesh.duplicate(); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
eyeo=[o for o in bpy.context.selected_objects if o!=body][0]; eyeo.name='CapeJones_Eyes'
# body: new material with the repainted texture
bmat=mat.copy(); bmat.name='CJ_Body'
for n in bmat.node_tree.nodes:
    if n.type=='TEX_IMAGE' and n.image==img: n.image=bimg
body.data.materials[0]=bmat
# delete slit faces from body
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.faces[i] for i in slit],context='FACES_ONLY'); bm.to_mesh(me); bm.free()
# eyes: push out a hair, blink shape keys
em=eyeo.data; emw=eyeo.matrix_world; emwi=emw.inverted()
for v in em.vertices: v.co += v.normal*0.0005/ max(eyeo.scale)
eyeo.shape_key_add(name='Basis')
for side,sgn in (('L',-1),('R',1)):
    sk=eyeo.shape_key_add(name='blink_'+side); sk.value=0
    vs=[v for v in em.vertices if np.sign((emw@v.co).x)==sgn]
    zs=[ (emw@v.co).z for v in vs]; zb=min(zs)+0.30*(max(zs)-min(zs))
    for v in vs:
        w=emw@v.co; w.z=zb+(w.z-zb)*0.12; w.y+=0.0004
        sk.data[v.index].co=emwi@w
# ---- jaw bone
bpy.context.view_layer.objects.active=arm; bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
ami=arm.matrix_world.inverted()
eb=arm.data.edit_bones; jb=eb.new('Jaw'); jb.head=ami@Vector((0,0.030,1.585)); jb.tail=ami@Vector((0,0.150,1.520)); jb.roll=0; jb.parent=eb['Head']
bpy.ops.object.mode_set(mode='OBJECT')
def smooth(a,b,x): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
jg=body.vertex_groups.new(name='Jaw')
gi={g.index:g.name for g in body.vertex_groups}
nj=0
for v in me.vertices:
    w=mw@v.co
    if w.z<1.45 or w.z>1.575 or w.y<0.03: continue
    ax=abs(w.x); below=zline(min(ax,MHW))-w.z
    if below<=0: continue
    if ax<MHW: wl=1.0                     # inside the slit: hard cut, lower lip rides the jaw
    else: wl=smooth(0.0,0.010,below)*max(0.0,1-(ax-MHW)/0.035)  # corners and cheeks blend
    wy=smooth(0.03,0.12,w.y); wb=smooth(1.455,1.495,w.z)
    jw=wl*wy*wb
    if jw<=0.002: continue
    for g in v.groups: g.weight*=(1-jw)
    jg.add([v.index],jw,'REPLACE'); nj+=1
print('jaw verts',nj)
# ---- mouth cavity, teeth, tongue
def add_part(name,loc,scale,color,jaw_rule,rough=0.5,emit=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=loc)
    o=bpy.context.active_object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(scale=True)
    m=bpy.data.materials.new(name+'_mat'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=color+(1,); p.inputs['Roughness'].default_value=rough
    o.data.materials.append(m)
    hg=o.vertex_groups.new(name='Head'); jg2=o.vertex_groups.new(name='Jaw')
    for v in o.data.vertices:
        w=jaw_rule(o.matrix_world@v.co); jg2.add([v.index],w,'REPLACE'); hg.add([v.index],1-w,'REPLACE')
    o.parent=arm; o.matrix_parent_inverse=arm.matrix_world.inverted()
    md=o.modifiers.new('Armature','ARMATURE'); md.object=arm
    return o
z0=zline(0); yf=ys
add_part('CapeJones_MouthCavity',(0,yf-0.022,z0-0.0065),(0.033,0.019,0.0145),(0.035,0.004,0.006),lambda p: 0.0 if p.z>z0-0.001 else 1.0,0.9)
add_part('CapeJones_TeethUpper',(0,yf-0.0075,z0-0.0042),(0.019,0.0045,0.0032),(0.93,0.91,0.86),lambda p:0.0,0.3)
add_part('CapeJones_TeethLower',(0,yf-0.0090,z0-0.0110),(0.017,0.0042,0.0030),(0.90,0.88,0.83),lambda p:1.0,0.3)
add_part('CapeJones_Tongue',(0,yf-0.0185,z0-0.0135),(0.021,0.014,0.0045),(0.45,0.10,0.11),lambda p:1.0,0.5)
for o in bpy.data.objects:
    if o.name.startswith('CapeJones_') and o.type=='MESH' and len(o.data.polygons)<2000:
        for p in o.data.polygons: p.use_smooth=True
# eyes follow the head
for g in list(eyeo.vertex_groups): eyeo.vertex_groups.remove(g)
hg=eyeo.vertex_groups.new(name='Head'); hg.add([v.index for v in em.vertices],1.0,'REPLACE')
print('eye mesh faces',len(em.polygons))
bpy.ops.wm.save_as_mainfile(filepath=outblend)
