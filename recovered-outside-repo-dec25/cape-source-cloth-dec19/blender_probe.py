import bpy,os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/hatch/workspace/god-molecule-ep1/cameo/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
for o in bpy.data.objects: print('OBJ',o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '',[m.type for m in o.modifiers])
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('BONES',len(arm.data.bones),[b.name for b in arm.data.bones][:20])
print('ACTIONS',[a.name for a in bpy.data.actions][:20],len(bpy.data.actions))
cape=bpy.data.objects.get('CapeJones_Cape')
if cape: print('VGROUPS',[g.name for g in cape.vertex_groups][:20],'mats',[m.name if m else None for m in cape.data.materials])
