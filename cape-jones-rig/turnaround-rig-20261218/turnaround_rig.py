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
  3/4 back (135) set A: the back sheet's pieces turned as a rig (round 4);
                set B: his 3/4-back model sheet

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


# ------------------------------------------------------------ his model sheets
# True hand-drawn full-figure model sheets (same family as the back sheet the
# back pack was cut from, back-art-back-rig-view-field-20261101/REPORT): the
# 3/4-front and the 3/4-back. Each is cut ONCE at the chin / skull line into a
# head drawing and a body drawing (parts/). Both sheets face screen LEFT, so
# both are mirrored to this rig's convention (+ angles turn to screen right).
MODEL = os.path.join(REPO, "cape-jones-rig", "sliced-clean-20261031", "B-model")
PARTS = os.path.join(HERE, "parts")
SHEET_CUTS = {  # name: (sheet folder, cut row on the sheet = neck join)
    "Q": ("model-sheet-3quarter-front-set2", 142),
    "BQ": ("model-sheet-3quarter-back-set2", 112),
}


def sheet_parts(name):
    """parts/head_<name>.png + parts/body_<name>.png from his model sheet."""
    hp, bp = os.path.join(PARTS, "head_%s.png" % name), os.path.join(PARTS, "body_%s.png" % name)
    if os.path.exists(hp) and os.path.exists(bp):
        return hp, bp
    folder, cut = SHEET_CUTS[name]
    im = load(os.path.join(MODEL, folder, "Row1_1.png"), flip=True)
    a = np.array(im)
    head = a.copy()
    head[cut:] = 0
    body = a.copy()
    body[:cut - 6] = 0            # 6 px overlap under the head drawing
    os.makedirs(PARTS, exist_ok=True)
    hb = Image.fromarray(head)
    hb.crop(hb.getchannel("A").getbbox()).save(hp)
    Image.fromarray(body).save(bp)
    return hp, bp


# ------------------------------------------------------------ head drawings
# name -> (file, faces) ; faces = +1 means the face points to screen right
# Two rig sets, both kept and both held to every gate (Marq 2026-12-18:
# "it's okay for us to have these multiple different rig pieces ... You need
# to perfect them both"):
#   A = round 1 pieces: his 3/4 rig pieces (search-system-3quarter-rig) +
#       front rig + side/back packs. The look and suit white he liked, and the
#       head turn he approved as perfect (its gate compares to round 1).
#   B = round 2 pieces: his hand-drawn model sheets for the 3/4 front and
#       3/4 back, cut once at the neck into parts/.
HEADS_A = {
    "F": (os.path.join(SL, "Head_Front.png"), 0),
    "Q": (os.path.join(Q, "piece-01-559x241.png"), -1),
    "S": (os.path.join(SIDE, "side_head_profile.png"), +1),
    "B": (os.path.join(BACK, "back_cowl_head.png"), 0),
}
HEADS_B = {
    "F": (os.path.join(SL, "Head_Front.png"), 0),
    "Q": (os.path.join(HERE, "parts", "head_Q_wrap.png"), +1),   # his 3/4-front sheet, cape cut off, far cowl wrapped under the jaw (make_head_q_wrap.py)
    "S": (os.path.join(SIDE, "side_head_profile.png"), +1),
    "BQ": (os.path.join(HERE, "parts", "head_BQ.png"), +1),    # his 3/4-back sheet
    "B": (os.path.join(BACK, "back_cowl_head.png"), 0),
}
RIG_SET = "A"
HEADS = dict(HEADS_A)


def use_set(name):
    """Switch the rig to piece set A or B (every view and head follows)."""
    global RIG_SET
    RIG_SET = name
    HEADS.clear()
    HEADS.update(HEADS_A if name == "A" else HEADS_B)


for _n in SHEET_CUTS:
    sheet_parts(_n)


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
    elif a < 157.5 and "BQ" in HEADS:
        name = "BQ"
    else:
        name = "B"
    faces = HEADS[name][1]
    flip = faces != 0 and (t < 0) == (faces > 0)
    return name, flip, t


_eyes = {}


def eye_set(name):
    """Eye whites found in the head drawing itself (no hand placement):
    near-white blobs enclosed by the cowl, in the upper half of the head."""
    key = HEADS[name][0]
    if key in _eyes:
        return _eyes[key]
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
    _eyes[key] = eyes
    return eyes


# ------------------------------------------------------------ turned mouths
# Round 4: the front rig's drawn mouth set (render_clean_rig_cut.mouth_shape:
# closed, halfsmile, A, E, O, TH, in the head's own ink line, no lips piece
# pasted on) on the turned heads. Each head's painted mouth is found in the
# drawing (the widest dark line across the lower face, inside the skin), so
# nothing is placed by hand. The shape is turned with the same cylinder warp
# as the body (x' = v * (A + B * v), v = +1 at the corner on the cheek side):
# at 3/4 the corner nearer the cheek stays wide and the far corner tucks in
# toward the front of the face; in profile the far half folds onto the lip
# line and only the near half shows, clipped to the face outline.
MOUTH_TURN = {"Q": (0.75, 0.25), "S": (0.5, 0.5)}
FRONT_SKIN_H = 65.0          # Head_Front.png skin height (rows 96..161)
_mouths = {}


def mouth_spot(name):
    """Sensor: (x0, x1, y, skin_h, face mask) of the head drawing's painted
    mouth, or None. The front head reads 39..77 at y 120.2, the rig's own
    MOUTH_C (58, 121) and width."""
    key = HEADS[name][0]
    if key in _mouths:
        return _mouths[key]
    a = np.array(load(key)).astype(int)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    skin = (al > 200) & (r > 170) & (r > g + 25) & (g > b + 15)
    out = None
    if skin.sum() > 200:
        ys = np.nonzero(skin)[0]
        sy0, sy1 = ys.min(), ys.max()
        hull = ndimage.binary_fill_holes(ndimage.binary_closing(skin, iterations=4))
        dark = (a[..., :3].max(2) < 140) & (al > 200) & hull & ~skin
        lab, n = ndimage.label(dark)
        best = None
        for i in range(1, n + 1):
            yy, xx = np.nonzero(lab == i)
            w, h = np.ptp(xx) + 1, np.ptp(yy) + 1
            cy = yy.mean()
            if w < 6 or w < 1.5 * h or not (sy0 + 0.35 * (sy1 - sy0) < cy < sy0 + 0.85 * (sy1 - sy0)):
                continue
            if best is None or w > best[1] - best[0] + 1:
                best = (xx.min(), xx.max(), float(cy))
        if best:
            out = best + (float(sy1 - sy0), hull)
    _mouths[key] = out
    return out


def draw_mouth_turned(im, name, mouth):
    """pl.mouth_shape drawn on a turned head (Q or S), in its native px."""
    spot = mouth_spot(name)
    if mouth in (None, "rest") or spot is None or name not in MOUTH_TURN:
        return im
    x0, x1, my, skin_h, hull = spot
    faces = HEADS[name][1] or 1
    A_, B_ = MOUTH_TURN[name]
    sc = skin_h / FRONT_SKIN_H
    a = np.array(im).copy()
    # 1. cover the painted mouth with the face's own skin (column blend
    #    between the rows just above and below it), inside the face only
    py0, py1 = int(my - 8 * sc), int(my + 17 * sc)
    face = ndimage.binary_erosion(hull, iterations=2)
    patched = np.zeros(face.shape, bool)
    for x in range(max(0, x0 - 3), min(a.shape[1] - 1, x1 + 4)):
        col = np.nonzero(face[:, x])[0]
        if not len(col):
            continue
        y0, y1 = max(py0, col.min() + 1), min(py1, col.max() - 1)
        if y1 <= y0:
            continue
        top, bot = a[y0 - 1, x, :3].astype(float), a[y1 + 1, x, :3].astype(float)
        for y in range(y0, y1 + 1):
            if face[y, x]:
                t = (y - y0) / max(1, y1 - y0)
                a[y, x, :3] = (top * (1 - t) + bot * t).astype(np.uint8)
                patched[y, x] = True
    # soften the column seams of the patch (only inside it, so no ink moves)
    soft = np.stack([ndimage.uniform_filter(a[..., c].astype(float), size=(1, 7)) for c in range(3)], -1)
    a[patched, :3] = soft[patched].astype(np.uint8)
    im = Image.fromarray(a)
    # 2. the shape, turned: v = +1 is the cheek-side corner (away from the
    #    way the head faces); mapped so the turned shape spans the painted one
    poly, lines = pl.mouth_shape(mouth)

    def turn(x):
        v = -faces * x / 18.0
        return -faces * 18.0 * v * (A_ + B_ * v)
    lo, hi = sorted((turn(-18.0), turn(18.0)))
    kx = (x1 - x0 + 1) / (hi - lo)
    SS = pl.MOUTH_SS

    def pts(seq):
        return [((x0 + (turn(x) - lo) * kx) * SS, (my + y * sc) * SS) for x, y in seq]
    ov = Image.new("RGBA", (im.width * SS, im.height * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if poly:
        d.polygon(pts(poly), fill=pl.GUM)
        inner = Image.new("L", ov.size, 0)
        ImageDraw.Draw(inner).polygon(pts(poly), fill=255)
        det = Image.new("RGBA", ov.size, (0, 0, 0, 0))
        dd = ImageDraw.Draw(det)
        ys = [y for _, y in poly]
        ytop, ybot = min(ys), max(ys)
        if mouth in ("A", "E", "TH"):
            dd.polygon(pts([(-20, ytop - 1), (20, ytop - 1), (20, ytop + (ybot - ytop) * (0.4 if mouth != "A" else 0.22)),
                            (-20, ytop + (ybot - ytop) * (0.4 if mouth != "A" else 0.22))]), fill=pl.TEETH)
        if mouth in ("A", "O"):
            q = pts([(-6, ybot - 3.5), (6, ybot + 4)])
            dd.ellipse((min(q[0][0], q[1][0]), q[0][1], max(q[0][0], q[1][0]), q[1][1]), fill=pl.TONGUE)
        if mouth == "TH":
            q = pts([(-4, ytop + 2.5), (4, ybot + 3)])
            dd.ellipse((min(q[0][0], q[1][0]), q[0][1], max(q[0][0], q[1][0]), q[1][1]), fill=pl.TONGUE)
        det.putalpha(Image.fromarray(np.minimum(np.array(det.getchannel("A")), np.array(inner))))
        ov.alpha_composite(det)
    for ln in lines:
        d.line(pts(ln), fill=pl.INK, width=max(2, round(1.8 * sc * SS)), joint="curve")
    ov = ov.resize(im.size, Image.LANCZOS)
    # clipped to the face: in profile nothing crosses the lip outline
    clip = ndimage.binary_dilation(hull, iterations=1)
    oa = np.array(ov)
    oa[~clip, 3] = 0
    im.alpha_composite(Image.fromarray(oa))
    return im


def dress_head(name, look=(0.0, 0.0), blink=0.0, eyes="pupils", mouth=None):
    """The head drawing with its eye controls applied (native px)."""
    im = load(HEADS[name][0])
    if name == "F" and mouth:
        im = pl.draw_mouth(im, mouth, 1.0)
    elif mouth:
        im = draw_mouth_turned(im, name, mouth)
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


FRONT_HIP_DX = 4.0   # front rig hips are centred at x 542.5, his neck at 546.5:
                     # in this view both hips move 4 px so the stance is under
                     # the neck (legs only, below the head-turn area)


def view_front():
    pose = dict(cape_sweep=0.0, cape_flare=0.0, cape_lift=0.0, upper_L=-6, fore_L=10,
                upper_R=7, fore_R=-9, skip_head=True)
    keep, keep_hip = pl.LIMB["leg_R"], dict(pl.HIP)
    pl.LIMB["leg_R"] = _mirrored_leg()
    pl.HIP.update({k: (x + FRONT_HIP_DX, y) for k, (x, y) in keep_hip.items()})
    pl._limbs.pop("leg_R", None)
    try:
        body = pl.figure(pose)
    finally:
        pl.LIMB["leg_R"] = keep
        pl.HIP.clear()
        pl.HIP.update(keep_hip)
        pl._limbs.pop("leg_R", None)
    hh = 172 * pl.S
    return {"body": body, "head": (550.0, 250.0 + hh), "axis": 550.0}


def _mirrored_leg():
    """His sliced Leg_Back.png stops at the edge of its own canvas, so the
    right boot's toe comes out cut off flat in the front view. For this view
    only, the right leg is his left leg drawing (Leg_Front) flipped, the
    standard cutout way to draw a symmetric idle stance from one drawing.
    No source file is touched; the flipped copy lives in parts/."""
    src = os.path.join(SL, "Leg_Front.png")
    out = os.path.join(PARTS, "Leg_Front_flipped.png")
    im = Image.open(src).convert("RGBA")
    if not os.path.exists(out):
        im.transpose(Image.FLIP_LEFT_RIGHT).save(out)
    w = im.width - 1
    (ax, ay), (bx, by, br) = pl.LIMB["leg_L"][1], pl.LIMB["leg_L"][2]
    return (out[:-4], (w - ax, ay), (w - bx, by, br), None)


# Round 4: his 3/4-back sheet draws the body turned the other way from the
# head (looking back over his shoulder: cape swung to one side, near arm on
# the other). In the turn the head is its own control, so the body must face
# the turn: past the side view (facing screen right) his back comes round to
# face screen left, cape over to the left, near arm on the right. The sheet
# body is used unmirrored for that; the head keeps facing the turn.
SHEET_BODY_FLIP = {"BQ"}


def view_sheet(name):
    """Whole-figure angle drawing from his model sheet (head cut off; the head
    is its own control). axis = midway between the boots."""
    _, bp = sheet_parts(name)
    body = load(bp)
    flip = name in SHEET_BODY_FLIP
    if flip:
        body = body.transpose(Image.FLIP_LEFT_RIGHT)
    # axis = between the boots: light (suit/boot) pixels in the bottom 6%
    arr = np.array(body).astype(int)
    bb = body.getchannel("A").getbbox()
    h = bb[3] - bb[1]
    band = arr[bb[3] - int(0.06 * h): bb[3]]
    light = (band[..., :3].min(axis=2) > 150) & (band[..., 3] > 40)
    xs = np.nonzero(light.any(axis=0))[0]
    axis = (xs.min() + xs.max()) / 2.0
    hd = load(HEADS[name][0])
    hcx = np.nonzero(np.array(hd)[..., 3].any(axis=0))[0].mean()
    folder, cut = SHEET_CUTS[name]
    full = load(os.path.join(MODEL, folder, "Row1_1.png"), flip=True)
    hbb = Image.fromarray(np.where(np.arange(full.height)[:, None, None] < cut, np.array(full), 0).astype(np.uint8)).getchannel("A").getbbox()
    hx = hbb[0] + hcx
    if flip:
        # the neck sits where the unmirrored sheet had it
        hx = body.width - 1 - hx
    return {"body": body, "head": (hx, float(cut)), "axis": axis}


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


def _belt_34(width):
    """Round 4: set A's 3/4 belt is the approved front rig's own standing belt
    (sliced/Belt_Overlay), turned 45 degrees by a cylinder warp: the buckle
    moves toward the side he faces and that side is foreshortened, the far
    side keeps its width. Replaces piece-12, the belt + briefs drawn for a
    SITTING pose (its waistband dipped like a diaper on a standing figure).
    The sheet faces screen LEFT here, so the near/facing side is the left."""
    b = load(os.path.join(SL, "Belt_Overlay.png"))
    a = np.array(b).astype(np.float32)
    h, w = a.shape[:2]
    A_, B_ = 0.80, 0.20                     # x' = u * (A_ + B_ * u), u in -1..1
    span = A_ + B_ + (A_ - B_)              # out width in half-widths (1.6)
    hw = width / span
    out_w = int(round(width)) + 2
    xo = np.arange(out_w, dtype=np.float32) - (A_ - B_) * hw   # x' relative to the buckle
    v = xo / hw
    u = (-A_ + np.sqrt(np.maximum(A_ * A_ + 4 * B_ * v, 0))) / (2 * B_)
    src = (u + 1) / 2 * (w - 1)
    x0 = np.clip(np.floor(src).astype(int), 0, w - 2)
    f = (src - x0)[None, :, None]
    o = a[:, x0] * (1 - f) + a[:, x0 + 1] * f
    o[:, (u < -1) | (u > 1)] = 0
    im = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
    k = width / float(w)                    # keep the band's height in scale
    return im.resize((out_w, max(1, round(h * k * 1.05))), Image.LANCZOS)


Q_CAPE = (400, 330, 1.15)    # set A 3/4 cape: hangs behind the shoulders (round 1: 470, 305, 1.25 stuck out like a panel)


def view_quarter(cape=None):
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
    cx_, cy_, cs_ = cape or Q_CAPE
    cape = piece("piece-13-743x723.png", cs_)
    torso = piece("piece-03-500x406.png", 1.65)
    belt12 = piece("piece-12-498x677.png", 1.55)   # layout only (hips), not drawn
    tx, ty = at(360, 290)
    bx_, by_ = at(360, 640)
    # cape behind everything
    c.alpha_composite(cape, at(cx_, cy_))
    # legs: far (screen-left) then near (screen-right), hips under the belt
    hip_y = by_ + belt12.height * 0.72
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
    c.alpha_composite(torso, (tx, ty))
    # standing belt over the waist, sat on the briefs as on the front rig
    # (its bottom edge overlaps the pelvis top), as wide as the torso at
    # the waist plus the band's own thickness
    ta = np.array(torso)[..., 3] > 40
    pel_top = round(hip_y - 62)
    rows = [y for y in range(torso.height) if ta[y].any()]
    wy = min(max(rows), max(0, pel_top - 40 - ty))
    wxs = np.nonzero(ta[wy])[0]
    ww = wxs.max() - wxs.min()
    belt = _belt_34(ww * 1.08)
    c.alpha_composite(belt, (round(tx + wxs.min() - ww * 0.04), pel_top + 26 - belt.height))
    c.alpha_composite(arms["R"]["lower"])
    c.alpha_composite(arms["R"]["hand"])
    hd = piece("piece-01-559x241.png", 1.65)
    hx, hy = at(445, 95)
    c = c.transpose(Image.FLIP_LEFT_RIGHT)
    return {"body": c, "head": (CW - (hx + hd.width / 2.0), hy + hd.height), "axis": CW - (tx + torso.width * 0.53),
            "belt": "Belt_Overlay"}


# side cape (round 3): the long cape hangs straight from the shoulder blade to
# the calf behind the back, the drape bunched over the shoulder and the back
# of the neck. Round 2 had the drape flying back off the neck like a scarf.
# Round 4: the shoulder drape piece is left off; behind the neck it read as
# cloth bunched at the neck (coordinator's look at round 3). The long cape
# alone hangs from behind the shoulder blade.
SIDE_CAPE = (1.3, (430, 365), -1, None, None, 0)   # long: scale, xy, rot; drape: scale, xy, rot (None = off)


def view_side(cape=None):
    """Profile facing screen right: side-rig-fixed idle layout of record."""
    c = _layer((1400, 1700))
    ls, lxy, lr, ds, dxy, dr = cape or SIDE_CAPE

    def put(name, s, xy, rot=None):
        im = load(os.path.join(SIDE, name), s)
        if rot:
            im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
        c.alpha_composite(im, xy)
    put("side_cape_long.png", ls, lxy, lr)
    if ds:
        put("side_cape_drape.png", ds, dxy, dr)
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


# Back view, back sheet pieces at scale 1.2 on 1400x1700. From behind the
# cape is the TOP layer over the back; the arms hang at the outer edge of the
# torso (shoulders at the torso's edges), so they show at his sides with the
# cape over their inner edge. (Round 1 had the upper arms set inside the
# torso and drawn over the cape: arms folded behind his back.)
BACK_PLANES = [  # (file, centre)
    ("back_thigh_left.png", (655, 1085)), ("back_thigh_right.png", (745, 1085)),
    ("back_shin_boot_left.png", (636, 1360)), ("back_shin_boot_right.png", (763, 1360)),
    ("back_belt_pelvis.png", (700, 883)), ("back_torso.png", (700, 659)),
    ("back_upper_arm_left.png", (494, 636)), ("back_upper_arm_right.png", (906, 636)),
    ("back_forearm_gauntlet_hand_left.png", (470, 912)),
    ("back_forearm_gauntlet_hand_right.png", (930, 912)),
    ("back_cape_full_SECONDARY.png", (700, 960)),       # cape over back + inner arm
    ("back_cape_drape_top.png", (700, 560)), ("back_cowl_neck.png", (700, 437)),
]
BACK_CAPE_W = 0.82   # cape width on the back view so the arms show at his sides


WRIST_CUT = 156      # back sheet's gauntlet pieces: narrowest row = wrist


def _back_forearm(fn):
    """Back-sheet forearm with the open palm cut off at the wrist and the
    front rig's back-of-fist glove (sliced/Hand_2_FistBack) hung under it:
    from behind, a relaxed idle hand shows its back, not a palm."""
    fa = load(os.path.join(BACK, fn))
    a = np.array(fa)
    a[WRIST_CUT:, :, 3] = 0
    arm = Image.fromarray(a)
    rows = np.nonzero(a[WRIST_CUT - 6, :, 3] > 40)[0]
    wx = (rows.min() + rows.max()) / 2.0
    left = "left" in fn
    fist = load(os.path.join(SL, "Hand_2_FistBack.png"), 74.0 / 94.0, flip=left)
    out = _layer((fa.width + 40, fa.height + 40))
    out.alpha_composite(fist, (round(20 + wx - fist.width / 2), WRIST_CUT - 14))
    out.alpha_composite(arm, (20, 0))
    return out


def view_back(arm_in=0.0, leg_out=0.0, cape_w=None):
    """arm_in / leg_out: proportion actuators (px on this 1400x1700 layout),
    solved in view(180) so the back matches the front's arm span and stance."""
    c = _layer((1400, 1700))
    for fn, (cx, cy) in BACK_PLANES:
        side = -1 if "left" in fn else 1 if "right" in fn else 0
        if "arm" in fn or "forearm" in fn:
            cx = cx - side * arm_in
        elif "thigh" in fn or "shin" in fn:
            cx = cx + side * leg_out
        if "forearm_gauntlet_hand" in fn:
            im = _back_forearm(fn)
            im = im.resize((round(im.width * 1.2), round(im.height * 1.2)), Image.LANCZOS)
            c.alpha_composite(im, (round(cx - (im.width - 48) / 2 - 24), round(cy - (im.height - 48) / 2)))
            continue
        im = load(os.path.join(BACK, fn), 1.2)
        if fn == "back_cape_full_SECONDARY.png":
            im = im.resize((round(im.width * (cape_w or BACK_CAPE_W)), im.height), Image.LANCZOS)
        c.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
    hd = load(HEADS["B"][0], 1.2)
    return {"body": c, "head": (700.0, 288 + hd.height / 2.0), "axis": 700.0}


# 3/4 back (135) for set A, built from the back sheet's own pieces as a rig
# turn instead of the round 1-3 squeeze of the whole back view. Turned 45
# degrees past the side view, his back faces the viewer and screen left, so
# the side that was nearest in the side view (screen right) is the near side:
# the back's flat planes (torso, belt, cape, cowl) are foreshortened by a
# cylinder warp, x' = u * (QB_A + QB_B * u) of the half-width R (near side
# kept wide, far side squeezed, the spine moves toward screen left), and the
# limbs ride the warp at their own centres: the far arm tucks behind the
# torso, the near arm hangs clear at his side with the cape over its inner
# edge.
QB_A, QB_B, QB_R = 0.75, 0.20, 217.0
QB_TUCK = 46.0     # the far arm sits this much further in, behind the torso's far edge


def _qb_x(x, cx=700.0):
    u = (x - cx) / QB_R
    return cx + QB_R * u * (QB_A + QB_B * u)


def _qb_warp(im, ox, cx=700.0):
    """Horizontally warp a layer placed at x offset ox on the 1400 canvas."""
    a = np.array(im).astype(np.float32)
    w = a.shape[1]
    xs_out = np.arange(1400, dtype=np.float32)
    # invert x' = cx + R*u*(A + B*u)
    v = (xs_out - cx) / QB_R
    disc = np.maximum(QB_A * QB_A + 4 * QB_B * v, 0)
    u = (-QB_A + np.sqrt(disc)) / (2 * QB_B)
    src = cx + u * QB_R - ox
    x0 = np.floor(src).astype(int)
    f = (src - x0)[None, :, None]
    ok = (x0 >= 0) & (x0 + 1 < w)
    x0c = np.clip(x0, 0, w - 2)
    out = a[:, x0c] * (1 - f) + a[:, x0c + 1] * f
    out[:, ~ok] = 0
    # premultiplied-free: alpha already interpolated with colour (pieces have
    # clean edges, line art is dark on light so no fringing shows)
    lay = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    full = _layer((1400, im.height))
    full.alpha_composite(lay)
    return full


def view_back_quarter(arm_in=0.0, leg_out=0.0, cape_w=None):
    c = _layer((1400, 1700))
    order = ["back_upper_arm_left.png", "back_forearm_gauntlet_hand_left.png",
             "back_thigh_left.png", "back_shin_boot_left.png",
             "back_thigh_right.png", "back_shin_boot_right.png",
             "back_belt_pelvis.png", "back_torso.png",
             "back_upper_arm_right.png", "back_forearm_gauntlet_hand_right.png",
             "back_cape_full_SECONDARY.png", "back_cape_drape_top.png", "back_cowl_neck.png"]
    pos = dict(BACK_PLANES)
    for fn in order:
        cx, cy = pos[fn]
        side = -1 if "left" in fn else 1 if "right" in fn else 0
        limb = side != 0
        if "arm" in fn or "forearm" in fn:
            cx = cx - side * arm_in
        elif "thigh" in fn or "shin" in fn:
            cx = cx + side * leg_out
        if "forearm_gauntlet_hand" in fn:
            im = _back_forearm(fn)
            im = im.resize((round(im.width * 1.2), round(im.height * 1.2)), Image.LANCZOS)
            tx = _qb_x(cx) + (QB_TUCK if side < 0 else 0)
            c.alpha_composite(im, (round(tx - (im.width - 48) / 2 - 24), round(cy - (im.height - 48) / 2)))
            continue
        im = load(os.path.join(BACK, fn), 1.2)
        if fn == "back_cape_full_SECONDARY.png":
            im = im.resize((round(im.width * (cape_w or BACK_CAPE_W)), im.height), Image.LANCZOS)
        if limb:
            tx = _qb_x(cx) + (QB_TUCK if side < 0 and "arm" in fn else 0)
            c.alpha_composite(im, (round(tx - im.width / 2), round(cy - im.height / 2)))
        else:
            ox = round(cx - im.width / 2)
            lay = _layer((im.width, 1700))
            lay.alpha_composite(im, (0, round(cy - im.height / 2)))
            c.alpha_composite(_qb_warp(lay, ox))
    hd = load(HEADS["B"][0], 1.2)
    return {"body": c, "head": (_qb_x(700.0), 288 + hd.height / 2.0), "axis": _qb_x(700.0)}


def _feet_centre(img, frac=0.12, contact=14):
    """Sensor: the stance centre, i.e. the midpoint between where the two
    boots touch the ground. Boots = the two biggest light (suit/boot) blobs
    in the bottom `frac` of the figure; each boot's contact point = centre of
    its lowest `contact` rows. In a 3/4 view the far boot sits higher on the
    page, so a plain bottom band would only see the near boot (that put the
    3/4 neck over one foot). Side view: the boots overlap = one blob."""
    a = np.array(img).astype(int)
    bb = img.getchannel("A").getbbox()
    h = bb[3] - bb[1]
    y0 = bb[3] - max(8, int(frac * h))
    band = a[y0: bb[3]]
    light = (band[..., :3].min(axis=2) > 150) & (band[..., 3] > 40)
    lab, n = ndimage.label(ndimage.binary_closing(light, iterations=2))
    if not n:
        xs = np.nonzero(band[..., 3].any(axis=0))[0]
        return (xs.min() + xs.max()) / 2.0
    sizes = ndimage.sum(light, lab, range(1, n + 1))
    blobs = [k + 1 for k in range(n) if sizes[k] >= 0.15 * sizes.max()]
    # one boot can come out as several blobs (split by its own ink lines):
    # blobs whose x ranges overlap are the same boot
    feet = []
    for k in sorted(blobs, key=lambda k: np.nonzero(lab == k)[1].min()):
        xs = np.nonzero(lab == k)[1]
        if feet and xs.min() <= feet[-1][1] + 4:
            feet[-1] = (feet[-1][0], max(feet[-1][1], xs.max()), feet[-1][2] + [k])
        else:
            feet.append((xs.min(), xs.max(), [k]))
    feet = sorted(feet, key=lambda f: -sum(sizes[k - 1] for k in f[2]))[:2]
    pts = []
    for _, _, ks in feet:
        ys, xs = np.nonzero(np.isin(lab, ks))
        low = ys >= ys.max() - contact
        pts.append((xs[low].min() + xs[low].max()) / 2.0)
    return float(np.mean(pts))


def _purple(a):
    """Cowl purple (his canon cowl colour family), any shade."""
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (a[..., 3] > 128) & (b > g + 35) & (r > g + 15)


SLOT_OF_HEAD = {"F": 0.0, "Q": 45.0, "S": 90.0, "BQ": 135.0, "B": 180.0}


def _neck_x(tmp, anchor_x, head_name, band=(-0.10, 0.06)):
    """Sensor: the neck. Hang this angle's own head drawing where render()
    would, then take the centre of the purple cowl neck in a thin band of
    rows around the collar (NECK). Measured on the picture, so it works the
    same for the front rig, his model sheets and the side/back packs."""
    probe = tmp.copy()
    hd, left, top = place_head(head_name, SLOT_OF_HEAD[head_name], anchor_x, NECK - HH, eyes="white")
    probe.alpha_composite(hd, (left, top))
    a = np.array(probe)
    y0, y1 = round(NECK + band[0] * HH), round(NECK + band[1] * HH)
    pur = _purple(a[y0:y1])
    lab, n = ndimage.label(pur)
    if not n:
        return anchor_x
    sizes = ndimage.sum(pur, lab, range(1, n + 1))
    ys, xs = np.nonzero(lab == int(np.argmax(sizes)) + 1)   # the neck = biggest purple blob there
    return float(xs.mean())


BALANCE_TOL_DEG = 0.25    # after the solve: neck over the stance to within this


def _normalise(v, head_name):
    """Auto-registration solve for one angle drawing (no hand placement).
    Sensors: the neck (where this angle's own head drawing meets the collar,
    see head_neck_offset), the ground line (lowest figure pixel) and the
    stance centre (midpoint of the two boots' ground contacts).
    Actuators, applied in order:
      1. scale  - head socket -> NECK, ground -> FEET, so every angle is the
                  same height and the head is always drawn at HH;
      2. balance - a skew about the ground line (feet stay flat) that puts
                  the neck straight over the stance, so no angle leans or
                  looks like he is falling over (his hand-drawn model-sheet
                  angles are already balanced, so their skew comes out ~0);
      3. register - the neck/stance plumb line -> the turn axis AXIS, so the
                  figure never drifts off centre as he turns.
    The solve is kept in v["solve"] and checked by check_turnaround.py."""
    body = v["body"]
    hx, hb = v["head"]
    bb = body.getchannel("A").getbbox()
    k = (FEET - NECK) / float(bb[3] - hb)
    nb = body.resize((round(body.width * k), round(body.height * k)), Image.LANCZOS)
    dy = FEET - bb[3] * k
    tmp = _layer((CW + 800, CH))
    tmp.paste(nb, (400, round(dy)), nb)
    neck_x = _neck_x(tmp, hx * k + 400, head_name)
    off = neck_x - (hx * k + 400)          # neck vs the point the head hangs on
    feet_x = _feet_centre(tmp)
    lean = (neck_x - feet_x) / float(FEET - NECK)          # x per px of height
    # out_x = in_x - lean*(FEET - y) + (AXIS - feet_x): neck and stance both land on AXIS
    out = tmp.transform((CW, CH), Image.AFFINE, (1, -lean, lean * FEET - AXIS + feet_x, 0, 1, 0),
                        resample=Image.BICUBIC)
    return {"body": out, "head": (AXIS - off, NECK),
            "solve": {"scale": k, "lean_px": neck_x - feet_x,
                      "lean_deg": float(np.degrees(np.arctan(lean))), "neck_offset": off}}


SLOT_HEAD = {0: "F", 45: "Q", 90: "S", 135: "BQ", 180: "B"}
_views = {}

ARM_BAND = (120, 330)     # rows below NECK: shoulders to wrists
LEG_BAND = (-110, -60)    # rows above FEET: the shins
PROP_TOL = 0.05           # back vs front arm span / stance may differ by 5%


def _span(img, band, ref):
    """Sensor: widest extent of the suit (white) in a band of rows."""
    a = np.array(img)
    white = (a[..., :3].min(axis=2) > 150) & (a[..., 3] > 200)
    best = 0
    for y in range(int(ref + band[0]), int(ref + band[1])):
        xs = np.nonzero(white[y])[0]
        if len(xs):
            best = max(best, int(xs.max() - xs.min()))
    return best


def shoulder_line(body, span):
    """Sensor: first row (from the neck down) where the suit is at least 60%
    of the arm span wide = the top of the shoulders."""
    a = np.array(body)
    white = (a[..., :3].min(axis=2) > 150) & (a[..., 3] > 200)
    for y in range(int(NECK) - 120, int(FEET)):
        xs = np.nonzero(white[y])[0]
        if len(xs) and xs.max() - xs.min() >= 0.6 * span:
            return y
    return None


def proportions(body):
    p = {"arm_span": _span(body, ARM_BAND, NECK), "stance": _span(body, LEG_BAND, FEET)}
    p["shoulder"] = shoulder_line(body, p["arm_span"])
    return p


ARM_SHOW = 50    # px of arm (suit) to show outside each cape edge, back view


def arm_outside(body):
    """Sensor: px of suit outside the left / right cape edge at 35% and 45%
    of neck-to-feet height (upper arm and forearm) on a back view, the
    smaller of the two rows. (At 25% the hood drape over the shoulders is
    the widest dark shape, so that row measures the drape, not the cape.)"""
    a = np.array(body).astype(int)
    dark = (a[..., :3].max(axis=2) < 70) & (a[..., 3] > 200)
    light = (a[..., :3].min(axis=2) > 150) & (a[..., 3] > 200)
    cape = ndimage.binary_opening(dark, iterations=4)
    lab, n = ndimage.label(cape)
    if not n:
        return 0, 0
    sz = ndimage.sum(cape, lab, range(1, n + 1))
    cape = lab == (int(np.argmax(sz)) + 1)
    out = []
    for fr in (0.35, 0.45):
        y = int(NECK + fr * (FEET - NECK))
        cx = np.nonzero(cape[y])[0]
        lx = np.nonzero(light[y])[0]
        out.append(((lx < cx.min() - 2).sum(), (lx > cx.max() + 2).sum()))
    return min(o[0] for o in out), min(o[1] for o in out)


def _grow_about_feet(body, r):
    """Actuator: uniform scale of a normalised body about (AXIS, FEET)."""
    return body.transform((CW, CH), Image.AFFINE,
                          (1 / r, 0, AXIS - AXIS / r, 0, 1 / r, FEET - FEET / r),
                          resample=Image.BICUBIC)


def _skull_w(name):
    """Sensor: skull width of a head drawing at the head's drawn height HH,
    taken as the median width over 25-55% of its height (the cranium)."""
    im = load(HEADS[name][0])
    al = np.array(im)[..., 3] > 40
    h = al.shape[0]
    ws = [np.ptp(np.nonzero(al[y])[0]) for y in range(int(h * .25), int(h * .55)) if al[y].any()]
    return float(np.median(ws)) * HH / h


def head_scale(name):
    """Actuator: the back head drawing carries a long neck flare, so at HH it
    draws a narrow skull on a thin neck. Scale it (top kept at the front
    head's top) until its skull is the front skull's width."""
    if name == "B":
        return _skull_w("F") / _skull_w("B")
    if name == "BQ" and "BQ" in HEADS:
        # the 3/4-back sheet head is a skull with no neck: at HH it drew 28%
        # wider than the 3/4-front skull. 3/4 back reads like 3/4 front.
        return _skull_w("Q") / _skull_w("BQ")
    return 1.0


# Heads drawn with no neck (cut flat under the skull): the top stays level
# with every other head, the cowl is carried down as a neck (the drawing's
# last clean row repeated, skin recoloured to the cowl) to the neck line +
# dy so it tucks into the body's neck, the cut faded over `fade` px so no
# seam shows, nudged dx toward the way it faces. Round 1 heads are not in
# here (their head turn is locked).
HEAD_FIT = {"BQ": {"dy": 18, "dx": 4, "fade": 14, "row": 4}}


def _fit_head(hd, fit, hh):
    """Carry a neckless head's cowl down as a neck, then fade the cut."""
    a = np.array(hd)
    ext = max(0, int(round(HH + fit["dy"] - hh)))
    row = a[-fit["row"]].copy()
    rgb = row[:, :3].astype(int)
    ink = rgb.max(axis=1) < 80
    purple = (rgb[:, 2] > rgb[:, 1] + 20) & (rgb[:, 0] > rgb[:, 1])
    if purple.any():
        cowl = np.median(rgb[purple], axis=0).astype(np.uint8)
        fix = (row[:, 3] > 0) & ~ink & ~purple
        row[fix, :3] = cowl
    a = np.concatenate([a[:-fit["row"]], np.repeat(row[None], ext + fit["row"], 0)], 0)
    n = fit["fade"]
    for r in range(n):
        a[-n + r, :, 3] = (a[-n + r, :, 3] * (1 - (r + 1) / (n + 1))).astype(np.uint8)
    return Image.fromarray(a)


def _normalise_r1(v):
    """Round 1 registration, kept for the front of record: neck join -> NECK,
    feet -> FEET, the front rig's own axis -> AXIS. The head turn Marq
    approved as perfect was drawn on this; round 2 ran the front through the
    auto solve too, which moved the front 4 px and changed every head-turn
    frame (gate: check_turnaround.py compares to approved/round1-head-turn)."""
    body = v["body"]
    hx, hb = v["head"]
    bb = body.getchannel("A").getbbox()
    k = (FEET - NECK) / float(bb[3] - hb)
    nb = body.resize((round(body.width * k), round(body.height * k)), Image.LANCZOS)
    dx, dy = AXIS - v["axis"] * k, FEET - bb[3] * k
    out = _layer((CW, CH))
    out.paste(nb, (round(dx), round(dy)), nb)
    return {"body": out, "head": (hx * k + dx, hb * k + dy),
            "solve": {"scale": k, "lean_px": 0.0, "lean_deg": 0.0, "neck_offset": 0.0, "r1": True}}


def view(slot):
    """Normalised body + head anchor for a positive slot angle, current set."""
    key = (RIG_SET, slot)
    if key in _views:
        return _views[key]
    if slot == 0:
        # the front of record, registered the round 1 way, then the WHOLE
        # figure (body and head pivot together, so the head turn is round
        # 1's to the pixel) moved by whole pixels until the neck is on AXIS
        v = _normalise_r1(view_front())
        dx = int(round(AXIS - _neck_x(v["body"], v["head"][0], "F")))
        moved = _layer((CW, CH))
        moved.alpha_composite(v["body"], (dx, 0))
        v["body"] = moved
        v["head"] = (v["head"][0] + dx, v["head"][1])
        v["solve"]["shift_px"] = dx
    elif slot == 45:
        src = view_quarter() if RIG_SET == "A" else view_sheet("Q")
        v = _normalise(src, SLOT_HEAD[45])
        v["solve"]["belt"] = src.get("belt", "sheet")
    elif slot == 90:
        v = _normalise(view_side(), SLOT_HEAD[90])
    elif slot == 180:
        # proportion solve: measure the back against the front, move the
        # arms in / legs out until arm span and stance match, re-measure
        # the back drawing's neck is long: its shoulders sat 70 px under the
        # front's, a thin neck on a low, bulky back. Grow it about the feet
        # until the shoulder line matches, then arms in / legs out to span.
        front = proportions(view(0)["body"])
        arm_in = leg_out = 0.0
        r = 1.0
        cape_w = BACK_CAPE_W
        for _ in range(5):
            v = _normalise(view_back(arm_in, leg_out, cape_w), SLOT_HEAD[180])
            if r == 1.0:
                p0 = proportions(v["body"])
                r = (FEET - front["shoulder"]) / float(FEET - p0["shoulder"])
            v["body"] = _grow_about_feet(v["body"], r)
            p = proportions(v["body"])
            k = v["solve"]["scale"] * r
            arm_in += (p["arm_span"] - front["arm_span"]) / 2.0 / k
            leg_out += (front["stance"] - p["stance"]) / 2.0 / k
        # cape width: widest cape that still shows ARM_SHOW px of arm each side
        while cape_w > 0.6 and min(arm_outside(v["body"])) < ARM_SHOW:
            cape_w -= 0.02
            v = _normalise(view_back(arm_in, leg_out, cape_w), SLOT_HEAD[180])
            v["body"] = _grow_about_feet(v["body"], r)
        v["solve"].update(arm_in=arm_in, leg_out=leg_out, grow=r, cape_w=cape_w,
                          arm_outside=arm_outside(v["body"]), proportions=p, front=front)
    elif slot == 135 and RIG_SET == "A":
        # set A has no 3/4-back drawing: the back sheet's pieces turned as a
        # rig (view_back_quarter), with the back view's proportion solve
        b = view(180)["solve"]
        v = _normalise(view_back_quarter(b["arm_in"], b["leg_out"], b["cape_w"]), "B")
        v["body"] = _grow_about_feet(v["body"], b["grow"])
        v["solve"].update(grow=b["grow"], turned="rig")
    elif slot == 135:
        v = _normalise(view_sheet("BQ"), SLOT_HEAD[135])
    _views[key] = v
    return v


def body_slot(angle):
    t = ((angle + 180) % 360) - 180
    a = abs(t)
    slot = min(SLOTS, key=lambda s: abs(s - a))
    return slot, t < 0 and slot not in (0, 180), (a - slot) * (1 if t >= 0 else -1), t


def _cranium_x(img):
    """Landmark: centre of the skull (alpha over 25-55% of the head height)."""
    al = np.array(img)[..., 3] > 40
    h = al.shape[0]
    xs = np.nonzero(al[int(h * .25): int(h * .55)])[1]
    return float(xs.mean())


def _head_geom(heads, name, ht, hx):
    """Round 1 head placement (the head turn Marq approved): the drawing
    scaled to HH, mirrored to face the turn, eased past its drawing angle and
    hung on hx. Returns (flip, scale, stretch, centre x)."""
    path, f = heads[name]
    flip = f != 0 and (ht < 0) == (f > 0)
    hh = HH * head_scale(name)
    hres = ht - round(ht / 45.0) * 45.0                       # degrees past the drawing
    hsx = 1.0 - 0.08 * min(1.0, abs(hres) / 22.5)
    faces = f * (-1 if flip else 1)
    # profile skull sits forward of the neck; keep the neck under the skull
    shift = faces * 0.10 * hh if name == "S" else faces * 0.04 * hh if name == "Q" else 0
    return flip, hh, hsx, hx + shift + hres * 0.35


def place_head(name, ht, hx, htop, look=(0.0, 0.0), blink=0.0, eyes="pupils", mouth=None):
    """The dressed head image and where it goes. Set A = round 1 exactly.
    Set B swaps in its own model-sheet drawing but keeps the round 1 head
    turn: its skull centre is put where set A's skull centre is for the same
    head angle, so the pivot, timing and path of the turn are round 1's."""
    flip, hh, hsx, cx = _head_geom(HEADS, name, ht, hx)
    hd = dress_head(name, look=(-look[0] if flip else look[0], look[1]), blink=blink,
                    eyes=eyes, mouth=mouth)
    if flip:
        hd = hd.transpose(Image.FLIP_LEFT_RIGHT)
    k = hh / hd.height
    hd = hd.resize((max(1, round(hd.width * k)), max(1, round(hh))), Image.LANCZOS)
    if hsx != 1.0:
        hd = hd.resize((max(1, round(hd.width * hsx)), hd.height), Image.LANCZOS)
    left = cx - hd.width / 2
    fit = HEAD_FIT.get(name) if name not in HEADS_A else None
    if fit:
        hd = _fit_head(hd, fit, hh)
        left += fit["dx"] * (-1 if flip else 1) * (1 if HEADS[name][1] >= 0 else -1)
    if name in HEADS_A and HEADS_A[name][0] != HEADS[name][0]:
        fa, ha, sa, ca = _head_geom(HEADS_A, name, ht, hx)
        ra = load(HEADS_A[name][0], flip=fa)
        ka = ha / ra.height
        ra = ra.resize((max(1, round(ra.width * ka * sa)), max(1, round(ha))), Image.LANCZOS)
        a_skull = (ca - ra.width / 2) + _cranium_x(ra)
        left = a_skull - _cranium_x(hd)
    return hd, round(left), round(htop)


def layers(body=0.0, head=0.0, look=(0.0, 0.0), blink=0.0, eyes="pupils", mouth=None,
           info=None):
    """The two layers of a frame: the body drawing on the full canvas, and
    the dressed head drawing with its top-left on the canvas. render() is
    their composite; the Blender and Tahoma2D lanes use them as levels."""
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
    htop = hb - HH
    hx = AXIS + (hx - AXIS) * sx
    if mirror:
        b = b.transpose(Image.FLIP_LEFT_RIGHT)
        hx = CW - hx
    # head: its own drawing for (body + head), scaled to this view's head size
    # a back-facing body with a front-facing head is not a turn a neck makes:
    # the head control is clamped to +-100 deg of the body
    name, hflip, ht = head_slot(t + head)
    hd, left, top = place_head(name, ht, hx, htop, look=look, blink=blink, eyes=eyes, mouth=mouth)
    if info is not None:
        info.update(slot=slot, mirror=mirror, head=name, head_flip=hflip,
                    head_img_flip=_head_geom(HEADS, name, ht, hx)[0],
                    head_box=(left, top, hd.width, hd.height))
    return b, hd, left, top


def render(body=0.0, head=0.0, look=(0.0, 0.0), blink=0.0, eyes="pupils", mouth=None,
           info=None):
    b, hd, left, top = layers(body, head, look, blink, eyes, mouth, info)
    out = _layer((CW, CH))
    out.alpha_composite(b)
    out.alpha_composite(hd, (left, top))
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
