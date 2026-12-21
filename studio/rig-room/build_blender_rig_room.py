import bpy, math, pathlib
HERE = pathlib.Path(__file__).parent
CELLS = pathlib.Path.home()/"workspace/cape-clean-fla-giga-dec20/cells-cape-jones"
VIEWS = ["yaw000-front","yaw045-3q-front-right","yaw090-side-right","yaw135-3q-back-right","yaw180-back","yaw225-3q-back-left","yaw270-side-left","yaw315-3q-front-left"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
try: scene.render.engine = "BLENDER_EEVEE"
except Exception: pass
scene.render.resolution_x, scene.render.resolution_y = 1280, 720

def collection(name):
    c = bpy.data.collections.new(name); scene.collection.children.link(c); return c
def img_plane(coll, name, path, loc, size=1.8, rot=(math.radians(90),0,0)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name
    for c in list(ob.users_collection): c.objects.unlink(ob)
    coll.objects.link(ob)
    mat = bpy.data.materials.new(name+"_mat"); mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    if path and pathlib.Path(path).exists():
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(path))
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        mat.node_tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        mat.blend_method = "BLEND"
    ob.data.materials.append(mat)
    return ob
def empty(coll, name, loc):
    ob = bpy.data.objects.new(name, None); ob.location = loc; coll.objects.link(ob); return ob

rig = collection("RIG_360_DIAL")
for i, v in enumerate(VIEWS):
    ang = math.radians(i*45)
    x, y = math.sin(ang)*3.2, -math.cos(ang)*3.2
    img_plane(rig, f"view{i}_{v}", CELLS/f"p0-level__{v}.png", (x, y, 1.0), 1.8,
              (math.radians(90), 0, -ang))
empty(rig, "MASTER_DIAL_0_to_7_whole_body_head_shoulders_cape", (0,0,2.2))

banks = collection("SWAP_BANKS")
for i, n in enumerate(["EYES_white_default_pupils_expression_only","MOUTH_viseme_bank","HANDS_LR_dorsal_fist_law","OUTFIT_swap_slots_chowder_screen_space","HEADCOMP_angle_bank"]):
    empty(banks, n, (-3.2+i*1.6, 2.6, 1.6))

room = collection("ROOM_PLATES_from_pictures")
plate = pathlib.Path.home()/"workspace/cape-coldopen-correct-dec20/f-4.jpg"
img_plane(room, "BACK_WALL_PLATE_approved_coldopen_frame", plate, (0, 3.4, 1.6), 6.4)
img_plane(room, "FLOOR_shadow_catcher_shell", None, (0, 0.4, 0), 6.4, (0,0,0))
img_plane(room, "SIDE_WALL_L_projection_shell", None, (-3.2, 0.4, 1.6), 6.0, (math.radians(90),0,math.radians(90)))
img_plane(room, "SIDE_WALL_R_projection_shell", None, (3.2, 0.4, 1.6), 6.0, (math.radians(90),0,math.radians(-90)))
img_plane(room, "FOREGROUND_OCCLUSION_holdout", None, (0, -3.8, 0.5), 6.4)
empty(room, "LAYOUT_CONTRACT_fieldguide_framecounter_locked", (0,3.4,3.4))

light = collection("LIGHTING_comp_recipe")
bpy.ops.object.light_add(type="POINT", location=(2.2,-1.5,3.0))
lamp = bpy.context.object; lamp.name = "LAMP_directional_source_rim_only_with_source"; lamp.data.energy = 800
for c in list(lamp.users_collection): c.objects.unlink(lamp)
light.objects.link(lamp)
empty(light, "AMBIENT_TINT_exposure_halfway_to_plate_contact_shadow_ambient_colored", (0,0,3.2))

bpy.ops.object.camera_add(location=(0,-8.5,1.8), rotation=(math.radians(88),0,0))
cam = bpy.context.object; cam.name = "CAMERA_layout_locked"; scene.camera = cam
scene["official_ep01"] = "EP01-PARTIAL-scenes-V18-full.mp4 both-3D; this rig room is 2D studio system, reference/build base"
scene["status"] = "NOT APPROVED pending owner verdict"
out = HERE/"cape-rig-room-dec21.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("SAVED", out, "collections", [c.name for c in bpy.data.collections], "objects", len(bpy.data.objects))
