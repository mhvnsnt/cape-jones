import bpy, math, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/workspace/cape-pantera-round7/cape/cape-jones-tripo-rigged-round7.glb"))
sc=bpy.context.scene
# find armature + walk action
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print("ARM",arm.name,"actions",[a.name for a in bpy.data.actions])
act=bpy.data.actions.get("walk_clean") or bpy.data.actions.get("walk")
if act:
    arm.animation_data_create(); arm.animation_data.action=act
    print("ACTION",act.name,act.frame_range)
# ground shadow catcher
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,0))
g=bpy.context.object; g.is_shadow_catcher=True
def light(name,typ,loc,energy,color,size=3):
    d=bpy.data.lights.new(name,typ); d.energy=energy; d.color=color
    if typ=='AREA': d.size=size
    o=bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=((0,0,0) if typ=='SUN' else (math.radians(60),0,math.radians(30)))
    return o
# retail 3-point: warm amber key (lounge), cool fill, purple rim (lot) animated up
key=light("KeyAmber",'AREA',(2.5,-3,3.2),900,(1,.62,.28),3)
fill=light("Fill",'AREA',(-3,-2.5,2),220,(.65,.75,1),4)
rim=light("RimPurple",'AREA',(-1.5,3,2.6),350,(.55,.25,1),3)
for o in (key,fill,rim):
    c=o.constraints.new('TRACK_TO'); 
    tgt=bpy.data.objects.new("tgt",None); sc.collection.objects.link(tgt); tgt.location=(0,0,1)
    c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
# world gradient-ish dark
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=(.015,.01,.035,1); bg.inputs[1].default_value=.55
# camera
cam=bpy.data.cameras.new("C"); cam.lens=42
co=bpy.data.objects.new("Cam",cam); sc.collection.objects.link(co); sc.camera=co
tgt2=bpy.data.objects.new("ctgt",None); sc.collection.objects.link(tgt2); tgt2.location=(0,0,.95)
cc=co.constraints.new('TRACK_TO'); cc.target=tgt2; cc.track_axis='TRACK_NEGATIVE_Z'; cc.up_axis='UP_Y'
sc.frame_start=1; sc.frame_end=144
for f,ang,rim_e,key_e in [(1,-28,300,950),(72,0,900,500),(144,28,1400,260)]:
    a=math.radians(ang); co.location=(3.4*math.sin(a),-3.4*math.cos(a),1.45)
    co.keyframe_insert("location",frame=f)
    rim.data.energy=rim_e; rim.data.keyframe_insert("energy",frame=f)
    key.data.energy=key_e; key.data.keyframe_insert("energy",frame=f)
sc.render.engine='BLENDER_EEVEE_NEXT' if hasattr(sc,'eevee') else 'BLENDER_EEVEE'
try: sc.eevee.taa_render_samples=32
except Exception as e: print(e)
sc.view_settings.view_transform='AgX'; sc.view_settings.look='Medium High Contrast'
sc.render.resolution_x=960; sc.render.resolution_y=540; sc.render.fps=24
sc.render.image_settings.file_format='FFmpeg' if False else 'PNG'
import sys
mode=sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "still"
if mode=="still":
    sc.frame_set(36); sc.render.filepath=os.path.expanduser("~/workspace/spawn-quality-dec18/wave1_still.png")
    bpy.ops.render.render(write_still=True)
else:
    sc.render.image_settings.file_format='FFMPEG'; sc.render.ffmpeg.format='MPEG4'; sc.render.ffmpeg.codec='H264'; sc.render.ffmpeg.constant_rate_factor='MEDIUM'
    sc.render.filepath=os.path.expanduser("~/workspace/spawn-quality-dec18/wave1-cape-jones-lighting-proof.mp4")
    bpy.ops.render.render(animation=True)
print("DONE",mode)
