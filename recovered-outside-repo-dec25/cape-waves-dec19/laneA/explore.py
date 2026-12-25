import bpy, os, math
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,"stage.glb"))
objs=list(bpy.data.objects)
root=bpy.data.objects.new("Root",None); sc.collection.objects.link(root)
for o in objs:
 if o.parent is None: o.parent=root
root.scale=(0.01,0.01,0.01)
bpy.context.view_layer.update()
# bbox per object, print large / named interesting
import collections
fam=collections.Counter()
for o in objs:
 if o.type!='MESH': continue
 mats=[s.material.name if s.material else '' for s in o.material_slots]
 key=mats[0].split('_s0')[-1].split('_s3')[-1].split('_s80')[-1] if mats else ''
 fam[key]+=1
print("FAMILIES",fam.most_common(40))
# world bbox overall + center objects
dg=bpy.context.evaluated_depsgraph_get()
for label,pt in [("center",(0,0)),("n",(0,3)),("s",(0,-3)),("e",(3,0)),("w",(-3,0)),("ne",(3,3)),("sw",(-3,-3))]:
 hit,loc,norm,idx,obj,mat=sc.ray_cast(dg,Vector((pt[0],pt[1],3.0)),Vector((0,0,-1)))
 print("RAY",label,hit,round(loc.z,3) if hit else None,obj.name if obj else None)
# objects near center with bbox
for o in objs:
 if o.type!='MESH': continue
 c=o.matrix_world.translation
 if abs(c.x)<2.5 and abs(c.y)<2.5 and abs(c.z)<2.5:
  dims=o.dimensions
  if max(dims)>0.3: print("NEAR",o.name,[round(v,2) for v in c],[round(v,2) for v in dims],[s.material.name if s.material else '' for s in o.material_slots][:2])
