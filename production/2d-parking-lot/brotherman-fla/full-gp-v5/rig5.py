"""BROTHERMAN rig v4: contour-cut pieces from full-linework GP overlay.
Rest pose recomposites the concept; FK rotates pieces about measured pivots.
Hands: FLA swaps mirrored before flip so thumbs stay anatomical (v3 bug)."""
import json, math, os
from PIL import Image, ImageDraw
ROOT = os.path.expanduser("~/workspace/cape-brotherman-gp-v5-dec19")
FLA = os.path.expanduser("~/workspace/cape-brotherman-gp-solved-dec19/pieces")
META = json.load(open(f"{ROOT}/pieces/meta.json"))
_cache = {}
def piece(n):
    if n not in _cache: _cache[n] = Image.open(f"{ROOT}/pieces/{n}.png").convert("RGBA")
    return _cache[n]
def rot(v, deg):  # clockwise on screen
    t = math.radians(deg); return (v[0]*math.cos(t)-v[1]*math.sin(t), v[0]*math.sin(t)+v[1]*math.cos(t))
def add(a, b): return (a[0]+b[0], a[1]+b[1])
def sub(a, b): return (a[0]-b[0], a[1]-b[1])
P0 = {k: tuple(v["pivot_canvas"]) for k, v in META.items()}
JOINTS0 = {"waist": (298, 515), "neck": (298, 215),
           "sh_R": P0["upper_arm_R"], "el_R": P0["forearm_R"], "wr_R": P0["hand_R"],
           "sh_L": P0["upper_arm_L"], "el_L": P0["forearm_L"], "wr_L": P0["hand_L"],
           "hip_R": P0["thigh_R"], "knee_R": P0["shin_R"], "ank_R": P0["boot_R"],
           "hip_L": P0["thigh_L"], "knee_L": P0["shin_L"], "ank_L": P0["boot_L"]}

def draw(c, name, pivot_at, angle, scale=1.0):
    im = piece(name); px, py = META[name]["pivot"]
    if scale != 1.0:
        im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
        px, py = px*scale, py*scale
    S = int(2*max(math.hypot(im.width, im.height), px, py, im.width-px, im.height-py)) + 20
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lay.alpha_composite(im, (round(S/2-px), round(S/2-py)))
    if angle: lay = lay.rotate(-angle, resample=Image.BICUBIC, center=(S/2, S/2))
    c.alpha_composite(lay, (round(pivot_at[0]-S/2), round(pivot_at[1]-S/2)))

# --- LOCKED SWAP REGISTRY (v5) ---
# One scale, one mirror, one anchor per swap kind/side, computed once from
# measured alpha bboxes. No per-pose handang/flip/scale overrides exist.
# Hand target = contour hand ink width 86px; wristband cropped off swap art
# (forearm piece already carries the band) so no double band / scale jump.
# Head target = contour head ink width 188px, chin anchor = contour pivot.
SWAP_HAND = {  # kind: (crop_bottom_frac_of_bbox, mirror_R, mirror_L)
 "fist": (0.78, True, False), "open": (0.82, False, True),
 "grab": (0.80, False, True), "point": (1.00, True, False)}
TARGET_HAND_W = 86.0; TARGET_HEAD_W = 188.0
_swap_cache = {}
def swap_hand_image(kind, side):
    key=(kind,side)
    if key in _swap_cache: return _swap_cache[key]
    name = f"hand_{kind}_{side}" if kind != "point" else "hand_point"
    im = Image.open(f"{FLA}/{name}.png").convert("RGBA")
    bb = im.getchannel("A").getbbox(); im = im.crop(bb)
    frac, mR, mL = SWAP_HAND[kind]
    if kind != "point": im = im.crop((0,0,im.width,round(im.height*frac)))
    scale = TARGET_HAND_W / im.width if kind!="point" else 118.0/im.width
    im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    mirror = mR if side=="R" else mL
    if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    anchor = (im.width//2, im.height-6) if kind!="point" else (14, im.height//2)
    _swap_cache[key]=(im,anchor,scale,mirror)
    return _swap_cache[key]
def draw_swap_hand(c, kind, side, wrist, fore_angle):
    """Orientation locked to forearm: fingers continue forearm direction.
    Art fingers up -> total 180+fore; point art right -> fore+90 (R side
    mirrored in registry so it points along the arm, thumb up)."""
    im, anchor, scale, mirror = swap_hand_image(kind, side)
    total = (180+fore_angle) if kind!="point" else (fore_angle+90 if side=="L" else fore_angle-90)
    S = int(2*max(math.hypot(im.width, im.height), anchor[0], anchor[1], im.width-anchor[0], im.height-anchor[1])) + 20
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lay.alpha_composite(im, (round(S/2-anchor[0]), round(S/2-anchor[1])))
    lay = lay.rotate(-total, resample=Image.BICUBIC, center=(S/2, S/2))
    c.alpha_composite(lay, (round(wrist[0]-S/2), round(wrist[1]-S/2)))
    return {"scale":round(scale,4),"mirror":mirror,"total_angle":total,"size":im.size}
def draw_swap_head(c, kind, neck, angle):
    im = Image.open(f"{FLA}/head_{kind}.png").convert("RGBA")
    bb = im.getchannel("A").getbbox(); im = im.crop(bb)
    scale = TARGET_HEAD_W / im.width
    im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    anchor = (im.width//2, im.height-6)  # chin, same seat as contour pivot
    S = int(2*max(math.hypot(im.width, im.height), anchor[0], anchor[1], im.width-anchor[0], im.height-anchor[1])) + 20
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lay.alpha_composite(im, (round(S/2-anchor[0]), round(S/2-anchor[1])))
    if angle: lay = lay.rotate(-angle, resample=Image.BICUBIC, center=(S/2, S/2))
    c.alpha_composite(lay, (round(neck[0]-S/2), round(neck[1]+6-S/2)))
    return {"scale":round(scale,4),"size":im.size}
def draw_armpit(c, side, sh, el, waist, lean):
    """Armpit stretch underlap (deformer): skin fan from torso side to inner
    upper arm, fills wedge when arm raises. Behind arm+torso, ink edge on
    the stretch boundary only."""
    sgn = -1 if side=="R" else 1
    # torso-side anchor in rest canvas coords, rotated with lean about waist
    rest_torso = (298+sgn*118, 372); rest_waist=(298,515)
    ox = waist[0]-rest_waist[0]; oy = waist[1]-rest_waist[1]
    torso_pt = add(waist, rot((rest_torso[0]-rest_waist[0], rest_torso[1]-rest_waist[1]), lean))
    # inner-arm point 55% shoulder->elbow, offset toward torso
    inner = (sh[0]+(el[0]-sh[0])*0.38, sh[1]+(el[1]-sh[1])*0.38)
    mid = ((torso_pt[0]+inner[0])/2, (torso_pt[1]+inner[1])/2 + 10)
    d = ImageDraw.Draw(c, "RGBA")
    skin=(232,160,110,255); shade=(198,118,74,255)
    d.polygon([sh, torso_pt, mid, inner], fill=skin)
    d.polygon([torso_pt, mid, inner], fill=shade)
def render(pose, W=960, H=1200, bg=(24, 18, 48, 255)):
    c = Image.new("RGBA", (W, H), bg)
    ox, oy = (W-597)/2, 24
    d = ImageDraw.Draw(c); d.ellipse([W/2-300, H-70, W/2+300, H-25], fill=(0, 0, 0, 120))
    lean = pose.get("lean", 0); root = pose.get("root", (0, 0))
    waist = add(add(JOINTS0["waist"], root), (ox, oy))
    def J0(k): return add(JOINTS0[k], (ox, oy))
    neck = add(waist, rot(sub(J0("neck"), J0("waist")), lean))
    J = {"waist": waist, "neck": neck}
    ang = {}
    for side in "RL":
        sh = add(neck, rot(sub(J0(f"sh_{side}"), J0("neck")), lean)); J[f"sh_{side}"] = sh
        ua = lean + pose.get(f"upper_{side}", 0); ang[f"upper_{side}"] = ua
        el = add(sh, rot(sub(J0(f"el_{side}"), J0(f"sh_{side}")), ua)); J[f"el_{side}"] = el
        fa = ua + pose.get(f"fore_{side}", 0); ang[f"fore_{side}"] = fa
        J[f"wr_{side}"] = add(el, rot(sub(J0(f"wr_{side}"), J0(f"el_{side}")), fa))
        hip = add(waist, rot(sub(J0(f"hip_{side}"), J0("waist")), lean*0.4)); J[f"hip_{side}"] = hip
        ta = pose.get(f"thigh_{side}", 0); ang[f"thigh_{side}"] = ta
        knee = add(hip, rot(sub(J0(f"knee_{side}"), J0(f"hip_{side}")), ta)); J[f"knee_{side}"] = knee
        sa = ta + pose.get(f"shin_{side}", 0); ang[f"shin_{side}"] = sa
        ank = add(knee, rot(sub(J0(f"ank_{side}"), J0(f"knee_{side}")), sa)); J[f"ank_{side}"] = ank
        ang[f"boot_{side}"] = sa + pose.get(f"boot_{side}", 0)
    for side in "RL":
        if abs(pose.get(f"upper_{side}",0))>12: draw_armpit(c, side, J[f"sh_{side}"], J[f"el_{side}"], waist, lean)
    raised = max(abs(pose.get("upper_R", 0)), abs(pose.get("upper_L", 0))) > 25
    for side in "RL": draw(c, f"boot_{side}", J[f"ank_{side}"], ang[f"boot_{side}"])
    for side in "RL": draw(c, f"shin_{side}", J[f"knee_{side}"], ang[f"shin_{side}"])
    for side in "RL": draw(c, f"thigh_{side}", J[f"hip_{side}"], ang[f"thigh_{side}"])
    def arm_front(side):
        draw(c, f"forearm_{side}", J[f"el_{side}"], ang[f"fore_{side}"])
        kind = pose.get(f"hand_{side}", "contour")
        if kind == "contour": draw(c, f"hand_{side}", J[f"wr_{side}"], ang[f"fore_{side}"])
        else: draw_swap_hand(c, kind, side, J[f"wr_{side}"], ang[f"fore_{side}"])
    if not raised:
        for side in "RL": arm_front(side)
        for side in "RL": draw(c, f"upper_arm_{side}", J[f"sh_{side}"], ang[f"upper_{side}"])
    draw(c, "neck", neck, lean)
    draw(c, "torso", waist, lean)
    draw(c, "pelvis", waist, lean*0.4)
    if raised:
        for side in "RL": draw(c, f"upper_arm_{side}", J[f"sh_{side}"], ang[f"upper_{side}"])
        for side in "RL": arm_front(side)
    hk = pose.get("head", "contour")
    if hk == "contour": draw(c, "head", neck, lean + pose.get("head_tilt", 0))
    else: draw_swap_head(c, hk, neck, lean + pose.get("head_tilt", 0))
    return c, J

POSES = {
 "idle": {},
 "flex": {"upper_R": 60, "upper_L": -60, "fore_R": 128, "fore_L": -128, "head": "laugh", "hand_R": "fist", "hand_L": "fist"},
 "laugh_open": {"head": "laugh", "hand_R": "open", "hand_L": "open",
                "upper_R": 22, "upper_L": -22, "fore_R": 18, "fore_L": -18},
 "grab_point": {"hand_R": "grab", "hand_L": "point",
                "upper_R": 16, "fore_R": 24, "upper_L": -20, "fore_L": -10},
 "walk_right": {"lean": 3, "root": (0, -5), "thigh_L": 11, "shin_L": 6, "boot_L": -6,
                "thigh_R": -10, "shin_R": -4, "boot_R": 4,
                "upper_R": -10, "fore_R": -6, "upper_L": 10, "fore_L": 6},
 "walk_left": {"lean": -3, "root": (0, -5), "thigh_R": -11, "shin_R": -6, "boot_R": 6,
               "thigh_L": 10, "shin_L": 4, "boot_L": -4,
               "upper_L": -10, "fore_L": -6, "upper_R": 10, "fore_R": 6},
}
def lerp_pose(a, b, t):
    keys = set(a) | set(b); out = {}
    for k in keys:
        va, vb = a.get(k), b.get(k)
        if va is None: va = 0 if isinstance(vb,(int,float)) else vb
        if vb is None: vb = 0 if isinstance(va,(int,float)) else va
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)): out[k] = va + (vb-va)*t
        elif k == "root": out[k] = tuple(va[i] + (vb[i]-va[i])*t for i in range(2)) if isinstance(va, tuple) and isinstance(vb, tuple) else vb
        else: out[k] = vb if t > 0.5 else va
    return out
if __name__ == "__main__":
    sheet = Image.new("RGBA", (2400, 800), (24, 18, 48, 255))
    for i, (n, p) in enumerate(POSES.items()):
        img, _ = render(p); img = img.resize((400, 500), Image.LANCZOS)
        sheet.alpha_composite(img, (i*400, 0)); ImageDraw.Draw(sheet).text((i*400+12, 8), n, fill=(255, 255, 255, 255))
    sheet.crop((0, 0, 2400, 620)).convert("RGB").save(f"{ROOT}/proof/poses-v5.jpg", quality=92)
    print("poses saved")
