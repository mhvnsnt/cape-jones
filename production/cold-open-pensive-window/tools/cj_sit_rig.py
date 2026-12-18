"""Cape Jones 3/4 SITTING 2D rig, posed with forward kinematics.

Pieces and rest placement come straight from the owner-approved locked sitting rig
(cape-jones-rig/rig-34-locked-default-sitting-20261101/build_locked_v2.py, neck v2 from
cape-jones-rig/rig-34-locked-default-sitting-neck-v2-20261101). Nothing there is edited:
the sitting rig stays read-only (CANON-MASTER-SHOW.md section 5). This file only reads its
pieces and rest numbers and adds joint-parented posing on top.

2D only: every piece is a PNG from cape-jones-rig/. No 3D file is ever loaded here.
"""
import math, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RIG = os.path.join(REPO, "cape-jones-rig")
P34 = f"{RIG}/sitting-rig-34-20261101/pieces"
PV7 = f"{RIG}/cut-limbs-v7c"
PDW = f"{RIG}/rig-34-disassembled-wired-20261101/pieces"

# id, file, resized size, pivot fraction, z (draw order; same order as the locked rig)
DEFS = [
    ("cape", f"{P34}/cape_back.png", (514, 900), (0.5, 0.5), 0),
    ("upperArmL", f"{P34}/upper_arm_L_socket.png", (125, 237), (0.5, 0), 1),
    ("thighR", f"{P34}/thigh_bent_R.png", (218, 299), (0.5, 0), 2),
    ("thighL", f"{P34}/thigh_bent_L.png", (230, 267), (0.5, 0), 3),
    ("forearmL", f"{PDW}/forearm_no_fist_L.png", (145, 275), (0.39, 0.11), 4),
    ("pelvis", f"{P34}/pelvis_belt.png", (218, 181), (0.5, 0.5), 4.1),
    ("kneeL", f"{P34}/knee_ball_spare.png", (74, 94), (0.5, 0.5), 4.2),
    ("elbowCapL", f"{PV7}/Arm_Front_Cap.png", (63, 63), (0.5, 0.5), 5),
    ("shinL", f"{P34}/shin_boot_L.png", (244, 410), (0.5, 0), 6),
    ("shinR", f"{P34}/shin_boot_mid.png", (256, 415), (0.5, 0), 6.1),
    ("kneeR", f"{P34}/knee_ball_spare.png", (74, 94), (0.5, 0.5), 7),
    ("torso", f"{P34}/torso.png", (291, 315), (0.5, 0), 8),
    ("neck", f"{RIG}/sliced/Neck.png", (109, 87), (0.5, 0.5), 8.5),
    ("head", f"{P34}/head_cowl.png", (130, 196), (0.5, 0.5), 9),
    ("upperArmR", f"{P34}/upper_arm_R.png", (112, 256), (0.5, 0), 10),
    ("forearmR", f"{PDW}/forearm_no_fist_R.png", (150, 274), (0.63, 0.11), 11),
    ("elbowCapR", f"{PV7}/Arm_Back_Cap.png", (63, 63), (0.5, 0.5), 12),
    ("handL", f"{P34}/hand_spare_L.png", (117, 170), (0.5, 0.5), 13),
    ("handR", f"{P34}/hand_spare_L.png", (117, 170), (0.5, 0.5), 13.1),
]
SAVED = {
    "cape": (360, 330, 0), "upperArmL": (490, 390, 5), "thighR": (590, 750, 6), "thighL": (400, 710, 2),
    "forearmL": (455, 580, -15), "pelvis": (565, 650, 0), "kneeL": (380, 885, 0), "elbowCapL": (465, 580, 0),
    "shinL": (225, 945, 0), "shinR": (395, 985, -10), "kneeR": (560, 950, 0), "torso": (550, 370, 0),
    "head": (635, 195, 0), "upperArmR": (805, 420, 15), "forearmR": (685, 650, 45), "elbowCapR": (775, 610, 0),
    "handL": (530, 740, -46), "handR": (565, 755, 70), "neck": (645, 329, 0),
}
FLIP = {"handR"}
# FK parents. Legs, pelvis, cape stay where the locked rig put them (sitting rig read-only).
PARENT = {
    "torso": "pelvis", "neck": "torso", "head": "neck",
    "upperArmL": "torso", "upperArmR": "torso",
    "elbowCapL": "upperArmL", "forearmL": "upperArmL",
    "elbowCapR": "upperArmR", "forearmR": "upperArmR",
    "handL": "forearmL", "handR": "forearmR",
}
ORDER = [d[0] for d in sorted(DEFS, key=lambda d: d[4])]


def _rot(deg):
    a = math.radians(deg)
    return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])


def _mat(pivot_world, rot_deg, pivot_local, scale=(1.0, 1.0), flip_w=None):
    """3x3 matrix: piece pixel -> rig canvas. Positive rot = clockwise on screen.
    scale = (sx, sy) in the piece's own axes (sy < 1 = foreshortened toward camera)."""
    R = _rot(rot_deg) @ np.diag(scale)
    M = np.eye(3)
    M[:2, :2] = R
    if flip_w is not None:
        F = np.array([[-1, 0, flip_w], [0, 1, 0], [0, 0, 1]], float)
    else:
        F = np.eye(3)
    T1 = np.array([[1, 0, -pivot_local[0]], [0, 1, -pivot_local[1]], [0, 0, 1]], float)
    T2 = np.array([[1, 0, pivot_world[0]], [0, 1, pivot_world[1]], [0, 0, 1]], float)
    return T2 @ M @ T1 @ F


class SitRig:
    def __init__(self, hand_file=None, hand_size=None):
        self.img = {}
        self.defs = {}
        for pid, src, size, pv, z in DEFS:
            if pid in ("handL", "handR") and hand_file:
                src = hand_file
                size = hand_size or size
            im = Image.open(src).convert("RGBA").resize(size, Image.LANCZOS)
            a = np.array(im).astype(np.float32) / 255.0
            a[..., :3] *= a[..., 3:4]  # premultiplied
            self.img[pid] = a
            self.defs[pid] = (size, pv, z)
        self.rest = {pid: self._rest_mat(pid) for pid in self.defs}
        self.attach = {}
        for c, p in PARENT.items():
            size, pv, _ = self.defs[c]
            cp = self.rest[c] @ np.array([pv[0] * size[0], pv[1] * size[1], 1.0])
            self.attach[c] = np.linalg.inv(self.rest[p]) @ cp

    def _rest_mat(self, pid):
        (w, h), (px, py), _ = self.defs[pid]
        x, y, r = SAVED[pid]
        return _mat((x + px * w, y + py * h), r, (px * w, py * h), flip_w=w if pid in FLIP else None)

    def pose(self, rot=None, shift=None, scale=None):
        """rot: extra degrees per piece (local, accumulates down the chain).
        shift: extra rig-canvas offset applied at a piece (moves it and its children)."""
        rot = rot or {}
        shift = shift or {}
        scale = scale or {}
        out, acc = {}, {}

        def solve(pid):
            if pid in out:
                return out[pid]
            (w, h), (px, py), _ = self.defs[pid]
            x, y, r = SAVED[pid]
            if pid in PARENT:
                par = PARENT[pid]
                Mp = solve(par)
                pw = (Mp @ self.attach[pid])[:2]
                a = acc[par] + rot.get(pid, 0.0)
            else:
                pw = np.array([x + px * w, y + py * h], float)
                a = rot.get(pid, 0.0)
            pw = pw + np.array(shift.get(pid, (0, 0)), float)
            acc[pid] = a
            out[pid] = _mat(pw, r + a, (px * w, py * h), scale=scale.get(pid, (1.0, 1.0)),
                            flip_w=w if pid in FLIP else None)
            return out[pid]

        for pid in self.defs:
            solve(pid)
        return out

    def point(self, mats, pid, fx, fy):
        (w, h), _, _ = self.defs[pid]
        return (mats[pid] @ np.array([fx * w, fy * h, 1.0]))[:2]


def warp_premul(src, M23, out_wh):
    import cv2
    return cv2.warpAffine(src, M23, out_wh, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def over(dst, src):
    """premultiplied over, in place"""
    a = np.clip(src[..., 3:4], 0, 1)
    dst *= (1 - a)
    dst += np.clip(src, 0, 1)
    return dst


STEEPLE_ORDER = [p for p in ORDER if p not in ("forearmL", "elbowCapL", "handL")]
_i = STEEPLE_ORDER.index("upperArmR") + 1
STEEPLE_ORDER[_i:_i] = []
STEEPLE_ORDER = STEEPLE_ORDER[:STEEPLE_ORDER.index("forearmR")] + ["elbowCapL", "forearmL"] + \
    STEEPLE_ORDER[STEEPLE_ORDER.index("forearmR"):]
STEEPLE_ORDER.insert(STEEPLE_ORDER.index("handR"), "handL")


def draw_rig(canvas, rig, mats, world_to_out, extra=None, order=None):
    """canvas: HxWx4 premultiplied float. world_to_out: 3x3 rig-canvas -> output pixels.
    extra: {after_piece_id: callable(canvas, mats)} for overlay passes (face pass etc)."""
    H, W = canvas.shape[:2]
    for pid in (order or ORDER):
        M = world_to_out @ mats[pid]
        layer = warp_premul(rig.img[pid], M[:2], (W, H))
        over(canvas, layer)
        if extra and pid in extra:
            extra[pid](canvas, mats)
    return canvas


def solve_arm(rig, side, wrist_target, finger_target, ua_rot, fa_scale, base_rot=None, base_scale=None, base_shift=None,
              hand_wrist=(0.5, 0.06), hand_tip=(0.5, 0.97)):
    """2D IK by search: forearm rotation so the forearm end lands on wrist_target, then hand
    rotation so the fingertips point at finger_target. Upper arm rotation is chosen by the
    animator (ua_rot) so the elbow stays a deliberate acting choice."""
    rot = dict(base_rot or {})
    sc = dict(base_scale or {})
    ua, fa, hd = f"upperArm{side}", f"forearm{side}", f"hand{side}"
    rot[ua] = ua_rot
    sc[fa] = fa_scale if isinstance(fa_scale, tuple) else (1.0, fa_scale)
    best = None
    for r in np.arange(-200, 200, 1.0):
        rot[fa] = r
        m = rig.pose(rot=rot, scale=sc)
        p = rig.point(m, fa, 0.5, 0.97)
        e = np.hypot(*(p - wrist_target))
        if best is None or e < best[0]:
            best = (e, r)
    rot[fa] = best[1]
    m = rig.pose(rot=rot, scale=sc)
    wrist = rig.point(m, fa, 0.5, 0.97)
    shift = dict(base_shift or {})
    bh = None
    for r in np.arange(-200, 200, 1.0):
        rot[hd] = r
        shift[hd] = (0, 0)
        m = rig.pose(rot=rot, scale=sc, shift=shift)
        d = wrist - rig.point(m, hd, *hand_wrist)
        tip = rig.point(m, hd, *hand_tip) + d
        e = np.hypot(*(tip - finger_target))
        if bh is None or e < bh[0]:
            bh = (e, r, tuple(d))
    shift[hd] = bh[2]
    rot[hd] = bh[1]
    return rot, sc, shift, best[0], bh[0]


# ---------------------------------------------------------------------------------------
# The owner's pensive "triangle fingers" pose (canonical-room-20261101.jpg: seated in the pink
# wingback by the window, hands together in front of chin/chest, fingertips touching).
# Hand piece: flat palm, fingers up, from the owner's hand library (sheet-08 Row5_19), used for
# both hands (handR mirrored) so the fingertips meet in a peak = the triangle.
STEEPLE_HAND = f"{RIG}/fight-and-sheets-20261031/hand-library/sheet-08/Row5_19.png"
STEEPLE_HAND_SIZE = (92, 148)
STEEPLE = dict(wL=(645, 530), tL=(700, 402), wR=(758, 532), tR=(704, 402), uaL=25, uaR=-20, fs=0.85,
               hand_wrist=(0.45, 0.95), hand_tip=(0.4, 0.03))
_STEEPLE_CACHE = {}


def steeple_rig():
    return SitRig(hand_file=STEEPLE_HAND, hand_size=STEEPLE_HAND_SIZE)


def steeple_solution(rig, key="base", **over_kw):
    """Solved arm chain for the steeple (cached). over_kw can move the targets for acting."""
    if key in _STEEPLE_CACHE:
        return _STEEPLE_CACHE[key]
    a = dict(STEEPLE, **over_kw)
    kw = dict(hand_wrist=a["hand_wrist"], hand_tip=a["hand_tip"])
    rot, sc, sh, e1, e2 = solve_arm(rig, "L", np.array(a["wL"], float), np.array(a["tL"], float), a["uaL"], a["fs"], **kw)
    rot, sc, sh, e3, e4 = solve_arm(rig, "R", np.array(a["wR"], float), np.array(a["tR"], float), a["uaR"], a["fs"],
                                    rot, sc, sh, **kw)
    _STEEPLE_CACHE[key] = (rot, sc, sh, (e1, e2, e3, e4))
    return _STEEPLE_CACHE[key]
