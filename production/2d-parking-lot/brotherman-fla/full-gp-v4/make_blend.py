import bpy, json, os
ROOT = os.path.expanduser("~/workspace/cape-brotherman-gp-full-dec19")
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
img = bpy.data.images.load(os.path.expanduser("~/workspace/cape-brotherman-gp-dec19/sheets/turnaround-front.png"))
bpy.ops.mesh.primitive_plane_add(size=2); pl = bpy.context.object; pl.name = "TurnaroundFront"
pl.scale = (597/1152, 1, 1)
mat = bpy.data.materials.new("ref"); mat.use_nodes = True
tex = mat.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = img
mat.node_tree.links.new(tex.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
pl.data.materials.append(mat)
gpdata = json.load(open(f"{ROOT}/grease-pencil/gp-strokes-front.json"))
def W(p): return ((p[0]/597-0.5)*2*(597/1152), (0.5-p[1]/1152)*2, 0.01)
gp = bpy.data.grease_pencils.new("FullLineworkOverlay")
obj = bpy.data.objects.new("GreasePencilFullLinework", gp); bpy.context.collection.objects.link(obj)
for lname in ["outline", "ink"]:
    layer = gp.layers.new(lname); frame = layer.frames.new(1)
    strokes = [[W(p) for p in c] for c in gpdata[lname] if len(c) >= 2]
    if hasattr(frame, "drawing"):
        drawing = frame.drawing; drawing.add_strokes([len(s) for s in strokes])
        for s, pts in zip(drawing.strokes, strokes):
            for pt, co in zip(s.points, pts): pt.position = co; pt.radius = 0.004
    else:
        for pts in strokes:
            st = frame.strokes.new(); st.points.add(len(pts))
            for pt, co in zip(st.points, pts): pt.co = co; pt.pressure = 1.0
    print(lname, len(strokes))
bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/grease-pencil/brotherman-full-linework-grease-pencil.blend")
print("blend saved")
