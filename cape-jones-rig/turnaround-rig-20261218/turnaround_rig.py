#!/usr/bin/env python3
"""Cape Jones TURNAROUND 2D rig (2026-12-18).

One 2D cutout rig that turns like a character in real space, the way network
cartoon rigs do it: every body part has a drawing for each angle, and the rig
swaps drawings as the character turns (drawing substitution), with a squash
in-between on the swap so the turn reads as a turn and not a pop. Head, eyes
and body are separate controls, so the head can lead the body, look over a
shoulder, and the eyes can be scrolled anywhere inside the eye whites.

Angle convention: 0 = facing camera, +90 = facing screen right (profile),
180 = back to camera, -90 = facing screen left. Negative angles are the
mirror of the positive drawings.

Drawing sets used, all from the owner's own sheets already in the repo
(nothing from 3D, nothing from studio production files):
  front  (0)    cape-jones-rig/sliced/ through the approved Purple Lot v3
                rig (production/2d-parking-lot/clean-rig-cut/), unchanged
  3/4    (45)   cape-jones-rig/search-system-3quarter-rig-20261101/pieces/
                (Mars 3/4 upload) + front legs
  side   (90)   side-pack-new-20261101/ (Mars side sheet), side-rig-fixed
                layout of record
  back   (180)  back-pack-base-20261101/ (Mars back sheet), batch-b layout
  3/4 back (135) back drawings squashed (real 3/4-back drawings still owed)

Controls: render(body=deg, head=deg (relative to body), look=(x, y) in -1..1,
blink=0..1, eyes='white'|'pupils', mouth=None|shape).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "production", "2d-parking-lot", "clean-rig-cut"))
import render_clean_rig_cut as pl  # noqa: E402  (approved front rig)

CW, CH = 1100, 1500          # figure canvas, same space as the Purple Lot rig
TOP, FEET, AXIS = 248, 1338, 550
HH = 172 * 0.95               # head drawing height in every angle (front head of record)
NECK = 250 + HH
SLOTS = [0, 45, 90, 135, 180]
INK = (14, 12, 16, 255)
PUPIL = (12, 8, 20, 255)

Q = os.path.join(REPO, "cape-jones-rig", "search-system-3quarter-rig-20261101", "pieces")
SIDE = os.path.join(REPO, "side-pack-new-20261101")
BACK = os.path.join(REPO, "back-pack-base-20261101")
SL = os.path.join(REPO, "cape-jones-rig", "sliced")


def load(path, s=1.0, flip=False):
    im = Image.open(path).convert("RGBA")
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if s != 1.0:
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    return im


# ------------------------------------------------------------ head drawings
# name -> (file, faces) ; faces = +1 means the face points to screen right
HEADS = {
    "F": (os.path.join(SL, "Head_Front.png"), 0),
    "Q": (os.path.join(Q, "piece-01-559x241.png"), -1),
    "S": (os.path.join(SIDE, "side_head_profile.png"), +1),
    "B": (os.path.join(BACK, "back_cowl_head.png"), 0),
}


def head_slot(total):
    """Which head drawing (and mirrored or not) for a total head angle."""
    t = ((total + 180) % 360) - 180          # -180..180
    a = abs(t)
    if a < 22.5:
        name = "F"
    elif a < 67.5:
        name = "Q"
    elif a < 112.5:
        name = "S"
    else:
        name = "B"
    faces = HEADS[name][1]
    flip = faces != 0 and (t < 0) == (faces > 0)
    return name, flip, t


_eyes = {}


def eye_set(name):
    """Eye whites found in the head drawing itself (no hand placement):
    near-white blobs enclosed by the cowl, in the upper half of the head."""
    if name in _eyes:
        return _eyes[name]
    im = load(HEADS[name][0])
    a = np.array(im).astype(int)
    h, w = a.shape[:2]
    white = (a[..., :3].min(axis=2) > 205) & (a[..., 3] > 200)
    lab, n = ndimage.label(white)
    eyes = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        area = len(ys)
        cy, cx = ys.mean(), xs.mean()
        if not (0.002 * h * w < area < 0.06 * h * w):
            continue
        if not (0.25 * h < cy < 0.62 * h):
            continue
        if xs.min() == 0 or xs.max() == w - 1:
            continue
        # must be enclosed by cowl colour (purple) above it
        above = a[max(0, ys.min() - 4), int(cx)]
        if not (above[2] > above[1] + 12 and above[0] >= above[1]):
            continue
        cowl = tuple(int(v) for v in a[max(0, ys.min() - 3), int(cx), :3])
        eyes.append({"mask": lab == i, "cx": cx, "cy": cy,
                     "x0": xs.min(), "x1": xs.max(), "y0": ys.min(), "y1": ys.max(),
                     "cowl": cowl})
    eyes.sort(key=lambda e: e["cx"])
    _eyes[name] = eyes
    return eyes


def dress_head(name, look=(0.0, 0.0), blink=0.0, eyes="pupils", mouth=None):
    """The head drawing with its eye controls applied (native px)."""
    im = load(HEADS[name][0])
    if name == "F" and mouth:
        im = pl.draw_mouth(im, mouth, 1.0)
    es = eye_set(name)
    if not es:
        return im
    a = np.array(im)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    lx, ly = look
    for e in es:
        ew, eh = e["x1"] - e["x0"] + 1, e["y1"] - e["y0"] + 1
        if eyes == "pupils":
            r = max(1.6, min(ew, eh) * 0.42)
            px = e["cx"] + lx * ew * 0.32
            py = e["cy"] + ly * eh * 0.30
            d.ellipse((px - r, py - r, px + r, py + r), fill=PUPIL)
    pup = np.array(ov)
    for e in es:
        m = e["mask"]
        a[m] = np.where(pup[m][:, 3:4] > 0, pup[m], a[m])
    # blink: the upper lid comes down from ABOVE the eye (cowl colour), its
    # edge drawn with the head's ink line; blink=1 closes the eye to a line
    if blink > 0:
        for e in es:
            m = e["mask"]
            grow = ndimage.binary_dilation(m, iterations=1)
            edge = e["y0"] - 1 + (e["y1"] - e["y0"] + 2) * min(1.0, blink)
            yy = np.arange(a.shape[0])[:, None] * np.ones((1, a.shape[1]))
            lid = grow & (yy <= edge)
            a[lid, :3] = e["cowl"]
            a[lid, 3] = 255
            line = grow & (np.abs(yy - edge) <= 1.2)
            a[line] = INK
    return Image.fromarray(a)


# ------------------------------------------------------------ body views
def _layer(size):
    return Image.new("RGBA", size, (0, 0, 0, 0))


def view_front():
    pose = dict(cape_sweep=0.0, cape_flare=0.0, cape_lift=0.0, upper_L=-6, fore_L=10,
                upper_R=7, fore_R=-9, skip_head=True)
    body = pl.figure(pose)
    hh = 172 * pl.S
    return {"body": body, "head": (550.0, 250.0 + hh), "axis": 550.0}


def _fill_belt_hole(im, scale):
    """piece-12 is the belt + briefs drawn for a SITTING pose: its top shows
    the grey inside of the waist band. Standing, the stomach fills that
    opening, so the opening is painted suit-white (no line art touched)."""
    a = np.array(im).astype(int)
    h, w = a.shape[:2]
    g = (a[..., 3] > 200) & (np.abs(a[..., 0] - a[..., 2]) < 12) & \
        (a[..., :3].mean(2) > 120) & (a[..., :3].mean(2) < 205)
    lab, n = ndimage.label(g)
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) > 250 * scale * scale and ys.max() < 0.62 * h:
            a[ys, xs, :3] = (238, 238, 242)
    return Image.fromarray(a.astype(np.uint8))


def view_quarter():
    """3/4 front. Upper body = Mars 3/4 sheet (cape, torso, belt, head) in
    the build_34_rig.py layout, brought to the front rig's scale; arms and
    standing legs = the approved front rig's own two-piece limb chains, so
    elbows and knees bend the same way in every angle. The sheet faces
    screen LEFT, so the finished view is mirrored to face right."""
    c = _layer((CW, CH))
    r = (172 * pl.S) / (151 * 1.65)          # 3/4 head height -> front head height
    dx, dy = 550 - (360 + 225 * 1.65 / 2) * r, 250 - 95 * r

    def piece(name, s):
        return load(os.path.join(Q, name), s * r)

    def at(x, y):
        return (round(x * r + dx), round(y * r + dy))
    cape = piece("piece-13-743x723.png", 1.25)
    torso = piece("piece-03-500x406.png", 1.65)
    belt = _fill_belt_hole(piece("piece-12-498x677.png", 1.55), 1.55 * r)
    tx, ty = at(360, 290)
    bx_, by_ = at(360, 640)
    # cape behind everything
    c.alpha_composite(cape, at(470, 305))
    # legs: far (screen-left) then near (screen-right), hips under the belt
    hip_y = by_ + belt.height * 0.72
    hips = {"L": (tx + torso.width * 0.36, hip_y), "R": (tx + torso.width * 0.70, hip_y)}
    legs = {s: pl.chain("leg_" + s, hips[s], 0, 0) for s in ("L", "R")}
    for s in ("L", "R"):
        c.alpha_composite(legs[s]["upper"])
        c.alpha_composite(legs[s]["lower"])
    # front pelvis piece (narrowed for 3/4) covers the leg tops under the belt
    pel = load(os.path.join(SL, "Pelvis.png"), pl.S)
    pel = pel.resize((round(pel.width * 0.80), pel.height), Image.LANCZOS)
    c.alpha_composite(pel, (round(tx + torso.width * 0.53 - pel.width / 2), round(hip_y - 62)))
    # arms: far arm (screen-left) wholly behind the torso; near arm's upper
    # piece tucked behind the torso, its forearm + hand in front
    sh = {"L": (tx + torso.width * 0.14, ty + torso.height * 0.20),
          "R": (tx + torso.width * 0.86, ty + torso.height * 0.20)}
    arms = {"L": pl.chain("arm_L", sh["L"], -4, 8), "R": pl.chain("arm_R", sh["R"], 6, -8)}
    for k in ("upper", "lower", "hand"):
        c.alpha_composite(arms["L"][k])
    c.alpha_composite(arms["R"]["upper"])
    c.alpha_composite(belt, (bx_, by_))
    c.alpha_composite(torso, (tx, ty))
    c.alpha_composite(arms["R"]["lower"])
    c.alpha_composite(arms["R"]["hand"])
    hd = piece("piece-01-559x241.png", 1.65)
    hx, hy = at(445, 95)
    c = c.transpose(Image.FLIP_LEFT_RIGHT)
    return {"body": c, "head": (CW - (hx + hd.width / 2.0), hy + hd.height), "axis": CW - (tx + torso.width * 0.53)}


def view_side():
    """Profile facing screen right: side-rig-fixed idle layout of record."""
    c = _layer((1400, 1700))

    def put(name, s, xy, rot=None):
        im = load(os.path.join(SIDE, name), s)
        if rot:
            im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
        c.alpha_composite(im, xy)
    put("side_cape_long.png", 1.15, (410, 380))
    put("side_cape_drape.png", 0.9, (430, 350))
    put("side_upper_arm_right.png", 1.15, (570, 410))                    # far arm behind body
    sys.path.insert(0, os.path.join(REPO, "side-rig-fixed-20261101", "tools"))
    from fk_pivot_rotate import rotate_about_pivot
    fore, _ = rotate_about_pivot(load(os.path.join(SIDE, "side_forearm_gauntlet_right.png"), 1.1), (15, 53), -90)
    fist, _ = rotate_about_pivot(load(os.path.join(SIDE, "side_fist_right.png"), 1.1), (10, 55), -90)
    c.alpha_composite(fore, (600, 690))
    c.alpha_composite(fist, (600, 870))
    put("side_thigh_right.png", 1.0, (610, 930))
    put("side_shin_right.png", 1.0, (610, 1130))
    put("side_boot_right.png", 1.0, (540, 1248))
    put("side_thigh_left.png", 1.0, (560, 930))
    put("side_shin_boot_left.png", 1.0, (560, 1092))
    put("side_pelvis_hip.png", 1.25, (570, 790))
    put("side_torso_belt.png", 1.3, (560, 360))
    put("side_cowl_neck.png", 1.3, (600, 280))
    put("side_upper_arm_left.png", 1.2, (640, 400))                      # near arm on top
    c.alpha_composite(fore, (670, 690))
    c.alpha_composite(fist, (670, 870))
    hd = load(HEADS["S"][0], 1.3)
    return {"body": c, "head": (600 + hd.width / 2.0, 120.0 + hd.height), "axis": 700.0}


BACK_PLANES = [  # (file, centre on 1400x1600, scale 1.2) — batch-b layout of record
    ("back_thigh_left.png", (655, 1085)), ("back_thigh_right.png", (745, 1085)),
    ("back_shin_boot_left.png", (636, 1360)), ("back_shin_boot_right.png", (763, 1360)),
    ("back_belt_pelvis.png", (700, 883)), ("back_torso.png", (700, 659)),
    ("back_cape_full_SECONDARY.png", (700, 960)),       # cape hangs OVER the back
    ("back_upper_arm_left.png", (605, 628)), ("back_upper_arm_right.png", (795, 628)),
    ("back_forearm_gauntlet_hand_left.png", (560, 920)),
    ("back_forearm_gauntlet_hand_right.png", (841, 920)),
    ("back_cape_drape_top.png", (700, 560)), ("back_cowl_neck.png", (700, 437)),
]


def view_back():
    c = _layer((1400, 1700))
    for fn, (cx, cy) in BACK_PLANES:
        im = load(os.path.join(BACK, fn), 1.2)
        c.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
    hd = load(HEADS["B"][0], 1.2)
    return {"body": c, "head": (700.0, 288 + hd.height / 2.0), "axis": 700.0}


def _normalise(v):
    """Scale/translate a view so the neck join (bottom of the head drawing)
    lands on NECK, the feet on FEET and the turn axis on AXIS. Every angle's
    head is then drawn at the same size HH, so the head never grows or
    shrinks as he turns."""
    body = v["body"]
    hx, hb = v["head"]
    bb = body.getchannel("A").getbbox()
    k = (FEET - NECK) / float(bb[3] - hb)
    nb = body.resize((round(body.width * k), round(body.height * k)), Image.LANCZOS)
    dx, dy = AXIS - v["axis"] * k, FEET - bb[3] * k
    out = _layer((CW, CH))
    out.paste(nb, (round(dx), round(dy)), nb)
    return {"body": out, "head": (hx * k + dx, hb * k + dy)}


_views = {}


def view(slot):
    """Normalised body + head anchor for a positive slot angle."""
    if slot in _views:
        return _views[slot]
    if slot == 0:
        v = _normalise(view_front())
    elif slot == 45:
        v = _normalise(view_quarter())
    elif slot == 90:
        v = _normalise(view_side())
    elif slot == 180:
        v = _normalise(view_back())
    elif slot == 135:
        b = view(180)
        body = b["body"].resize((round(CW * 0.86), CH), Image.LANCZOS)
        out = _layer((CW, CH))
        out.alpha_composite(body, (round(AXIS - AXIS * 0.86), 0))
        hx, hb = b["head"]
        v = {"body": out, "head": (AXIS + (hx - AXIS) * 0.86 + 0.06 * HH, hb)}
    _views[slot] = v
    return v


def body_slot(angle):
    t = ((angle + 180) % 360) - 180
    a = abs(t)
    slot = min(SLOTS, key=lambda s: abs(s - a))
    return slot, t < 0 and slot not in (0, 180), (a - slot) * (1 if t >= 0 else -1), t


def render(body=0.0, head=0.0, look=(0.0, 0.0), blink=0.0, eyes="pupils", mouth=None,
           info=None):
    head = max(-100.0, min(100.0, head))   # a neck turns about 100 deg each way
    slot, mirror, resid, t = body_slot(body)
    v = view(slot)
    # squash on the swap: 1.0 on the drawing, 0.88 at the swap point
    sx = 1.0 - 0.12 * min(1.0, abs(resid) / 22.5)
    b = v["body"]
    if sx != 1.0:
        nb = b.resize((round(CW * sx), CH), Image.LANCZOS)
        b = _layer((CW, CH))
        b.alpha_composite(nb, (round(AXIS - AXIS * sx), 0))
    hx, hb = v["head"]
    hh = HH
    htop = hb - hh
    hx = AXIS + (hx - AXIS) * sx
    if mirror:
        b = b.transpose(Image.FLIP_LEFT_RIGHT)
        hx = CW - hx
    out = _layer((CW, CH))
    out.alpha_composite(b)
    # head: its own drawing for (body + head), scaled to this view's head size
    name, hflip, ht = head_slot(t + head)
    # a back-facing body with a front-facing head is not a turn a neck makes:
    # the head control is clamped to +-100 deg of the body
    hd = dress_head(name, look=(-look[0] if hflip else look[0], look[1]), blink=blink,
                    eyes=eyes, mouth=mouth)
    if hflip:
        hd = hd.transpose(Image.FLIP_LEFT_RIGHT)
    k = hh / hd.height
    hd = hd.resize((max(1, round(hd.width * k)), max(1, round(hh))), Image.LANCZOS)
    hres = ht - round(ht / 45.0) * 45.0                       # degrees past the drawing
    hsx = 1.0 - 0.08 * min(1.0, abs(hres) / 22.5)
    if hsx != 1.0:
        hd = hd.resize((max(1, round(hd.width * hsx)), hd.height), Image.LANCZOS)
    # profile skull sits forward of the neck; keep the neck under the skull
    faces = (HEADS[name][1] * (-1 if hflip else 1))
    shift = faces * 0.10 * hh if name == "S" else faces * 0.04 * hh if name == "Q" else 0
    hx2 = hx + shift + hres * 0.35
    out.alpha_composite(hd, (round(hx2 - hd.width / 2), round(htop)))
    if info is not None:
        info.update(slot=slot, mirror=mirror, head=name, head_flip=hflip,
                    head_box=(round(hx2 - hd.width / 2), round(htop), hd.width, hd.height))
    return out


def on_ground(fig, size=(1280, 720), feet=(640, 690), h=600, bg=(64, 62, 72)):
    """Figure on a plain studio floor with a contact shadow (turn tests)."""
    W, H = size
    im = Image.new("RGBA", size, bg + (255,))
    d = ImageDraw.Draw(im)
    for y in range(H // 2, H):
        t = (y - H / 2) / (H / 2)
        d.line([(0, y), (W, y)], fill=tuple(int(c * (0.85 + 0.25 * t)) for c in bg) + (255,))
    k = h / float(FEET - TOP)
    f = fig.resize((round(CW * k), round(CH * k)), Image.LANCZOS)
    sh = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((feet[0] - 120, feet[1] - 14, feet[0] + 120, feet[1] + 14), fill=(0, 0, 0, 90))
    im.alpha_composite(sh)
    im.alpha_composite(f, (round(feet[0] - AXIS * k), round(feet[1] - FEET * k)))
    return im


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/turn"
    os.makedirs(out, exist_ok=True)
    for a in (0, 45, 90, 135, 180, -135, -90, -45):
        info = {}
        im = render(a, info=info)
        on_ground(im).convert("RGB").save(os.path.join(out, "angle_%+04d.png" % a))
        print(a, json.dumps(info))
