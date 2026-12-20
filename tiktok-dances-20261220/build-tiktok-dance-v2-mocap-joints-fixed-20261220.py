"""V2 mocap JOINTS FIXED 2026-12-20 (Mars: joints/rigging/pegging messed up).

Root cause of broken V2: upper limbs were rotated with PIL rotate(-angle)
(mirrored) while elbow/knee positions were computed for rotate(+angle),
so forearms/shins detached from upper limbs; both elbows also used a wrong
shared centre (76,222) and hand-made black ball caps.

Fix: animation goes ON TOP of the approved joint-locked v7c rig, unchanged:
- Pieces: cape-jones-rig/cut-limbs-v7c (Upper/Lower/Cap), sliced/ body pieces.
- Ball centres: Arm_Front (60,222), Arm_Back (99,222), Leg_Front (95,314),
  Leg_Back (100,314); anchors shoulder (76,30), hip L(77,40) R(84,40).
- Shoulders L(430,445) R(670,445), hips L(470,740) R(615,740), SCALE 0.95,
  body paste positions exactly as joint_locked_rig_v7c.py.
- limb(): paste piece so anchor sits on joint, PIL rotate(angle, center=joint).
  Down vector -> (sin,cos), same rot_vec used for elbow/knee -> gap 0.
- Mocap angles are absolute direction from straight-down (+ = screen right),
  which equals PIL rotation direction. Applied rotation =
  mocap_abs - rest_abs, where rest_abs = atan2(ball-anchor) of the approved
  piece, so the limb direction matches mocap without moving any peg.
- Peg order (v7c): cape-back < legs (front of cape) < upper arms < pelvis/
  collar/torso/belt < lower arms snapped above torso < neck/head.
  Caps drawn at elbow/knee centres. Baked clean mouth, two eyes, no labels,
  no burn-in, no square crop. V1 locked untouched.
"""
import os, math, json, subprocess
from PIL import Image, ImageDraw

W = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.expanduser("~/workspace/cape-jones-rig/sliced")
CUT = os.path.expanduser("~/workspace/cape-jones-rig/cut-limbs-v7c")
SCALE = 0.95
SHOULDER = {"L": (430, 445), "R": (670, 445)}
HIP = {"L": (470, 740), "R": (615, 740)}
ARM = {"L": ((60, 222), (76, 30)), "R": ((99, 222), (76, 30))}
LEG = {"L": ((95, 314), (77, 40)), "R": ((100, 314), (84, 40))}
ARM_PIECES = {"L": ("Arm_Front_Upper.png", "Arm_Front_Lower.png", "Arm_Front_Cap.png"),
              "R": ("Arm_Back_Upper.png", "Arm_Back_Lower.png", "Arm_Back_Cap.png")}
LEG_PIECES = {"L": ("Leg_Front_Upper.png", "Leg_Front_Lower.png", "Leg_Front_Cap.png"),
              "R": ("Leg_Back_Upper.png", "Leg_Back_Lower.png", "Leg_Back_Cap.png")}

_cache = {}
def load(path, scale=SCALE):
    key = (path, scale)
    if key not in _cache:
        im = Image.open(path).convert("RGBA")
        _cache[key] = im.resize((int(im.size[0]*scale), int(im.size[1]*scale)), Image.LANCZOS)
    return _cache[key]

def paste_at(c, im, cx, top):
    c.alpha_composite(im, (int(cx - im.size[0]/2), int(top)))

def limb_layer(path, joint, angle, anchor):
    # Same peg math as v7c full-canvas rotate, done on a padded piece layer:
    # anchor sits at layer centre, rotate about it, place centre on joint.
    im = load(path); ax, ay = anchor[0]*SCALE, anchor[1]*SCALE
    pad = int(math.hypot(im.size[0], im.size[1])) + 4
    layer = Image.new("RGBA", (2*pad, 2*pad), (0, 0, 0, 0))
    layer.paste(im, (int(pad-ax), int(pad-ay)), im)
    layer = layer.rotate(angle, center=(pad, pad), expand=False, resample=Image.BICUBIC)
    return layer, (int(joint[0]-pad), int(joint[1]-pad))

def limb(c, path, joint, angle, anchor):
    layer, at = limb_layer(path, joint, angle, anchor)
    c.alpha_composite(layer, at)

def cap_at(c, path, joint):
    im = load(path)
    c.alpha_composite(im, (int(joint[0]-im.size[0]/2), int(joint[1]-im.size[1]/2)))

def rot_vec(v, angle_deg):
    a = math.radians(angle_deg); x, y = v
    return (x*math.cos(a) + y*math.sin(a), -x*math.sin(a) + y*math.cos(a))

def rest_abs(ball, anchor):
    return math.degrees(math.atan2(ball[0]-anchor[0], ball[1]-anchor[1]))

def build(cfg):
    bob, sway = cfg["bob"], cfg["sway"]
    def P(x, y): return (x + sway, y + bob)
    c = Image.new("RGBA", (1100, 1500), (0, 0, 0, 0))
    paste_at(c, load(os.path.join(BASE, "Cape_Back_Main.png")), 550+sway, 410+bob)
    joints = {}
    for side in ("L", "R"):  # legs in front of cape-back
        hip = P(*HIP[side]); ball, anchor = LEG[side]
        vec = (ball[0]-anchor[0], ball[1]-anchor[1])
        rot = cfg["leg_upper"][side] - rest_abs(ball, anchor)
        up, low, cap = LEG_PIECES[side]
        limb(c, os.path.join(CUT, up), hip, rot, anchor)
        rv = rot_vec(vec, rot)
        knee = (hip[0] + rv[0]*SCALE, hip[1] + rv[1]*SCALE)
        limb(c, os.path.join(CUT, low), knee, cfg["leg_lower"][side], (ball[0], 0))
        cap_at(c, os.path.join(CUT, cap), knee)
        joints[f"knee{side}"] = knee
    # Arm-front-snap (approved rule): whole arm chain snaps above torso only
    # while that forearm's alpha overlaps torso alpha by >1000px, per frame.
    torso = load(os.path.join(BASE, "Torso_Chest.png"))
    torso_mask = Image.new("L", (1100, 1500), 0)
    torso_mask.paste(torso.split()[3], (int(550+sway-torso.size[0]/2), int(400+bob)))
    elbows, upper_layers, lower_layers, snapped = {}, {}, {}, {}
    for side in ("L", "R"):
        sh = P(*SHOULDER[side]); ball, anchor = ARM[side]
        vec = (ball[0]-anchor[0], ball[1]-anchor[1])
        rot = cfg["arm_upper"][side] - rest_abs(ball, anchor)
        up, low, _ = ARM_PIECES[side]
        upper_layers[side] = limb_layer(os.path.join(CUT, up), sh, rot, anchor)
        rv = rot_vec(vec, rot)
        elbows[side] = (sh[0] + rv[0]*SCALE, sh[1] + rv[1]*SCALE)
        joints[f"elbow{side}"] = elbows[side]
        lower_layers[side] = limb_layer(os.path.join(CUT, low), elbows[side],
                                        cfg["arm_lower"][side], (ball[0], 0))
        lay, at = lower_layers[side]
        alpha = Image.new("L", (1100, 1500), 0); alpha.paste(lay.split()[3], at)
        import numpy as np
        overlap = int(((np.array(alpha) > 10) & (np.array(torso_mask) > 10)).sum())
        snapped[side] = overlap > 1000
    joints["snapped"] = snapped
    for side in ("L", "R"):
        if not snapped[side]:
            lay, at = upper_layers[side]; c.alpha_composite(lay, at)
    paste_at(c, load(os.path.join(BASE, "Pelvis.png")), 550+sway, 680+bob)
    paste_at(c, load(os.path.join(BASE, "Cape_Collar.png")), 550+sway, 370+bob)
    paste_at(c, load(os.path.join(BASE, "Torso_Chest.png")), 550+sway, 400+bob)
    paste_at(c, load(os.path.join(BASE, "Belt_Overlay.png")), 550+sway, 670+bob)
    for side in ("L", "R"):
        if snapped[side]:
            lay, at = upper_layers[side]; c.alpha_composite(lay, at)
        _, _, cap = ARM_PIECES[side]
        lay, at = lower_layers[side]; c.alpha_composite(lay, at)
        cap_at(c, os.path.join(CUT, cap), elbows[side])
    paste_at(c, load(os.path.join(BASE, "Neck.png"), scale=1.05), 550+sway, 360+bob)
    paste_at(c, load(os.path.join(BASE, "Head_Front.png")), 550+sway, 250+bob)
    return c, joints

def bg():
    c = Image.new("RGBA", (720, 1280), (233, 220, 196, 255)); d = ImageDraw.Draw(c)
    d.rectangle([110, 140, 250, 560], fill=(246, 238, 205), outline=(150, 125, 90), width=4)
    d.rectangle([55, 720, 665, 980], fill=(196, 178, 158))
    d.rectangle([0, 980, 720, 1280], fill=(154, 104, 66))
    for y in range(1020, 1280, 64): d.line([0, y, 720, y], fill=(120, 78, 46), width=3)
    return c

if __name__ == "__main__":
    cfgs = json.load(open(f"{W}/mocap-rig-angles.json"))
    frames_dir = f"{W}/frames-fixed"; os.makedirs(frames_dir, exist_ok=True)
    dur, n = 7.92, int(7.92*24)
    def render(i):
        cfg = cfgs[min(len(cfgs)-1, int(i/24*30))]
        ch, joints = build(cfg)
        frame = bg()
        frame.alpha_composite(ch.resize((858, 1170), Image.LANCZOS), (360-429, 1240-1170))
        frame.convert("RGB").save(f"{frames_dir}/{i:04d}.png")
        if i in (0, n//4, n//2, 3*n//4, n-1):
            frame.convert("RGB").save(f"{W}/v2fixed-check-{i}.png")
        return i, {k: ((round(v[0]), round(v[1])) if isinstance(v, tuple) else v)
                   for k, v in joints.items()}
    from multiprocessing import Pool
    with Pool(4) as pool:
        for i, joints in pool.imap_unordered(render, range(n)):
            if i in (0, n//4, n//2, 3*n//4, n-1): print(i, joints, flush=True)
    out = os.path.expanduser("~/workspace/tiktok-dance-v2-20261220/cape-jones-tiktok-dance-V2-mocap-joints-fixed-20261220.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-i", f"{frames_dir}/%04d.png",
                    "-i", f"{W}/source.mp4", "-map", "0:v", "-map", "1:a", "-t", str(dur),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-c:a", "aac",
                    "-movflags", "+faststart", out], check=True)
    print(out, os.path.getsize(out))
