#!/usr/bin/env python3
"""PURPLE LOT — clean-sliced rig test cut (2D track).

Rebuild of the Purple Lot short on the CLEAN-SLICED rig the owner already
approved (cape-jones-rig/sliced/, sliced with slice_clean.py on 2026-10-31
from his own exploded sheet), after V2 was rejected on 2026-11-26 for
square-box parts and a rig swap.

What this uses, all from the repo:
- Body parts: cape-jones-rig/sliced/*.png (clean alpha, cut along the art's
  own edges, no boxes). Arms are ONE piece each (the sheet draws them that
  way) and pivot at the shoulder ball, tucked behind the torso. No caps,
  no discs, no added joint pieces of any kind.
- Remote hand: production/2d-parking-lot/v2/rig-parts/remote_small.png laid
  ON TOP of the arm's own fist, wrist-to-wrist, fingers at the far end,
  remote pointing down at rest (hand regression log, 2026-11-23).
- Glove gag close-up hand: v2/rig-parts/hand_bare_gag.png (bare hand,
  only inside the CJ-PL-04 gag beat).
- Eyes for the smug side-eye: v2/rig-parts/eyes_smug_sideeye.png.
- Background: purple-lot-layered-v2/composite-sodium.png and
  composite-purple.png (true-separated plate), cross-faded at the click.
- Pupils for the fourth-wall button: drawn dots, the pupil_gag.py method.
- Timeline: boards/BOARD-LIST.md (CJ-PL-01..07, 480f @ 24fps), poses on
  twos (12 drawings a second, 240 drawings), camera cuts at the board
  boundaries.

Nothing in this script opens any Cartoon Network file.

Usage: python3 render_clean_rig_cut.py <frames_out_dir> [first] [last]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SL = os.path.join(REPO, "cape-jones-rig", "sliced")
V2P = os.path.join(REPO, "production", "2d-parking-lot", "v2", "rig-parts")
BG = os.path.join(REPO, "production", "2d-parking-lot", "purple-lot-layered-v2")

W, H = 1280, 720
FPS, NF = 24, 480
CW, CH = 1100, 1500          # figure canvas (same space as joint_locked_rig_v7c)
S = 0.95                     # part scale on the figure canvas (v7c value)

_cache = {}


def part(path, scale=S):
    key = (path, scale)
    if key not in _cache:
        im = Image.open(path).convert("RGBA")
        if scale != 1:
            im = im.resize((max(1, round(im.size[0] * scale)),
                            max(1, round(im.size[1] * scale))), Image.LANCZOS)
        _cache[key] = im
    return _cache[key]


def sl(name, scale=S):
    return part(os.path.join(SL, name + ".png"), scale)


def v2(name, scale=1.0):
    return part(os.path.join(V2P, name + ".png"), scale)


# ---------------------------------------------------------------- easing
def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def track(keys, f):
    """keys: list of (frame, value); smoothstep between keys, held outside."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            return v0 + (v1 - v0) * smooth((f - f0) / max(1, f1 - f0))
    return keys[-1][1]


# ---------------------------------------------------------------- rig math
def rotate_about(im, pivot_in_im, angle, dest, canvas):
    """Paste `im` so that its pixel `pivot_in_im` lands on `dest`, rotated by
    `angle` degrees (PIL sign: positive = counter-clockwise on screen)."""
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.paste(im, (round(dest[0] - pivot_in_im[0]), round(dest[1] - pivot_in_im[1])), im)
    if angle:
        layer = layer.rotate(angle, center=dest, resample=Image.BICUBIC)
    canvas.alpha_composite(layer)


def rot_vec(v, angle):
    a = math.radians(angle)
    x, y = v
    return (x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a))


SHOULDER = {"L": (430, 445), "R": (670, 445)}      # v7c / Nov 1 rig of record
HIP = {"L": (470, 740), "R": (615, 740)}           # v7c / Nov 1 rig of record

# ---------------------------------------------------------------- the 2D rig
# Two-piece limbs (the Nov 1 rig of record: upper arm + forearm + hand,
# thigh + shin), socket-cut from the sliced one-piece art along the joint
# ball's OWN outline circle (V3 swap-system method, docs/V3-SWAP-SYSTEM.md,
# HANDOFF rule 9): the ball belongs to the lower piece, the upper piece ends
# in a concave socket of the same circle. No caps, no discs, nothing added.
# Ball circles fitted from these exact files (RANSAC + Kasa on the ball's
# dark outline, RMS 0.85-0.86 px; fit script: check_layer_order.py --fit).
LIMB = {
    # name: (src, shoulder/hip anchor, joint ball (cx, cy, r), wrist row or None)
    "arm_L": ("Arm_Front", (76, 30), (59.7, 223.1, 32.0), 410),
    "arm_R": ("Arm_Back", (76, 30), (99.7, 221.9, 31.4), 410),
    "leg_L": ("Leg_Front", (77, 40), (92.0, 301.2, 37.3), None),
    "leg_R": ("Leg_Back", (84, 40), (104.4, 300.7, 38.6), None),
}
SEAM = 2.0      # upper piece runs this far under the ball so no seam opens on rotation


def _wrist_x(alpha, row):
    xs = np.nonzero(alpha[row] > 128)[0]
    return (xs.min() + xs.max()) / 2.0


def clean_edge(a, band=3, close=11):
    """The slices have a broken outline in places: a see-through gap between
    the gauntlet's white edge and its black line, and stray light specks
    outside it. Once a piece rotates over the white suit that reads as a
    dashed, broken edge. Fix: the piece's own silhouette (gaps closed) gets
    a solid ink band `band` px wide at its edge, and the art sits inside it.
    Nothing is added beyond the outline the art already draws."""
    alpha = a[..., 3] > 0
    m = Image.fromarray((alpha * 255).astype(np.uint8))
    sil = np.array(m.filter(ImageFilter.MaxFilter(close)).filter(ImageFilter.MinFilter(close))) > 0
    inner = np.array(Image.fromarray((sil * 255).astype(np.uint8)).filter(
        ImageFilter.MinFilter(2 * band + 1))) > 0
    out = np.zeros_like(a)
    out[sil] = (14, 12, 16, 255)
    keep = alpha & inner
    out[keep] = a[keep]
    out[keep, 3] = 255
    return out


_limbs = {}


def limb_pieces(key):
    """Upper / lower (/ hand) pieces at figure scale, plus their pivots in
    each piece's own pixels. Split at figure scale so the cut is exact."""
    if key in _limbs:
        return _limbs[key]
    src, anchor, (bx, by, br), wrist = LIMB[key]
    im = sl(src)
    a = clean_edge(np.array(im))
    Hh, Ww = a.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww]
    cx, cy, r = bx * S, by * S, br * S
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    lower_owns = (dist <= r) | (yy > cy)
    upper_owns = ~((dist <= r - SEAM) | (yy > cy + SEAM))
    up = a.copy(); up[~upper_owns] = 0
    lo = a.copy(); lo[~lower_owns] = 0
    out = {"upper": Image.fromarray(up), "anchor": (anchor[0] * S, anchor[1] * S),
           "joint": (cx, cy)}
    if wrist is not None:
        wy = wrist * S
        wx = _wrist_x(a[..., 3], round(wy))
        hand = a.copy(); hand[yy < wy] = 0
        lo[yy >= wy + SEAM] = 0            # forearm ends at the cuff
        out["hand"] = Image.fromarray(hand)
        out["wrist"] = (wx, wy)
    out["lower"] = Image.fromarray(lo)
    _limbs[key] = out
    return out


def place(piece, pivot_in_piece, dest, angle):
    """A full-canvas layer with `piece` placed so its pivot lands on `dest`,
    rotated `angle` degrees about it (PIL sign: + = counter-clockwise)."""
    layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    layer.paste(piece, (round(dest[0] - pivot_in_piece[0]), round(dest[1] - pivot_in_piece[1])), piece)
    if angle:
        # rotate premultiplied, so transparent pixels can't bleed a dark fringe
        # into the edge of the piece
        pm = layer.convert("RGBa").rotate(angle, center=dest, resample=Image.BICUBIC)
        layer = pm.convert("RGBA")
    return layer


def chain(key, root, a_upper, a_lower, a_hand=0.0):
    """Forward kinematics for one two-piece limb. Returns the layers and the
    joint positions. The lower piece inherits the upper's rotation; a_lower
    is the bend at the elbow/knee, a_hand the bend at the wrist."""
    L = limb_pieces(key)
    ax, ay = L["anchor"]
    jx, jy = L["joint"]
    v = rot_vec((jx - ax, jy - ay), a_upper)
    joint = (root[0] + v[0], root[1] + v[1])
    upper = place(L["upper"], L["anchor"], root, a_upper)
    lower = place(L["lower"], L["joint"], joint, a_upper + a_lower)
    res = {"upper": upper, "lower": lower, "joint": joint}
    if "hand" in L:
        wx, wy = L["wrist"]
        w = rot_vec((wx - jx, wy - jy), a_upper + a_lower)
        wrist = (joint[0] + w[0], joint[1] + w[1])
        res["wrist"] = wrist
        res["arm_angle"] = a_upper + a_lower
        res["hand"] = place(L["hand"], L["wrist"], wrist, a_upper + a_lower + a_hand)
    return res


# The 2D rig's layer order, bottom to top. Owner's own words, 2026-10-31
# (cape-jones-rig/CAPE-LAYER-CORRECTION-20261031.md: "Cape_Collar OVER
# Cape_Back_Main. Torso_Chest OVER Cape_Collar."), the compositing template
# (cape-jones-rig/compositing-templates.md) and the Nov 1 rig of record
# (cape-jones-rig/dance-arm-snap-20261031/build_arm_snap.py). The cape
# collar is on the BACK side of the torso: only the shoulder band peeks out.
# check_layer_order.py fails the build if this ever changes.
LAYER_ORDER = [
    "Cape_Back_Main",
    "leg_upper", "leg_lower",
    "arm_upper",
    "Pelvis",
    "Cape_Collar",
    "Torso_Chest",
    "Belt_Overlay",
    "arm_lower", "hand",
    "Neck", "Head_Front",
]
SNAP_PX = 1000   # ARM-FRONT-SNAP-RULE: a forearm over the chest by more than this
                 # draws its whole arm chain above the torso


def cape_warp(cape, sweep, flare, lift):
    """One continuous cape, deformed by a mesh of thin horizontal strips.
    sweep: sideways hem offset (fraction of cape width), flare: hem widening,
    lift: hem raised (fraction of cape height). Top edge stays pinned."""
    cw, ch = cape.size
    pad_x, pad_y = int(cw * 0.9), int(ch * 0.2)
    ow, oh = cw + 2 * pad_x, ch + pad_y
    cx = cw / 2.0
    mesh = []
    step = 6
    for y0 in range(0, oh, step):
        y1 = min(oh, y0 + step)
        quad = []
        for (dx_, dy_) in ((0, y0), (0, y1), (ow, y1), (ow, y0)):
            # invert the forward map approximately (fixed-point on v)
            yd = dy_
            v = yd / ch
            for _ in range(4):
                v = min(1.6, max(0.0, (yd + lift * ch * v * v) / ch))
            sx_center = cx + pad_x + sweep * cw * (v ** 1.6)
            scale = 1.0 + flare * (v ** 1.4)
            sx = (dx_ - sx_center) / scale + cx
            quad.append((sx, v * ch))
        mesh.append(((0, y0, ow, y1), (quad[0][0], quad[0][1], quad[1][0], quad[1][1],
                                       quad[2][0], quad[2][1], quad[3][0], quad[3][1])))
    out = cape.transform((ow, oh), Image.MESH, mesh, resample=Image.BICUBIC)
    return out, pad_x


def figure(p, tint=None, order_log=None):
    """Assemble Jones on the 2D rig in LAYER_ORDER. p = pose dict.
    tint: {layer name: rgb} paints a layer a flat colour (used by the layer
    check). order_log: a list that receives each layer name as it is drawn."""
    c = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    bx, by = p.get("root_x", 0), p.get("breath", 0)

    def put(name, layer):
        if tint and name in tint:
            arr = np.array(layer)
            arr[..., :3][arr[..., 3] > 0] = tint[name]
            layer = Image.fromarray(arr)
        c.alpha_composite(layer)
        if order_log is not None:
            order_log.append(name)

    def body(name, top, scale=S, dx=0):
        img = sl(name, scale)
        layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        layer.alpha_composite(img, (round(550 + bx + dx - img.size[0] / 2), round(top + by)))
        return layer

    # 1 cape back: one deforming piece, top pinned at the shoulders
    cape = sl("Cape_Back_Main")
    warped, pad = cape_warp(cape, p["cape_sweep"], p["cape_flare"], p["cape_lift"])
    layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    layer.alpha_composite(warped, (round(550 + bx - cape.size[0] / 2 - pad), round(410 + by * 0.5)))
    put("Cape_Back_Main", layer)

    # 2 legs: thigh then shin (the knee ball sits on the shin)
    legs = {}
    for side in ("R", "L"):
        hip = (HIP[side][0] + bx * 0.3, HIP[side][1])
        legs[side] = chain("leg_" + side, hip, p.get("thigh_" + side, 0), p.get("shin_" + side, 0))
    for side in ("R", "L"):
        put("leg_upper", legs[side]["upper"])
        put("leg_lower", legs[side]["lower"])

    # 3 arms: work out both chains, then decide the front-snap per side
    lift = p.get("shoulder_lift", {})
    arms = {}
    for side in ("R", "L"):
        sh = (SHOULDER[side][0] + bx, SHOULDER[side][1] + by - lift.get(side, 0))
        arms[side] = chain("arm_" + side, sh, p["upper_" + side], p["fore_" + side], p.get("wrist_" + side, 0))
    torso_alpha = np.array(body("Torso_Chest", 400))[..., 3] > 0
    snap = {s: int(((np.array(arms[s]["lower"])[..., 3] > 0) & torso_alpha).sum()) > SNAP_PX for s in arms}
    # cowl pass (docs/2D-RIG-LAYER-ORDER.md, kneefeet_figure.py): an arm raised
    # past the shoulder (>90 deg) draws its UPPER piece only above collar/torso,
    # so the shoulder ball tucks under the bicep instead of showing beside the
    # collar. The forearm stays in its normal pass; a whole-chain cowl is banned.
    cowl = {s: (not snap[s]) and abs(p["upper_" + s]) > 90 for s in arms}
    for side in ("R", "L"):
        if not snap[side] and not cowl[side]:
            put("arm_upper", arms[side]["upper"])

    # 4 pelvis, 5 cape collar (BACK layer), 6 torso over it, 7 belt
    put("Pelvis", body("Pelvis", 680))
    put("Cape_Collar", body("Cape_Collar", 370))
    put("Torso_Chest", body("Torso_Chest", 400))
    put("Belt_Overlay", body("Belt_Overlay", 670))
    for side in ("R", "L"):
        if cowl[side]:
            put("arm_upper", arms[side]["upper"])

    # 8 forearms and hands (front side of the body)
    for side in ("R", "L"):
        A = arms[side]
        if snap[side]:
            put("arm_upper", A["upper"])
        put("arm_lower", A["lower"])
        if side == "L" and p.get("remote"):
            hand = v2("remote_small", 0.52)
            hw, hh = hand.size
            # remote_small: wrist at bottom-centre, fingers up; turn it 180 deg so
            # its wrist sits on the forearm's cuff and the fingers are at the far end
            put("hand", place(hand, (hw * 0.46, hh * 0.98), A["wrist"], A["arm_angle"] + 180))
        else:
            put("hand", A["hand"])

    # 9 neck, 10 head (nod moves the head layer)
    head_layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    neck = sl("Neck", 1.0)
    head_layer.alpha_composite(neck, (round(550 + bx - neck.size[0] / 2), round(360 + by)))
    put("Neck", head_layer)
    head_layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    head = sl("Head_Front").copy()
    hd = ImageDraw.Draw(head)
    sc = S
    eyes = p.get("eyes", "white")
    if eyes == "smug":
        e = v2("eyes_smug_sideeye", 0.42)
        head.alpha_composite(e, (round(head.size[0] / 2 - e.size[0] / 2), round(76.4 * sc - e.size[1] / 2)))
    if eyes == "pupil":
        r = max(1.5, 2.2 * sc)
        pr = p.get("pupil_roll", 1.0)          # 0 = looking off right, 1 = at audience
        off = (1 - pr) * 5.0 * sc
        for ex in (34.5, 82.9):
            x, y = ex * sc + off, 76.5 * sc
            hd.ellipse((x - r, y - r, x + r, y + r), fill=(12, 8, 20, 255))
    mouth = p.get("mouth")
    if mouth:
        m = sl(mouth, 0.34)
        head.alpha_composite(m, (round(head.size[0] / 2 - m.size[0] / 2), round(128 * sc - m.size[1] / 2)))
    hx = 550 + bx + p.get("head_x", 0)
    head_layer.alpha_composite(head, (round(hx - head.size[0] / 2),
                                      round(250 + by + p.get("head_y", 0) + p.get("nod", 0))))
    put("Head_Front", head_layer)
    return c


# ---------------------------------------------------------------- lighting
def rim(fig, color, strength, side=1):
    """2-4px rim on the side facing the light: alpha edge shifted away."""
    if strength <= 0:
        return fig
    a = fig.getchannel("A")
    shifted = Image.new("L", a.size, 0)
    shifted.paste(a, (-3 * side, 1))
    edge = np.clip(np.asarray(a, np.float32) - np.asarray(shifted, np.float32), 0, 255) / 255.0
    edge *= strength
    arr = np.asarray(fig, np.float32).copy()
    for i in range(3):
        arr[..., i] = arr[..., i] * (1 - edge) + color[i] * edge
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


SODIUM = (255, 170, 90)
PURPLE = (190, 120, 255)


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


# ---------------------------------------------------------------- timeline
# Board boundaries (BOARD-LIST.md)
SHOTS = [
    (1, 72, "WIDE"), (73, 120, "MEDIUM"), (121, 168, "MEDIUM"),
    (169, 205, "GAG"), (206, 312, "WIDE"), (313, 379, "MEDIUM"),
    (380, 468, "MEDCLOSE"), (469, 480, "BLACK"),
]
# camera: (centre x, centre y, zoom) on the 2048x1152 plate
CAM = {"WIDE": (1024, 640, 1.0), "MEDIUM": (1000, 690, 1.9), "MEDCLOSE": (1000, 625, 6.0)}
FEET = (1000, 905)                 # where his feet stand on the plate
FIG_PLATE_H = 360                   # head-top to feet, plate px (WIDE reads small)
FIG_TOP, FIG_FEET = 248, 1338       # on the figure canvas


def pose_at(f):
    """Pose for drawing frame f (already snapped to twos)."""
    breath = 2.2 * math.sin(2 * math.pi * f / 46.0)
    # screen-left arm holds the remote. Elbow bends: the forearm swings up to
    # bring the remote in front of the chest (f84-112), then the whole arm goes
    # up and over (f121-150), forearm trailing the upper arm by a few frames.
    upL = track([(1, -6), (84, -6), (104, 10), (121, 12), (146, -150), (168, -146),
                 (206, -148), (312, -144), (340, -40), (352, -6), (480, -6)], f)
    foL = track([(1, 10), (84, 10), (112, 118), (124, 118), (138, 40), (152, -6),
                 (168, -10), (206, -12), (312, -8), (336, 70), (348, 30), (360, 10), (480, 10)], f)
    upL += 1.6 * math.sin(2 * math.pi * f / 37.0)
    foL += 2.0 * math.sin(2 * math.pi * (f - 5) / 37.0)
    upR = 7 + 1.4 * math.sin(2 * math.pi * (f + 9) / 41.0)
    foR = -9 + 1.8 * math.sin(2 * math.pi * (f + 4) / 41.0)
    # shoulder rises with the raise (no locked shoulder)
    liftL = 9.0 * smooth((-(upL) - 20) / 120.0)
    # weight on the back leg, knees soft, feet stay put (thigh/shin cancel)
    sway = 1.2 * math.sin(2 * math.pi * f / 46.0)
    # cape leads the arm (cape-first gag): its sweep starts ~6 frames early
    sweep = track([(1, 0.0), (80, 0.0), (100, 0.04), (112, -0.03), (115, -0.10),
                   (136, -0.34), (150, -0.26), (168, -0.22), (206, -0.16),
                   (300, -0.12), (322, -0.05), (350, 0.02), (372, 0.0)], f)
    sweep += 0.015 * math.sin(2 * math.pi * f / 29.0)
    flare = track([(1, 0.0), (112, 0.03), (115, 0.08), (136, 0.42), (168, 0.30),
                   (206, 0.24), (312, 0.18), (346, 0.04), (372, 0.0)], f)
    lift = track([(1, 0.0), (114, 0.0), (134, 0.20), (160, 0.12), (206, 0.08),
                  (312, 0.06), (346, 0.0)], f)
    p = dict(breath=breath, upper_L=upL, fore_L=foL, upper_R=upR, fore_R=foR,
             shoulder_lift={"L": liftL}, thigh_L=-1.5 + sway, shin_L=1.5 - sway,
             thigh_R=1.0 + sway, shin_R=-1.0 - sway, cape_sweep=sweep,
             cape_flare=flare, cape_lift=lift, remote=f >= 112, mouth=None, eyes="white")
    if 313 <= f <= 379:
        p["head_x"] = track([(313, 0), (324, -6), (340, -6), (352, 5), (366, 5), (379, 0)], f)
        p["eyes"] = "smug" if f >= 330 else "white"
        p["mouth"] = "Mouth_Smile" if f >= 352 else None
    if f >= 380:
        p["eyes"] = "smug" if f < 418 else "pupil"
        p["mouth"] = "Mouth_Smile"
        p["nod"] = track([(380, 0), (392, 0), (398, 7), (406, 0)], f)
        p["pupil_roll"] = track([(418, 0.0), (440, 1.0)], f)
    return p


def t_purple(f):
    return 0.0 if f < 206 else 1.0     # the click is a hard switch, like an LED


_plates = {}


def plate(t):
    if "s" not in _plates:
        _plates["s"] = Image.open(os.path.join(BG, "composite-sodium.png")).convert("RGB")
        _plates["p"] = Image.open(os.path.join(BG, "composite-purple.png")).convert("RGB")
    if t <= 0:
        return _plates["s"].copy()
    if t >= 1:
        return _plates["p"].copy()
    return Image.blend(_plates["s"], _plates["p"], t)


def shot_of(f):
    for a, b, name in SHOTS:
        if a <= f <= b:
            return name
    return "BLACK"


def cam_rect(cam):
    cx, cy, z = cam
    w, h = 2048 / z, 1152 / z
    x0 = min(max(0, cx - w / 2), 2048 - w)
    y0 = min(max(0, cy - h / 2), 1152 - h)
    return x0, y0, w, h


def comp_shot(f, pose, t, cam):
    """Crop the plate for the camera, then draw Jones straight at output
    resolution (so close shots keep the rig's full detail)."""
    x0, y0, w, h = cam_rect(cam)
    k = W / w                                   # plate px -> output px
    out = plate(t).crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((W, H), Image.LANCZOS)
    if cam[2] >= 4:
        out = out.filter(ImageFilter.GaussianBlur(2.5))   # shallow focus on close shots
    out = out.convert("RGBA")
    fig = figure(pose)
    light = mix(SODIUM, PURPLE, t)
    fig = rim(fig, light, 0.85 if t > 0 else 0.55, side=-1)
    s = FIG_PLATE_H / (FIG_FEET - FIG_TOP) * k
    bb = fig.getbbox()
    fig = fig.crop(bb)
    fs = fig.resize((max(1, round(fig.size[0] * s)), max(1, round(fig.size[1] * s))), Image.LANCZOS)
    fx = (FEET[0] - x0) * k
    fy = (FEET[1] - y0) * k
    ox = fx + (bb[0] - 550) * s
    oy = fy + (bb[1] - FIG_FEET) * s
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse((fx - 95 * k, fy - 14 * k, fx + 95 * k, fy + 14 * k), fill=(0, 0, 0, 120))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(2, 8 * k))))
    out.alpha_composite(fs, (round(ox), round(oy)))
    return out


def gag_frame(f):
    """CJ-PL-04 close-up: bare hand lifts slowly, Jones out of focus behind
    at frame left, click. Gloves are back on at the next cut (f206)."""
    pose = pose_at(168)
    back = comp_shot(f, pose, 0.0, (930, 620, 2.6)).filter(ImageFilter.GaussianBlur(9))
    out = back.convert("RGBA")
    hand = v2("hand_bare_gag", 0.62)
    rise = track([(169, 1.0), (192, 0.0)], f)          # slow lift
    click = 1 if 196 <= f <= 199 else 0                 # thumb press
    x = 690
    y = 150 + rise * 260 + click * 5
    out.alpha_composite(hand, (round(x), round(y)))
    return out


def render(f):
    fd = f - ((f - 1) % 2)          # on twos
    shot = shot_of(f)
    if shot == "BLACK":
        return Image.new("RGB", (W, H), (0, 0, 0))
    if shot == "GAG":
        return gag_frame(fd).convert("RGB")
    t = t_purple(f)
    return comp_shot(fd, pose_at(fd), t, CAM[shot]).convert("RGB")


def main():
    out = sys.argv[1]
    a = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    b = int(sys.argv[3]) if len(sys.argv) > 3 else NF
    os.makedirs(out, exist_ok=True)
    last = None
    for f in range(a, b + 1):
        # poses change on twos; the camera cuts land on board frames, so a
        # drawing is reused only when shot and drawing frame both match
        key = (shot_of(f), f - ((f - 1) % 2))
        if key != last:
            img = render(f)
            last = key
        img.save(os.path.join(out, "f%04d.png" % f))
        if f % 40 == 0:
            print("frame", f, flush=True)


if __name__ == "__main__":
    main()
