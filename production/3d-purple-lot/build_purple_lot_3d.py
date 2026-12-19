"""3D Purple Lot, round 1: Marq's own Tripo Cape Jones on the full 140-bone rig
(3d-assets/cape-jones-tripo), acting the same 7 boards as the approved 2D cut
(production/2d-parking-lot/boards/BOARD-LIST.md), in the M Spawn world's lot
(mspawn-world/objects/*.yaml), with the cloth cape re-simulated over the whole
performance and the sodium lamp relit purple on the 2D cut's exact timing.

  python build_purple_lot_3d.py <out.blend>        (Python with bpy, Blender 5.x)

Motion (24 fps, 480 frames, same as the 2D cut):
  base     his idle motion capture (CMU 18_08, the rig's own idle clip),
           resampled from 30 to 24 fps, so he breathes and shifts all through
  f73-100  right hand reaches to the remote at his belt (two-bone IK)
  f112-150 cape-first: a gust lifts the cape a beat before the arm rises
  f121-150 arm rises with the remote; collarbone takes 35% of the lift
           (shoulder rhythm), chest twists to the arm, spine leans away,
           hips counter-turn: shoulders, spine and hips all move, never
           elbow-only (Marq's rule, Dec 14)
  f196     thumb presses the button
  f206     the lamp stutters on purple (color_key.lamp_level timing); he
           looks up at it
  f313-379 arm comes down, he looks around at the fixed light
  f380-468 his line (jaw driven by his own recording's envelope, placed at
           15.8 s like the 2D cut), small nod, then hard cut to black
"""
import bpy, sys, os, math, json, wave
import numpy as np
from mathutils import Matrix, Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(REPO, "3d-assets/cape-jones-tripo/blend/cape-jones-tripo-rigged.blend")
CLOTH_REST = os.path.join(REPO, "3d-assets/cape-jones-tripo/reports/cloth_report.json")
VOICE = os.path.join(REPO, "production/2d-parking-lot/clean-rig-cut/audio/purple-lot-line-marq-20261218.wav")
WORLD = os.path.join(REPO, "mspawn-world/objects")
OUT = sys.argv[-1]
FPS, NF = 24, 480
LINE_AT_S = 15.8

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
vl = bpy.context.view_layer
arm = bpy.data.objects["Character"]
pb = arm.pose.bones
AM = arm.matrix_world.copy()
AMi = AM.inverted()
R3 = AMi.to_3x3()
BODY = [b.name for b in arm.data.bones if not b.name.startswith("cape_")]


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(f, a, b):
    return ease((f - a) / float(b - a))


def wpos(n, tail=False):
    b = pb[n]
    return AM @ (b.tail if tail else b.head)


def rot_world(n, axis_w, ang, about=None):
    """Rotate pose bone n by ang (rad) about a world axis through its head."""
    b = pb[n]
    M = b.matrix.copy()
    h = M.translation.copy() if about is None else about
    ax = (R3 @ Vector(axis_w)).normalized()
    R = Quaternion(ax, ang).to_matrix().to_4x4()
    b.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ M
    vl.update()


def aim(n, d_world, w=1.0):
    """Turn bone n (about its head) so its Y axis points along d_world."""
    b = pb[n]
    M = b.matrix.copy()
    y = (M.to_3x3() @ Vector((0, 1, 0))).normalized()
    d = (R3 @ Vector(d_world)).normalized()
    q = y.rotation_difference(d)
    if w < 1.0:
        q = Quaternion().slerp(q, w)
    h = M.translation.copy()
    b.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M
    vl.update()


def local_rot(n, axis, ang):
    b = pb[n]
    b.rotation_quaternion = b.rotation_quaternion @ Quaternion(Vector(axis), ang)


# ------------------------------------------------------------ 1. idle base
idle = bpy.data.actions["idle"]
arm.animation_data.action = idle
if idle.slots:
    arm.animation_data.action_slot = idle.slots[0]
base = []
for f in range(1, NF + 1):
    src = 1 + ((f - 1) * 30.0 / FPS) % 120.0
    sc.frame_set(int(src), subframe=src - int(src))
    base.append({n: pb[n].matrix_basis.copy() for n in BODY})
arm.animation_data.action = None
for b in pb:
    b.rotation_mode = "QUATERNION"

# curl axis per finger joint: of the bone's local X and Z, the one (and the
# sign) that moves the tip furthest toward the palm. Palms face down in the
# rest T-pose, so "toward the palm" is down. (Round 1 test frames showed a
# fixed X axis spreads these fingers sideways instead of closing the fist.)
for b in pb:
    b.matrix_basis = Matrix()
vl.update()
CURL = {}
for n in [x for x in BODY if x.startswith("RightHand") and x != "RightHand"]:
    t0 = wpos(n, True).z
    best = None
    for ax in ((1, 0, 0), (0, 0, 1)):
        for sg in (1.0, -1.0):
            pb[n].rotation_quaternion = Quaternion(ax, 0.5 * sg)
            vl.update()
            drop = t0 - wpos(n, True).z
            if best is None or drop > best[0]:
                best = (drop, Vector(ax) * sg)
            pb[n].rotation_quaternion = Quaternion()
            vl.update()
    CURL[n] = best[1]

# rest-pose anchors for the remote prop
_hz = (AM.to_3x3() @ pb["RightHand"].matrix.to_3x3() @ Vector((0, 0, 1))).normalized()   # thumb side
_hx = (AM.to_3x3() @ pb["RightHand"].matrix.to_3x3() @ Vector((1, 0, 0))).normalized()   # back of hand
rest_grip = (wpos("RightHandMiddle1") * 0.6 + wpos("RightHand") * 0.4) - _hx * 0.032 + _hz * 0.03
rest_hand_y = _hz
# thumb target: the button on top of the remote, just past the index knuckle,
# kept in the hand's own space so it rides the hand
_btn_w = rest_grip + _hx * 0.03 + _hz * 0.025
BTN_LOCAL = pb["RightHand"].matrix.inverted() @ (AMi @ _btn_w)
rest_belt = wpos("RightUpLeg") + Vector((0.075, 0.115, 0.02))

# ------------------------------------------------------------ 2. jaw from his read
def voice_env():
    w = wave.open(VOICE)
    sr, ch = w.getframerate(), w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch).mean(1)
    hop = sr // 100
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    db = 20 * np.log10(e + 1e-9)
    onset = np.flatnonzero(db > db.max() - 18)[0] / 100.0
    k = np.flatnonzero(db > db.max() - 12)[-1]
    while k + 1 < len(db) and db[k + 1] > db.max() - 30:
        k += 1
    end = (k + 1) / 100.0
    return db, onset, end


DB, ONSET, VEND = voice_env()


def jaw_open(f):
    t = (f - 1 + 1) / FPS                    # one frame lead, like the 2D sheet
    tv = t - LINE_AT_S + ONSET
    if tv < ONSET - 0.03 or tv > VEND:
        return 0.0
    i = int(tv * 100)
    seg = DB[max(0, i - 2):i + 3]
    if len(seg) == 0:
        return 0.0
    o = np.clip((seg.mean() - (DB.max() - 28)) / 22.0, 0, 1)
    return float(o) ** 0.8


# ------------------------------------------------------------ 3. performance
def look(f):
    """(yaw, pitch) in degrees, + = his left / up."""
    keys = [(1, 0, 0), (140, 0, 0), (160, -14, -10), (205, -14, -12), (209, 24, 20), (250, 26, 18),
            (290, 8, 6), (312, 6, 4), (322, 22, 10), (338, 22, 8), (350, -18, 6), (364, -18, 4),
            (378, 0, 0), (480, 0, 0)]
    for (a, ya, pa), (b, yb, pb_) in zip(keys, keys[1:]):
        if a <= f <= b:
            s = ease((f - a) / float(b - a))
            return ya + (yb - ya) * s, pa + (pb_ - pa) * s
    return 0, 0


def nod(f):
    if 396 <= f <= 412:
        return -7 * math.sin(math.pi * (f - 396) / 16.0)
    return 0.0


final = []
jaw_track, arm_w = [], []
for i, f in enumerate(range(1, NF + 1)):
    for n in BODY:
        pb[n].matrix_basis = base[i][n]
    vl.update()
    up = Vector((0, 0, 1))
    right = (wpos("RightArm") - wpos("LeftArm"))
    right.z = 0
    right.normalize()
    fwd = up.cross(right).normalized()
    raise_w = ramp(f, 121, 150) * (1 - ramp(f, 318, 352))
    reach_w = ramp(f, 73, 98) * (1 - ramp(f, 330, 356))
    # weight shift, hips counter-turn, chest breath before the rise
    rot_world("Hips", up, math.radians(3.0) * raise_w)
    rot_world("Spine1", fwd, math.radians(-3.0) * raise_w)
    rot_world("Spine2", up, math.radians(-7.0) * raise_w)
    rot_world("Spine2", right, math.radians(-3.0) * ramp(f, 104, 121) * (1 - ramp(f, 140, 170)))
    # head: look + nod (neck 40%, head 60%)
    ya, pa = look(f)
    pa += nod(f)
    for n, share in (("Neck", 0.4), ("Head", 0.6)):
        rot_world(n, up, math.radians(ya) * share)
        r2 = (wpos("RightArm") - wpos("LeftArm")).normalized()
        rot_world(n, r2, math.radians(pa) * share)
    # right arm: two-bone IK to the belt, then up with the remote
    S = wpos("RightArm")
    l1, l2 = pb["RightArm"].length, pb["RightForeArm"].length
    T_idle = wpos("RightHand")
    belt = wpos("RightUpLeg") + right * 0.07 + fwd * 0.115 + up * 0.03
    press = 0.015 * math.sin(math.pi * min(1, max(0, (f - 192) / 8.0)))
    raised = S + fwd * (0.17 + press) + up * 0.32 + right * 0.04
    P = belt.lerp(raised, raise_w) if raise_w > 0 else belt
    T = T_idle.lerp(P, reach_w)
    if reach_w > 0:
        d = T - S
        L = min(d.length, (l1 + l2) * 0.985)
        u = d.normalized()
        pole = (-up * 0.6 + right * 1.0 - fwd * 0.2)
        v = (pole - u * pole.dot(u)).normalized()
        ca = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
        a = math.acos(max(-1, min(1, ca)))
        E = S + (u * math.cos(a) + v * math.sin(a)) * l1
        W = S + u * L
        aim("RightArm", E - S, 1.0)
        aim("RightForeArm", W - wpos("RightForeArm"), 1.0)
        # wrist follows the forearm, rolled so the remote (thumb side) points
        # up at the lamp while raised
        aim("RightHand", (W - E).normalized(), 1.0)
        if raise_w > 0:
            b = pb["RightHand"]
            Mh = b.matrix.copy()
            yax = (AM.to_3x3() @ Mh.to_3x3() @ Vector((0, 1, 0))).normalized()
            zax = (AM.to_3x3() @ Mh.to_3x3() @ Vector((0, 0, 1))).normalized()
            want = (fwd * 0.65 + up * 0.45 - right * 0.1)     # remote juts out of the fist toward camera and up, so it reads
            want = (want - yax * want.dot(yax)).normalized()
            ang = math.atan2(zax.cross(want).dot(yax), zax.dot(want)) * raise_w
            rot_world("RightHand", yax, ang)
    # shoulder rhythm: 35% of the above-horizontal lift goes to the collarbone
    for s in ("Left", "Right"):
        sh, ua = pb[s + "Shoulder"], pb[s + "Arm"]
        upc = (pb["Spine2"].matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
        Ma = ua.matrix.copy()
        dd = (Ma.to_3x3() @ Vector((0, 1, 0))).normalized()
        el = math.asin(max(-1, min(1, dd.dot(upc))))
        if el > 0:
            hh = (dd - upc * dd.dot(upc)).normalized()
            ax = hh.cross(dd).normalized()
            Ms = sh.matrix.copy()
            hd = Ms.translation.copy()
            sh.matrix = Matrix.Translation(hd) @ Quaternion(ax, 0.35 * el).to_matrix().to_4x4() @ Matrix.Translation(-hd) @ Ms
            vl.update()
            M = Ma.to_3x3().to_4x4()
            M.translation = ua.matrix.translation
            ua.matrix = M
            vl.update()
    # grip on the remote, thumb on the button at f196
    grip = ramp(f, 100, 106) * (1 - ramp(f, 350, 360))
    for n in CURL:
        k = n.replace("RightHand", "")
        if k.startswith("Thumb"):
            continue
        ang = {"1": 38, "2": 52, "3": 34}.get(k[-1], 30) * grip
        local_rot(n, CURL[n], math.radians(ang))
    vl.update()
    if grip > 0:
        # thumb onto the button (aimed at it, not a blind curl), pressing f192-200
        pr = math.sin(math.pi * min(1, max(0, (f - 192) / 8.0)))
        hx = (AM.to_3x3() @ pb["RightHand"].matrix.to_3x3() @ Vector((1, 0, 0))).normalized()
        Bw = AM @ (pb["RightHand"].matrix @ BTN_LOCAL) - hx * 0.008 * pr
        for n, w in (("RightHandThumb1", 0.55), ("RightHandThumb2", 1.0), ("RightHandThumb3", 1.0)):
            aim(n, Bw - wpos(n), w * grip)
    # jaw: negative X opens (rig README)
    jo = jaw_open(f)
    local_rot("Jaw", (1, 0, 0), -math.radians(15.0) * jo)
    # shoulder helpers follow the upper arm at half rotation
    for s in ("Left", "Right"):
        pb[s + "ShoulderHelper"].rotation_quaternion = Quaternion().slerp(pb[s + "Arm"].rotation_quaternion, 0.5)
    vl.update()
    final.append({n: pb[n].matrix_basis.copy() for n in BODY})
    jaw_track.append(jo)
    arm_w.append(raise_w)
print("performance baked:", NF, "frames; jaw open on", sum(1 for j in jaw_track if j > 0.05), "frames")

# write the action
act = bpy.data.actions.new("purple_lot")
act["cj_frames"] = NF
act["cj_fps"] = FPS
act["cj_speed_mps"] = 0.0
arm.animation_data.action = act
pb["Hips"].keyframe_insert("location", frame=1)
if act.slots:
    arm.animation_data.action_slot = act.slots[0]
cb = act.layers[0].strips[0].channelbags[0]


def put(path, idx, vals, group):
    fc = cb.fcurves.find(path, index=idx) or cb.fcurves.new(path, index=idx, group_name=group)
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(vals))
    co = np.empty(len(vals) * 2)
    co[0::2] = np.arange(1, len(vals) + 1)
    co[1::2] = vals
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [1] * len(vals))   # linear
    fc.update()


for n in BODY:
    locs = np.array([list(final[i][n].to_translation()) for i in range(NF)])
    qs = []
    for i in range(NF):
        q = final[i][n].to_quaternion()
        if qs and np.dot(qs[-1], list(q)) < 0:
            q = -q
        qs.append(list(q))
    qs = np.array(qs)
    for j in range(3):
        put(f'pose.bones["{n}"].location', j, locs[:, j], n)
    for j in range(4):
        put(f'pose.bones["{n}"].rotation_quaternion', j, qs[:, j], n)

# blinks (white eyes; the 2D cut's fourth-wall pupils are a 3D gap)
eyes = bpy.data.objects["CapeJones_Eyes"]
kb = eyes.data.shape_keys.key_blocks
for fb in (38, 131, 214, 221, 296, 336, 372, 431):
    for df, v in ((-2, 0), (0, 1), (1, 1), (4, 0)):
        for k in ("blink_L", "blink_R"):
            kb[k].value = v
            kb[k].keyframe_insert("value", frame=fb + df)

# ------------------------------------------------------------ 4. cloth cape
# The rig's own cloth model (3d-assets/cape-jones-tripo/scripts/cj_cloth.py):
# 11x9 Verlet grid pinned to Spine2, stretch/shear/bend constraints, body
# capsules and 4,000 samples of his posed back and legs, baked into the 88
# cape bones. Here it runs once over the whole 480-frame performance (not a
# loop), with a settle pre-roll, a light breeze, the cape-first gust before
# the arm rises (f112-150) and a puff when the lamp kicks on (f206).
rest = json.load(open(CLOTH_REST))
NC, NR = rest["grid"]
X0 = np.array(rest["rest_particles"], float)
AMn = np.array(AM)
AMin = np.linalg.inv(AMn)
BN = {(c, r): f"cape_{c:02d}_{r}" for c in range(NC) for r in range(NR - 1)}


def seg(n):
    b = pb[n]
    return (AMn @ np.append(np.array(b.head), 1))[:3], (AMn @ np.append(np.array(b.tail), 1))[:3]


CAPS = [(a, b, r) for a, b, r in rest["capsules"]]
for b in pb:
    if b.name.startswith("cape_"):
        b.matrix_basis = Matrix()
S2rest = AMn @ np.array(arm.data.bones["Spine2"].matrix_local)
cons = []
for c in range(NC):
    for r in range(NR):
        for dc, dr in ((0, 1), (1, 0), (1, 1), (0, 2), (2, 0)):
            if c + dc < NC and r + dr < NR:
                cons.append(((c, r), (c + dc, r + dr)))
        if c + 1 < NC and r + 1 < NR:
            cons.append(((c + 1, r), (c, r + 1)))
ci = np.array([[a[0] * NR + a[1], b[0] * NR + b[1]] for a, b in cons])
cl = np.array([np.linalg.norm(X0[a] - X0[b]) for a, b in cons])
CNT = np.bincount(ci.ravel(), minlength=NC * NR).astype(float)
SUB, ITER = 10, 10
g = np.array([0, 0, -9.81])
body = bpy.data.objects["CapeJones_Body"]
bme = body.data
BMW = np.array(body.matrix_world)
bco = np.array([BMW @ np.append(np.array(v.co), 1) for v in bme.vertices])[:, :3]
bno = np.array([BMW[:3, :3] @ np.array(v.normal) for v in bme.vertices])
bno /= np.linalg.norm(bno, axis=1, keepdims=True) + 1e-9
rng = np.random.default_rng(3)
cand = np.where((bco[:, 1] < 0.06) & (bco[:, 2] > 0.35) & (bco[:, 2] < 1.52))[0]
SI = rng.choice(cand, min(4000, len(cand)), replace=False)
SP, SN = bco[SI], bno[SI]
dbones = [b.name for b in arm.data.bones if b.use_deform and not b.name.startswith("cape_")]
SW = np.zeros((len(SI), len(dbones)))
for k, i in enumerate(SI):
    for gg in bme.vertices[i].groups:
        nm = body.vertex_groups[gg.group].name
        if nm in dbones:
            SW[k, dbones.index(nm)] = gg.weight
SW /= SW.sum(1, keepdims=True) + 1e-9
RESTI = [np.linalg.inv(np.array(arm.data.bones[n].matrix_local)) for n in dbones]


def body_samples():
    D = np.array([AMn @ np.array(pb[n].matrix) @ RESTI[j] @ AMin for j, n in enumerate(dbones)])
    M = np.einsum("kb,bij->kij", SW, D)
    P = np.einsum("kij,kj->ki", M[:, :3, :3], SP) + M[:, :3, 3]
    N = np.einsum("kij,kj->ki", M[:, :3, :3], SN)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    return P, N


MARGIN = 0.035


def push_out(X, P, N):
    d2 = ((X[:, None, :] - P[None, :, :]) ** 2).sum(-1)
    j = d2.argmin(1)
    s, n = P[j], N[j]
    dn = ((X - s) * n).sum(1)
    tang = np.linalg.norm((X - s) - dn[:, None] * n, axis=1)
    hit = (dn < MARGIN) & (dn > -0.08) & (tang < 0.05)
    hit[0::NR] = False
    D = np.zeros_like(X)
    D[hit] = (MARGIN - dn[hit])[:, None] * n[hit]
    return X + D, D


RADII = []
for b in pb:
    if not b.name.startswith("cape_"):
        b.matrix_basis = Matrix()
vl.update()
for a, b, r in CAPS:
    A, B = seg(a)[0], seg(b)[0]
    d = B - A
    t = np.clip(((X0[:, 1:] - A) @ d) / (d @ d), 0, 1)
    dist = np.linalg.norm(X0[:, 1:] - (A + t[..., None] * d), axis=-1).min()
    RADII.append(min(r, 0.92 * dist))

frames = []
for f in range(1, NF + 1):
    sc.frame_set(f)
    S2 = AMn @ np.array(pb["Spine2"].matrix)
    caps = [(seg(a)[0], seg(b)[0]) for a, b, _ in CAPS]
    frames.append((S2, caps, np.array(pb["Spine2"].matrix), body_samples()))


def wind(t, f):
    """World accel on the cape. Behind him is -Y (he faces +Y here)."""
    breeze = np.array([0.25 * math.sin(1.3 * t), -0.6 - 0.35 * math.sin(0.7 * t + 1), 0.15 * math.sin(2.1 * t)])
    gust = math.sin(math.pi * min(1, max(0, (f - 112) / 38.0))) ** 2
    puff = math.sin(math.pi * min(1, max(0, (f - 206) / 14.0))) ** 2
    return breeze + np.array([0.6, -7.5, 6.0]) * gust + np.array([0.0, -3.5, 2.5]) * puff


X = X0.reshape(-1, 3).copy()
Xp = X.copy()
dt = 1.0 / FPS / SUB
rec = []


def step(fa, fb, a, X, Xp, f, t):
    S2, caps, _, (BP, BNn) = fa
    S2n, capsn, _, (BPn, BNn2) = fb
    S = S2 * (1 - a) + S2n * a
    pin = (S @ np.linalg.inv(S2rest) @ np.c_[X0[:, 0], np.ones(NC)].T).T[:, :3]
    v = (X - Xp) * 0.985
    Xp = X.copy()
    acc = g + wind(t, f)
    X = X + v + acc * dt * dt
    for it in range(ITER):
        A = X[ci[:, 0]]
        B = X[ci[:, 1]]
        d = B - A
        ln = np.linalg.norm(d, axis=1) + 1e-9
        corr = (d * ((ln - cl) / ln)[:, None]) * 0.5
        ac = np.zeros_like(X)
        np.add.at(ac, ci[:, 0], corr)
        np.add.at(ac, ci[:, 1], -corr)
        X = X + ac / CNT[:, None] * 1.6
        X[0::NR] = pin
        for k, (ca, cb_) in enumerate(caps):
            ca2 = ca * (1 - a) + capsn[k][0] * a
            cb2 = cb_ * (1 - a) + capsn[k][1] * a
            dd = cb2 - ca2
            tt = np.clip(((X - ca2) @ dd) / (dd @ dd), 0, 1)
            q = ca2 + tt[:, None] * dd
            w = X - q
            dist = np.linalg.norm(w, axis=1) + 1e-9
            hit = dist < RADII[k]
            hit[0::NR] = False
            X[hit] = q[hit] + w[hit] / dist[hit, None] * RADII[k]
    X, Dp = push_out(X, BP * (1 - a) + BPn * a, BNn * (1 - a) + BNn2 * a)
    Xp = Xp + Dp
    X[0::NR] = pin
    return X, Xp


for s in range(48 * SUB):                       # settle on frame 1 for 2 s
    X, Xp = step(frames[0], frames[0], 0.0, X, Xp, 1, s * dt)
for f in range(NF):
    fn = frames[min(f + 1, NF - 1)]
    for s in range(SUB):
        X, Xp = step(frames[f], fn, s / SUB, X, Xp, f + 1, (f + s / SUB) / FPS + 2.0)
    rec.append(X.reshape(NC, NR, 3).copy())

hem = []
for (c, r), n in BN.items():
    bone = arm.data.bones[n]
    Lb = np.array(bone.matrix_local)
    Lp = np.array(bone.parent.matrix_local)
    rel = np.linalg.inv(Lp) @ Lb
    h0, t0 = X0[c, r], X0[c, r + 1]
    a0 = X0[min(c + 1, NC - 1), r] - X0[max(c - 1, 0), r]

    def frm(dv, av):
        y = dv / np.linalg.norm(dv)
        z = np.cross(av, y)
        z /= np.linalg.norm(z) + 1e-9
        x = np.cross(y, z)
        return np.c_[x, y, z]
    F0 = frm(t0 - h0, a0)
    L0 = np.linalg.norm(t0 - h0)
    rot = np.zeros((NF, 4))
    loc = np.zeros((NF, 3))
    scl = np.ones((NF, 3))
    for f in range(NF):
        Pp = rec[f]
        h, tl = Pp[c, r], Pp[c, r + 1]
        av = Pp[min(c + 1, NC - 1), r] - Pp[max(c - 1, 0), r]
        Rw = frm(tl - h, av) @ F0.T
        M = np.eye(4)
        M[:3, :3] = AMin[:3, :3] @ Rw @ AMn[:3, :3] @ Lb[:3, :3]
        M[:3, 3] = (AMin @ np.append(h, 1))[:3]
        basis = np.linalg.inv(rel) @ np.linalg.inv(frames[f][2]) @ M
        l_, q_, _ = Matrix(basis.tolist()).decompose()
        q_ = np.array(q_)
        if f and np.dot(q_, rot[f - 1]) < 0:
            q_ = -q_
        rot[f] = q_
        loc[f] = l_
        scl[f] = (1, np.linalg.norm(tl - h) / L0, 1)
    pb[n].rotation_mode = "QUATERNION"
    for j in range(3):
        put(f'pose.bones["{n}"].location', j, loc[:, j], n)
        put(f'pose.bones["{n}"].scale', j, scl[:, j], n)
    for j in range(4):
        put(f'pose.bones["{n}"].rotation_quaternion', j, rot[:, j], n)
mid = NC // 2
for f in range(NF):
    v = rec[f][mid, -1] - rec[f][mid, 0]
    hem.append(math.degrees(math.acos(np.clip(np.dot(v / np.linalg.norm(v), [0, 0, -1]), -1, 1))))
print("cape hem angle from vertical: min %.1f max %.1f" % (min(hem), max(hem)))

# ------------------------------------------------------------ 5. place him in the lot
root = bpy.data.objects.new("CJ_Root", None)
sc.collection.objects.link(root)
root.location = (0.2, 9.5, 0.0)
root.rotation_euler = (0, 0, math.pi)          # face the camera (-Y)
arm.parent = root
vl.update()

# ------------------------------------------------------------ 6. the remote
def remote(name, parent_bone, at, along):
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    o.scale = (0.022, 0.15, 0.045)
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width = 0.006
    bv.segments = 3
    bv.affect = "EDGES"
    m = bpy.data.materials.new(name + "_mat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.035, 0.035, 0.04, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.22
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.6
    me.materials.append(m)
    led = bpy.data.objects.new(name + "_LED", bpy.data.meshes.new(name + "_LED"))
    sc.collection.objects.link(led)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.006)
    bm.to_mesh(led.data)
    bm.free()
    lm = bpy.data.materials.new(name + "_led")
    lm.use_nodes = True
    em = lm.node_tree.nodes["Principled BSDF"]
    em.inputs["Emission Color"].default_value = (0.55, 0.2, 1.0, 1)
    em.inputs["Emission Strength"].default_value = 4.0
    led.data.materials.append(lm)
    led.parent = o
    led.location = (0, 0.52, 0)            # LED at the tip, out past the thumb
    # place in rest pose, then bone-parent so it rides the hand / hips
    arm.data.pose_position = "REST"
    vl.update()
    mw = arm.matrix_world
    pos = mw @ (AMi @ at)
    yw = (mw.to_3x3() @ (R3 @ along)).normalized()
    q = Vector((0, 1, 0)).rotation_difference(yw)
    o.parent = arm
    o.parent_type = "BONE"
    o.parent_bone = parent_bone
    vl.update()
    o.matrix_world = Matrix.Translation(pos) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((0.022, 0.15, 0.045, 1))
    arm.data.pose_position = "POSE"
    vl.update()
    return o, lm


rem_hand, led_mat = remote("LED_Remote", "RightHand", rest_grip, rest_hand_y)
rem_belt, _ = remote("LED_Remote_Belt", "Hips", rest_belt, Vector((0, 0, -1)))
for o, show in ((rem_hand, lambda f: f >= 104), (rem_belt, lambda f: f < 104)):
    for f in (1, 103, 104):
        for x in [o] + list(o.children):
            x.hide_render = not show(f)
            x.keyframe_insert("hide_render", frame=f)
em = led_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, v in ((1, 1.5), (195, 1.5), (196, 30.0), (199, 30.0), (202, 2.0)):
    em.default_value = v
    em.keyframe_insert("default_value", frame=f)

# ------------------------------------------------------------ 7. the lot (M Spawn world layout)
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1,)


MATS = {}


def mat(color, rough=0.6, metal=0.0, emis=None, es=0.0):
    key = (color, rough, metal, emis, es)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new("m_" + color.strip("#"))
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emis:
        p.inputs["Emission Color"].default_value = srgb(emis)
        p.inputs["Emission Strength"].default_value = es
    MATS[key] = m
    return m


def _strip_comment(line):
    """Drop a YAML comment: a # outside quotes that starts the line or follows a space."""
    q = None
    for i, ch in enumerate(line):
        if q:
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[:i].rstrip()
    return line.rstrip()


def yaml_lite(path):
    """Enough YAML for the world's object files (flat keys, inline lists/maps)."""
    import re
    d, parts = {}, []
    for line in open(path):
        s = _strip_comment(line)
        if not s.strip():
            continue
        if s.strip().startswith("- {"):
            parts.append(_inline(s.strip()[2:]))
        elif ":" in s and not s.startswith(" "):
            k, v = s.split(":", 1)
            v = v.strip()
            d[k.strip()] = _inline(v) if v.startswith("{") else (_val(v) if v else None)
    d["parts_"] = parts
    return d


def _val(v):
    v = v.strip().strip('"')
    if v.startswith("["):
        return [_val(x) for x in v.strip("[]").split(",")]
    try:
        return float(v)
    except ValueError:
        return v


def _inline(s):
    s = s.strip()[1:-1]
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "[{":
            depth += 1
        if ch in "]}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    r = {}
    for kv in out:
        if ":" in kv:
            k, v = kv.split(":", 1)
            r[k.strip()] = _val(v)
    return r


def yup(p):
    return Vector((p[0], p[2], p[1]))


def add_box(name, size, pos, m, bevel=0.0):
    import bmesh
    me = bpy.data.meshes.new(name)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    o.scale = (size[0], size[2], size[1])
    o.location = yup(pos)
    me.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 4
        bv.limit_method = "NONE"
        o.modifiers.new("ws", "WEIGHTED_NORMAL")
    return o


def add_cyl(name, r, h, pos, m, rot_deg=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=32, location=yup(pos))
    o = bpy.context.active_object
    o.name = name
    # yaml cylinders stand along Y (up); rot_deg is about the yaml axes
    o.rotation_euler = (math.radians(rot_deg[0]), math.radians(rot_deg[2]), math.radians(rot_deg[1]))
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


lamp_lens = None
for fn in sorted(os.listdir(WORLD)):
    d = yaml_lite(os.path.join(WORLD, fn))
    oid = d.get("id")
    if oid in ("cape_jones", "living_room", "night_sky") or oid is None:
        continue
    pos = d.get("pos") or [0, 0, 0]
    if d.get("kind") == "box":
        m = mat(d["color"], rough=d.get("roughness", 0.7) if isinstance(d.get("roughness"), float) else 0.7)
        add_box(oid, d["size"], pos, m)
    elif d.get("kind") == "repeat":
        p = d["part"]
        for k in range(int(d["count"])):
            q = [d["from"][j] + d["step"][j] * k for j in range(3)]
            add_box(f"{oid}_{k}", p["size"], q, mat(p["color"], 0.8))
    elif d.get("kind") == "group":
        is_car = oid.startswith("car_")
        for k, p in enumerate(d["parts_"]):
            q = [pos[j] + p["at"][j] for j in range(3)]
            nm = p.get("name", f"{oid}_{k}")
            if p["shape"] == "box":
                dark = p["color"] in ("#141820",)
                m = mat(p["color"], 0.08 if dark else (0.35 if is_car else 0.6), 0.0 if not is_car else 0.2,
                        p.get("emissive"), p.get("emissive_strength", 0.0) if p.get("emissive") else 0.0)
                o = add_box(f"{oid}_{nm}", p["size"], q, m, bevel=(0.14 if is_car and not dark else (0.1 if dark else 0.0)))
                if nm == "lamp_lens":
                    lamp_lens = o
            else:
                add_cyl(f"{oid}_{nm}", p["size"][0], p["size"][1], q, mat(p["color"], 0.5), p.get("rot_deg", [0, 0, 0]))
        if is_car:   # headlight and tail-light trims so the cars read as cars
            for sx in (-0.6, 0.6):
                add_box(f"{oid}_head{sx}", [0.3, 0.12, 0.04], [pos[0] + sx, 0.7, pos[2] + 2.06], mat("#E9E4D8", 0.2))
                add_box(f"{oid}_tail{sx}", [0.3, 0.1, 0.04], [pos[0] + sx, 0.7, pos[2] - 2.06], mat("#7A1010", 0.2))

# asphalt: noise bump and rough variation on the lot ground
g_ = bpy.data.objects.get("lot_ground")
if g_:
    m = bpy.data.materials.new("asphalt")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = srgb("#2B2B30")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 180.0
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.25
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.55
    mr.inputs["To Max"].default_value = 0.95
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    g_.data.materials.clear()
    g_.data.materials.append(m)

# ------------------------------------------------------------ 8. light: sodium, then purple
SODIUM = srgb("#FF8A2B")[:3]
PURPLE = (0.62, 0.30, 1.0)          # the purple key, saturated (color-key sheet lilac 209,173,236 on white)


def lamp_level(f):
    """Same timing as the 2D cut (color_key.lamp_level)."""
    if f < 206:
        return 0.0
    return {206: 1.0, 207: 1.0, 208: 0.25, 209: 0.25, 210: 1.15, 211: 1.15, 212: 0.55, 213: 0.55}.get(f, 1.0)


lamp_pos = Vector((0.95, 10.5, 5.72))
L = bpy.data.lights.new("Streetlight", "SPOT")
L.spot_size = math.radians(70)
L.spot_blend = 0.6
L.shadow_soft_size = 0.25
lo = bpy.data.objects.new("Streetlight", L)
sc.collection.objects.link(lo)
lo.location = lamp_pos
lo.rotation_euler = (0, 0, 0)
lo.rotation_euler = (math.pi, 0, 0)          # straight down
F = bpy.data.lights.new("PurpleBounce", "AREA")
F.size = 9
F.shape = "DISK"
fo = bpy.data.objects.new("PurpleBounce", F)
sc.collection.objects.link(fo)
fo.location = (0.6, 8.0, 0.25)
fo.rotation_euler = (0, 0, 0)               # faces up: light bouncing off the lit ground
M_ = bpy.data.lights.new("Moon", "AREA")
M_.size = 6
mo = bpy.data.objects.new("Moon", M_)
sc.collection.objects.link(mo)
mo.location = (-4.0, 2.0, 6.0)
d = Vector((0.2, 9.5, 1.2)) - mo.location
mo.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
world = bpy.data.worlds.new("Night")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]

lens_em = None
if lamp_lens:
    lens_em = lamp_lens.data.materials[0].copy()
    lamp_lens.data.materials[0] = lens_em
    lens_em = lens_em.node_tree.nodes["Principled BSDF"]
for f in range(1, NF + 1):
    lv = lamp_level(f)
    hum = 1.0 + 0.04 * math.sin(2 * math.pi * f / 9.0)
    t = min(1.0, lv)
    flick = 1.0 if lv > 0 or (f % 37) not in (3, 4) else 0.55          # the broken sodium lamp sputters
    col = tuple(SODIUM[i] * (1 - t) + PURPLE[i] * t for i in range(3))
    L.color = col
    L.energy = (1600 * flick) * (1 - t) + 2600 * lv * hum
    L.keyframe_insert("color", frame=f)
    L.keyframe_insert("energy", frame=f)
    F.color = col
    F.energy = 130 * (1 - t) + 420 * lv * hum
    F.keyframe_insert("color", frame=f)
    F.keyframe_insert("energy", frame=f)
    M_.color = (0.45, 0.5, 0.9) if t == 0 else (0.55, 0.38, 1.0)
    M_.energy = 110 + 20 * t
    M_.keyframe_insert("color", frame=f)
    M_.keyframe_insert("energy", frame=f)
    sky = srgb("#07060D")[:3]
    pur_sky = (0.045, 0.012, 0.11)
    bg.inputs[0].default_value = tuple(sky[i] * (1 - t) + pur_sky[i] * t for i in range(3)) + (1,)
    bg.inputs[1].default_value = 1.0
    bg.inputs[0].keyframe_insert("default_value", frame=f)
    if lens_em:
        lens_em.inputs["Emission Color"].default_value = col + (1,)
        lens_em.inputs["Emission Strength"].default_value = 6 * flick * (1 - t) + 40 * lv * hum
        lens_em.inputs["Emission Color"].keyframe_insert("default_value", frame=f)
        lens_em.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
for dat in (L, F, M_):
    if dat.animation_data and dat.animation_data.action:
        for fc in dat.animation_data.action.fcurves if hasattr(dat.animation_data.action, "fcurves") else []:
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"

# ------------------------------------------------------------ 9. cameras (the 2D cut's boards)
cam_d = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
SHOTS = [(1, 72, "WIDE"), (73, 120, "MEDIUM"), (121, 168, "MEDIUM"), (169, 205, "GAG"),
         (206, 312, "WIDE"), (313, 379, "MEDIUM"), (380, 468, "MEDCLOSE"), (469, 480, "BLACK")]


def shot_cam(f, kind):
    head = Vector((0.2, 9.5, 1.58))
    if kind == "WIDE":
        u = (f - 1) / 480.0
        return Vector((0.55, 1.0 - 0.3 * u, 1.55)), Vector((0.45, 9.5, 1.55)), 28, 0
    if kind == "MEDIUM":
        return Vector((0.35, 6.1, 1.38)), Vector((0.2, 9.5, 1.18)), 32, 0
    if kind == "GAG":
        return None
    if kind == "MEDCLOSE":
        s = ease((f - 380) / 88.0)
        return Vector((0.28, 7.75 + 0.12 * s, 1.63)), head, 50, 0
    return Vector((0.35, 6.1, 1.38)), Vector((0.2, 9.5, 1.18)), 32, 0


rem_led = [c for c in rem_hand.children][0]
# shot light for the close-up only: a small sodium kicker so the hand and the
# remote read against the night (standard insert-shot lighting)
KD = bpy.data.lights.new("GagKick", "AREA")
KD.size = 0.4
KD.color = SODIUM
kick = bpy.data.objects.new("GagKick", KD)
sc.collection.objects.link(kick)
for f, e in ((1, 0.0), (168, 0.0), (169, 9.0), (205, 9.0), (206, 0.0)):
    KD.energy = e
    KD.keyframe_insert("energy", frame=f)
for a, b, kind in SHOTS:
    for f in range(a, b + 1):
        if kind == "GAG":
            sc.frame_set(f)
            hp = rem_hand.matrix_world.translation.copy()
            headp = arm.matrix_world @ pb["Head"].head
            loc = hp + Vector((-0.34, -0.80, -0.10))    # his right-front, a bit below: hand reads, face at frame edge
            tgt = hp.lerp(headp, 0.12)
            lens, dof = 45, 1
            kick.location = loc + Vector((-0.5, 0.1, 0.35))
            kick.rotation_euler = (hp - kick.location).to_track_quat("-Z", "Y").to_euler()
            kick.keyframe_insert("location", frame=f)
            kick.keyframe_insert("rotation_euler", frame=f)
        else:
            loc, tgt, lens, dof = shot_cam(f, kind)
        cam.location = loc
        cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        cam_d.lens = lens
        cam_d.dof.use_dof = bool(dof)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_d.keyframe_insert("lens", frame=f)
        cam_d.dof.keyframe_insert("use_dof", frame=f)
cam_d.dof.focus_object = rem_hand
cam_d.dof.aperture_fstop = 2.0

sc.frame_start, sc.frame_end = 1, NF
sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
sc.render.image_settings.file_format = "PNG"
report = {"frames": NF, "fps": FPS, "jaw_open_frames": int(sum(1 for j in jaw_track if j > 0.05)),
          "cape_hem_deg": [round(min(hem), 1), round(max(hem), 1)], "line_at_s": LINE_AT_S,
          "voice_onset_s": round(ONSET, 2), "voice_end_s": round(VEND, 2)}
json.dump(report, open(os.path.join(HERE, "build_report.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT))
print("saved", OUT, report)
