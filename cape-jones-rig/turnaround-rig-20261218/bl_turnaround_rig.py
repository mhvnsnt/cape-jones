"""Blender lane for the Cape Jones turnaround 2D rig (round 4).

The same drawing-substitution rig as turnaround_rig.py and the viewer, built
in Blender as a cutout rig: every drawing is an image plane, nothing is 3D.

- ARMATURE "TurnRig": root (on the turn axis at the ground line) -> body ->
  head (at the neck). Custom properties on it carry the controls:
  body_turn, head_turn (deg), mouth (index into MOUTHS), eyes ("white").
- BODY level: one plane per body drawing (slots 0, 45, 90, 135, 180, from
  viewer/<set>/), origin on the turn axis at the feet, so the swap squash
  (x scale 1.0 -> 0.88 at the swap point) and the mirror for negative angles
  (x scale < 0) happen about the axis exactly as render() does.
- HEAD level: one plane per head drawing and mouth drawing (F, Q, S with
  rest + closed, halfsmile, A, E, O, TH; BQ and B), placed per frame from
  turnaround_rig's own head solve (render(info=...)), so set B's heads keep
  round 1's head turn here too.
- the timeline is the turn test (make_turn_test.controls) on twos with
  CONSTANT keys, eyes white (his default), then a mouth run on the 3/4.
- 2D layer order: body drawings carry their own layer order baked in from
  the rig (cape back < legs < arms < torso ...); the head sits over the
  body, as in every 2D rig view.

Not here yet (in the PIL rig and the viewer): pupils and blink.

Run with Blender's Python (the bpy module, python3.11 here):
  python3.11 bl_turnaround_rig.py build <A|B> <out.blend>
  python3.11 bl_turnaround_rig.py render <file.blend> <out_dir> <frame> [...]
  python3.11 bl_turnaround_rig.py gate <A|B> <file.blend> [frame ...]
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import turnaround_rig as T  # noqa: E402
import make_turn_test as MT  # noqa: E402

PX = 100.0
MOUTHS = ["rest", "closed", "halfsmile", "A", "E", "O", "TH"]
# mouth run on the 3/4 settle (frames 300-335), his drawn set, on twos
MOUTH_RUN = [(300, "rest"), (312, "O"), (316, "E"), (320, "A"), (324, "halfsmile"),
             (328, "closed"), (330, "TH"), (332, "E"), (334, "rest")]


def mouth_at(f):
    cur = "rest"
    for s, m in MOUTH_RUN:
        if f >= s:
            cur = m
    return cur


def bu(x, y):
    return ((x - T.AXIS) / PX, (T.FEET - y) / PX)


def image_material(name, path):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    try:
        mat.surface_render_method = "BLENDED"
    except Exception:
        pass
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    tex.image.alpha_mode = "STRAIGHT"
    tex.interpolation = "Linear"
    tex.extension = "CLIP"
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def plane(name, path, x0, z0, x1, z1, depth, parent=None):
    """Image plane with corners (x0, z0) top-left and (x1, z1) bottom-right
    in object space (Blender units, picture plane X-Z)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 3, 2, 1)])
    uvl = me.uv_layers.new()
    uv = {0: (0, 1), 1: (1, 1), 2: (1, 0), 3: (0, 0)}
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uv[me.loops[li].vertex_index]
    me.materials.append(image_material(name, path))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (0, depth, 0)
    if parent is not None:
        ob.parent = parent
    return ob


def armature():
    arm = bpy.data.armatures.new("TurnRig")
    ob = bpy.data.objects.new("TurnRig", arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for nm, h, t, par in (("root", (0, 0, 0), (0, 0, 0.5), None),
                          ("body", (0, 0, 0.5), (0, 0, (T.FEET - T.NECK) / PX), "root"),
                          ("head", (0, 0, (T.FEET - T.NECK) / PX), (0, 0, (T.FEET - T.NECK + T.HH) / PX), "body")):
        b = arm.edit_bones.new(nm)
        b.head, b.tail = h, t
        if par:
            b.parent = arm.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")
    ob["body_turn"] = 0.0
    ob["head_turn"] = 0.0
    ob["mouth"] = 0          # index into MOUTHS (rest, closed, halfsmile, A, E, O, TH)
    ob["eyes"] = "white"
    return ob


def key_constant(ob):
    ad = ob.animation_data
    if not (ad and ad.action):
        return
    fcs = getattr(ad.action, "fcurves", None)
    if fcs is None:          # Blender 5 layered actions
        fcs = [fc for layer in ad.action.layers for strip in layer.strips
               for bag in strip.channelbags for fc in bag.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


def frame_state(f):
    body, head, look, blink = MT.controls(f)
    return body, head, mouth_at(f)


def build(rig_set, out_blend):
    T.use_set(rig_set)
    vdir = os.path.join(HERE, "viewer", rig_set)
    rig = json.load(open(os.path.join(vdir, "rig.json")))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = MT.FPS
    sc.frame_start, sc.frame_end = 0, MT.NF - 1
    sc.render.resolution_x, sc.render.resolution_y = T.CW, T.CH
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 16
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.use_denoising = False
    sc.render.filter_size = 0.75
    cam_d = bpy.data.cameras.new("FigureCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = T.CH / PX
    cam = bpy.data.objects.new("FigureCam", cam_d)
    sc.collection.objects.link(cam)
    cam.location = ((T.CW / 2 - T.AXIS) / PX, -40, (T.FEET - T.CH / 2) / PX)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    rg = armature()

    bodies = {}
    for s, b in rig["bodies"].items():
        im = Image.open(os.path.join(vdir, b["file"]))
        x0, z0 = bu(b["x"], b["y"])
        x1, z1 = bu(b["x"] + im.width, b["y"] + im.height)
        bodies[int(s)] = plane("body_%s_%03d" % (rig_set, int(s)), os.path.join(vdir, b["file"]),
                               x0, z0, x1, z1, 0.0, rg)
    heads = {}
    for n, H in rig["heads"].items():
        files = {"rest": H["file"]}
        files.update(H.get("mouths", {}))
        for m, fn in files.items():
            # unit plane, top-left at the origin: placed + sized per frame
            heads[(n, m)] = plane("head_%s_%s_%s" % (rig_set, n, m), os.path.join(vdir, fn),
                                  0, 0, 1, -1, -0.01, rg)
    allobs = list(bodies.values()) + list(heads.values())
    xsheet = []
    for f in range(0, MT.NF, 2):
        body, head, mouth = frame_state(f)
        info = {}
        T.render(body, head, eyes="white", mouth=None if mouth == "rest" else mouth, info=info)
        slot, mirror, resid, t = T.body_slot(body)
        sx = 1.0 - 0.12 * min(1.0, abs(resid) / 22.5)
        n = info["head"]
        hm = mouth if (n, mouth) in heads else "rest"
        left, top, w, h = info["head_box"]
        flip = info["head_img_flip"]
        rg["body_turn"], rg["head_turn"], rg["mouth"] = float(body), float(head), MOUTHS.index(mouth)
        for k in ("body_turn", "head_turn", "mouth"):
            rg.keyframe_insert('["%s"]' % k, frame=f)
        for ob in allobs:
            on = ob is bodies[slot] or ob is heads[(n, hm)]
            ob.hide_render = ob.hide_viewport = not on
            ob.keyframe_insert("hide_render", frame=f)
            ob.keyframe_insert("hide_viewport", frame=f)
        bo = bodies[slot]
        bo.scale = (-sx if mirror else sx, 1, 1)
        bo.keyframe_insert("scale", frame=f)
        ho = heads[(n, hm)]
        x0, z0 = bu(left, top)
        ho.location = (x0 + (w / PX if flip else 0), -0.01, z0)
        ho.scale = ((-1 if flip else 1) * w / PX, 1, h / PX)
        ho.keyframe_insert("location", frame=f)
        ho.keyframe_insert("scale", frame=f)
        xsheet.append({"frame": f, "body": body, "head": head, "slot": slot, "mirror": mirror,
                       "squash": round(sx, 4), "head_drawing": n, "head_flip": flip, "mouth": hm})
    for ob in allobs + [rg]:
        key_constant(ob)
    sc.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out_blend))
    bpy.ops.file.make_paths_relative()          # drawings stay in viewer/<set>/ in the repo
    bpy.ops.wm.save_mainfile()
    with open(os.path.splitext(out_blend)[0] + "-xsheet.json", "w") as fh:
        json.dump(xsheet, fh, indent=0)
    print("built", out_blend, len(xsheet), "drawings on twos")


def render(blend, out_dir, frames):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
    sc = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    outs = []
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out_dir, "bl_%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        outs.append(sc.render.filepath)
    return outs


def gate(rig_set, blend, frames):
    """No-regress gate: each Blender frame matches the PIL rig's frame
    (silhouette IoU >= 0.985, mean colour difference on the figure <= 12)."""
    T.use_set(rig_set)
    out = os.path.join("/tmp", "bl_gate_" + rig_set)
    render(blend, out, frames)
    bad = 0
    for f in frames:
        body, head, mouth = frame_state(f - f % 2)
        pil = np.array(T.render(body, head, eyes="white", mouth=None if mouth == "rest" else mouth)).astype(int)
        bl = np.array(Image.open(os.path.join(out, "bl_%04d.png" % f)).convert("RGBA")).astype(int)
        a, b = pil[..., 3] > 128, bl[..., 3] > 128
        iou = (a & b).sum() / float((a | b).sum())
        both = a & b
        dc = np.abs(pil[..., :3][both] - bl[..., :3][both]).mean()
        ok = iou >= 0.985 and dc <= 12
        bad += not ok
        print("%s frame %d (body %.0f, head %.0f, mouth %s): IoU %.4f, colour diff %.1f" %
              ("ok  " if ok else "FAIL", f, body, head, mouth, iou, dc))
    print("BLENDER GATE %s" % ("PASSED" if not bad else "FAILED"))
    return not bad


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "build":
        build(a[1], a[2])
    elif a[0] == "render":
        render(a[1], a[2], [int(x) for x in a[3:]])
    elif a[0] == "gate":
        sys.exit(0 if gate(a[1], a[2], [int(x) for x in a[3:]]) else 1)
