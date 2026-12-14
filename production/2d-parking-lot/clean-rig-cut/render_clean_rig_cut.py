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


SHOULDER = {"L": (430, 445), "R": (670, 445)}      # v7c
HIP = {"L": (470, 740), "R": (615, 740)}           # v7c
ARM_PIVOT = (76, 30)                               # shoulder ball, v7c whole-arm anchor
ARM_WRIST = (80, 418)                              # end of the gauntlet cuff (measured)
LEG_PIVOT = {"L": (95, 40), "R": (100, 40)}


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


def figure(p):
    """Assemble Rig Jones on the clean-sliced parts. p = pose dict."""
    c = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    bx, by = p.get("root_x", 0), p.get("breath", 0)

    # cape (behind everything), one deforming piece pinned at the collar
    cape = sl("Cape_Back_Main")
    warped, pad = cape_warp(cape, p["cape_sweep"], p["cape_flare"], p["cape_lift"])
    cx0 = 550 + bx - cape.size[0] / 2 - pad
    c.alpha_composite(warped, (round(cx0), round(410 + by * 0.5)))

    def at(img, top_center_y, dx=0, dy=0):
        c.alpha_composite(img, (round(550 + bx + dx - img.size[0] / 2), round(top_center_y + by + dy)))

    # legs, feet planted (hip pivots), drawn behind the pelvis
    for side, name in (("R", "Leg_Back_CLEAN"), ("L", "Leg_Front_CLEAN")):
        leg = sl(name)
        pv = (LEG_PIVOT[side][0] * S, LEG_PIVOT[side][1] * S)
        rotate_about(leg, pv, p.get("leg_" + side, 0), (HIP[side][0] + bx * 0.3, HIP[side][1]), c)

    at(sl("Pelvis"), 680)
    at(sl("Torso_Chest"), 400)
    at(sl("Belt_Overlay"), 670)

    # arms: ONE piece each, pivot at the shoulder ball, in front of the torso; the top of
    # the piece tucks under the cape collar, which is drawn after it
    wrists = {}
    for side, name in (("R", "Arm_Back"), ("L", "Arm_Front")):
        arm = sl(name)
        pv = (ARM_PIVOT[0] * S, ARM_PIVOT[1] * S)
        sh = (SHOULDER[side][0] + bx, SHOULDER[side][1] + by)
        ang = p["arm_" + side]
        rotate_about(arm, pv, ang, sh, c)
        v = ((ARM_WRIST[0] - ARM_PIVOT[0]) * S, (ARM_WRIST[1] - ARM_PIVOT[1]) * S)
        rv = rot_vec(v, ang)
        wrists[side] = ((sh[0] + rv[0], sh[1] + rv[1]), ang)

    at(sl("Cape_Collar"), 370)

    # remote hand laid on top of the arm's own fist, wrist-to-wrist
    if p.get("remote"):
        (wx, wy), ang = wrists["L"]
        hand = v2("remote_small", 0.52)
        hw, hh = hand.size
        # remote_small: wrist at bottom-centre, fingers up. The arm runs
        # shoulder->fist downward, so turn the hand 180 deg to put its wrist
        # on the arm's wrist and its fingers at the far end.
        rotate_about(hand, (hw * 0.46, hh * 0.98), ang + 180, (wx, wy - 6 * S), c)

    # neck + head (nod rotates about the skull base)
    head_layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    neck = sl("Neck", 1.0)
    head_layer.alpha_composite(neck, (round(550 + bx - neck.size[0] / 2), round(360 + by)))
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
    head_layer.alpha_composite(head, (round(hx - head.size[0] / 2), round(250 + by + p.get("head_y", 0))))
    nod = p.get("nod", 0)
    if nod:
        shifted = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        shifted.alpha_composite(head_layer, (0, round(nod)))
        head_layer = shifted
    c.alpha_composite(head_layer)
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
    armL = track([(1, -5), (84, -5), (112, 9), (121, 9), (150, -152), (168, -148),
                  (206, -150), (312, -146), (346, -5), (480, -5)], f)
    armL += 1.6 * math.sin(2 * math.pi * f / 37.0)
    armR = 6 + 1.4 * math.sin(2 * math.pi * (f + 9) / 41.0)
    # cape leads the arm (cape-first gag): its sweep starts ~6 frames early
    sweep = track([(1, 0.0), (80, 0.0), (100, 0.04), (112, -0.03), (115, -0.10),
                   (136, -0.34), (150, -0.26), (168, -0.22), (206, -0.16),
                   (300, -0.12), (322, -0.05), (350, 0.02), (372, 0.0)], f)
    sweep += 0.015 * math.sin(2 * math.pi * f / 29.0)
    flare = track([(1, 0.0), (112, 0.03), (115, 0.08), (136, 0.42), (168, 0.30),
                   (206, 0.24), (312, 0.18), (346, 0.04), (372, 0.0)], f)
    lift = track([(1, 0.0), (114, 0.0), (134, 0.20), (160, 0.12), (206, 0.08),
                  (312, 0.06), (346, 0.0)], f)
    p = dict(breath=breath, arm_L=armL, arm_R=armR, cape_sweep=sweep,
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
