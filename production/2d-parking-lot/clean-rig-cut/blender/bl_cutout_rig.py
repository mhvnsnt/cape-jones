"""Blender cutout rig of Cape Jones for the Purple Lot (CJ-PL-01..07).

The same 2D rig as render_clean_rig_cut.py (the Nov 1 rig of record: two-piece
limbs socket-cut at the ball, sliced art in cape-jones-rig/sliced), rebuilt in
Blender as a real cutout rig:

- an ARMATURE: root, body, head, cape, and per side upper arm -> forearm ->
  hand (+ the remote hand), thigh -> shin. Bones lie in the picture plane
  (X right, Z up), so a bone's local-Z rotation is the rig's 2D angle.
- each rig piece is an image plane skinned 100% to its bone (Armature
  modifier), so the piece turns about its own joint like the PIL rig.
- the CAPE is one subdivided mesh with three shape keys (sweep, flare, lift)
  that are exactly the cape_warp() deformer (it is linear in all three).
- the MOUTH SET and the pupils are GREASE PENCIL drawings on the head bone,
  one Grease Pencil keyframe per X-sheet drawing (LINE_SHEET), the same
  shapes as mouth_shape(), over a second head drawing whose painted mouth is
  covered with its own skin (Head_Front / Head_Front_mouthset swap).
- the 2D LAYER ORDER (2D-RIG-LAYER-ORDER.md: cape back < legs < upper arms
  < pelvis < Cape_Collar < torso < belt < forearms/hands < neck < head) is
  keyed per drawing as depth, including ARM-FRONT-SNAP and the cowl pass.
- poses are keyed from pose_at() on twos (CONSTANT interpolation), so the
  Blender timeline is the same X-sheet as the PIL cut.

Run with Blender's Python (bpy module) or `blender -b -P`:
  python bl_cutout_rig.py build  <out.blend>
  python bl_cutout_rig.py render <file.blend> <out_dir> <frame> [frame ...]
  python bl_cutout_rig.py gate   <file.blend> [frame ...]   (no-regress gate)
Nothing here opens any Cartoon Network file.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import render_clean_rig_cut as R  # noqa: E402

PIECES = os.path.join(HERE, "pieces")
PX = 100.0                       # figure px per Blender unit
DEPTH = 0.02                     # depth step between layers (Blender units)


def bu(pt):
    """figure-canvas px (y down) -> Blender (X, Z)."""
    return ((pt[0] - 550.0) / PX, (R.FIG_FEET - pt[1]) / PX)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


# ------------------------------------------------------------------ pieces
def save_piece(name, im):
    os.makedirs(PIECES, exist_ok=True)
    path = os.path.join(PIECES, name + ".png")
    im.save(path)
    return path


def rig_geometry():
    """Rest positions (figure px) of every joint, and every piece with its
    image, pivot in the piece, pivot on the canvas and owning bone."""
    S = R.S
    joints, pieces = {}, []
    for side in ("L", "R"):
        for kind, root in (("arm", R.SHOULDER[side]), ("leg", R.HIP[side])):
            L = R.limb_pieces(kind + "_" + side)
            a, j = L["anchor"], L["joint"]
            up = ("upper_" if kind == "arm" else "thigh_") + side
            lo = ("lower_" if kind == "arm" else "shin_") + side
            joints[up] = root
            joints[lo] = add(root, sub(j, a))
            pieces.append((kind + "_upper_" + side, L["upper"], a, root, up, 0))
            pieces.append((kind + "_lower_" + side, L["lower"], j, joints[lo], lo, 0))
            if "hand" in L:
                w = L["wrist"]
                joints["hand_" + side] = add(joints[lo], sub(w, j))
                pieces.append(("hand_" + side, L["hand"], w, joints["hand_" + side], "hand_" + side, 0))
    joints["remote_L"] = joints["hand_L"]
    for nm, im in (("remote_gloved", R.v2("remote_small", 0.52)),
                   ("remote_bare", R.part(os.path.join(R.HERE, "parts", "hand_bare_remote.png"), 0.52))):
        hw, hh = im.size
        pieces.append((nm, im, (hw * 0.46, hh * 0.98), joints["remote_L"], "remote_L", 180))
    for nm, top, sc in (("Pelvis", 680, S), ("Cape_Collar", 370, S), ("Torso_Chest", 400, S),
                        ("Belt_Overlay", 670, S), ("Neck", 360, 1.0)):
        im = R.sl(nm, sc)
        pieces.append((nm, im, (round(im.size[0] / 2), 0), (550, top), "body", 0))
    head = R.sl("Head_Front")
    hw = head.size[0]
    head_tl = (round(550 - hw / 2), 250)
    pieces.append(("Head_Front", head, (0, 0), head_tl, "head", 0))
    e = R.v2("eyes_smug_sideeye", 0.42)
    eo = (round(hw / 2 - e.size[0] / 2), round(76.4 * S - e.size[1] / 2))
    pieces.append(("eyes_smug", e, (0, 0), add(head_tl, eo), "head", 0))
    # mouth skin patch: the same column fill as draw_mouth()
    a = np.array(head).copy()
    cx, cy = R.MOUTH_C[0] * S, R.MOUTH_C[1] * S
    x0, x1 = int(cx - 21 * S), int(cx + 22 * S)
    y0, y1 = int(cy - 8 * S), int(cy + 17 * S)
    for x in range(x0, x1 + 1):
        t0, b0 = a[y0 - 1, x, :3].astype(float), a[y1 + 1, x, :3].astype(float)
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            a[y, x, :3] = (t0 * (1 - t) + b0 * t).astype(np.uint8)
    # a second head DRAWING with the painted mouth covered by its own skin
    # (a drawing swap, so no patch edge can show)
    pieces.append(("Head_Front_mouthset", Image.fromarray(a), (0, 0), head_tl, "head", 0))
    joints.update(root=(550, R.FIG_FEET), body=(550, 700), head=(550, 300), cape=(550, 410))
    return joints, pieces, head_tl


BONES = [  # name, parent
    ("root", None), ("body", "root"), ("cape", "root"), ("head", "body"),
    ("upper_L", "body"), ("lower_L", "upper_L"), ("hand_L", "lower_L"), ("remote_L", "lower_L"),
    ("upper_R", "body"), ("lower_R", "upper_R"), ("hand_R", "lower_R"),
    ("thigh_L", "root"), ("shin_L", "thigh_L"), ("thigh_R", "root"), ("shin_R", "thigh_R"),
]


def make_armature(joints):
    arm = bpy.data.armatures.new("CapeJones_2DRig")
    ob = bpy.data.objects.new("CapeJones_2DRig", arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for name, parent in BONES:
        b = arm.edit_bones.new(name)
        x, z = bu(joints[name])
        b.head = (x, 0, z)
        b.tail = (x, 0, z + 0.3)        # bone points +Z: local Z = -Y, so a
        b.roll = 0                       # local-Z turn is CCW on screen
        if parent:
            b.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in ob.pose.bones:
        pb.rotation_mode = "XYZ"
    return ob


def image_material(name, path):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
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


def piece_mesh(name, im, pivot, dest, bone, rot, rig, nx=1, ny=1):
    w, h = im.size
    path = save_piece(name, im)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    verts, uvs, faces = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = w * i / nx, h * j / ny
            dx, dy = u - pivot[0], v - pivot[1]
            rx, ry = dx * c + dy * s, -dx * s + dy * c      # rot_vec()
            X, Z = bu((dest[0] + rx, dest[1] + ry))
            verts.append((X, 0.0, Z))
            uvs.append((u / w, 1 - v / h))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    uvl = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    me.materials.append(image_material(name, path))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(verts))), 1.0, "REPLACE")
    mod = ob.modifiers.new("rig", "ARMATURE")
    mod.object = rig
    return ob, (w, h)


def cape_mesh(rig):
    cape = R.sl("Cape_Back_Main")
    cw, ch = cape.size
    ob, _ = piece_mesh("Cape_Back_Main", cape, (cw / 2, 0), (550, 410), "cape", 0, rig, nx=12, ny=40)
    me = ob.data
    ob.shape_key_add(name="Basis")
    keys = {}
    for nm in ("sweep", "flare", "lift"):
        k = ob.shape_key_add(name=nm)
        k.slider_min, k.slider_max = -10, 10
        keys[nm] = k
    for vi, vtx in enumerate(me.vertices):
        u = vtx.co.x * PX + cw / 2                      # cape px
        v = (R.FIG_FEET - vtx.co.z * PX - 410) / ch     # 0..1 down the cape
        v = min(1.0, max(0.0, v))
        co = vtx.co
        keys["sweep"].data[vi].co = (co.x + cw * v ** 1.6 / PX, co.y, co.z)
        keys["flare"].data[vi].co = (co.x + (u - cw / 2) * v ** 1.4 / PX, co.y, co.z)
        keys["lift"].data[vi].co = (co.x, co.y, co.z + ch * v * v / PX)
    return ob


# ------------------------------------------------------------ grease pencil
def gp_material(name, rgba, fill):
    mat = bpy.data.materials.new(name)
    bpy.data.materials.create_gpencil_data(mat)
    g = mat.grease_pencil
    def lin(c):                       # material colours are scene-linear
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    col = tuple(lin(c) for c in rgba[:3]) + (1.0,)
    g.show_stroke, g.show_fill = (not fill), fill
    g.color, g.fill_color = col, col
    return mat


def clip_convex(poly, clip):
    """Sutherland-Hodgman: poly clipped to the convex polygon clip."""
    def inside(p, a, b, sgn):
        return sgn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) >= 0

    def inter(p, q, a, b):
        x1, y1, x2, y2, x3, y3, x4, y4 = *p, *q, *a, *b
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(d) < 1e-9:
            return q
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    area = sum(clip[i][0] * clip[i - 1][1] - clip[i - 1][0] * clip[i][1] for i in range(len(clip)))
    sgn = -1 if area > 0 else 1
    out = list(poly)
    for i in range(len(clip)):
        a, b = clip[i - 1], clip[i]
        inp, out = out, []
        for k in range(len(inp)):
            p, q = inp[k - 1], inp[k]
            if inside(q, a, b, sgn):
                if not inside(p, a, b, sgn):
                    out.append(inter(p, q, a, b))
                out.append(q)
            elif inside(p, a, b, sgn):
                out.append(inter(p, q, a, b))
        if not out:
            return []
    return out


def ellipse(x0, y0, x1, y1, n=28):
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def mouth_strokes(name):
    """mouth_shape() as Grease Pencil strokes: (layer, points, cyclic)."""
    poly, lines = R.mouth_shape(name)
    out = []
    if poly:
        out.append(("gum", poly, True))
        ys = [y for _, y in poly]
        yt, yb = min(ys), max(ys)
        if name in ("A", "E", "TH"):
            yb2 = yt + (yb - yt) * (0.4 if name != "A" else 0.22)
            t = clip_convex([(-20, yt - 1), (20, yt - 1), (20, yb2), (-20, yb2)], poly)
            if t:
                out.append(("teeth", t, True))
        tongue = None
        if name in ("A", "O"):
            tongue = ellipse(-6, yb - 3.5, 6, yb + 4)
        if name == "TH":
            tongue = ellipse(-4, yt + 2.5, 4, yb + 3)
        if tongue:
            t = clip_convex(tongue, poly)
            if t:
                out.append(("tongue", t, True))
    for ln in lines:
        out.append(("ink", ln, False))
    return out


def make_gp(rig, head_tl):
    gp = bpy.data.grease_pencils.new("MouthSet_GP")
    ob = bpy.data.objects.new("MouthSet_GP", gp)
    bpy.context.scene.collection.objects.link(ob)
    ob.use_grease_pencil_lights = False      # flat ink, like the drawn pieces
    mats = {"gum": gp_material("gp_gum", R.GUM, True), "teeth": gp_material("gp_teeth", R.TEETH, True),
            "tongue": gp_material("gp_tongue", R.TONGUE, True), "ink": gp_material("gp_ink", R.INK, False),
            "pupil": gp_material("gp_pupil", (12, 8, 20, 255), True)}
    order = ["gum", "teeth", "tongue", "ink", "pupil"]
    for nm in order:
        gp.materials.append(mats[nm])
    layers = {nm: gp.layers.new(nm) for nm in ("mouth_fill_gum", "mouth_fill_teeth",
                                                "mouth_fill_tongue", "mouth_ink", "pupils")}
    lay_of = {"gum": "mouth_fill_gum", "teeth": "mouth_fill_teeth", "tongue": "mouth_fill_tongue",
              "ink": "mouth_ink", "pupil": "pupils"}
    S = R.S
    mc = (head_tl[0] + R.MOUTH_C[0] * S, head_tl[1] + R.MOUTH_C[1] * S)
    width = max(2, round(1.8 * R.MOUTH_SS * S)) / R.MOUTH_SS     # figure px, as PIL

    def stroke(frame, kind, pts_px, cyclic, radius):
        d = frame.drawing
        n0 = len(d.strokes)
        d.add_strokes([len(pts_px)])
        s = d.strokes[n0]
        for i, (x, y) in enumerate(pts_px):
            X, Z = bu((x, y))
            s.points[i].position = (X, 0.0, Z)
            s.points[i].radius = radius
        s.cyclic = cyclic
        s.material_index = order.index(kind)
        if cyclic:
            # Blender 5 draws a fill only for strokes with a non-zero fill_id
            fi = d.attributes.get("fill_id") or d.attributes.new("fill_id", "INT", "CURVE")
            fi.data[n0].value = n0 + 1
        d.tag_positions_changed()

    return ob, gp, layers, lay_of, mc, width, stroke


# ------------------------------------------------------------------ poses
def pose_for(f):
    """The pose the PIL cut draws at drawing frame f (gag shot included)."""
    if R.shot_of(f) == "GAG":
        pose = R.pose_at(f)
        pose["bare_hand"] = True
        lift = R.track([(169, 1.0), (192, 0.0)], f)
        click = 1.0 if 196 <= f <= 199 else 0.0
        pose["fore_L"] += 10.0 * lift - 2.0 * click
        pose["upper_L"] += 4.0 * lift
        return pose
    return R.pose_at(f)


_torso = {}


def draw_order(p):
    """Same decisions as figure(): ARM-FRONT-SNAP and the cowl pass."""
    bx, by = p.get("root_x", 0), p.get("breath", 0)
    key = (round(bx), round(by))
    if key not in _torso:
        t = R.sl("Torso_Chest")
        lay = Image.new("RGBA", (R.CW, R.CH), (0, 0, 0, 0))
        lay.alpha_composite(t, (round(550 + bx - t.size[0] / 2), round(400 + by)))
        _torso[key] = np.array(lay)[..., 3] > 0
    torso = _torso[key]
    lift = p.get("shoulder_lift", {})
    snap, cowl = {}, {}
    for s in ("R", "L"):
        sh = (R.SHOULDER[s][0] + bx, R.SHOULDER[s][1] + by - lift.get(s, 0))
        A = R.chain("arm_" + s, sh, p["upper_" + s], p["fore_" + s], p.get("wrist_" + s, 0))
        snap[s] = int(((np.array(A["lower"])[..., 3] > 0) & torso).sum()) > R.SNAP_PX
        cowl[s] = (not snap[s]) and abs(p["upper_" + s]) > 90
    o = ["Cape_Back_Main"]
    for s in ("R", "L"):
        o += ["leg_upper_" + s, "leg_lower_" + s]
    o += ["arm_upper_" + s for s in ("R", "L") if not snap[s] and not cowl[s]]
    o += ["Pelvis", "Cape_Collar", "Torso_Chest", "Belt_Overlay"]
    o += ["arm_upper_" + s for s in ("R", "L") if cowl[s]]
    for s in ("R", "L"):
        if snap[s]:
            o.append("arm_upper_" + s)
        o.append("arm_lower_" + s)
        o += ["hand_L", "remote_gloved", "remote_bare"] if s == "L" else ["hand_R"]
    o += ["Neck", "Head_Front", "Head_Front_mouthset", "eyes_smug", "MouthSet_GP"]
    return o, snap, cowl


def key_constant(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def build(out_blend):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = R.FPS
    sc.frame_start, sc.frame_end = 1, R.NF
    sc.render.resolution_x, sc.render.resolution_y = R.CW, R.CH
    sc.render.film_transparent = True
    sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"
    sc.eevee.taa_render_samples = 8          # flat unlit cels: 8 AA samples is enough
    cam_d = bpy.data.cameras.new("FigureCam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = R.CH / PX
    cam = bpy.data.objects.new("FigureCam", cam_d)
    sc.collection.objects.link(cam)
    cam.location = (0, -40, (R.FIG_FEET - R.CH / 2) / PX)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam

    joints, pieces, head_tl = rig_geometry()
    rig = make_armature(joints)
    obs = {}
    for name, im, pivot, dest, bone, rot in pieces:
        obs[name], _ = piece_mesh(name, im, pivot, dest, bone, rot, rig)
    obs["Cape_Back_Main"] = cape_mesh(rig)
    gpo, gp, layers, lay_of, mc, width, stroke = make_gp(rig, head_tl)
    obs["MouthSet_GP"] = gpo
    # Grease Pencil object rides the head bone (bone parent, kept in place)
    hb = rig.data.bones["head"]
    gpo.parent, gpo.parent_type, gpo.parent_bone = rig, "BONE", "head"
    gpo.matrix_parent_inverse = (rig.matrix_world @ hb.matrix_local @
                                 Matrix.Translation((0, hb.length, 0))).inverted()

    pb = rig.pose.bones
    last_mouth, last_pupil = "unset", "unset"
    xsheet = []
    for f in range(1, R.NF + 1, 2):
        shot = R.shot_of(f)
        if shot == "BLACK":
            continue
        p = pose_for(f)
        bx, by = p.get("root_x", 0), p.get("breath", 0)
        pb["body"].location = (bx / PX, -by / PX, 0)
        pb["cape"].location = (bx / PX, -0.5 * by / PX, 0)
        pb["head"].location = (p.get("head_x", 0) / PX, -(p.get("head_y", 0) + p.get("nod", 0)) / PX, 0)
        lift = p.get("shoulder_lift", {})
        for s in ("L", "R"):
            pb["upper_" + s].location = (0, lift.get(s, 0) / PX, 0)
            pb["upper_" + s].rotation_euler = (0, 0, math.radians(p["upper_" + s]))
            pb["lower_" + s].rotation_euler = (0, 0, math.radians(p["fore_" + s]))
            pb["hand_" + s].rotation_euler = (0, 0, math.radians(p.get("wrist_" + s, 0)))
            pb["thigh_" + s].rotation_euler = (0, 0, math.radians(p.get("thigh_" + s, 0)))
            pb["shin_" + s].rotation_euler = (0, 0, math.radians(p.get("shin_" + s, 0)))
        for b in pb:
            b.keyframe_insert("location", frame=f)
            b.keyframe_insert("rotation_euler", frame=f)
        ck = obs["Cape_Back_Main"].data.shape_keys.key_blocks
        for nm, val in (("sweep", p["cape_sweep"]), ("flare", p["cape_flare"]), ("lift", p["cape_lift"])):
            ck[nm].value = val
            ck[nm].keyframe_insert("value", frame=f)
        # drawing swaps (hand level, eyes level, mouth level)
        remote, bare = bool(p.get("remote")), bool(p.get("bare_hand"))
        mouth = p.get("mouth")
        vis = {"hand_L": not remote, "remote_gloved": remote and not bare, "remote_bare": remote and bare,
               "eyes_smug": p.get("eyes") == "smug", "Head_Front": not mouth,
               "Head_Front_mouthset": bool(mouth)}
        for nm, on in vis.items():
            obs[nm].hide_render = obs[nm].hide_viewport = not on
            obs[nm].keyframe_insert("hide_render", frame=f)
            obs[nm].keyframe_insert("hide_viewport", frame=f)
        order, snap, cowl = draw_order(p)
        for i, nm in enumerate(order):
            obs[nm].location = (0, -DEPTH * i, 0) if nm != "MouthSet_GP" else obs[nm].location
            if nm != "MouthSet_GP":
                obs[nm].keyframe_insert("location", index=1, frame=f)
        # Grease Pencil drawings: a new keyframe only when the drawing changes
        if mouth != last_mouth:
            for lay in ("mouth_fill_gum", "mouth_fill_teeth", "mouth_fill_tongue", "mouth_ink"):
                layers[lay].frames.new(f)
            if mouth:
                for kind, pts, cyc in mouth_strokes(mouth):
                    fr = [x for x in layers[lay_of[kind]].frames if x.frame_number == f][0]
                    px = [(mc[0] + x * R.S, mc[1] + y * R.S) for x, y in pts]
                    stroke(fr, kind, px, cyc, (width / 2) / PX if kind == "ink" else 0.002)
            last_mouth = mouth
        pupil = round(p.get("pupil_roll", 1.0), 3) if p.get("eyes") == "pupil" else None
        if pupil != last_pupil:
            fr = layers["pupils"].frames.new(f)
            if pupil is not None:
                r = max(1.5, 2.2 * R.S)
                off = (1 - pupil) * 5.0 * R.S
                for ex in (34.5, 82.9):
                    x, y = head_tl[0] + ex * R.S + off, head_tl[1] + 76.5 * R.S
                    stroke(fr, "pupil", ellipse(x - r, y - r, x + r, y + r, 16), True, 0.002)
            last_pupil = pupil
        xsheet.append(dict(frame=f, shot=shot, hand="bare_remote" if vis["remote_bare"] else
                           ("gloved_remote" if vis["remote_gloved"] else "gloved"),
                           eyes=p.get("eyes", "white"), mouth=mouth or "painted",
                           snap_L=snap["L"], snap_R=snap["R"], cowl_L=cowl["L"], cowl_R=cowl["R"],
                           collar_depth=order.index("Cape_Collar"), torso_depth=order.index("Torso_Chest")))
    # the depth of the GP mouth follows the head (keyed on the head plane)
    gpo.location = (0, 0, 0)
    for ob in list(obs.values()) + [rig]:
        key_constant(ob)
    sk = obs["Cape_Back_Main"].data.shape_keys
    key_constant(sk)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out_blend), relative_remap=True)
    return xsheet


def render(blend, out_dir, frames):
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    for f in frames:
        sc.frame_set(f)
        # the Grease Pencil mouth sits just in front of the head plane
        gp = bpy.data.objects["MouthSet_GP"]
        head_y = min(bpy.data.objects[n].location.y for n in ("Head_Front", "Head_Front_mouthset", "eyes_smug"))
        gp.location = (0, head_y - DEPTH, 0)
        sc.render.filepath = os.path.join(out_dir, "fig%04d.png" % f)
        bpy.ops.render.render(write_still=True)


def gate(blend, frames):
    """No-regress gate for the Blender lane: the Blender rig must draw the
    same figure as the approved 2D rig (render_clean_rig_cut.figure) and keep
    the 2D layer order. Fails (exit 1) on any miss."""
    import json
    xs = json.load(open(os.path.splitext(blend)[0] + "-xsheet.json"))
    fails = 0
    for row in xs:   # Cape_Collar is BEHIND Torso_Chest in every drawing
        if not row["collar_depth"] < row["torso_depth"]:
            print("FAIL layer order f%d collar over torso" % row["frame"])
            fails += 1
    tmp = "/tmp/bl_gate"
    render(blend, tmp, frames)
    for f in frames:
        a = np.array(R.figure(pose_for(f))).astype(float)
        b = np.array(Image.open(os.path.join(tmp, "fig%04d.png" % f)).convert("RGBA")).astype(float)
        ma, mb = a[..., 3] > 128, b[..., 3] > 128
        iou = (ma & mb).sum() / max(1, (ma | mb).sum())
        d = np.abs(a[..., :3] - b[..., :3])[ma & mb].mean()
        ok = iou >= 0.99 and d <= 8.0
        fails += not ok
        print("%s f%d silhouette IoU %.4f, colour diff %.2f" % ("PASS" if ok else "FAIL", f, iou, d))
    print("GATE", "PASS" if not fails else "FAIL (%d)" % fails)
    return fails


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if argv[0] == "build":
        import json
        xs = build(argv[1])
        with open(os.path.splitext(argv[1])[0] + "-xsheet.json", "w") as fh:
            json.dump(xs, fh, indent=0)
        print("built", argv[1], len(xs), "drawings")
    elif argv[0] == "render":
        render(os.path.abspath(argv[1]), argv[2], [int(x) for x in argv[3:]])
    elif argv[0] == "gate":
        sys.exit(1 if gate(os.path.abspath(argv[1]), [int(x) for x in argv[2:]] or
                           [1, 113, 147, 185, 197, 233, 385, 401, 431]) else 0)
