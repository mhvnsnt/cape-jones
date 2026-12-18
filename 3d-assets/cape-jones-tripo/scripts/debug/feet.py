import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/user/work/out/cape-jones-tripo-rigged.glb')
sc=bpy.context.scene; arm=[o for o in sc.objects if o.type=='ARMATURE'][0]; body=bpy.data.objects['CapeJones_Body']; dg=bpy.context.evaluated_depsgraph_get()
def minz():
    ev=body.evaluated_get(dg); m=ev.to_mesh(); c=np.array([ (body.matrix_world@v.co).z for v in m.vertices]); ev.to_mesh_clear(); return c.min()
arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
sc.frame_set(1); dg.update(); print('rest minz',minz())
for c in ('idle','walk','talk_gesture'):
    a=bpy.data.actions[c]; arm.animation_data.action=a; arm.animation_data.action_slot=a.slots[0]
    zs=[]
    for f in (1,10,20): sc.frame_set(f); dg.update(); zs.append(round(minz(),3))
    print(c,zs,'jaw q',[round(x,3) for x in arm.pose.bones['Jaw'].rotation_quaternion])
