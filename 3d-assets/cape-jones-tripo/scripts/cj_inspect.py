import bpy,sys,mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for o in bpy.context.scene.objects:
    print(o.name,o.type,tuple(round(x,3) for x in o.dimensions), o.parent.name if o.parent else None)
arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]
for b in arm.data.bones:
    if b.name in ('Hips','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','LeftUpLeg','LeftFoot'):
        h=arm.matrix_world@b.head_local; t=arm.matrix_world@b.tail_local
        print(b.name,[round(v,3) for v in h],[round(v,3) for v in (t-h).normalized()])
m=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
print('verts',len(m.data.vertices),'faces',len(m.data.polygons),'vgroups',len(m.vertex_groups),'mats',[s.material.name for s in m.material_slots])
bb=[m.matrix_world@mathutils.Vector(c) for c in m.bound_box]
print('bbox min',[round(min(v[i] for v in bb),3) for i in range(3)],'max',[round(max(v[i] for v in bb),3) for i in range(3)])
