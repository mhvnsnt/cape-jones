import bpy,json,sys
path=sys.argv[sys.argv.index('--')+1];out=sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=path)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
rest={}
for b in arm.data.bones:
 m=arm.matrix_world@b.matrix_local;q=m.to_quaternion();rest[b.name]=[q.x,q.y,q.z,q.w]
json.dump(rest,open(out,'w'));print('REST',len(rest))
