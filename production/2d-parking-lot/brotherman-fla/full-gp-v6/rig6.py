"""BROTHERMAN rig v4: contour-cut pieces from full-linework GP overlay.
Rest pose recomposites the concept; FK rotates pieces about measured pivots.
Hands: FLA swaps mirrored before flip so thumbs stay anatomical (v3 bug)."""
import json, math, os
from PIL import Image, ImageDraw
ROOT = os.path.expanduser("~/workspace/cape-brotherman-gp-v6-dec19")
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
 # Anatomy (v6, owner Dec19 18:19): palm-to-viewer, thumb MEDIAL (toward
 # body midline). Character R hand screen-left: thumb on screen-right
 # edge of hand; L hand screen-right: thumb on screen-left edge.
 # Source art audited: open_R thumb-right/open_L thumb-left already
 # anatomical -> mirror neither... registry below bakes L/R so rendered
 # thumb is medial in every pose; verified by gate thumb-side check.
 "fist": (0.78, False, True), "open": (0.82, True, False),
 "grab": (0.80, True, False), "point": (1.00, False, False)}
TARGET_HAND_W = 86.0; TARGET_HEAD_W = 188.0
_swap_cache = {}
def swap_hand_image(kind, side):
    key=(kind,side)
    if key in _swap_cache: return _swap_cache[key]
    name = f"hand_{kind}_{side}" if kind != "point" else "hand_point"
    im = Image.open(f"{FLA}/{name}.png").convert("RGBA")
    bb = im.getchannel("A").getbbox(); im = im.crop(bb)
    # fill enclosed white holes (grab art bg blob) with skin; border-connected
    # white (wristband) untouched, cropped below anyway
    import numpy as _np
    _a=_np.array(im); _white=(_a[:,:,:3]>235).all(axis=2)&(_a[:,:,3]>200)
    _seen=_np.zeros(_white.shape,bool); _stack=[(0,x) for x in range(_white.shape[1])]+[( _white.shape[0]-1,x) for x in range(_white.shape[1])]
    while _stack:
        y,x=_stack.pop()
        if 0<=y<_white.shape[0] and 0<=x<_white.shape[1] and _white[y,x] and not _seen[y,x]:
            _seen[y,x]=True; _stack += [(y+1,x),(y-1,x),(y,x+1),(y,x-1)]
    _hole=_white&~_seen; _a[_hole]=[232,160,110,255]; im=Image.fromarray(_a)
    frac, mR, mL = SWAP_HAND[kind]
    if kind != "point": im = im.crop((0,0,im.width,round(im.height*frac)))
    scale = TARGET_HAND_W / im.width if kind!="point" else 134.0/im.width
    im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    mirror = mR if side=="R" else mL
    if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    anchor = (im.width//2, im.height-16) if kind!="point" else (16, im.height//2)
    _swap_cache[key]=(im,anchor,scale,mirror)
    return _swap_cache[key]
def draw_swap_hand(c, kind, side, wrist, fore_angle):
    """Orientation locked to forearm: fingers continue forearm direction.
    Art fingers up -> total 180+fore; point art right -> fore+90 (R side
    mirrored in registry so it points along the arm, thumb up)."""
    im, anchor, scale, mirror = swap_hand_image(kind, side)
    total = (180+fore_angle) if kind!="point" else (fore_angle+90)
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
# --- HAND ORIENTATION LIBRARY + JOINT LIMITS (v6 owner 18:19-18:20) ---
# View is pose-authored, never random: each swap kind IS a view.
HAND_VIEW = {"open": "palm", "fist": "back", "grab": "side", "point": "side",
             "contour": "back"}
JOINT_LIMITS = {"upper": (-165, 165), "fore": (-150, 150), "head_tilt": (-35, 35),
                "lean": (-20, 20), "thigh": (-70, 70), "shin": (-90, 90),
                "boot": (-60, 60), "shrug": (0, 40)}
def validate_pose(pose):
    errs = []
    for side in "RL":
        for j in ["upper", "fore", "thigh", "shin", "boot", "shrug"]:
            k = f"{j}_{side}"; v = pose.get(k, 0); lo, hi = JOINT_LIMITS[j]
            if not lo <= v <= hi: errs.append(f"{k}={v} outside {lo}..{hi}")
        kind = pose.get(f"hand_{side}", "contour")
        view = pose.get(f"hand_view_{side}")
        if view and HAND_VIEW.get(kind) != view:
            errs.append(f"hand_{side} kind {kind} is {HAND_VIEW.get(kind)} view, pose authored {view}")
    for k in ["head_tilt", "lean"]:
        v = pose.get(k, 0); lo, hi = JOINT_LIMITS[k]
        if not lo <= v <= hi: errs.append(f"{k}={v} outside {lo}..{hi}")
    return errs
# --- FACE LIFE: blink + mouth visemes, canonical anchors (head-local) ---
# Measured on head piece: eyes (62,86)/(126,86), mouth centre (94,140),
# head pivot (93,185). Same anchor/scale every swap, no pops.
EYE_L, EYE_R, MOUTH = (62, 86), (126, 86), (94, 140)
VISEMES = ["rest", "A", "O", "E", "M"]
def face_layer(blink=0.0, viseme="rest"):
    im = Image.new("RGBA", (188, 191), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    skin = (238, 170, 120, 255); ink = (20, 14, 10, 255)
    if blink > 0:
        for ex, ey in [EYE_L, EYE_R]:
            h = max(2, int(17 * blink))
            d.ellipse([ex-19, ey-9, ex+19, ey-9+h+4], fill=skin)
            d.arc([ex-19, ey-9, ex+19, ey+9], 15, 165, fill=ink, width=4)
    mx, my = MOUTH
    if viseme == "A":
        d.ellipse([mx-27, my-9, mx+27, my+24], fill=(110, 28, 32, 255), outline=ink, width=4)
        d.rectangle([mx-24, my-8, mx+24, my+1], fill=(250, 248, 240, 255))
        d.ellipse([mx-15, my+10, mx+15, my+23], fill=(198, 84, 92, 255))
    elif viseme == "O":
        d.ellipse([mx-15, my-8, mx+15, my+22], fill=(110, 28, 32, 255), outline=ink, width=4)
        d.ellipse([mx-8, my+8, mx+8, my+20], fill=(198, 84, 92, 255))
    elif viseme == "E":
        d.rounded_rectangle([mx-29, my-8, mx+29, my+10], 8, fill=(250, 248, 240, 255), outline=ink, width=4)
        d.line([mx-29, my+1, mx+29, my+1], fill=ink, width=3)
    elif viseme == "M":
        d.rectangle([mx-28, my-9, mx+28, my+8], fill=skin)
        d.arc([mx-26, my-12, mx+26, my+10], 20, 160, fill=ink, width=5)
    return im
def draw_face(c, neck, angle, blink, viseme):
    if blink <= 0 and viseme == "rest": return
    im = face_layer(blink, viseme); px, py = 93, 185
    S = 560; lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lay.alpha_composite(im, (round(S/2-px), round(S/2-py)))
    if angle: lay = lay.rotate(-angle, resample=Image.BICUBIC, center=(S/2, S/2))
    c.alpha_composite(lay, (round(neck[0]-S/2), round(neck[1]-S/2)))
def draw_trapezius(c, side, neck, sh, el, waist, lean):
    """Trapezius stretch underlap (owner Dec19 18:18 CST): the neck-to-
    shoulder muscle. Skin/shade fan from neck base to shoulder pivot and
    down the inner deltoid, behind torso+arm+neck, so shoulder/head
    pivoting never opens a background gap. Same method as armpit fan.
    Top edge follows neck->shoulder slope with ink line; polygon kept
    inside rest silhouette so rest pose is unchanged."""
    sgn = -1 if side=="R" else 1
    def R(pt):  # rest canvas pt -> posed, rotated lean about waist rest
        rest_waist=(298,515)
        return add(waist, rot((pt[0]-rest_waist[0], pt[1]-rest_waist[1]), lean))
    neck_side = R((298+sgn*52, 228))          # neck base side
    neck_low  = R((298+sgn*66, 262))          # lower neck / trap belly
    torso_top = R((298+sgn*128, 300))         # chest/tank top side
    # deltoid point 30% shoulder->elbow (moves with arm pivot)
    delt = (sh[0]+(el[0]-sh[0])*0.30, sh[1]+(el[1]-sh[1])*0.30)
    # top-edge midpoint, slight sag below neck->shoulder line (trap slope)
    top_mid = ((neck_side[0]+sh[0])/2, (neck_side[1]+sh[1])/2 + 6)
    d = ImageDraw.Draw(c, "RGBA")
    skin=(232,160,110,255); shade=(198,118,74,255); ink=(20,14,10,255)
    d.polygon([neck_side, top_mid, sh, delt, torso_top, neck_low], fill=skin)
    d.polygon([neck_low, torso_top, delt, sh], fill=shade)
    d.line([neck_side, top_mid, sh], fill=ink, width=5)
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
        sh = add(neck, rot(sub(J0(f"sh_{side}"), J0("neck")), lean))
        sh = (sh[0], sh[1] - pose.get(f"shrug_{side}", 0)); J[f"sh_{side}"] = sh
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
    for side in "RL":
        draw_trapezius(c, side, neck, J[f"sh_{side}"], J[f"el_{side}"], waist, lean)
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
    if hk == "contour":
        draw(c, "head", neck, lean + pose.get("head_tilt", 0))
        draw_face(c, neck, lean + pose.get("head_tilt", 0),
                  pose.get("blink", 0), pose.get("viseme", "rest"))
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
 "shrug_tilt": {"shrug_R": 26, "shrug_L": 26, "head_tilt": 14,
                "upper_R": 34, "upper_L": -34, "fore_R": 30, "fore_L": -30,
                "hand_R": "open", "hand_L": "open"},
 "head_turn": {"head_tilt": -22, "lean": -4, "upper_R": 48, "fore_R": 60,
               "upper_L": -14, "fore_L": -20, "hand_R": "point"},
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
    sheet.crop((0, 0, 2400, 620)).convert("RGB").save(f"{ROOT}/proof/poses-v6.jpg", quality=92)
    print("poses saved")
