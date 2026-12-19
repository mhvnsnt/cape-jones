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

key_col = {"sodium": (1.0, 0.62, 0.30), "purple": (0.78, 0.50, 1.0),
           # neutral: white light; the 2D colour key (color_key.key_figure) tints him
           # exactly the way it tints the 2D cast, so 3D and 2D share one grade
           "neutral": (1.0, 0.97, 0.94)}[LIGHT]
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

# ---- toon + ink (--toon): cel bands from Cycles' own light passes, Freestyle ink
# Flat albedo (DiffCol) x lighting snapped to 3 bands (shadow / mid / lit), the
# light's own hue kept, a little gloss, then Freestyle contour lines on top. This
# is the industry "3D in a 2D show" look (cel shading + ink), done in the
# compositor so it renders on the CPU with no GPU.
TOON = "--toon" in argv
if TOON:
    # Tripo exports every material fully metallic, which hides the texture in the
    # diffuse pass (and is why the plain renders read dark): toon uses the albedo
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    mi = n.inputs["Metallic"]
                    for lk in list(mi.links):
                        m.node_tree.links.remove(lk)
                    mi.default_value = 0.0
    vl = bpy.context.view_layer
    vl.use_pass_diffuse_color = True
    vl.use_pass_diffuse_direct = True
    vl.use_pass_diffuse_indirect = True
    vl.use_pass_glossy_direct = True
    vl.use_pass_emit = True
    INK = float(opt("--ink", "2.0"))
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = INK
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.as_render_pass = True
    fs.crease_angle = math.radians(float(opt("--crease", "118")))
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("ink")
    ls.select_by_visibility = True
    ls.select_by_edge_types = True
    ls.select_silhouette = True
    ls.select_border = "--borderlines" in argv   # open card edges (fur, hair) scribble
    ls.select_crease = "--crease" in argv
    ls.select_external_contour = True
    ls.select_material_boundary = "--matlines" in argv
    st = ls.linestyle or bpy.data.linestyles.new("ink")
    ls.linestyle = st
    st.color = (0.07, 0.03, 0.055)
    st.thickness = INK
    st.thickness_position = "CENTER"
    sc.use_nodes = True
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N = nt.nodes.new; L = nt.links.new
    rl = N("CompositorNodeRLayers")
    add = N("CompositorNodeMixRGB"); add.blend_type = "ADD"; add.inputs[0].default_value = 1
    L(rl.outputs["DiffDir"], add.inputs[1]); L(rl.outputs["DiffInd"], add.inputs[2])
    bw = N("CompositorNodeRGBToBW"); L(add.outputs[0], bw.inputs[0])
    # bands: thresholds on the light level (measured on the neutral rig: lit ~0.9-1.4)
    T1, T2 = float(opt("--t1", "0.16")), float(opt("--t2", "0.55"))
    cr = N("CompositorNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"
    e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.34, 0.34, 0.38, 1)
    e[1].position = T1; e[1].color = (0.70, 0.70, 0.72, 1)
    e3 = e.new(T2); e3.color = (0.98, 0.98, 0.98, 1)
    L(bw.outputs[0], cr.inputs[0])
    # the light's hue, normalised: light / max(lum, 0.05)
    mx = N("CompositorNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0.05
    L(bw.outputs[0], mx.inputs[0])
    hue = N("CompositorNodeMixRGB"); hue.blend_type = "DIVIDE"; hue.inputs[0].default_value = 1
    L(add.outputs[0], hue.inputs[1]); L(mx.outputs[0], hue.inputs[2])
    tint = N("CompositorNodeMixRGB"); tint.blend_type = "MIX"; tint.inputs[0].default_value = 0.45
    tint.inputs[1].default_value = (1, 1, 1, 1); L(hue.outputs[0], tint.inputs[2])
    lq = N("CompositorNodeMixRGB"); lq.blend_type = "MULTIPLY"; lq.inputs[0].default_value = 1
    L(cr.outputs[0], lq.inputs[1]); L(tint.outputs[0], lq.inputs[2])
    alb = N("CompositorNodeMixRGB"); alb.blend_type = "MULTIPLY"; alb.inputs[0].default_value = 1
    L(rl.outputs["DiffCol"], alb.inputs[1]); L(lq.outputs[0], alb.inputs[2])
    gl = N("CompositorNodeMixRGB"); gl.blend_type = "ADD"; gl.inputs[0].default_value = float(opt("--gloss", "0.06"))
    L(alb.outputs[0], gl.inputs[1]); L(rl.outputs["GlossDir"], gl.inputs[2])
    em = N("CompositorNodeMixRGB"); em.blend_type = "ADD"; em.inputs[0].default_value = 1
    L(gl.outputs[0], em.inputs[1]); L(rl.outputs["Emit"], em.inputs[2])
    sa = N("CompositorNodeSetAlpha"); L(em.outputs[0], sa.inputs[0]); L(rl.outputs["Alpha"], sa.inputs[1])
    ov = N("CompositorNodeAlphaOver"); L(sa.outputs[0], ov.inputs[1]); L(rl.outputs["Freestyle"], ov.inputs[2])
    comp = N("CompositorNodeComposite"); L(ov.outputs[0], comp.inputs[0])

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
