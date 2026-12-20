import bpy, json, math
pts=json.load(open("/var/tmp/tahoma-fix/out/approved-pivots-f0.json"))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
gp=bpy.data.grease_pencils.new("ApprovedRigOverlay")
obj=bpy.data.objects.new("GP_Approved_Pivots_Guide",gp); bpy.context.collection.objects.link(obj)
layer=gp.layers.new("ApprovedPivots",set_active=True)
frame=layer.frames.new(1)
drawing=frame.drawing
mat=bpy.data.materials.new("GP_Guide"); bpy.data.materials.create_gpencil_data(mat)
mat.grease_pencil.color=(0,1,0.7,1); gp.materials.append(mat)
def xy(x,y): return ((x-550)/500.0,(750-y)/500.0,0)
for k,(x,y) in pts.items():
    r=(34 if k=="mouth" else 26)/500.0; cx,cy,_=xy(x,y)
    drawing.add_strokes([24]); stroke=drawing.strokes[-1]; stroke.material_index=0
    for i in range(24):
        a=i/24*2*math.pi; stroke.points[i].position=(cx+r*math.cos(a),cy+r*math.sin(a),0)
    stroke.cyclic=True
bpy.ops.wm.save_as_mainfile(filepath="/var/tmp/tahoma-fix/out/grease-pencil-approved-rig-overlay-20261220.blend")
print("GP strokes",len(drawing.strokes))
