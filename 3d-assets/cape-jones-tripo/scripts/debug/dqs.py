import bpy
bpy.ops.wm.open_mainfile(filepath='/home/user/work/out/step3b.blend')
b=bpy.data.objects['CapeJones_Body']
for m in b.modifiers:
    if m.type=='ARMATURE': m.use_deform_preserve_volume=True; print('DQS on',m.name)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/dqs.blend')
