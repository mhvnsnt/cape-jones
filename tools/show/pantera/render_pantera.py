"""Render Pantera's show rig for a 2D Cape Jones shot (transparent PNGs).

python render_pantera.py <rig.blend> <action> <out_dir> [--frames a-b|a,b,c] [--yaw deg]
   [--size WxH] [--samples n] [--light sodium|purple] [--ortho_scale m] [--cam az,el,dist]

Camera and lights follow the Purple Lot plate: the lot's streetlight is
screen-right and behind, so Pantera gets a warm sodium key from screen right,
a cool sky fill from the left, and a hot rim on his right edge. Orthographic
camera at a low height so the figure drops onto the 2D plate at one scale.
"""
import bpy, sys, os, math
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
BLEND, ACTION, OUT = argv[0], argv[1], argv[2]
def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
YAW = float(opt("--yaw", "-53"))   # mesh front is -Y: -53 deg = three-quarter, facing screen-left
W, H = map(int, opt("--size", "800x1000").split("x"))
SAMPLES = int(opt("--samples", "48"))
LIGHT = opt("--light", "sodium")
OSCALE = float(opt("--ortho_scale", "2.6"))
EL = float(opt("--elev", "4"))
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
for t in arm.animation_data.nla_tracks:
    t.mute = True
act = bpy.data.actions[ACTION]
arm.animation_data.action = act
nf = int(act.frame_range[1])
fr = opt("--frames")
if fr is None:
    frames = list(range(1, nf + 1))
elif "-" in fr:
    a, b = map(int, fr.split("-")); frames = list(range(a, min(b, nf) + 1))
else:
    frames = [int(x) for x in fr.split(",")]

# turn him so he faces screen-left, three-quarter to camera (yaw about up)
arm.rotation_mode = "XYZ"
base = arm.rotation_euler.copy()
arm.rotation_euler = (base.x, base.y, base.z + math.radians(YAW))
# stand him on the origin: some refits sit his hips a quarter metre off it
hips = arm.matrix_world @ arm.data.bones["Hips"].head_local
bpy.context.view_layer.update()
hips_now = arm.matrix_world @ arm.data.bones["Hips"].head_local
arm.location = (arm.location.x - hips_now.x, arm.location.y - hips_now.y, arm.location.z)

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"

# world: dark blue night sky, very low
wd = bpy.data.worlds.new("lot") if not sc.world else sc.world
sc.world = wd
wd.use_nodes = True
bg = wd.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.035, 0.045, 0.09, 1)
bg.inputs[1].default_value = 0.6

cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"; cam_d.ortho_scale = OSCALE
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam)
dist = 12.0
el = math.radians(EL)
cam.location = (0, -dist * math.cos(el), 0.95 + dist * math.sin(el))
cam.rotation_euler = (math.radians(90) - el, 0, 0)
cam_d.shift_y = 0.0
sc.camera = cam

def light(name, kind, energy, color, loc, rot, size=1.0):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o

key_col = (1.0, 0.62, 0.30) if LIGHT == "sodium" else (0.78, 0.50, 1.0)
light("key", "SUN", 3.2, key_col, (5, 2, 6), Euler((math.radians(55), 0, math.radians(110))))
light("rim", "SUN", 5.0, key_col, (4, 6, 4), Euler((math.radians(70), 0, math.radians(150))))
light("fill", "SUN", 0.6, (0.45, 0.55, 1.0), (-5, -3, 3), Euler((math.radians(60), 0, math.radians(-120))))
# soft front bounce from the lit asphalt toward camera, so faces and light
# costumes (Leopard King's white fur) still read against the night plate
light("bounce", "AREA", 260.0, (1.0, 0.78, 0.60), (0.8, -4.0, 0.6),
      Euler((math.radians(85), 0, math.radians(10))), size=4.0)

# no 3D ground: the contact shadow is drawn in 2D at composite time, the same
# soft ellipse the 2D cast stands on (a shadow-catcher plane left a hard edge)
if "--ground" in argv:
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    bpy.context.active_object.is_shadow_catcher = True

# where the ground under him lands in the picture, for the 2D composite
import json
from bpy_extras.object_utils import world_to_camera_view
bpy.context.view_layer.update()
def px(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [v.x * W, (1 - v.y) * H]
o0, o1 = px((0, 0, 0)), px((0, 0, 1))
json.dump({"origin_px": o0, "px_per_m": o0[1] - o1[1], "size": [W, H], "yaw": YAW, "light": LIGHT},
          open(os.path.join(OUT, "anchor.json"), "w"))
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, "%s_%04d.png" % (ACTION, f))
    bpy.ops.render.render(write_still=True)
    print("rendered", f, flush=True)
