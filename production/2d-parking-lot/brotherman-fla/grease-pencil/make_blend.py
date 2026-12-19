import bpy,json,os
ROOT=os.path.expanduser("~/workspace/cape-brotherman-gp-dec19")
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
# reference image plane
img=bpy.data.images.load(f"{ROOT}/sheets/turnaround-all-angles.webp")
bpy.ops.mesh.primitive_plane_add(size=2)
pl=bpy.context.object;pl.name="TurnaroundReference";pl.scale=(2048/1152,1,1)
mat=bpy.data.materials.new("ref");mat.use_nodes=True
tex=mat.node_tree.nodes.new("ShaderNodeTexImage");tex.image=img
bsdf=mat.node_tree.nodes["Principled BSDF"]
mat.node_tree.links.new(tex.outputs["Color"],bsdf.inputs["Base Color"])
pl.data.materials.append(mat)
# Grease Pencil overlay strokes from landmarks
data=json.load(open(f"{ROOT}/grease-pencil/landmarks.json"))
gp=bpy.data.grease_pencils.new("PlacementOverlay")
obj=bpy.data.objects.new("GreasePencilOverlay",gp);bpy.context.collection.objects.link(obj)
layer=gp.layers.new("joints");frame=layer.frames.new(1);drawing=frame.drawing
def W(p): return ((p[0]/2048-0.5)*2*(2048/1152),(0.5-p[1]/1152)*2,0.01)
import math
strokes=[]
for view,lm in data["landmarks"].items():
 for a,b in data["bones"]:
  if a in lm and b in lm: strokes.append([W(lm[a]),W(lm[b])])
 for k,pt in lm.items():
  strokes.append([(W(pt)[0]+0.02*math.cos(i/8*2*math.pi),W(pt)[1]+0.02*math.sin(i/8*2*math.pi),0.01) for i in range(9)])
drawing.add_strokes([len(s) for s in strokes])
for s,pts in zip(drawing.strokes,strokes):
 for pt,co in zip(s.points,pts): pt.position=co;pt.radius=0.01
bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/grease-pencil/brotherman-placement-grease-pencil.blend")
print("blend saved",len(strokes))
