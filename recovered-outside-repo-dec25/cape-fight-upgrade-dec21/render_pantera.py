import bpy, math, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/workspace/cape-pantera-round8/pantera/out/classic_V6_warpfix.glb"))
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
try: sc.render.engine='BLENDER_WORKBENCH'
except: sc.render.engine='BLENDER_WORKBENCH'
sc.render.resolution_x=512; sc.render.resolution_y=512; sc.render.resolution_percentage=100
sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
# camera side view
cam=bpy.data.cameras.new("cam"); co=bpy.data.objects.new("cam",cam); sc.collection.objects.link(co)
co.location=(0,-4.2,1.0); co.rotation_euler=(math.radians(90),0,0); cam.lens=50; sc.camera=co
# lights
for loc,e in [((2,-3,3),800),((-2,-2,2),400)]:
    ld=bpy.data.lights.new("l",'POINT'); ld.energy=e; lo=bpy.data.objects.new("l",ld); lo.location=loc; sc.collection.objects.link(lo)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print("ARM",arm.name, arm.location, arm.dimensions)
clips=[('t3_ko_Character',1,32),('t3_hit_launch_Character',1,20)]
out=os.path.expanduser("~/workspace/cape-fight-upgrade-dec21/pantera_frames")
for name,a,b in clips:
    act=bpy.data.actions.get(name)
    if not act: print("MISSING",name); continue
    arm.animation_data.action=act
    for f in range(a,b+1,2):
        sc.frame_set(f)
        sc.render.filepath=os.path.join(out,f"{name}_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
    print("DONE",name)
