import bpy, os, collections
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,"stage.glb"))
objs=list(bpy.data.objects)
root=bpy.data.objects.new("R",None); sc.collection.objects.link(root)
for o in objs:
 if o.parent is None: o.parent=root
root.scale=(0.01,0.01,0.01); bpy.context.view_layer.update()
rows=[]
for o in objs:
 if o.type!='MESH': continue
 cs=[o.matrix_world@Vector(c) for c in o.bound_box]
 mn=[min(c[i] for c in cs) for i in range(3)]; mx=[max(c[i] for c in cs) for i in range(3)]
 dims=[mx[i]-mn[i] for i in range(3)]; ctr=[(mn[i]+mx[i])/2 for i in range(3)]
 rows.append((dims[0]*dims[1],o.name,ctr,dims,[s.material.name if s.material else '' for s in o.material_slots][:1]))
rows.sort(reverse=True)
for r in rows[:50]: print("BIG",round(r[0],2),r[1],"ctr",[round(v,2) for v in r[2]],"dims",[round(v,2) for v in r[3]],r[4])
c=collections.Counter()
for _,n,ctr,d,_ in rows: c[int(max(abs(ctr[0]),abs(ctr[1])))]+=1
print("DIST",sorted(c.items()))
print("total meshes",len(rows))
# tall objects (walls/statues)
rows2=sorted(rows,key=lambda r:-r[3][2])
for r in rows2[:25]: print("TALL",round(r[3][2],2),r[1],"ctr",[round(v,2) for v in r[2]],"dims",[round(v,2) for v in r[3]])
