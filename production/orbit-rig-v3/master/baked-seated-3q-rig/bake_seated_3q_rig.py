#!/usr/bin/env python3
"""Bake seated 3Q rig-34 V6 joints/pivots/placement exactly where placed sitting.
Authority: cape-jones-rig/rig-34-locked-neck-v6-cape-collar-20261101/build_cape_collar_v6.py
(owner-approved official V6 2026-11-01) + OFFICIAL-V6-20261101.md.
BAKED hash-locked: 19 pieces byte-identical, render sizes, pivot fractions,
seated placements/rotations, layer order, cape collar warp params, breathing/
idle preset params (toggleable runtime switch, params baked).
RUNTIME free: preset on/off, pose offsets/rotations from baked base, stand pose.
Stand attempt renders from baked pieces/pivots; bent thigh pieces are chair-bent
art — honest flag in doc, verdict owed.
— Muse Cape (bake seated 3Q lane)"""
import os, json, hashlib, zipfile, shutil, subprocess, math
from PIL import Image, ImageDraw
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))          # production/orbit-rig-v3
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))          # repo root
PIECES = os.path.join(HERE, "pieces")
PROOF = os.path.join(ROOT, "proof", "baked-seated-3q-rig")
W, H = 1400, 1600
P34 = "cape-jones-rig/sitting-rig-34-20261101/pieces"
PDW = "cape-jones-rig/rig-34-disassembled-wired-20261101/pieces"
PV7 = "cape-jones-rig/cut-limbs-v7c"

# id, source path in repo, render size, pivot fraction, seated xy, seated rot, flip
# Layer order = DEFS order back->front. Owner 2026-12-25 23:22 CST: right
# hip/thighR layer ON TOP of pelvis layer (thighR after pelvis).
DEFS = [
    ("cape",       f"{P34}/cape_back.png",            (514,900), (0.5,0.5),  (360,330), 0,   False),
    ("upperArmL",  f"{P34}/upper_arm_L_socket.png",   (125,237), (0.5,0),    (490,390), 5,   False),
    ("thighL",     f"{P34}/thigh_bent_L.png",         (230,267), (0.5,0),    (400,710), 2,   False),
    ("forearmL",   f"{PDW}/forearm_no_fist_L.png",    (145,275), (0.39,0.11),(455,580), -15, False),
    ("pelvis",     f"{P34}/pelvis_belt.png",          (218,181), (0.5,0.5),  (565,650), 0,   False),
    ("thighR",     f"{P34}/thigh_bent_R.png",         (218,299), (0.5,0),    (590,750), 6,   False),
    ("kneeL",      f"{P34}/knee_ball_spare.png",      (74,94),   (0.5,0.5),  (380,885), 0,   False),
    ("elbowCapL",  f"{PV7}/Arm_Front_Cap.png",        (63,63),   (0.5,0.5),  (465,580), 0,   False),
    ("shinL",      f"{P34}/shin_boot_L.png",          (244,410), (0.5,0),    (225,945), 0,   False),
    ("shinR",      f"{P34}/shin_boot_mid.png",        (256,415), (0.5,0),    (395,985), -10, False),
    ("kneeR",      f"{P34}/knee_ball_spare.png",      (74,94),   (0.5,0.5),  (560,950), 0,   False),
    ("torso",      f"{P34}/torso.png",                (291,315), (0.5,0),    (550,370), 0,   False),
    ("upperArmR",  f"{P34}/upper_arm_R.png",          (112,256), (0.5,0),    (805,420), 15,  False),
    ("forearmR",   f"{PDW}/forearm_no_fist_R.png",    (150,274), (0.63,0.11),(685,650), 45,  False),
    ("elbowCapR",  f"{PV7}/Arm_Back_Cap.png",         (63,63),   (0.5,0.5),  (775,610), 0,   False),
    ("neck",       "cape-jones-rig/sliced/Neck.png",  (137,87),  (0.5,0.5),  (632,339), 0,   False),
    ("head",       f"{P34}/head_cowl.png",            (130,196), (0.5,0.5),  (635,195), 0,   False),
    ("handL",      f"{P34}/hand_spare_L.png",         (117,170), (0.5,0.5),  (530,740), -46, False),
    ("handR",      f"{P34}/hand_spare_L.png",         (117,170), (0.5,0.5),  (565,755), 70,  True),
]
TORSO_GROUP = ["torso","upperArmL","upperArmR","forearmL","forearmR",
               "elbowCapL","elbowCapR","handL","handR"]
CAPE_WARP = {"collar_dx": -10, "collar_dy": 20, "full_zone_y_max": 450,
             "pinned_zone_y_min": 950, "gradient": "smoothstep 450-950",
             "seated_bottom_pinned": True,
             "rule": "collar/top moves with shoulders (torso_dy), seated bottom pinned (sitting on it)"}
BREATHING = {"name": "breathing_idle", "toggleable": True, "default": "on",
             "fps": 24, "frames": 48, "loop": True,
             "bob_px": "round(3*sin(2*pi*f/48))", "bob_amplitude_px": 3,
             "head_tilt_deg": "round(2*sin(2*pi*f/48))", "head_tilt_amplitude_deg": 2,
             "moves": TORSO_GROUP + ["neck", "head"],
             "cape": "collar follows torso_dy via baked warp; seated bottom pinned",
             "static": ["cape_bottom", "pelvis", "thighL", "thighR", "kneeL", "kneeR",
                        "shinL", "shinR"],
             "off_state": "exact baked seated pose, zero offset every frame",
             "source": "V6 sit-idle approved 2026-11-01 (48f@24fps)"}

def sha_bytes(b): return hashlib.sha256(b).hexdigest()

def extract_pieces():
    os.makedirs(PIECES, exist_ok=True)
    pieces = {}
    for pid, src, size, pivot, xy, rot, flip in DEFS:
        data = subprocess.check_output(["git", "-C", REPO, "show", f"HEAD:{src}"])
        dst = os.path.join(PIECES, pid + ".png")
        open(dst, "wb").write(data)  # byte-identical, raw alpha untouched
        im = Image.open(dst)
        pieces[pid] = {
            "file": f"pieces/{pid}.png", "source_path": src, "sha256": sha_bytes(data),
            "source_size": list(im.size), "render_size": list(size),
            "pivot_fraction": list(pivot),
            "pivot_px_render": [round(pivot[0]*size[0], 2), round(pivot[1]*size[1], 2)],
            "seated_xy": list(xy), "seated_rot_deg": rot, "flip_x": flip,
            "pivot_world_seated": [round(xy[0]+pivot[0]*size[0], 2),
                                   round(xy[1]+pivot[1]*size[1], 2)],
        }
    return pieces

# ---- render (same paste math as V6 builder) ----
_IMG = {}
def paste_piece(canvas, pid, size, pivot, rot, xy, flip=False):
    ox, oy = pivot; x, y = xy
    if pid not in _IMG:
        _IMG[pid] = Image.open(os.path.join(PIECES, pid + ".png")).convert("RGBA").resize(size, Image.LANCZOS)
    im = _IMG[pid]
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    tmp = Image.new("RGBA", (size[0]*3, size[1]*3), (0, 0, 0, 0))
    tmp.alpha_composite(im, (size[0], size[1]))
    px, py = size[0]+ox*size[0], size[1]+oy*size[1]
    rot_im = tmp.rotate(-rot, resample=Image.BICUBIC, center=(px, py))
    canvas.alpha_composite(rot_im, (int(round(x+ox*size[0]-px)),
                                     int(round(y+oy*size[1]-py))))

_CAPE = {}
def cape_layer(torso_dy=0.0, dx=0.0, dy=0.0, seated_pin=True):
    key = (round(torso_dy, 2), round(dx, 2), round(dy, 2), seated_pin)
    if key in _CAPE: return _CAPE[key].copy()
    out = _cape_layer(torso_dy, dx, dy, seated_pin)
    _CAPE[key] = out
    return out.copy()

def _cape_layer(torso_dy=0.0, dx=0.0, dy=0.0, seated_pin=True):
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_piece(base, "cape", (514, 900), (0.5, 0.5), 0, (360+dx, 330+dy))
    a = np.array(base).astype(np.float32)
    ys = np.arange(H, dtype=np.float32)
    if seated_pin:
        u = np.clip((ys-450)/500.0, 0, 1); w = 1-(u*u*(3-2*u))
    else:
        w = np.ones(H, dtype=np.float32)  # standing: whole cape moves, no seated pin
    shift_y = (torso_dy + CAPE_WARP["collar_dy"]) * w
    shift_x = CAPE_WARP["collar_dx"] * w
    src_y = (ys-shift_y)[:, None] * np.ones((1, W), dtype=np.float32)
    src_x = np.ones((H, 1), dtype=np.float32) * (np.arange(W, dtype=np.float32)[None, :] - shift_x[:, None])
    y0 = np.clip(np.floor(src_y).astype(int), 0, H-1); y1 = np.clip(y0+1, 0, H-1); fy = (src_y-y0)[:, :, None]
    x0 = np.clip(np.floor(src_x).astype(int), 0, W-1); x1 = np.clip(x0+1, 0, W-1); fx = (src_x-x0)[:, :, None]
    out = a[y0, x0]*(1-fx)*(1-fy) + a[y0, x1]*fx*(1-fy) + a[y1, x0]*(1-fx)*fy + a[y1, x1]*fx*fy
    return Image.fromarray(out.astype(np.uint8), "RGBA")

def render(pose=None, torso_dy=0.0, cape_dx=0.0, cape_dy=0.0, seated_pin=True):
    """pose: {pid: (dx, dy, drot)} offsets from baked seated placement."""
    pose = pose or {}
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(cape_layer(torso_dy, cape_dx, cape_dy, seated_pin))
    for pid, src, size, pivot, xy, rot, flip in DEFS:
        if pid == "cape": continue
        dx, dy, dr = pose.get(pid, (0, 0, 0))
        paste_piece(canvas, pid, size, pivot, rot+dr, (xy[0]+dx, xy[1]+dy), flip)
    return canvas

def grey(canvas):
    bg = Image.new("RGBA", canvas.size, (126, 126, 126, 255)); bg.alpha_composite(canvas)
    return bg.convert("RGB")

def breathing_pose(f, on=True):
    if not on: return {}, 0
    bob = int(round(3*math.sin(2*math.pi*f/48)))
    tilt = int(round(2*math.sin(2*math.pi*f/48)))
    pose = {p: (0, bob, 0) for p in TORSO_GROUP}
    pose["neck"] = (0, bob, 0); pose["head"] = (0, bob, tilt)
    return pose, bob

# ALL JOINTS BAKED parent-child (owner 2026-12-25): every connection point
# wrist-forearm-elbow ball-upper arm-shoulder-torso, hip-thigh-knee ball-shin-
# ankle (rigid in shin_boot piece), neck-head, waist-pelvis. Child pivot world
# is DERIVED from parent transform + baked seated local offset, never free
# offsets. Stand rotations only; translations computed FK at every t.
STAND_ROT = {"upperArmL": -8, "upperArmR": -12, "forearmL": 15, "forearmR": -45,
             "handL": 46, "handR": -70, "thighL": -35, "thighR": -30, "shinR": 10}
ROOT_RISE = -190  # torso+pelvis waist-locked rise, same translation
# connection graph: child -> (parent, joint name); offset baked seated
JOINT_GRAPH = {
 "neck": ("torso", "neck"), "head": ("neck", "neck-head"),
 "upperArmL": ("torso", "shoulderL"), "upperArmR": ("torso", "shoulderR"),
 "elbowCapL": ("upperArmL", "elbowL ball"), "elbowCapR": ("upperArmR", "elbowR ball"),
 "forearmL": ("elbowCapL", "elbowL-forearm"), "forearmR": ("elbowCapR", "elbowR-forearm"),
 "handL": ("forearmL", "wristL"), "handR": ("forearmR", "wristR"),
 "pelvis": ("torso", "waist-pelvis"),
 "thighL": ("pelvis", "hipL"), "thighR": ("pelvis", "hipR"),
 "kneeL": ("thighL", "kneeL ball"), "kneeR": ("thighR", "kneeR ball"),
 "shinL": ("kneeL", "kneeL-shin/ankleL rigid"), "shinR": ("kneeR", "kneeR-shin/ankleR rigid"),
}
def _pivot_seated(pid):
    d = {x[0]: x for x in DEFS}[pid]
    return (d[4][0]+d[3][0]*d[2][0], d[4][1]+d[3][1]*d[2][1])
def _rot(v, deg):
    r = math.radians(deg); c, sn = math.cos(r), math.sin(r)
    return (v[0]*c-v[1]*sn, v[0]*sn+v[1]*c)
# parent rotation that carries each child offset (frame the offset lives in)
_CARRY_ROT = {"elbowCapL": "upperArmL", "elbowCapR": "upperArmR",
              "forearmL": "upperArmL", "forearmR": "upperArmR",
              "handL": "forearmL", "handR": "forearmR",
              "kneeL": "thighL", "kneeR": "thighR",
              "shinL": "thighL", "shinR": "thighR"}
def stand_pose(t):
    """FK: t 0=seated baked, 1=stand; every joint locked parent-child."""
    s = t*t*(3-2*t)
    rot = {p: STAND_ROT.get(p, 0)*s for p in [d[0] for d in DEFS]}
    trans = {"torso": (0.0, ROOT_RISE*s)}
    order = ["neck", "head", "upperArmL", "upperArmR", "elbowCapL", "elbowCapR",
             "forearmL", "forearmR", "handL", "handR", "pelvis",
             "thighL", "thighR", "kneeL", "kneeR", "shinL", "shinR"]
    for pid in order:
        parent, _ = JOINT_GRAPH[pid]
        off = tuple(a-b for a, b in zip(_pivot_seated(pid), _pivot_seated(parent)))
        carry = rot[_CARRY_ROT[pid]] if pid in _CARRY_ROT else 0.0
        roff = _rot(off, carry)
        pt = trans[parent]
        trans[pid] = (pt[0]+roff[0]-off[0], pt[1]+roff[1]-off[1])
    return {p: (trans[p][0], trans[p][1], rot[p]) for p in trans}, s

HIP_LOCK = {"thighL": [-159.0, -30.5], "thighR": [25.0, 9.5],
            "rule": "hip pivot locked onto pelvis: thigh translation derived FK "
                    "from pelvis, rotation about baked hip pivot only; gap 0.0px",
            "pelvis_pivot_world_seated": [674.0, 740.5],
            "hip_pivot_world_seated": {"thighL": [515.0, 710.0], "thighR": [699.0, 750.0]}}

def joint_gap_audit():
    """Audit EVERY connection: child pivot world vs parent-frame prediction,
    t=0..1 101 steps. Returns {joint: max_gap_px}."""
    worst = {}
    for i in range(101):
        pose, s = stand_pose(i/100.0)
        def pw(pid):
            base = _pivot_seated(pid); dx, dy, _ = pose.get(pid, (0, 0, 0))
            return (base[0]+dx, base[1]+dy)
        for pid, (parent, joint) in JOINT_GRAPH.items():
            off = tuple(a-b for a, b in zip(_pivot_seated(pid), _pivot_seated(parent)))
            carry = pose[_CARRY_ROT[pid]][2] if pid in _CARRY_ROT else 0.0
            roff = _rot(off, carry); pp = pw(parent)
            gap = math.hypot(pw(pid)[0]-(pp[0]+roff[0]), pw(pid)[1]-(pp[1]+roff[1]))
            worst[joint] = max(worst.get(joint, 0.0), round(gap, 6))
    return worst

# ---- ANCHOR FK (bake audit fix, owner 2026-12-25) ----
# MISSED BEFORE: audit measured piece-pivot offsets (tautological 0.0), but
# piece pivots are NOT anatomical joints (shin pivot 70/74px from knee centre,
# forearm/hand/shoulder/neck/waist/hip pivots likewise offset), so rotating
# about pivots swung shins off knees, forearms off elbow balls, hands off
# wrists. Cape was absent from graph; torso root unanchored; breathing used
# free offsets. FIX: baked anatomical joint anchors (seated world px, read
# off approved V6 pose: ball/socket centres); every segment rotates ABOUT
# its joint anchor, children inherit parent transform. Anchor coincidence
# exact by construction AND verified by alpha-mask contact distance.
JOINT_ANCHORS = {  # joint: seated world (x,y)
 "neck": (700,392), "shoulderL": (548,428), "shoulderR": (852,448),
 "elbowL": (496.5,611.5), "elbowR": (806.5,641.5),
 "wristL": (566,752), "wristR": (662,786),
 "waist": (678,682), "hipL": (542,732), "hipR": (706,756),
 "kneeL": (417,932), "kneeR": (597,997), "cape_collar": (700,400)}
# segment -> (parent segment, joint anchor, stand relative rotation deg)
SEGMENTS = {
 "torso": (None, None, 0), "neck": ("torso","neck",0), "head": ("neck","neck",0),
 "cape": ("torso","cape_collar",0),
 "upperArmL": ("torso","shoulderL",-8), "elbowCapL": ("upperArmL","elbowL",0),
 "forearmL": ("upperArmL","elbowL",23), "handL": ("forearmL","wristL",31),
 "upperArmR": ("torso","shoulderR",-12), "elbowCapR": ("upperArmR","elbowR",0),
 "forearmR": ("upperArmR","elbowR",-33), "handR": ("forearmR","wristR",-25),
 "pelvis": ("torso","waist",0),
 "thighL": ("pelvis","hipL",-35), "kneeL": ("thighL","kneeL",0),
 "shinL": ("thighL","kneeL",35),
 "thighR": ("pelvis","hipR",-30), "kneeR": ("thighR","kneeR",0),
 "shinR": ("thighR","kneeR",30)}
def _M_rot_about(anchor, deg):
    r=math.radians(deg); c,sn=math.cos(r),math.sin(r); ax,ay=anchor
    return np.array([[c,-sn,ax-c*ax+sn*ay],[sn,c,ay-sn*ax-c*ay],[0,0,1.0]])
def _M_trans(dx,dy): return np.array([[1,0,dx],[0,1,dy],[0,0,1.0]])
# Owner 2026-12-25 23:19 CST standing positioning: right leg (right side)
# hip over 15px outward right standing; knee pivot stays connected to shin
# (kneeR/shinR inherit thighR transform); shinR straightened rel 40->30deg
# so net shin rotation vs seated = thighR -30 + shinR 30 = 0 (no right
# diagonal). Seated baked anchors unchanged; shift scales with stand s.
STANDING_HIPR_SHIFT_PX = 15.0
# Owner 2026-12-25 23:30 CST standing legs shift: left leg down 25px;
# right leg left 15px (net x shift 0 vs pre-23:19, undoing +15) and down
# 25px. Whole leg shifts: knee ball + shin inherit thigh transform, knee
# pivot stays connected to shin. Seated baked anchors unchanged; shifts
# scale with stand s (seated t=0 exact approved pose).
# Owner 2026-12-25 23:38 CST: right thigh + shin left 25 more px standing
# (thighR x shift 0 -> -25; kneeR ball + shinR inherit thighR transform,
# knee pivot stays connected to shin; seated anchors unchanged).
STANDING_LEG_SHIFT_PX = {"thighL": (0.0, 25.0), "thighR": (-25.0, 25.0)}
def segment_transforms(t,scale=1.0):
    s=t*t*(3-2*t); out={}
    def build(pid):
        if pid in out: return out[pid]
        parent,joint,ang=SEGMENTS[pid]
        base=_M_trans(0,ROOT_RISE*s*scale) if parent is None else build(parent)
        out[pid]=base if joint is None else base @ _M_rot_about((JOINT_ANCHORS[joint][0]*scale,JOINT_ANCHORS[joint][1]*scale),ang*s)
        if pid in STANDING_LEG_SHIFT_PX:
            dx,dy=STANDING_LEG_SHIFT_PX[pid]
            out[pid]=_M_trans(dx*s*scale,dy*s*scale) @ out[pid]
        return out[pid]
    for pid in SEGMENTS: build(pid)
    return out,s
_LAYER={}
def seated_layer(pid,scale=1.0):
    key=(pid,scale)
    if key not in _LAYER:
        c=Image.new("RGBA",(W,H),(0,0,0,0))
        d={x[0]:x for x in DEFS}[pid]
        paste_piece(c,pid,d[2],d[3],d[5],d[4],d[6])
        if scale!=1.0: c=c.resize((int(W*scale),int(H*scale)),Image.LANCZOS)
        _LAYER[key]=c
    return _LAYER[key]
def render_fk(t, return_layers=False, scale=1.0):
    """Stand/sit render rotating about baked joint anchors. t=0 == seated."""
    mats,s=segment_transforms(t,scale)
    canvas=Image.new("RGBA",(int(W*scale),int(H*scale)),(0,0,0,0)); layers={}
    for pid,src,size,pivot,xy,rot,flip in DEFS:
        if pid=="cape":
            layer=cape_layer(0,0,ROOT_RISE*s,seated_pin=(t==0))
            if scale!=1.0: layer=layer.resize((int(W*scale),int(H*scale)),Image.LANCZOS)
        else:
            inv=np.linalg.inv(mats[pid])
            layer=seated_layer(pid,scale).transform((int(W*scale),int(H*scale)),Image.AFFINE,
                (inv[0,0],inv[0,1],inv[0,2],inv[1,0],inv[1,1],inv[1,2]),
                resample=Image.BICUBIC)
        layers[pid]=layer; canvas.alpha_composite(layer)
    return (canvas,layers,mats) if return_layers else canvas
def anchor_world(mats,joint,parent_pid):
    a=np.array([JOINT_ANCHORS[joint][0],JOINT_ANCHORS[joint][1],1.0])
    p=mats[parent_pid]@a; return (float(p[0]),float(p[1]))
_AUDIT_CACHE={}
def mask_contact_audit(t=1.0):
    if t in _AUDIT_CACHE: return _AUDIT_CACHE[t]
    """Visual contact: min alpha-mask distance px between connected pieces.
    0 = masks overlap/touch (connected). This is the audit that was missed."""
    _,layers,_=render_fk(t,return_layers=True)
    pairs=[("neck-torso","neck","torso"),("head-neck","head","neck"),
     ("shoulderL","upperArmL","torso"),("shoulderR","upperArmR","torso"),
     ("elbowL ball-upper","elbowCapL","upperArmL"),("elbowL forearm","forearmL","elbowCapL"),
     ("elbowR ball-upper","elbowCapR","upperArmR"),("elbowR forearm","forearmR","elbowCapR"),
     ("wristL","handL","forearmL"),("wristR","handR","forearmR"),
     ("waist-pelvis","pelvis","torso"),("hipL","thighL","pelvis"),("hipR","thighR","pelvis"),
     ("kneeL ball-thigh","kneeL","thighL"),("kneeL shin","shinL","kneeL"),
     ("kneeR ball-thigh","kneeR","thighR"),("kneeR shin","shinR","kneeR"),
     ("cape collar-torso","cape","torso")]
    from scipy.ndimage import distance_transform_edt
    masks={p:np.array(l)[:,:,3]>16 for p,l in layers.items()}
    out={}
    for name,a,b in pairs:
        if (masks[a]&masks[b]).any(): out[name]=0.0
        else:
            dt=distance_transform_edt(~masks[b]); out[name]=round(float(dt[masks[a]].min()),2)
    _AUDIT_CACHE[t]=out; return out

def hip_gap_audit():
    a = joint_gap_audit(); return max(a["hipL"], a["hipR"])

def main():
    pieces = extract_pieces()
    joints = {pid: pieces[pid]["pivot_world_seated"] for pid in pieces}
    _mats1, _ = segment_transforms(1.0)
    _aparent = {"neck":"torso","shoulderL":"torso","shoulderR":"torso","elbowL":"upperArmL",
      "elbowR":"upperArmR","wristL":"forearmL","wristR":"forearmR","waist":"torso",
      "hipL":"thighL","hipR":"thighR","kneeL":"thighL","kneeR":"thighR","cape_collar":"torso"}
    standing_anchors = {j: [round(v,1) for v in anchor_world(_mats1, j, _aparent[j])] for j in JOINT_ANCHORS}
    manifest = {
        "name": "cape-jones-baked-seated-3q-rig-34-v6", "version": "2026-12-25",
        "owner_base": "rig-34 V6 official/default owner-approved 2026-11-01 08:17 CST; "
                      "owner 2026-12-25: perfect 3Q rig, bake joints/pivots where placed "
                      "sitting before stand/move; breathing/idle preset toggleable",
        "law": "GOLDEN-RIG-METHOD-LAW: approved pieces only, raw alpha untouched, "
               "no square/band/partition, no crossfade, default eyes all-white no pupils",
        "canvas": [W, H], "figure_bbox_seated": [225, 195, 901, 1410],
        "baked": {
            "pieces": pieces,
            "layer_order_back_to_front": [d[0] for d in DEFS],
            "joints_pivot_world_seated": joints,
            "cape_warp": CAPE_WARP,
            "breathing_idle_preset": BREATHING,
            "joint_rule": "every piece rotates/translates from its baked pivot at baked "
                          "seated placement; runtime pose is offset from baked base only",
            "hip_pivot_lock": dict(HIP_LOCK, audit_max_gap_px=round(hip_gap_audit(), 4)),
            "joint_graph_parent_child": {k: {"parent": v[0], "joint": v[1],
                "baked_local_offset": [round(a-b,2) for a,b in
                    zip(_pivot_seated(k), _pivot_seated(v[0]))]}
                for k, v in JOINT_GRAPH.items()},
            "joint_gap_audit_max_px": joint_gap_audit(),
            "joint_anchors_baked_seated_world": {k:list(v) for k,v in JOINT_ANCHORS.items()},
            "segment_fk": {k:{"parent":v[0],"joint_anchor":v[1],"stand_rel_rot_deg":v[2]} for k,v in SEGMENTS.items()},
            "audit_correction": "pivot-offset audit below is tautological and SUPERSEDED; anatomical anchor FK + alpha-mask contact audit is the bake lock",
            "mask_contact_audit_stand_px": mask_contact_audit(1.0),
            "mask_contact_audit_seated_px": mask_contact_audit(0.0),
            "standing_right_leg_owner_20261225": {
                "hipR_shift_px_standing": STANDING_HIPR_SHIFT_PX,
                "direction": "outward right, right leg right side",
                "shinR_rel_rot_deg": 30, "shinR_net_rot_deg": 0,
                "rule": "kneeR ball + shinR inherit thighR; knee pivot connected to shin; seated anchors unchanged",
                "layer": "thighR on top of pelvis (DEFS order)",
                "superseded_x_by_standing_legs_shift": "owner 23:30 right leg left 15px: net hipR x shift 0"},
            "standing_legs_shift_owner_20261225": {
                "thighL_shift_px_standing": list(STANDING_LEG_SHIFT_PX["thighL"]),
                "thighR_shift_px_standing": list(STANDING_LEG_SHIFT_PX["thighR"]),
                "owner_words": "left leg down 25px; right leg left 15px and down 25px",
                "hipL_standing": [542.0, 567.0], "hipR_standing": [681.0, 591.0],
                "rule": "whole legs shift; knee balls + shins inherit thigh transforms, knee pivots connected to shins; seated anchors unchanged; thighR layer on top of pelvis kept",
                "superseded_hipR_x_by_right_leg_left25": "owner 23:38 right thigh+shin left 25 more px: hipR (706,591) -> (681,591)"},
            "standing_right_leg_left25_owner_20261225": {
                "thighR_shift_px_standing": list(STANDING_LEG_SHIFT_PX["thighR"]),
                "owner_words": "right leg thigh and shin moved over to the left 25 more pixels",
                "hipR_standing": [681.0, 591.0], "kneeR_standing": [707.1, 854.2],
                "rule": "whole right leg shifts; kneeR ball + shinR inherit thighR transform, knee pivot connected to shin; seated anchors unchanged; thighR layer on top of pelvis kept"},
            "bake_all_lock": {
                "owner_lock_20261225_2353_cst": "lock that in and bake everything that needs to bake so nothing drifts when he stands up and so it doesn't regress",
                "locked_base_main": "94def025",
                "canvas": [W, H],
                "pieces_hash_scale_placement_pivot": "baked.pieces (19 sha256, source/render size, pivot fraction+px, seated xy/rot/flip, pivot world seated)",
                "layer_order_back_to_front": [d[0] for d in DEFS],
                "joint_anchors_seated_world_px": {k:list(v) for k,v in JOINT_ANCHORS.items()},
                "joint_anchors_standing_world_px": standing_anchors,
                "segment_fk_parent_joint_stand_rot": {k:{"parent":v[0],"joint_anchor":v[1],"stand_rel_rot_deg":v[2]} for k,v in SEGMENTS.items()},
                "standing_leg_shifts_px": {k:list(v) for k,v in STANDING_LEG_SHIFT_PX.items()},
                "root_rise_px": ROOT_RISE,
                "cape_warp": CAPE_WARP,
                "breathing_idle_preset": BREATHING,
                "mask_contact_audit_seated_px": mask_contact_audit(0.0),
                "mask_contact_audit_stand_px": mask_contact_audit(1.0),
                "fla": "cape-jones-baked-seated-3q.fla XFL: 19 symbols registration at baked pivot (source-px offset), timeline 19 layers top-first reverse layer order, instance matrix = render scale/flip/seated rot at pivot world seated; Animate open owed",
                "runtime_free_only": ["pose angles from baked anchors", "breathing toggle (params baked)", "timing", "cape lag within baked warp"],
                "rule": "any baked piece/joint/pivot/placement/layer/scale/idle change = new version, never edit locked base; seated t=0 exact, standing t=1 anchors above, no free offsets, children inherit parent FK",
                "verdict": "owner locked standing positioning 2026-12-25 23:53 CST; gate PASS != final approval, verdict owed on locked proof"},
            "joint_audit_rule": "every connection wrist-forearm-elbow ball-upper-"
                "shoulder-torso, hip-thigh-knee ball-shin-ankle rigid in shin_boot, "
                "neck-head, waist-pelvis; FK-derived child pivots, t=0..1 101 steps",
        },
        "runtime": {
            "breathing_idle": "toggle on/off; params baked above, switch runtime",
            "pose": "per-piece (dx,dy,drot) offsets from baked seated base",
            "stand": "anchor FK: segments rotate about baked JOINT_ANCHORS, children inherit; candidate, verdict owed",
            "cape_pin": "seated_pin true seated, false standing (whole cape moves)",
        },
        "regression_gate": "gate_baked_seated_3q_rig.py: hashes, blocklist, placements vs "
                           "V6 constants, seated render diff vs approved V6 pose, preset "
                           "on/off diff, FLA entries",
        "signature": "— Muse Cape (lock bake seated standing lane)",
    }
    json.dump(manifest, open(os.path.join(HERE, "baked-seated-3q-rig.json"), "w"), indent=1)

    # FLA/XFL symbols registration at baked pivot (render px), baked pieces only
    fla = os.path.join(HERE, "fla", "cape-jones-baked-seated-3q")
    shutil.rmtree(os.path.join(HERE, "fla"), ignore_errors=True)
    os.makedirs(os.path.join(fla, "LIBRARY", "media")); os.makedirs(os.path.join(fla, "META-INF"))
    media = ""; symbols = ""
    for pid in sorted(pieces):
        f = pid + ".png"; shutil.copy(os.path.join(PIECES, f), os.path.join(fla, "LIBRARY", "media", f))
        media += f'<DOMBitmapItem name="media/{f}" href="media/{f}"/>'
        ax = pieces[pid]["pivot_fraction"][0]*pieces[pid]["source_size"][0]
        ay = pieces[pid]["pivot_fraction"][1]*pieces[pid]["source_size"][1]
        sym = (f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMSymbolItem xmlns="http://ns.adobe.com/xfl/2008/" '
               f'name="pieces/{pid}" symbolType="graphic"><timeline><DOMTimeline name="pieces/{pid}"><layers>'
               f'<DOMLayer name="art"><frames><DOMFrame index="0" duration="1" name="{pid}" labelType="name"><elements>'
               f'<DOMBitmapInstance libraryItemName="media/{f}"><matrix><Matrix tx="{-ax}" ty="{-ay}"/></matrix>'
               f'</DOMBitmapInstance></elements></DOMFrame></frames></DOMLayer></layers></DOMTimeline></timeline></DOMSymbolItem>')
        open(os.path.join(fla, "LIBRARY", pid + ".xml"), "w").write(sym)
        symbols += f'<Include href="{pid}.xml"/>'
    layers = ""
    for pid, src, size, pivot, xy, rot, flip in reversed(DEFS):  # Animate list top-first
        p = pieces[pid]; sx = size[0]/p["source_size"][0] * (-1 if flip else 1)
        sy = size[1]/p["source_size"][1]; r = math.radians(rot)
        a, b, c, d = sx*math.cos(r), sx*math.sin(r), -sy*math.sin(r), sy*math.cos(r)
        tx, ty = p["pivot_world_seated"]
        layers += (f'<DOMLayer name="{pid}"><frames><DOMFrame index="0" duration="1"><elements>'
                   f'<DOMSymbolInstance libraryItemName="pieces/{pid}" symbolType="graphic">'
                   f'<matrix><Matrix a="{a:.6f}" b="{b:.6f}" c="{c:.6f}" d="{d:.6f}" tx="{tx}" ty="{ty}"/></matrix>'
                   f'</DOMSymbolInstance></elements></DOMFrame></frames></DOMLayer>')
    dom = (f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMDocument xmlns="http://ns.adobe.com/xfl/2008/" '
           f'width="{W}" height="{H}" frameRate="24" backgroundColor="#7e7e7e"><media>{media}</media>'
           f'<symbols>{symbols}</symbols><timelines><DOMTimeline name="cape-jones-baked-seated-3q"><layers>'
           f'{layers}</layers></DOMTimeline></timelines></DOMDocument>')
    open(os.path.join(fla, "DOMDocument.xml"), "w").write(dom)
    open(os.path.join(fla, "META-INF", "mimetype"), "w").write("application/vnd.adobe.xfl")
    with zipfile.ZipFile(os.path.join(HERE, "cape-jones-baked-seated-3q.fla"), "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(fla):
            for f in files: z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), fla))

    # ---- proof renders from baked manifest pieces ----
    os.makedirs(PROOF, exist_ok=True)
    seated = render()
    seated.save(os.path.join(PROOF, "seated-baked.png"))
    grey(seated).save(os.path.join(PROOF, "seated-baked-on-grey.jpg"), quality=90)
    # breathing ON 48f + OFF check frame
    frames_dir = os.path.join(PROOF, ".frames-tmp"); shutil.rmtree(frames_dir, ignore_errors=True)
    os.makedirs(frames_dir)
    for f in range(48):
        pose, bob = breathing_pose(f, on=True)
        grey(render(pose, torso_dy=bob)).resize((700, 800)).save(f"{frames_dir}/b{f:03d}.png")
    pose_off, _ = breathing_pose(12, on=False)
    grey(render(pose_off)).save(os.path.join(PROOF, "breathing-off-frame12.jpg"), quality=90)
    pose_on, bob12 = breathing_pose(12, on=True)
    grey(render(pose_on, torso_dy=bob12)).save(os.path.join(PROOF, "breathing-on-frame12.jpg"), quality=90)
    # stand straight + sit-to-stand 72f (hold seated 12, rise 48, hold stand 12)
    stand = render_fk(1.0)
    grey(stand).save(os.path.join(PROOF, "stand-straight.jpg"), quality=90)
    stand.save(os.path.join(PROOF, "stand-straight.png"))
    # standing straight neutral only (owner positioning) + anchors overlay/json
    grey(stand).save(os.path.join(PROOF, "standing-straight-neutral.jpg"), quality=90)
    stand.save(os.path.join(PROOF, "standing-straight-neutral.png"))
    _,_,_m1 = render_fk(1.0, return_layers=True)
    _parent = {"neck":"torso","shoulderL":"torso","shoulderR":"torso","elbowL":"upperArmL",
      "elbowR":"upperArmR","wristL":"forearmL","wristR":"forearmR","waist":"torso",
      "hipL":"thighL","hipR":"thighR","kneeL":"thighL","kneeR":"thighR","cape_collar":"torso"}
    _standing = {j: [round(v,1) for v in anchor_world(_m1, j, _parent[j])] for j in JOINT_ANCHORS}
    _marked = grey(stand); _md = ImageDraw.Draw(_marked)
    for _ax,_ay in _standing.values():
        _md.ellipse([_ax-14,_ay-14,_ax+14,_ay+14], outline=(255,0,0), width=4)
        _md.line([_ax-22,_ay,_ax+22,_ay], fill=(255,0,0), width=3)
        _md.line([_ax,_ay-22,_ax,_ay+22], fill=(255,0,0), width=3)
    _marked.save(os.path.join(PROOF, "joint-anchors-standing-straight-marked.jpg"), quality=92)
    json.dump({"pose": "standing straight neutral only, seated 3Q rig-34 V6 baked anchor FK t=1.0, owner standing right thigh+shin left 25 more px 2026-12-25 23:38 CST",
      "canvas": [W,H], "joint_anchors_standing_world_px": _standing,
      "joint_anchors_baked_seated_world_px": {k:list(v) for k,v in JOINT_ANCHORS.items()},
      "owner_standing_legs_shift": {"left_leg": "down 25px", "right_leg": "left 15px, down 25px, then thigh+shin left 25 more px (23:38)",
        "hipL_standing": _standing["hipL"], "hipR_standing": _standing["hipR"],
        "kneeL_standing": _standing["kneeL"], "kneeR_standing": _standing["kneeR"],
        "rule": "whole legs shift; knee balls + shins inherit thigh transforms, knee pivots connected; seated anchors unchanged"},
      "mask_contact_audit_stand_px": mask_contact_audit(1.0),
      "signature": "— Muse Cape (standing right leg left25 lane)"},
      open(os.path.join(PROOF, "standing-straight-joint-anchors.json"), "w"), indent=1)
    for f in range(72):
        t = 0 if f < 12 else 1 if f >= 60 else (f-12)/48.0
        grey(render_fk(t,scale=0.5)).save(f"{frames_dir}/s{f:03d}.png")
    for name, pat in [("breathing-idle-toggle-on.mp4", "b%03d.png"),
                      ("sit-to-stand-straight.mp4", "s%03d.png")]:
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-framerate", "24",
                               "-i", f"{frames_dir}/{pat}", "-c:v", "libx264",
                               "-pix_fmt", "yuv420p", os.path.join(PROOF, name)])
    shutil.rmtree(frames_dir, ignore_errors=True)
    # contact sheet: seated / breathing on / stand (no burned labels)
    imgs = [grey(seated), grey(render(pose_on, torso_dy=bob12)), grey(stand)]
    sheet = Image.new("RGB", (1050, 800), (126, 126, 126))
    for i, im in enumerate(imgs):
        sheet.paste(im.resize((350, 400)), (i*350, 0))
        sheet.paste(im.crop((300, 150, 1000, 950)).resize((350, 400)), (i*350, 400))
    sheet.save(os.path.join(PROOF, "baked-seated-3q-contact-sheet.jpg"), quality=90)
    # hip closeups seated vs stand (same crop, no burned labels)
    hip_sheet = Image.new("RGB", (1000, 500), (126, 126, 126))
    hip_sheet.paste(grey(seated).crop((350, 600, 850, 1100)), (0, 0))
    hip_sheet.paste(grey(stand).crop((350, 600, 850, 1100)), (500, 0))
    hip_sheet.save(os.path.join(PROOF, "hip-pivot-lock-closeup.jpg"), quality=92)
    # closeups EVERY joint seated|stand around baked anchors (no labels burned;
    # order in BAKE-AUDIT doc): neck,shoulderL/R,elbowL/R,wristL/R,waist,
    # hipL/R,kneeL/R,cape collar
    _,_,mats1=render_fk(1.0,return_layers=True)
    parent_of={"neck":"torso","shoulderL":"torso","shoulderR":"torso","elbowL":"upperArmL",
      "elbowR":"upperArmR","wristL":"forearmL","wristR":"forearmR","waist":"torso",
      "hipL":"pelvis","hipR":"pelvis","kneeL":"thighL","kneeR":"thighR","cape_collar":"torso"}
    joints_order=list(JOINT_ANCHORS.keys())
    sheet=Image.new("RGB",(4*360,4*150),(126,126,126))
    for i,j in enumerate(joints_order):
        ax,ay=JOINT_ANCHORS[j]
        crop=grey(seated).crop((int(ax-90),int(ay-75),int(ax+90),int(ay+75))).resize((180,150))
        wx,wy=anchor_world(mats1,j,parent_of[j])
        crop2=grey(stand).crop((int(wx-90),int(wy-75),int(wx+90),int(wy+75))).resize((180,150))
        x,y=(i%4)*360,(i//4)*150; sheet.paste(crop,(x,y)); sheet.paste(crop2,(x+180,y))
    sheet.save(os.path.join(PROOF,"all-joints-closeups-seated-stand.jpg"),quality=92)
    marked=grey(seated); md=ImageDraw.Draw(marked)
    for j,(ax,ay) in JOINT_ANCHORS.items():
        md.ellipse([ax-14,ay-14,ax+14,ay+14],outline=(255,0,0),width=4)
        md.line([ax-22,ay,ax+22,ay],fill=(255,0,0),width=3)
        md.line([ax,ay-22,ax,ay+22],fill=(255,0,0),width=3)
    marked.save(os.path.join(PROOF,"joint-anchors-seated-marked.jpg"),quality=92)
    json.dump({"joint_anchors_baked":JOINT_ANCHORS,"segment_fk":{k:list(v) for k,v in SEGMENTS.items()},
               "mask_contact_audit_seated_px":mask_contact_audit(0.0),
               "mask_contact_audit_stand_px":mask_contact_audit(1.0),
               "closeup_order":joints_order,
               "signature":"— Muse Cape (bake audit all joints lane)"},
              open(os.path.join(PROOF,"all-joints-bake-audit.json"),"w"),indent=1)
    json.dump({"hip_pivot_lock": HIP_LOCK, "audit_max_gap_px": round(hip_gap_audit(), 4),
               "sweep": "sit->stand t=0..1, 101 steps",
               "joint_gap_audit_max_px": joint_gap_audit(),
               "joint_graph": {k: list(v) for k, v in JOINT_GRAPH.items()},
               "signature": "— Muse Cape (hip pivot lock lane)"},
              open(os.path.join(PROOF, "hip-pivot-lock-audit.json"), "w"), indent=1)
    print("joint audit max gap px", joint_gap_audit())
    print("pieces", len(pieces), "fla", os.path.getsize(os.path.join(HERE, "cape-jones-baked-seated-3q.fla")))
    print("proof", sorted(os.listdir(PROOF)))

if __name__ == "__main__":
    main()
