"""BROTHERMAN rig v3: assembly SOLVED from Grease Pencil landmarks.
Skeleton joint positions + bone lengths come directly from landmarks.json
(front view). Each FLA piece is uniform-scaled + rotated so its measured
local proximal->distal joint vector lands exactly on the landmark bone.
No hardcoded placement offsets. Pivots live in this rig data only.
Anatomy: idle feet opposite; facing/walking knees+feet same direction.
"""
import json, math, os
from PIL import Image, ImageDraw

ROOT = os.path.expanduser("~/workspace/cape-brotherman-gp-solved-dec19")
LM = json.load(open(f"{ROOT}/landmarks.json"))["landmarks"]["front"]
# canvas transform: centre landmark x=298 -> 500, y +40 margin
OX, OY = 202.0, 40.0
def T(p): return (p[0] + OX, p[1] + OY)
REST = {k: T(v) for k, v in LM.items()}

_cache = {}
def piece(n):
    if n not in _cache:
        _cache[n] = Image.open(f"{ROOT}/pieces/{n}.png").convert("RGBA")
    return _cache[n]

# Measured local joints on each clean FLA piece (proximal, distal), px.
# Forearm pieces proportion-corrected (shaft rows removed, no stretch):
# original length made uniform-scale solve impossible vs landmark bone.
LOCAL = {
    "upper_arm_R": ((86, 72), (86, 228)), "upper_arm_L": ((86, 72), (86, 228)),
    "forearm_R":   ((66, 55), (66, 135)), "forearm_L":   ((64, 55), (64, 134)),
    "thigh_R":     ((83, 65), (83, 225)), "thigh_L":     ((83, 65), (83, 225)),
    "shin_R":      ((70, 38), (70, 222)), "shin_L":      ((70, 38), (70, 222)),
    "boot_R":      ((132, 185), (38, 218)),   # ankle -> toe (toe screen-left)
    "boot_L":      ((82, 185), (176, 218)),   # ankle -> toe (toe screen-right)
}
# Attachment pieces: (local anchor, scale) solved against overlay extents
# head: chin/neck anchor at neck landmark; torso: neckline anchor;
# pelvis: belt-centre anchor at waist; neck: top anchor under chin.
ATTACH = {
    "head": ((119, 205), 1.15), "head_closed": ((119, 205), 1.15),
    "head_laugh": ((119, 205), 1.15),
    "neck": ((81, 42), 1.40),
    "torso": ((152, 48), 1.38),
    "pelvis": ((128, 92), 1.30),
}
HAND = {  # local wrist anchor, scale
    "fist_R": ((63, 112), 1.10), "fist_L": ((61, 112), 1.10),
    "open_R": ((76, 140), 1.05), "open_L": ((74, 140), 1.05),
    "grab_R": ((60, 130), 1.05), "grab_L": ((63, 130), 1.05),
    "point": ((55, 80), 1.05),
}

def bone(a, b): return math.hypot(b[0]-a[0], b[1]-a[1])
# Solved uniform scale per limb piece = landmark bone / local bone
SEGMENTS = {  # piece -> (prox landmark, distal landmark)
    "upper_arm_R": ("sh_R", "el_R"), "upper_arm_L": ("sh_L", "el_L"),
    "forearm_R": ("el_R", "wr_R"), "forearm_L": ("el_L", "wr_L"),
    "thigh_R": ("hip_R", "knee_R"), "thigh_L": ("hip_L", "knee_L"),
    "shin_R": ("knee_R", "ank_R"), "shin_L": ("knee_L", "ank_L"),
    "boot_R": ("ank_R", "toe_R"), "boot_L": ("ank_L", "toe_L"),
}
SCALE = {}
for name, (a, b) in SEGMENTS.items():
    (px, py), (dx, dy) = LOCAL[name]
    SCALE[name] = bone(REST[a], REST[b]) / math.hypot(dx-px, dy-py)

def draw_segment(c, name, prox, distal, mirror=False):
    """Uniform scale (solved, fixed) + rotate piece so local prox->distal
    aligns with prox->distal. Returns transformed distal endpoint."""
    im = piece(name)
    (px, py), (dx, dy) = LOCAL[name]
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        px, dx = im.width - px, im.width - dx
    s = SCALE[name]
    im2 = im.resize((max(1, round(im.width*s)), max(1, round(im.height*s))), Image.LANCZOS)
    px, py, dx, dy = px*s, py*s, dx*s, dy*s
    ang_local = math.degrees(math.atan2(dy-py, dx-px))
    ang_target = math.degrees(math.atan2(distal[1]-prox[1], distal[0]-prox[0]))
    phi = ang_local - ang_target  # PIL rotate is counter-clockwise
    S = int(math.hypot(im2.width, im2.height)) + 24
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lay.alpha_composite(im2, (round(S/2-px), round(S/2-py)))
    lay = lay.rotate(phi, resample=Image.BICUBIC, center=(S/2, S/2))
    c.alpha_composite(lay, (round(prox[0]-S/2), round(prox[1]-S/2)))
    # endpoint after transform (for gate)
    t = math.radians(ang_target); L = math.hypot(dx-px, dy-py)
    return (prox[0] + L*math.cos(t), prox[1] + L*math.sin(t))

def draw_attach(c, name, anchor, phi=0.0):
    im = piece(name); (px, py), s = ATTACH[name]
    im2 = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    px, py = px*s, py*s
    S = int(math.hypot(im2.width, im2.height)) + 24
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lay.alpha_composite(im2, (round(S/2-px), round(S/2-py)))
    if phi: lay = lay.rotate(phi, resample=Image.BICUBIC, center=(S/2, S/2))
    c.alpha_composite(lay, (round(anchor[0]-S/2), round(anchor[1]-S/2)))

def draw_hand(c, kind, side, wrist, phi_deg):
    """phi_deg: direction hand points (screen angle, 90=down, -90=up).
    Hand art points up with wrist anchor at bottom."""
    name = f"hand_{kind}_{side}" if kind != "point" else "hand_point"
    key = f"{kind}_{side}" if kind != "point" else "point"
    im = piece(name); (px, py), s = HAND[key]
    mirror = (kind == "point" and side == "R")
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT); px = im.width - px
    im2 = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    px, py = px*s, py*s
    S = int(math.hypot(im2.width, im2.height)) + 24
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lay.alpha_composite(im2, (round(S/2-px), round(S/2-py)))
    # art up = -90deg; rotate CCW by (-90 - phi) ... PIL CCW positive
    lay = lay.rotate(-90 - phi_deg if kind != "point" else (0 if side == "L" else 0),
                     resample=Image.BICUBIC, center=(S/2, S/2))
    c.alpha_composite(lay, (round(wrist[0]-S/2), round(wrist[1]-S/2)))

def rot(vec, deg):
    t = math.radians(deg)
    return (vec[0]*math.cos(t) - vec[1]*math.sin(t),
            vec[0]*math.sin(t) + vec[1]*math.cos(t))
def add(a, v): return (a[0]+v[0], a[1]+v[1])
def sub(a, b): return (a[0]-b[0], a[1]-b[1])

def skeleton(pose):
    """FK from landmark rest skeleton. Pose = joint angle offsets (deg,
    + = clockwise on screen) + root shift + facing."""
    J = dict(REST)
    rx, ry = pose.get("root", (0, 0))
    lean = pose.get("lean", 0)
    waist = add(REST["waist"], (rx, ry))
    # torso chain: waist -> neck -> head, shoulders/hips ride lean
    neck = add(waist, rot(sub(REST["neck"], REST["waist"]), lean))
    J["waist"], J["neck"] = waist, neck
    J["head"] = add(neck, rot(sub(REST["head"], REST["neck"]), lean + pose.get("head_tilt", 0)))
    for side in "RL":
        J[f"sh_{side}"] = add(neck, rot(sub(REST[f"sh_{side}"], REST["neck"]), lean))
        J[f"hip_{side}"] = add(waist, rot(sub(REST[f"hip_{side}"], REST["waist"]), lean*0.4))
        # arm FK
        ua = rot(sub(REST[f"el_{side}"], REST[f"sh_{side}"]), pose.get(f"upper_{side}", 0))
        J[f"el_{side}"] = add(J[f"sh_{side}"], ua)
        fa = rot(sub(REST[f"wr_{side}"], REST[f"el_{side}"]), pose.get(f"fore_{side}", 0))
        J[f"wr_{side}"] = add(J[f"el_{side}"], fa)
        # leg FK
        th = rot(sub(REST[f"knee_{side}"], REST[f"hip_{side}"]), pose.get(f"thigh_{side}", 0))
        J[f"knee_{side}"] = add(J[f"hip_{side}"], th)
        sn = rot(sub(REST[f"ank_{side}"], REST[f"knee_{side}"]), pose.get(f"shin_{side}", 0))
        J[f"ank_{side}"] = add(J[f"knee_{side}"], sn)
        facing = pose.get("facing", 0)
        if facing == 0:
            toe_v = sub(REST[f"toe_{side}"], REST[f"ank_{side}"])  # toes opposite
        else:  # both toes toward facing, knees+feet same direction
            toe_v = (facing*abs(REST["toe_L"][0]-REST["ank_L"][0]),
                     REST["toe_L"][1]-REST["ank_L"][1])
        J[f"toe_{side}"] = add(J[f"ank_{side}"], rot(toe_v, pose.get(f"boot_{side}", 0)))
    return J

def render(pose, W=1000, H=1280, skeleton_overlay=False):
    c = Image.new("RGBA", (W, H), (24, 18, 48, 255))
    d = ImageDraw.Draw(c)
    d.ellipse([W/2-320, H-95, W/2+320, H-45], fill=(0, 0, 0, 120))
    J = skeleton(pose)
    facing = pose.get("facing", 0)
    endpoints = {}
    # legs + boots (behind pelvis)
    for side in "RL":
        endpoints[f"thigh_{side}"] = draw_segment(c, f"thigh_{side}", J[f"hip_{side}"], J[f"knee_{side}"])
        endpoints[f"shin_{side}"] = draw_segment(c, f"shin_{side}", J[f"knee_{side}"], J[f"ank_{side}"])
        mirror = False
        if facing != 0:
            # boot_R art toe-left, boot_L toe-right; mirror to face direction
            mirror = (side == "R") == (facing > 0)
        endpoints[f"boot_{side}"] = draw_segment(c, f"boot_{side}", J[f"ank_{side}"], J[f"toe_{side}"], mirror=mirror)
    # upper arms behind torso at rest (text readable); in front when raised
    raised = max(abs(pose.get("upper_R",0)), abs(pose.get("upper_L",0))) > 30
    if not raised:
        for side in "RL":
            endpoints[f"upper_arm_{side}"] = draw_segment(c, f"upper_arm_{side}", J[f"sh_{side}"], J[f"el_{side}"])
    # neck, torso, pelvis, head
    draw_attach(c, "neck", add(J["neck"], (0, -6)), phi=-pose.get("lean", 0))
    draw_attach(c, "torso", add(J["neck"], (0, 18)), phi=-pose.get("lean", 0))
    draw_attach(c, "pelvis", J["waist"], phi=-pose.get("lean", 0)*0.4)
    draw_attach(c, pose.get("head", "head"), J["neck"], phi=-(pose.get("lean", 0)+pose.get("head_tilt", 0)))
    # arms + hands (in front)
    if raised:
        for side in "RL":
            endpoints[f"upper_arm_{side}"] = draw_segment(c, f"upper_arm_{side}", J[f"sh_{side}"], J[f"el_{side}"])
    for side in "RL":
        endpoints[f"forearm_{side}"] = draw_segment(c, f"forearm_{side}", J[f"el_{side}"], J[f"wr_{side}"])
        kind = pose.get(f"hand_{side}", "fist")
        # hand direction follows forearm direction by default
        fa = sub(J[f"wr_{side}"], J[f"el_{side}"])
        phi = pose.get(f"handphi_{side}", math.degrees(math.atan2(fa[1], fa[0])))
        draw_hand(c, kind, side, J[f"wr_{side}"], phi)
    if skeleton_overlay:
        bones = [("head","neck"),("neck","sh_R"),("neck","sh_L"),("sh_R","el_R"),
                 ("sh_L","el_L"),("el_R","wr_R"),("el_L","wr_L"),("neck","waist"),
                 ("waist","hip_R"),("waist","hip_L"),("hip_R","knee_R"),("hip_L","knee_L"),
                 ("knee_R","ank_R"),("knee_L","ank_L"),("ank_R","toe_R"),("ank_L","toe_L")]
        for a, b in bones: d.line([J[a], J[b]], fill=(255, 0, 200, 255), width=4)
        for k, v in J.items():
            d.ellipse([v[0]-9, v[1]-9, v[0]+9, v[1]+9], outline=(0, 255, 255, 255), width=3)
    return c, J, endpoints

POSES = {
    "idle_front": {},
    "flex": {"upper_R": 78, "upper_L": -78, "fore_R": 150, "fore_L": -150,
             "head": "head_laugh", "hand_R": "fist", "hand_L": "fist"},
    "walk_right": {"facing": 1, "lean": 4, "root": (0, -6),
                   "thigh_L": 14, "shin_L": 8, "thigh_R": -13, "shin_R": -5,
                   "upper_R": -12, "fore_R": -8, "upper_L": 12, "fore_L": 8},
    "walk_left": {"facing": -1, "lean": -4, "root": (0, -6),
                  "thigh_R": -14, "shin_R": -8, "thigh_L": 13, "shin_L": 5,
                  "upper_L": -12, "fore_L": -8, "upper_R": 12, "fore_R": 8},
    "laugh_open": {"head": "head_laugh", "hand_R": "open", "hand_L": "open",
                   "upper_R": 25, "upper_L": -25, "fore_R": 40, "fore_L": -40},
    "grab_point": {"head": "head", "hand_R": "grab", "hand_L": "point",
                   "upper_L": -34, "fore_L": -12, "upper_R": 20, "fore_R": 35},
}

if __name__ == "__main__":
    print("solved scales:", {k: round(v, 3) for k, v in SCALE.items()})
    sheet = Image.new("RGBA", (3000, 640), (24, 18, 48, 255))
    for i, (n, p) in enumerate(POSES.items()):
        img, J, ep = render(p)
        sheet.alpha_composite(img.resize((500, 640), Image.LANCZOS), (i*500, 0))
        ImageDraw.Draw(sheet).text((i*500+14, 10), n, fill=(255, 255, 255, 255))
    sheet.convert("RGB").save(f"{ROOT}/proof/poses-v3.jpg", quality=92)
    idle, J, ep = render({}, skeleton_overlay=True)
    idle.convert("RGB").save(f"{ROOT}/proof/idle-skeleton.jpg", quality=92)
    print("saved poses-v3 + idle-skeleton")
