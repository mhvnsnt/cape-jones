"""BROTHERMAN rig v4: contour-cut pieces from full-linework GP overlay.
Rest pose recomposites the concept; FK rotates pieces about measured pivots.
Hands: FLA swaps mirrored before flip so thumbs stay anatomical (v3 bug)."""
import json, math, os
from PIL import Image, ImageDraw
ROOT = os.path.expanduser("~/workspace/cape-brotherman-gp-v17-dec20")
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
 "fist": (0.78, False, True),  # v9 hands swapped L<->R owner 20:02; back-view fist source
 "open": (0.82, False, True),
 "grab": (0.80, False, True), "point": (1.00, False, False)}
TARGET_HAND_W = 96.0
# v15 owner Dec20 10:10: hands not centered at wrists, push ~5 units toward
# center / scale. Wrist pivot = SENSED forearm distal centroid (R 66,595 /
# L 529,595, width 66/67) +5 toward center = R(71,595) L(524,595) in meta.
# v14 pivot sat 14/12px toward center of tape centerline yet swap anchor
# proximal-centroid placed there while contour proximal centroid sits on
# tape center: swap hands read offset. Per-type prox-dist LENGTH scale vs
# native contour hand length 145px (hand standard), never one ink width.
# v16 owner Dec20 12:07: point hand baby hand in intro v4. Root cause:
# point canon 134 was total bbox incl cuff, scale 0.931 vs 1.31-1.35 for
# fist/open/grab; alpha area 5180px vs fist 8072. Canon by AREA PARITY:
# Scale parity: fist/open/grab art scales 1.31-1.35, point was 0.931.
# 144px source * 1.306 = 188 canon, area 10200 = open-hand parity.
# Gate checks area/thickness/visible
# length independently, never canon==len tautology.
HAND_LEN={"fist":113.0,"open":145.0,"grab":130.0,"point":188.0,
 "thumbsup":150.0,"peace":150.0,"rockon":150.0,"chop":140.0,
 "relaxed":135.0,"beckon":140.0,"fistpump":115.0,"point2":145.0}
_swap_cache = {}
def swap_hand_image(kind, side):
    key=(kind,side)
    if key in _swap_cache: return _swap_cache[key]
    name = "hand_fist_L" if kind=="fist" else (f"hand_{kind}_{side}" if kind != "point" else "hand_point")  # v8 back-view fist source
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
    scale = HAND_LEN[kind] / (im.width if kind=="point" else im.height)
    if kind == "point":
        # v16: crop art cuff + black band (proximal 23%) like every other
        # swap hand; forearm tape is the band, double cuff read disconnected
        im = im.crop((round(im.width*0.23),0,im.width,im.height))
    im = im.resize((round(im.width*scale), round(im.height*scale)), Image.LANCZOS)
    mirror = mR if side=="R" else mL
    if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    import numpy as _n2; _al=_n2.array(im)[:,:,3]>10; _rows=_n2.where(_al.any(axis=1))[0]
    _prox=float(_n2.where(_al[_rows[-12:]])[1].mean()) if len(_rows) else im.width/2
    if kind=="point":
        # sensed wrist: alpha centroid of proximal 18% columns (cuff cut end)
        _palm=_al[:, round(im.width*0.12):round(im.width*0.38)]
        _py,_px=_n2.where(_palm)
        # wrist anchor: 10px overlap under tape, y = sensed palm axis
        anchor=(10, round(float(_py.mean())))
    else:
        anchor = (round(_prox), im.height-20)  # v15 prox centroid on sensed wrist, overlap under tape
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
HEAD_H = 191.0  # v8 canonical chin-to-crown = contour head height; scale NEVER changes per pose, only uniform perspective
def draw_swap_head(c, kind, neck, angle):
    im = Image.open(f"{FLA}/head_{kind}.png").convert("RGBA")
    bb = im.getchannel("A").getbbox(); im = im.crop(bb)
    scale = HEAD_H / im.height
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
             "contour": "back", "thumbsup": "side", "peace": "palm",
             "rockon": "palm", "chop": "palm", "relaxed": "palm",
             "beckon": "side", "fistpump": "back", "point2": "side"}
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

# --- v8: MESH-SKINNED TRAPEZIUS (owner Dec19 18:42 CST) ---
# Owner-specified BROTHERMAN mesh skinning (opt-in registry). The v6 fan
# sat BEHIND torso/neck, so pivoting still opened a visible gap at the
# neck/shoulder/torso junction. v8: triangulated grid mesh over the
# trap region sampled from rest art, vertices weighted head/shoulder/
# torso bones, warped continuously, drawn OVER torso/neck junction and
# UNDER upper arm/head. Stretch is in the mesh, no butt joint anywhere.
_rest_cache=None
def rest_composite():
    global _rest_cache
    if _rest_cache is not None: return _rest_cache
    c=Image.new("RGBA",(597,1200),(0,0,0,0))
    for n in ["torso","neck","upper_arm_R","upper_arm_L","head"]:
        c.alpha_composite(piece(n),tuple(META[n]["origin"]))
    _rest_cache=c; return c
TRAP_POLY_R=[(298,178),(246,200),(176,232),(108,262),(66,322),(92,392),(172,406),(242,362),(288,326),(298,292)]
def trap_source(side):
    sgn=-1 if side=="R" else 1
    poly=[(298+sgn*(298-x),y) for x,y in TRAP_POLY_R]
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
    bbox=(min(xs),min(ys),max(xs),max(ys))
    src=Image.new("RGBA",(bbox[2]-bbox[0],bbox[3]-bbox[1]),(0,0,0,0))
    d=ImageDraw.Draw(src,"RGBA"); lp=[(x-bbox[0],y-bbox[1]) for x,y in poly]
    d.polygon(lp,fill=(232,160,110,255))
    d.polygon([lp[4],lp[5],lp[6],lp[7],lp[8]],fill=(198,118,74,255))
    rest=rest_composite().crop(bbox)
    mask=Image.new("L",src.size,0); ImageDraw.Draw(mask).polygon(lp,fill=255)
    src.paste(rest,(0,0),Image.composite(rest.getchannel("A"),Image.new("L",src.size,0),mask))
    return src,bbox,poly
_trap_cache={}
def draw_trap_mesh(c,side,pose,J,waist,neck,lean,ox,oy):
    if side not in _trap_cache: _trap_cache[side]=trap_source(side)
    src,bbox,poly=_trap_cache[side]
    tilt=pose.get("head_tilt",0); upper=pose.get(f"upper_{side}",0)
    waist0=(298+ox,515+oy); neck0=(298+ox,215+oy)
    sh0=add(JOINTS0[f"sh_{side}"],(ox,oy)); sh=J[f"sh_{side}"]
    def warp(p):
        pc=(p[0]+ox,p[1]+oy)
        d_neck=math.hypot(pc[0]-neck0[0],pc[1]-neck0[1])
        d_sh=math.hypot(pc[0]-sh0[0],pc[1]-sh0[1])
        d_waist=math.hypot(pc[0]-waist0[0],pc[1]-waist0[1])
        wh=math.exp(-d_neck/85.0); ws=math.exp(-d_sh/105.0); wt=0.30+math.exp(-d_waist/320.0)
        tot=wh+ws+wt; wh,ws,wt=wh/tot,ws/tot,wt/tot
        th=add(neck,rot(sub(pc,neck0),lean+tilt))
        ts=add(sh,rot(sub(pc,sh0),lean+upper*0.45))
        tt=add(waist,rot(sub(pc,waist0),lean))
        return (wh*th[0]+ws*ts[0]+wt*tt[0], wh*th[1]+ws*ts[1]+wt*tt[1])
    step=14; mesh=[]
    for gy in range(0,src.height,step):
        for gx in range(0,src.width,step):
            x1=min(gx+step,src.width); y1=min(gy+step,src.height)
            corners=[(bbox[0]+gx,bbox[1]+gy),(bbox[0]+gx,bbox[1]+y1),
                     (bbox[0]+x1,bbox[1]+y1),(bbox[0]+x1,bbox[1]+gy)]
            quad=[]
            for p in corners:
                w=warp(p); quad += [w[0],w[1]]
            mesh.append(((gx,gy,x1,y1),tuple(quad)))
    warped=src.transform(c.size,Image.MESH,mesh,resample=Image.BICUBIC)
    c.alpha_composite(warped,(0,0))
    # ink top edge neck->shoulder follows mesh
    d=ImageDraw.Draw(c,"RGBA"); sgn=-1 if side=="R" else 1
    edge=[warp((298+sgn*t*150,196+t*62)) for t in [i/12 for i in range(13)]]
    return warp


# --- v8: SHOULDER-GIRDLE MESH SKINNING (owner Dec19 19:09 CST) ---
# Mesh stretch where TORSO attaches to ARM and arm attaches to torso:
# trapezius + deltoid + armpit + lat as ONE triangulated mesh sampled
# from rest art, vertices weighted head/arm/torso bones, drawn OVER
# torso junction UNDER upper arm. Arm rotation stretches the mesh
# continuously - no butt joint, no fan hidden behind torso (v6/v7 gap).
GIRDLE_POLY_R=[(268,182),(200,202),(128,242),(76,280),(44,330),(50,430),(76,492),
               (140,512),(176,452),(180,366),(192,296),(222,236),(258,212)]
_girdle_cache={}
def girdle_source(side):
    sgn=-1 if side=="R" else 1
    poly=[(298+sgn*(298-x),y) for x,y in GIRDLE_POLY_R]
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
    bbox=(min(xs),min(ys),max(xs),max(ys))
    src=Image.new("RGBA",(bbox[2]-bbox[0],bbox[3]-bbox[1]),(232,160,110,255))
    rest=rest_composite().crop(bbox)
    mask=Image.new("L",src.size,0); ImageDraw.Draw(mask).polygon([(x-bbox[0],y-bbox[1]) for x,y in poly],fill=255)
    from PIL import ImageFilter
    import numpy as np
    mask=mask.filter(ImageFilter.GaussianBlur(5))  # feather seam into torso art
    _ma=np.array(mask).astype(float)
    _fade=np.ones(src.height); _fade[-70:]=np.linspace(1,0.15,70)
    mask=Image.fromarray((_ma*_fade[:,None]).astype(np.uint8))
    src.paste(rest,(0,0),Image.composite(rest.getchannel("A"),Image.new("L",src.size,0),mask))
    # where rest art transparent inside poly (armpit wedge at rest is bg):
    # fill skin/shade so stretch region is skin, not background
    import numpy as _np
    a=_np.array(src); m=_np.array(mask)>40; transp=m&(a[:,:,3]<40)
    a[transp]=[214,138,88,255]
    teal=m&(a[:,:,2].astype(int)>a[:,:,0].astype(int)+12)&(a[:,:,1].astype(int)>a[:,:,0].astype(int)+8)  # v13 no shirt colour in stretch source
    a[teal]=[222,150,98,255]  # v9 no tank-teal smear in trap mesh
    a[:,:,3]=_np.maximum(a[:,:,3],(_np.array(mask)).astype(_np.uint8))
    return Image.fromarray(a),bbox,poly
def draw_girdle_mesh(c,side,pose,J,waist,neck,lean,ox,oy):
    if side not in _girdle_cache: _girdle_cache[side]=girdle_source(side)
    src,bbox,poly=_girdle_cache[side]
    tilt=pose.get("head_tilt",0); upper=pose.get(f"upper_{side}",0)
    waist0=(298+ox,515+oy); neck0=(298+ox,215+oy)
    sh0=add(JOINTS0[f"sh_{side}"],(ox,oy)); sh=J[f"sh_{side}"]
    def warp(p):
        pc=(p[0]+ox,p[1]+oy)
        d_neck=math.hypot(pc[0]-neck0[0],pc[1]-neck0[1])
        d_sh=math.hypot(pc[0]-sh0[0],pc[1]-sh0[1])
        d_waist=math.hypot(pc[0]-waist0[0],pc[1]-waist0[1])
        wh=math.exp(-d_neck/75.0); ws=math.exp(-d_sh/150.0); wt=0.35+math.exp(-d_waist/300.0)
        tot=wh+ws+wt; wh,ws,wt=wh/tot,ws/tot,wt/tot
        th=add(neck,rot(sub(pc,neck0),lean+tilt))
        ts=add(sh,rot(sub(pc,sh0),lean+upper))
        tt=add(waist,rot(sub(pc,waist0),lean))
        return (wh*th[0]+ws*ts[0]+wt*tt[0], wh*th[1]+ws*ts[1]+wt*tt[1])
    step=18; mesh=[]
    for gy in range(0,src.height,step):
        for gx in range(0,src.width,step):
            x1=min(gx+step,src.width); y1=min(gy+step,src.height)
            corners=[(bbox[0]+gx,bbox[1]+gy),(bbox[0]+gx,bbox[1]+y1),
                     (bbox[0]+x1,bbox[1]+y1),(bbox[0]+x1,bbox[1]+gy)]
            quad=[]
            for p in corners:
                w=warp(p); quad += [w[0],w[1]]
            mesh.append(((gx,gy,x1,y1),tuple(quad)))
    c.alpha_composite(src.transform(c.size,Image.MESH,mesh,resample=Image.BICUBIC),(0,0))
    return warp


# --- v10 owner Dec19 20:47-20:48: pec-deltoid + tank-shoulder-trap skin
# attach stretch, elbow pivot stretch. Mesh/polygon stretch OVER torso
# junction UNDER upper arm; elbow stretch under forearm. No gaps, no toy peg.
def _perp(a,b,w):
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1
    return (-dy/L*w,dx/L*w)
def draw_pec_deltoid(c,side,pose,J,waist,lean,ox,oy):
    sgn=-1 if side=="R" else 1
    def R(pt):
        rw=(298,515); return add(waist,rot((pt[0]-rw[0],pt[1]-rw[1]),lean))
    sh,el=J[f"sh_{side}"],J[f"el_{side}"]
    chest_top=R((298+sgn*92,258)); chest=R((298+sgn*112,340)); lat=R((298+sgn*116,408))
    arm15=(sh[0]+(el[0]-sh[0])*0.15,sh[1]+(el[1]-sh[1])*0.15)
    arm45=(sh[0]+(el[0]-sh[0])*0.45,sh[1]+(el[1]-sh[1])*0.45)
    arm70=(sh[0]+(el[0]-sh[0])*0.70,sh[1]+(el[1]-sh[1])*0.70)
    d=ImageDraw.Draw(c,"RGBA")
    arm30=(sh[0]+(el[0]-sh[0])*0.45,sh[1]+(el[1]-sh[1])*0.45)
    mid=((chest[0]+arm30[0])/2,(chest[1]+arm30[1])/2+42)
    # v12: no straight ink cut lines (squash-noodle edge); bottom wedge
    # filled skin to lat/arm70 so no background triangle at armpit bottom
    d.polygon([chest_top,sh,arm15,arm30,mid,chest],fill=(222,150,98,255))
    d.polygon([chest,mid,arm30],fill=(214,138,88,255))

def _arm_frame(side,J):
    sh,el=J[f"sh_{side}"],J[f"el_{side}"]
    dx,dy=el[0]-sh[0],el[1]-sh[1]; L=math.hypot(dx,dy) or 1
    ux,uy=dx/L,dy/L
    px,py=-uy,ux
    if py>0: px,py=-px,-py  # up perp (deltoid top)
    sgn=-1 if side=="R" else 1
    ox_,oy_=(px,py) if px*sgn>0 else (-px,-py)  # outer perp, away from torso
    return sh,el,(ux,uy),L,(px,py),(ox_,oy_),(-ox_,-oy_)
def interior_triangle_points(side,J,waist,lean):
    """v12 owner Dec19 22:05: triangle at TOP of shoulder INSIDE the
    silhouette - the notch between torso/strap edge (medial), trap slope
    (top) and deltoid inner/top edge (lateral), inboard of the outline.
    v11 filled OUTSIDE the outline (flap above/behind deltoid) - wrong
    spot, removed. This polygon is strictly interior: right edge follows
    torso piece edge, left/bottom edges follow arm medial edge, top edge
    trap anchor -> deltoid top. Skin mesh stretch fills it at all angles."""
    sgn=-1 if side=="R" else 1
    def R(pt):
        rw=(298,515); return add(waist,rot((pt[0]-rw[0],pt[1]-rw[1]),lean))
    sh,el,u,L,up,outer,medial=_arm_frame(side,J)
    torso_edge=[R((298+sgn*120,214)),R((298+sgn*133,262)),
                R((298+sgn*140,296)),R((298+sgn*147,338))]
    def arm_pt(t,w): return (sh[0]+u[0]*L*t+medial[0]*w, sh[1]+u[1]*L*t+medial[1]*w)
    # top-mid inside trap slope, then shoulder pivot: polygon stays
    # interior, no bowtie, covers notch medial to deltoid
    top_mid=R((298+sgn*152,232))
    pts=torso_edge+[arm_pt(0.45,20),arm_pt(0.25,30),arm_pt(0.08,38),sh,top_mid]
    return pts
def draw_interior_triangle(c,side,J,waist,lean):
    pts=interior_triangle_points(side,J,waist,lean)
    d=ImageDraw.Draw(c,"RGBA")
    d.polygon(pts,fill=(232,160,110,255))
    d.polygon([pts[2],pts[3],pts[4],pts[5]],fill=(222,150,98,255))  # shade low
    return pts
def interior_hull_points(side,J,waist,lean):
    """Silhouette hull for clipping stretch fills: anything outside this
    is outside the outline and must stay background (no v11 outside flap)."""
    sgn=-1 if side=="R" else 1
    def R(pt):
        rw=(298,515); return add(waist,rot((pt[0]-rw[0],pt[1]-rw[1]),lean))
    sh,el,u,L,up,outer,medial=_arm_frame(side,J)
    def arm_outer(t,w): return (sh[0]+u[0]*L*t+outer[0]*w, sh[1]+u[1]*L*t+outer[1]*w)
    _upper=0
    def arm_med(t,w): return (sh[0]+u[0]*L*t+medial[0]*w, sh[1]+u[1]*L*t+medial[1]*w)
    # concave hull: notch between arm inner edge and torso/belt stays
    # background (green idle circles), stretch only inside outline
    return [R((298+sgn*120,214)),
            add(sh,rot((-sgn*24,-56),lean)),
            arm_outer(0.35,54),arm_outer(0.75,48),
            (el[0]+outer[0]*42,el[1]+outer[1]*42),
            (el[0]+medial[0]*38,el[1]+medial[1]*38),
            arm_med(0.45,26),
            R((298+sgn*140,380)),R((298+sgn*140,338)),R((298+sgn*133,262))]
def draw_elbow_stretch(c,side,J):
    sh,el,wr=J[f"sh_{side}"],J[f"el_{side}"],J[f"wr_{side}"]
    a=(sh[0]+(el[0]-sh[0])*0.72,sh[1]+(el[1]-sh[1])*0.72)
    b=(el[0]+(wr[0]-el[0])*0.30,el[1]+(wr[1]-el[1])*0.30)
    pa=_perp(sh,el,44); pb=_perp(el,wr,40)
    d=ImageDraw.Draw(c,"RGBA")
    d.polygon([add(a,pa),add(el,_perp(sh,wr,46)),add(b,pb),sub(b,pb),sub(el,_perp(sh,wr,46)),sub(a,pa)],fill=(232,160,110,255))
    d.polygon([a,el,b,sub(b,pb),sub(a,pa)],fill=(214,138,88,255))

# --- v8 EXPANDED FLA PIECES (generated sheet, likeness locked) ---
# 6 heads, 8 hands, 6 mouths, 6 eye pairs. Canonical scale/anchor per
# kind, pose-authored view, no per-pose scale/flip overrides.
FLA_HANDS=["thumbsup","peace","rockon","chop","relaxed","beckon","fistpump","point2"]
FLA_HEADS=["grin","smirk","shout","grimace","laugh2","angry"]
FLA_MOUTHS=["grin","smirk","shout","grimace","laugh","frown"]
FLA_EYES=["wide","angry","happy","wink","halflid","glance"]
_fla_cache={}
def fla_piece(cat,name,target_w):
    key=(cat,name)
    if key in _fla_cache: return _fla_cache[key]
    im=Image.open(f"{ROOT}/pieces/fla/{cat}_{name}.png").convert("RGBA")
    bb=im.getchannel("A").getbbox(); im=im.crop(bb)
    if cat=="hand": im=im.crop((0,0,im.width,round(im.height*0.80)))  # wristband seat, stub off
    scale=target_w/im.width
    im=im.resize((round(target_w),round(im.height*scale)),Image.LANCZOS)
    _fla_cache[key]=im; return im
_fla_len_cache={}
def fla_piece_len(kind):
    if kind in _fla_len_cache: return _fla_len_cache[kind]
    im=Image.open(f"{ROOT}/pieces/fla/hand_{kind}.png").convert("RGBA")
    bb=im.getchannel("A").getbbox(); im=im.crop(bb)
    im=im.crop((0,0,im.width,round(im.height*0.80)))
    scale=HAND_LEN[kind]/im.height
    im=im.resize((round(im.width*scale),round(HAND_LEN[kind])),Image.LANCZOS)
    _fla_len_cache[kind]=im; return im
def draw_fla_hand(c,kind,side,wrist,fore_angle):
    im=fla_piece_len(kind)
    if side=="R": im=im.transpose(Image.FLIP_LEFT_RIGHT)  # v9 swapped L<->R baked
    import numpy as _n3; _al=_n3.array(im)[:,:,3]>10; _rows=_n3.where(_al.any(axis=1))[0]
    anchor=(round(float(_n3.where(_al[_rows[-12:]])[1].mean())),im.height-20); total=180+fore_angle  # v15 sensed wrist overlap
    S=int(2*max(math.hypot(im.width,im.height),anchor[0],anchor[1]))+20
    lay=Image.new("RGBA",(S,S),(0,0,0,0))
    lay.alpha_composite(im,(round(S/2-anchor[0]),round(S/2-anchor[1])))
    lay=lay.rotate(-total,resample=Image.BICUBIC,center=(S/2,S/2))
    c.alpha_composite(lay,(round(wrist[0]-S/2),round(wrist[1]-S/2)))
    return {"width":im.width,"view":HAND_VIEW[kind]}
_fla_head_cache={}
def fla_head(name):
    # v8: FLA heads include neck below chin (~17% height) - crop at chin,
    # lock chin-to-crown height to contour 191px. Width-locking v7 inflated
    # head height ~25% (250px art -> 240px render) = scale pop owner flagged.
    if name in _fla_head_cache: return _fla_head_cache[name]
    im=Image.open(f"{ROOT}/pieces/fla/head_{name}.png").convert("RGBA")
    bb=im.getchannel("A").getbbox(); im=im.crop(bb)
    im=im.crop((0,0,im.width,round(im.height*0.83)))  # chin line
    scale=HEAD_H/im.height
    im=im.resize((round(im.width*scale),round(HEAD_H)),Image.LANCZOS)
    _fla_head_cache[name]=im; return im
def draw_fla_head(c,name,neck,angle):
    im=fla_head(name); anchor=(im.width//2,im.height-6)
    S=560; lay=Image.new("RGBA",(S,S),(0,0,0,0))
    lay.alpha_composite(im,(round(S/2-anchor[0]),round(S/2-anchor[1])))
    if angle: lay=lay.rotate(-angle,resample=Image.BICUBIC,center=(S/2,S/2))
    c.alpha_composite(lay,(round(neck[0]-S/2),round(neck[1]-S/2)))
    return {"width":im.width}
def draw_fla_face(c,neck,angle,mouth,eyes):
    if not mouth and not eyes: return
    im=Image.new("RGBA",(188,191),(0,0,0,0))
    if eyes:
        e=fla_piece("eyes",eyes,152.0); im.alpha_composite(e,(94-e.width//2,84-e.height//2))
    if mouth:
        m=fla_piece("mouth",mouth,118.0); im.alpha_composite(m,(94-m.width//2,142-m.height//2))
    S=560; lay=Image.new("RGBA",(S,S),(0,0,0,0))
    lay.alpha_composite(im,(round(S/2-93),round(S/2-185)))
    if angle: lay=lay.rotate(-angle,resample=Image.BICUBIC,center=(S/2,S/2))
    c.alpha_composite(lay,(round(neck[0]-S/2),round(neck[1]-S/2)))

def draw_wrist_underlap(c, side, el, wr):
    """v17 junction socket (lock-hole close on APPROVED v16): skin underlap
    behind hand, under forearm tape. Approved v16 gate allowed junction
    bg<=2; strict permanent lock requires 0 (expr_shout/angry/point_both_R
    were 1). Tapered wrist flesh quad along elbow->wrist axis, halfwidth 30
    (inside forearm distal width 66/67) tapering to 21 past wrist, rounded
    cap. Drawn first in arm_front so hand art + forearm tape cover it; only
    fills junction wedge. Face/straps/triangle/pieces/point hand unchanged."""
    import math as _m
    ax=(wr[0]-el[0],wr[1]-el[1]); L=max(_m.hypot(*ax),1); a=(ax[0]/L,ax[1]/L)
    p=(-a[1],a[0])
    def pt(t,u): return (wr[0]+a[0]*t+p[0]*u, wr[1]+a[1]*t+p[1]*u)
    d=ImageDraw.Draw(c,"RGBA"); skin=(232,160,110,255); shade=(214,138,88,255)
    d.polygon([pt(-36,-30),pt(-36,30),pt(38,21),pt(38,-21)],fill=skin)
    d.polygon([pt(-36,0),pt(-36,30),pt(38,21),pt(38,0)],fill=shade)
    cx,cy=pt(38,0); d.ellipse([cx-21,cy-21,cx+21,cy+21],fill=skin)

def render(pose, W=960, H=1200, bg=(24, 18, 48, 255)):
    c = Image.new("RGBA", (W, H), bg)
    ox, oy = (W-597)/2, 24+max(0,(H-1200)//2)  # v17 no-crop headroom
    d = ImageDraw.Draw(c); d.ellipse([W/2-300, oy+1130, W/2+300, oy+1175], fill=(0, 0, 0, 120))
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
    raised = max(abs(pose.get("upper_R", 0)), abs(pose.get("upper_L", 0))) > 25
    for side in "RL": draw(c, f"boot_{side}", J[f"ank_{side}"], ang[f"boot_{side}"])
    for side in "RL": draw(c, f"shin_{side}", J[f"knee_{side}"], ang[f"shin_{side}"])
    for side in "RL": draw(c, f"thigh_{side}", J[f"hip_{side}"], ang[f"thigh_{side}"])
    def arm_front(side):
        # v8 owner: fist/hand UNDER forearm + wrist tape, tape covers seam,
        # hand rotates with forearm + authored wrist angle (limit +-35)
        kind = pose.get(f"hand_{side}", "contour")
        draw_wrist_underlap(c, side, J[f"el_{side}"], J[f"wr_{side}"])
        wa = ang[f"fore_{side}"] + max(-35,min(35,pose.get(f"wrist_{side}",0)))
        if kind == "contour": draw(c, f"hand_{side}", J[f"wr_{side}"], wa)
        elif kind in FLA_HANDS: draw_fla_hand(c, kind, side, J[f"wr_{side}"], wa)
        else: draw_swap_hand(c, kind, side, J[f"wr_{side}"], wa)
        draw(c, f"forearm_{side}", J[f"el_{side}"], ang[f"fore_{side}"])
    # v12 owner 22:05: stretch fills clipped INSIDE silhouette hull only;
    # v11 outside-outline flap removed. Mesh behind torso, never covers
    # tank/BROTHERMAN text.
    _stretch=Image.new("RGBA",c.size,(0,0,0,0))
    for side in "RL":
        draw_girdle_mesh(_stretch, side, pose, J, waist, neck, lean, ox, oy)
    for side in "RL": draw_pec_deltoid(_stretch, side, pose, J, waist, lean, ox, oy)
    # interior triangle BEHIND torso (owner green circles): straps/text
    # drawn over it exact, fill only shows in interior notch
    for side in "RL": draw_interior_triangle(_stretch, side, J, waist, lean)
    _mask=Image.new("L",c.size,0); _md=ImageDraw.Draw(_mask)
    for side in "RL": _md.polygon(interior_hull_points(side,J,waist,lean),fill=255)
    import numpy as _np12
    from PIL import ImageFilter as _IF
    _body=Image.new("RGBA",c.size,(0,0,0,0))
    draw(_body,"torso",waist,lean); draw(_body,"neck",neck,lean)
    for side in "RL": draw(_body,f"upper_arm_{side}",J[f"sh_{side}"],ang[f"upper_{side}"])
    _union=_body.getchannel("A").filter(_IF.MaxFilter(13))  # dilate ~6px
    _tri=Image.new("L",c.size,0); _td=ImageDraw.Draw(_tri)
    for side in "RL": _td.polygon(interior_triangle_points(side,J,waist,lean),fill=255)
    _torso=Image.new("RGBA",c.size,(0,0,0,0))
    draw(_torso,"torso",waist,lean); draw(_torso,"neck",neck,lean)
    _m=_np12.minimum(_np12.array(_mask),
        _np12.maximum(_np12.array(_union),_np12.array(_tri)))
    _m=_np12.where(_np12.array(_torso)[:,:,3]>40,0,_m)  # never over straps/text/skin of torso
    _sa=_np12.array(_stretch)
    _teal=(_sa[:,:,2].astype(int)>_sa[:,:,0].astype(int))&(_sa[:,:,3]>0)
    _sa[_teal,:3]=[222,150,98]  # v13 stretch is skin only, never shirt colour
    _sa[:,:,3]=_np12.minimum(_sa[:,:,3],_m)
    c.alpha_composite(Image.fromarray(_sa),(0,0))
    draw(c, "neck", neck, lean)
    draw(c, "torso", waist, lean)
    draw(c, "pelvis", waist, lean*0.4)
    _elbow=Image.new("RGBA",c.size,(0,0,0,0))
    for side in "RL": draw_elbow_stretch(_elbow, side, J)
    _emask=Image.new("L",c.size,0); _emd=ImageDraw.Draw(_emask)
    for side in "RL":
        _sh,_el,_u,_L,_up,_outer,_med=_arm_frame(side,J); _wr=J[f"wr_{side}"]
        _emd.polygon([add(_sh,(_outer[0]*58,_outer[1]*58)),
                      add(_el,(_outer[0]*50,_outer[1]*50)),
                      add(_wr,(_outer[0]*44,_outer[1]*44)),
                      add(_wr,(_med[0]*36,_med[1]*36)),
                      add(_el,(_med[0]*38,_med[1]*38)),
                      add(_sh,(_med[0]*58,_med[1]*58))],fill=255)
    _ea=_np12.array(_elbow); _ea[:,:,3]=_np12.minimum(_ea[:,:,3],_np12.array(_emask))
    c.alpha_composite(Image.fromarray(_ea),(0,0))
    for side in "RL": draw(c, f"upper_arm_{side}", J[f"sh_{side}"], ang[f"upper_{side}"])
    for side in "RL": arm_front(side)
    hk = pose.get("head", "contour"); ha = lean + pose.get("head_tilt", 0)
    if pose.get("head_expr"):
        draw_fla_head(c, pose["head_expr"], neck, ha)
    elif hk == "contour":
        draw(c, "head", neck, ha)
        draw_face(c, neck, ha, pose.get("blink", 0), pose.get("viseme", "rest"))
        draw_fla_face(c, neck, ha, pose.get("mouth_expr"), pose.get("eye_expr"))
    else: draw_swap_head(c, hk, neck, ha)
    persp = pose.get("perspective", 1.0)
    if persp != 1.0:
        # v8: scale change ONLY as uniform perspective (whole body+head
        # together, e.g. lean-in), documented per pose. Head alone never scales.
        nw, nh = round(W*persp), round(H*persp)
        big = c.resize((nw, nh), Image.LANCZOS)
        out = Image.new("RGBA", (W, H), bg)
        out.alpha_composite(big, (round(W/2-nw/2), round(H-nh)))
        c = out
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
 "trap_stress": {"shrug_R": 34, "shrug_L": 6, "head_tilt": -26, "lean": 6,
                "upper_R": 102, "upper_L": -45, "fore_R": 40, "fore_L": -30,
                "hand_R": "thumbsup", "hand_L": "peace", "head_expr": "grin"},
 "expr_shout": {"head_expr": "shout", "upper_R": 70, "upper_L": -70,
                "fore_R": 90, "fore_L": -90, "hand_R": "rockon", "hand_L": "rockon"},
 "expr_angry": {"head_expr": "angry", "lean": 5, "upper_R": 30, "upper_L": -30,
                "fore_R": 55, "fore_L": -55, "hand_R": "fistpump", "hand_L": "chop"},
 "face_swap": {"mouth_expr": "laugh", "eye_expr": "happy",
               "hand_R": "beckon", "hand_L": "relaxed",
               "upper_R": 38, "fore_R": 42, "upper_L": -24, "fore_L": -18},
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
    sheet.crop((0, 0, 2400, 620)).convert("RGB").save(f"{ROOT}/proof/poses-v8.jpg", quality=92)
    print("poses saved")
