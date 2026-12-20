# Cape Jones cut-out test in Blender (free Harmony-equivalent route).
# Pieces as textured planes, each parented to a peg Empty; front-arm peg
# keyframed waving. This is a wiring test, NOT an approved rig placement.
import bpy, os, math
ROOT=os.path.expanduser("~/workspace/cape-jones-rig")
OUT=os.path.join(ROOT,"free-harmony-equivalents-20261220/output")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.frame_start,scene.frame_end=1,24
scene.render.fps=24
scene.render.resolution_x,scene.render.resolution_y=480,600
try: scene.eevee.taa_render_samples=4
except Exception: pass
scene.render.resolution_percentage=100
scene.render.engine='BLENDER_EEVEE'
scene.render.film_transparent=False
world=bpy.data.worlds.new("W"); scene.world=world
world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.85,0.85,0.85,1)
world.node_tree.nodes["Background"].inputs[1].default_value=1.0
cam=bpy.data.cameras.new("Cam"); cam.type='ORTHO'; cam.ortho_scale=8.0
co=bpy.data.objects.new("Cam",cam); scene.collection.objects.link(co)
co.location=(0,0,10); scene.camera=co
# name, file, x, y, z, width_units (height from aspect)
PIECES=[
 ("CapeBack","Cape_Back_Main.png",0.2,-0.6,-0.30,3.2),
 ("LegBack","Leg_Back_CLEAN.png",0.75,-2.2,-0.20,1.1),
 ("LegFront","Leg_Front_CLEAN.png",-0.55,-2.2,-0.10,1.0),
 ("ArmBack","Arm_Back.png",1.15,0.55,-0.05,0.85),
 ("Pelvis","Pelvis.png",0.1,-0.85,0.0,1.5),
 ("Torso","Torso_Chest.png",0.1,0.75,0.10,2.0),
 ("CapeCollar","Cape_Collar.png",0.1,1.45,0.05,2.3),
 ("Neck","Neck.png",0.1,1.70,0.12,0.7),
 ("Head","Head_Front.png",0.1,2.35,0.20,1.5),
 ("ArmFront","Arm_Front.png",-1.05,0.55,0.25,0.85),
]
pegs={}
for name,fn,x,y,z,w in PIECES:
    path=os.path.join(ROOT,"sliced",fn)
    _im=bpy.data.images.load(path); iw,ih=_im.size; h=w*ih/iw
    peg=bpy.data.objects.new(f"PEG_{name}",None); scene.collection.objects.link(peg)
    peg.location=(x,y+h/2 if name.startswith("Arm") else y,z)  # arm peg at shoulder (top)
    peg.empty_display_type='PLAIN_AXES'; peg.empty_display_size=0.2
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-h/2 if name.startswith("Arm") else 0,0))
    ob=bpy.context.active_object; ob.name=name; ob.scale=(w/2,h/2,1)
    ob.parent=peg
    mat=bpy.data.materials.new(name+"_mat"); mat.use_nodes=True
    nt=mat.node_tree; nt.nodes.clear()
    out=nt.nodes.new("ShaderNodeOutputMaterial")
    emit=nt.nodes.new("ShaderNodeEmission")
    tex=nt.nodes.new("ShaderNodeTexImage"); tex.image=_im
    mix=nt.nodes.new("ShaderNodeMixShader"); transp=nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(tex.outputs["Color"],emit.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"],mix.inputs["Fac"])
    nt.links.new(transp.outputs[0],mix.inputs[1]); nt.links.new(emit.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs["Surface"])
    try: mat.surface_render_method='BLENDED'
    except Exception: pass
    ob.data.materials.append(mat)
    pegs[name]=peg
# wave: front arm peg rotates -10 -> -55 -> -10 deg over 24f
arm=pegs["ArmFront"]
for f,deg in [(1,-10),(12,-55),(24,-10)]:
    scene.frame_set(f); arm.rotation_euler=(0,0,math.radians(deg))
    arm.keyframe_insert("rotation_euler",frame=f)
# head bob
head=pegs["Head"]
for f,dy in [(1,0),(12,0.08),(24,0)]:
    scene.frame_set(f); head.location.y=2.35+dy; head.keyframe_insert("location",frame=f)
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"cape-jones-blender-cutout-test-20261220.blend"))
scene.render.filepath=os.path.join(OUT,"blender-frame-")
scene.render.image_settings.file_format='PNG'
for _f in (1,12,24):
    scene.frame_set(_f); scene.render.filepath=os.path.join(OUT,f"blender-key-{_f:04d}.png"); bpy.ops.render.render(write_still=True)
print("BLENDER_TEST_OK pieces",len(PIECES))
