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
HEADS = {
    "F": (os.path.join(SL, "Head_Front.png"), 0),
    "Q": (os.path.join(HERE, "parts", "head_Q.png"), +1),      # his 3/4-front sheet
    "S": (os.path.join(SIDE, "side_head_profile.png"), +1),
    "BQ": (os.path.join(HERE, "parts", "head_BQ.png"), +1),    # his 3/4-back sheet
    "B": (os.path.join(BACK, "back_cowl_head.png"), 0),
}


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
    elif a < 157.5:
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
    keep = pl.LIMB["leg_R"]
    pl.LIMB["leg_R"] = _mirrored_leg()
    pl._limbs.pop("leg_R", None)
    try:
        body = pl.figure(pose)
    finally:
        pl.LIMB["leg_R"] = keep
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


def view_sheet(name):
    """Whole-figure angle drawing from his model sheet (head cut off; the head
    is its own control). axis = midway between the boots."""
    _, bp = sheet_parts(name)
    body = load(bp)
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
    return {"body": body, "head": (hbb[0] + hcx, float(cut)), "axis": axis}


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


def view_back():
    c = _layer((1400, 1700))
    for fn, (cx, cy) in BACK_PLANES:
        if "forearm_gauntlet_hand" in fn:
            im = _back_forearm(fn)
            im = im.resize((round(im.width * 1.2), round(im.height * 1.2)), Image.LANCZOS)
            c.alpha_composite(im, (round(cx - (im.width - 48) / 2 - 24), round(cy - (im.height - 48) / 2)))
            continue
        im = load(os.path.join(BACK, fn), 1.2)
        if fn == "back_cape_full_SECONDARY.png":
            im = im.resize((round(im.width * BACK_CAPE_W), im.height), Image.LANCZOS)
        c.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
    hd = load(HEADS["B"][0], 1.2)
    return {"body": c, "head": (700.0, 288 + hd.height / 2.0), "axis": 700.0}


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


def _neck_x(tmp, anchor_x, head_name, band=(-0.10, 0.06)):
    """Sensor: the neck. Hang this angle's own head drawing where render()
    would, then take the centre of the purple cowl neck in a thin band of
    rows around the collar (NECK). Measured on the picture, so it works the
    same for the front rig, his model sheets and the side/back packs."""
    hd = dress_head(head_name, eyes="white")
    k = HH / float(hd.height)
    hd = hd.resize((max(1, round(hd.width * k)), round(HH)), Image.LANCZOS)
    f = HEADS[head_name][1]
    shift = f * 0.10 * HH if head_name == "S" else f * 0.04 * HH if head_name == "Q" else 0.0
    probe = tmp.copy()
    probe.alpha_composite(hd, (round(anchor_x + shift - hd.width / 2), round(NECK - HH)))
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


def view(slot):
    """Normalised body + head anchor for a positive slot angle."""
    if slot in _views:
        return _views[slot]
    if slot == 0:
        v = _normalise(view_front(), SLOT_HEAD[0])
    elif slot == 45:
        v = _normalise(view_sheet("Q"), SLOT_HEAD[45])
    elif slot == 90:
        v = _normalise(view_side(), SLOT_HEAD[90])
    elif slot == 180:
        v = _normalise(view_back(), SLOT_HEAD[180])
    elif slot == 135:
        v = _normalise(view_sheet("BQ"), SLOT_HEAD[135])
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
