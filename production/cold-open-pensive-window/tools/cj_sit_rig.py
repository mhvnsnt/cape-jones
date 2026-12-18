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
    def __init__(self, hand_file=None, hand_size=None, flip=None):
        self.flip = set(FLIP if flip is None else flip)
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
        return _mat((x + px * w, y + py * h), r, (px * w, py * h), flip_w=w if pid in self.flip else None)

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
                            flip_w=w if pid in self.flip else None)
            return out[pid]

        for pid in self.defs:
            solve(pid)
        return out

    def point(self, mats, pid, fx, fy):
        (w, h), _, _ = self.defs[pid]
        return (mats[pid] @ np.array([fx * w, fy * h, 1.0]))[:2]


# Clean steeple forearms: the sitting rig's own forearm_hand pieces, cut at the wrist cuff (the
# hand library palm takes over from the cuff) and stood upright, elbow end on top. The older
# forearm_no_fist pieces carry a loose elbow ball and a rough matte edge that showed as a broken
# wrist when foreshortened, so the steeple no longer uses them. Read-only: cut in memory.
STEEPLE_FOREARM = {
    # side: (file, elbow-end centre, cuff centre, cuff-bottom line (two points), output width)
    "L": (f"{P34}/forearm_hand_L.png", (96, 6), (60, 104), ((36, 96), (84, 114)), 92),
    "R": (f"{P34}/forearm_hand_R.png", (78, 6), (72, 119), ((48, 110), (96, 128)), 98),
}


def _upright_forearm(side, length):
    """Returns (premultiplied image, elbow point frac, wrist point frac) for the upright forearm."""
    import cv2
    fn, top, cuff, (c0, c1), _ = STEEPLE_FOREARM[side]
    a = np.array(Image.open(fn).convert("RGBA")).astype(np.float32) / 255.0
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    # keep only the side of the cuff line the elbow is on
    sgn = lambda x, y: (c1[0] - c0[0]) * (y - c0[1]) - (c1[1] - c0[1]) * (x - c0[0])
    keep = np.sign(sgn(xx, yy)) == np.sign(sgn(*top))
    a[~keep] = 0
    # rotate so the elbow->cuff axis points straight down
    ang = math.degrees(math.atan2(cuff[1] - top[1], cuff[0] - top[0])) - 90.0
    big = np.zeros((h * 3, w * 3, 4), np.float32)
    big[h:2 * h, w:2 * w] = a
    M = cv2.getRotationMatrix2D((w * 1.5, h * 1.5), ang, 1.0)
    r = cv2.warpAffine(big, M, (w * 3, h * 3), flags=cv2.INTER_CUBIC)
    tp = M @ np.array([top[0] + w, top[1] + h, 1.0])
    cp = M @ np.array([cuff[0] + w, cuff[1] + h, 1.0])
    ys, xs = np.where(r[..., 3] > 0.02)
    y0, x0 = ys.min(), xs.min()
    r = r[y0:ys.max() + 1, x0:xs.max() + 1]
    tp, cp = tp - (x0, y0), cp - (x0, y0)
    hh, ww = r.shape[:2]
    k = length / hh
    r = cv2.resize(r, (max(1, int(round(ww * k))), int(length)), interpolation=cv2.INTER_AREA)
    r = np.clip(r, 0, 1)
    r[..., :3] *= r[..., 3:4]
    return r, (tp[0] / ww, tp[1] / hh), (cp[0] / ww, cp[1] / hh)


def use_clean_forearms(rig, length=180, hand_wrist=(0.45, 0.95)):
    """Swap in the clean upright forearms and make the wrist a real joint: the hand's pivot is its
    own wrist point and it is attached to the forearm's cuff end, so the hand can only rotate
    about the wrist and can never drift off the forearm (no free-floating hand offsets)."""
    rig.fa_pts = {}
    for side in ("L", "R"):
        pid = f"forearm{side}"
        img, elb, wri = _upright_forearm(side, length)
        rig.img[pid] = img
        h, w = img.shape[:2]
        # put the bone on the forearm's own centre line (alpha centroid of the elbow and cuff rows),
        # so the drawn forearm sits centred on the joint line instead of hanging off one side
        al = img[..., 3]

        def _cx(fy, band=0.08):
            r0, r1 = int(max(0, (fy - band) * h)), int(min(h, (fy + band) * h)) + 1
            row = al[r0:r1].sum(0)
            return float((np.arange(w) * row).sum() / max(row.sum(), 1e-6) / w)
        elb, wri = (_cx(elb[1] + 0.06), elb[1]), (_cx(wri[1] - 0.06), wri[1])
        _, _, z = rig.defs[pid]
        rig.defs[pid] = ((w, h), elb, z)
        rig.fa_pts[side] = (elb, wri)
        hid = f"hand{side}"
        hs, _, hz = rig.defs[hid]
        # pivot is given in the piece's display space, so a mirrored hand mirrors its pivot
        rig.defs[hid] = (hs, (1 - hand_wrist[0], hand_wrist[1]) if hid in rig.flip else hand_wrist, hz)
        rig.hand_wrist = hand_wrist
        rig.attach[hid] = np.array([wri[0] * w, wri[1] * h, 1.0])
    return rig


WRIST_FRAC = 0.97   # forearm cuff end, as a fraction of the upright forearm piece height


def _ang(v):
    return math.degrees(math.atan2(v[1], v[0]))  # screen coords: clockwise positive


def ik_arm(rig, side, wrist_target, tip_target, rot, sc, elbow_out=True, wrist_limit=40.0,
           hand_tip=(0.4, 0.03), iters=12):
    """Analytic two-bone IK (shoulder-elbow-wrist) with a pole that keeps the elbow out, plus a
    wrist joint limit for the hand. Bone lengths are measured from the posed pieces, so the arm
    can't stretch; the hand hangs off the wrist joint, so the joint can't open.
    Returns (rot, info) with info = wrist gap, tip gap, wrist bend."""
    rot = dict(rot)
    ua, fa, hd = f"upperArm{side}", f"forearm{side}", f"hand{side}"
    rot[ua] = 0.0
    rot[fa] = 0.0
    rot[hd] = 0.0
    T = np.array(tip_target, float)
    W = np.array(wrist_target, float)
    for _ in range(iters):
        m = rig.pose(rot=rot, scale=sc)
        S = rig.point(m, ua, 0.5, 0.0)
        E0 = rig.point(m, fa, *rig.fa_pts[side][0])
        l1 = np.linalg.norm(E0 - S)
        W0 = rig.point(m, fa, *rig.fa_pts[side][1])
        l2 = np.linalg.norm(W0 - E0)
        d = np.linalg.norm(W - S)
        d = min(max(d, abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
        a = math.acos(np.clip((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
        base = math.atan2(*(W - S)[::-1])
        cands = [base + a, base - a]
        Es = [S + l1 * np.array([math.cos(t), math.sin(t)]) for t in cands]
        # pole vector: elbows out to their own side (screen-left arm's elbow to the left, screen-
        # right arm's to the right), so the forearms angle in toward each other like the hands
        out = -1 if side == "L" else 1
        E = max(Es, key=lambda e: out * e[0]) if elbow_out else min(Es, key=lambda e: out * e[0])
        rot[ua] += _ang(E - S) - _ang(E0 - S)
        m = rig.pose(rot=rot, scale=sc)
        E1 = rig.point(m, fa, *rig.fa_pts[side][0])
        W1 = rig.point(m, fa, *rig.fa_pts[side][1])
        rot[fa] += _ang(W - E1) - _ang(W1 - E1)
        # hand: aim the fingertips at the tip target; the wrist bend (hand axis vs forearm axis,
        # measured in the drawing) is clamped to the joint limit
        m = rig.pose(rot=rot, scale=sc)
        E1 = rig.point(m, fa, *rig.fa_pts[side][0])
        W1 = rig.point(m, fa, *rig.fa_pts[side][1])
        Wj = rig.point(m, hd, *rig.hand_wrist)
        Tp = rig.point(m, hd, *hand_tip)
        fdir = _ang(W1 - E1)
        want = (_ang(T - Wj) - fdir + 180) % 360 - 180
        got = (_ang(Tp - Wj) - fdir + 180) % 360 - 180
        clamped = abs(want) > wrist_limit
        want = float(np.clip(want, -wrist_limit, wrist_limit))
        rot[hd] += want - got
        m = rig.pose(rot=rot, scale=sc)
        Tp = rig.point(m, hd, *hand_tip)
        if clamped or np.linalg.norm(T - Tp) > 1.0:
            W = W + 0.5 * (T - Tp)
    m = rig.pose(rot=rot, scale=sc)
    info = dict(wrist_gap=float(np.linalg.norm(rig.point(m, fa, *rig.fa_pts[side][1]) - rig.point(m, hd, *rig.hand_wrist))),
                tip_gap=float(np.linalg.norm(rig.point(m, hd, *hand_tip) - T)),
                wrist_bend=float((_ang(rig.point(m, hd, *hand_tip) - rig.point(m, hd, *rig.hand_wrist))
                                  - _ang(rig.point(m, fa, *rig.fa_pts[side][1]) - rig.point(m, fa, *rig.fa_pts[side][0])) + 180) % 360 - 180))
    return rot, info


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
STEEPLE_HAND_SIZE = (124, 200)  # Dec 18 r4: Marq said the hands were ~60-75% of the right size
# "L"/"R" here are the rig's piece names = SCREEN left/right. Screen-left is his RIGHT arm, screen-right is
# his LEFT arm (Marq: "it's his left arm, but it's my right"). Each forearm feeds the hand on its own side.
STEEPLE = dict(eL=(455, 650), wL=(580, 555), tL=(701, 405), eR=(938, 655), wR=(826, 555), tR=(705, 405),
               fa_len=180, wrist_limit=40.0,
               hand_wrist=(0.45, 0.95), hand_tip=(0.12, 0.15))
_STEEPLE_CACHE = {}


def ik_arm_posed(rig, side, elbow_target, wrist_target, tip_target, rot, sc, wrist_limit=40.0,
                 hand_tip=(0.4, 0.03), ua_sy=(0.75, 1.05), fa_sy=(0.85, 1.1), iters=14):
    """Two-bone IK with an animator-placed elbow (the pole as a position) and length-only
    foreshortening: the upper arm and forearm aim at their targets and scale along their own
    length axis (within limits) so a bone that points toward the camera reads shorter, the
    standard 2D cut-out treatment. The hand stays a child joint on the wrist (bend limit)."""
    rot, sc = dict(rot), dict(sc)
    ua, fa, hd = f"upperArm{side}", f"forearm{side}", f"hand{side}"
    rot[ua] = rot[fa] = rot[hd] = 0.0
    sc[ua] = sc[fa] = (1.0, 1.0)
    E = np.array(elbow_target, float)
    W = np.array(wrist_target, float)
    T = np.array(tip_target, float)
    m = rig.pose(rot=rot, scale=sc)
    S = rig.point(m, ua, 0.5, 0.0)
    E0 = rig.point(m, fa, *rig.fa_pts[side][0])
    l1 = np.linalg.norm(E0 - S)
    rot[ua] = _ang(E - S) - _ang(E0 - S)
    sc[ua] = (1.0, float(np.clip(np.linalg.norm(E - S) / l1, *ua_sy)))
    for _ in range(iters):
        m = rig.pose(rot=rot, scale=sc)
        E1 = rig.point(m, fa, *rig.fa_pts[side][0])
        W1 = rig.point(m, fa, *rig.fa_pts[side][1])
        rot[fa] += _ang(W - E1) - _ang(W1 - E1)
        l2 = np.linalg.norm(W1 - E1) / sc[fa][1]
        sc[fa] = (1.0, float(np.clip(np.linalg.norm(W - E1) / l2, *fa_sy)))
        m = rig.pose(rot=rot, scale=sc)
        E1 = rig.point(m, fa, *rig.fa_pts[side][0])
        W1 = rig.point(m, fa, *rig.fa_pts[side][1])
        Wj = rig.point(m, hd, *rig.hand_wrist)
        Tp = rig.point(m, hd, *hand_tip)
        fdir = _ang(W1 - E1)
        want = (_ang(T - Wj) - fdir + 180) % 360 - 180
        got = (_ang(Tp - Wj) - fdir + 180) % 360 - 180
        want = float(np.clip(want, -wrist_limit, wrist_limit))
        rot[hd] += want - got
        m = rig.pose(rot=rot, scale=sc)
        Tp = rig.point(m, hd, *hand_tip)
        W = W + 0.5 * (T - Tp)
    m = rig.pose(rot=rot, scale=sc)
    fe, fw = rig.point(m, fa, *rig.fa_pts[side][0]), rig.point(m, fa, *rig.fa_pts[side][1])
    hw_, ht = rig.point(m, hd, *rig.hand_wrist), rig.point(m, hd, *hand_tip)
    info = dict(wrist_gap=float(np.linalg.norm(fw - hw_)), tip_gap=float(np.linalg.norm(ht - T)),
                wrist_bend=float((_ang(ht - hw_) - _ang(fw - fe) + 180) % 360 - 180),
                ua_sy=sc[ua][1], fa_sy=sc[fa][1])
    return rot, sc, info


def steeple_rig():
    # Palms face the camera, so each thumb points OUTWARD (his right hand = screen left has its
    # thumb on screen left). The library hand has its thumb on the right, so the screen-left hand is
    # the mirrored one. Only the fingertips touch; the palms stay apart (gate checks the overlap).
    return use_clean_forearms(SitRig(hand_file=STEEPLE_HAND, hand_size=STEEPLE_HAND_SIZE, flip={"handL"}),
                              STEEPLE["fa_len"], STEEPLE["hand_wrist"])


def steeple_solution(rig, key="base", **over_kw):
    """Solved arm chain for the steeple (cached): two-bone IK per arm with elbows out, wrists as
    real joints, fingertips meeting in the peak. Returns (rot, scale, shift, info)."""
    if key in _STEEPLE_CACHE:
        return _STEEPLE_CACHE[key]
    a = dict(STEEPLE, **over_kw)
    rot, sc = {}, {}
    rot, sc, iL = ik_arm_posed(rig, "L", a["eL"], a["wL"], a["tL"], rot, sc, hand_tip=a["hand_tip"], wrist_limit=a["wrist_limit"])
    rot, sc, iR = ik_arm_posed(rig, "R", a["eR"], a["wR"], a["tR"], rot, sc, hand_tip=a["hand_tip"], wrist_limit=a["wrist_limit"])
    _STEEPLE_CACHE[key] = (rot, sc, {}, dict(L=iL, R=iR))
    return _STEEPLE_CACHE[key]
