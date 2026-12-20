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
    for _n,_y in (("Cape_Collar.png",370),("Pelvis.png",680),("Belt_Overlay.png",670)):
        _im=load(os.path.join(BASE,_n)); torso_mask.paste(_im.split()[3],(int(550+sway-_im.size[0]/2),int(_y+bob)))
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
        import numpy as np
        def _ov(layer):
            lay, at = layer; alpha = Image.new("L", (1100, 1500), 0)
            alpha.paste(lay.split()[3], at)
            return int(((np.array(alpha) > 10) & (np.array(torso_mask) > 10)).sum())
        # Mars layering: biceps/upper arm must never disappear behind torso.
        # Snap WHOLE chain if upper OR lower overlaps torso/collar/pelvis at
        # all (>150px), elbow crosses centre, or arm is raised/across front.
        cross = (elbows[side][0] > 550+sway) if side=="L" else (elbows[side][0] < 550+sway)
        snapped[side] = (_ov(upper_layers[side]) > 150 or _ov(lower_layers[side]) > 150
                         or cross or abs(cfg["arm_upper"][side]) > 65)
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
    # Mars 2026-12-20 16:20 CST FACE-LAYER rule: arms across face are TOP
    # layer; face/neck must NOT float above arms. Same as torso rule: if
    # EITHER upper (bicep) OR lower (forearm/hand) overlaps head+neck alpha
    # at all, redraw the WHOLE chain (upper -> lower -> elbow cap) above
    # neck/head. Previous build only redrew lower arm and only >300px over
    # head alone, so biceps/neck crossings stayed buried under face/neck.
    import numpy as np
    hm = Image.new("L", (1100, 1500), 0)
    head = load(os.path.join(BASE, "Head_Front.png"))
    hm.paste(head.split()[3], (int(550+sway-head.size[0]/2), int(250+bob)))
    neck = load(os.path.join(BASE, "Neck.png"), scale=1.05)
    _nm = Image.new("L", (1100, 1500), 0)
    _nm.paste(neck.split()[3], (int(550+sway-neck.size[0]/2), int(360+bob)))
    hm = Image.fromarray(np.maximum(np.array(hm), np.array(_nm)))
    face_top = {}
    for side in ("L", "R"):
        def _ovf(layer):
            lay, at = layer; alpha = Image.new("L", (1100, 1500), 0)
            alpha.paste(lay.split()[3], at)
            return int(((np.array(alpha) > 10) & (np.array(hm) > 10)).sum())
        ov_up, ov_low = _ovf(upper_layers[side]), _ovf(lower_layers[side])
        face_top[side] = (ov_up, ov_low)
        if ov_up > 0 or ov_low > 0:
            lay, at = upper_layers[side]; c.alpha_composite(lay, at)
            lay, at = lower_layers[side]; c.alpha_composite(lay, at)
            _, _, cap = ARM_PIECES[side]
            cap_at(c, os.path.join(CUT, cap), elbows[side])
    joints["face_top"] = face_top
    return c, joints

_BG_CACHE = None
def bg():
    # Mars 2026-12-20 16:25 CST: same layered approved card background,
    # NO flat procedural lazy background regress. Approved empty plate:
    # canonical main room 2D (Mars "perfect" 2026-11-01), layered painted
    # room, centre-cropped to vertical. Character placement unchanged.
    global _BG_CACHE
    if _BG_CACHE is None:
        plate = Image.open(os.path.expanduser(
            "~/workspace/cape-jones-rig/canonical-main-room-10-angles-20261101/"
            "canonical-main-room-approved-2d-20261101.png")).convert("RGBA")
        scale = 1280 / plate.size[1]
        plate = plate.resize((int(plate.size[0]*scale), 1280), Image.LANCZOS)
        x = 1020  # offset so coffee table/lamp not under feet
        _BG_CACHE = plate.crop((x, 0, x+720, 1280))
    return _BG_CACHE.copy()

if __name__ == "__main__":
    # V4 MIX 2026-12-20 (Mars 17:03 CST: V2 fun but glitchy arms, V3 too slow/clean/boring). Lighter One Euro (mincut 2.2/beta .025 landmarks, 1.8/.02 angles) + SG win5: V2 energy/speed, V3 clean arms.
    # Industry pipeline, animation ON TOP of approved rig unchanged:
    # 1) visibility-aware landmark repair: low-visibility (<0.5) wrist/elbow
    #    points interpolated between good frames instead of snapping.
    # 2) One Euro filter (Casiez et al.) on landmark xy: low cutoff at rest
    #    kills jitter, speed-adaptive cutoff preserves fast dance beats.
    # 3) Angles smoothed as unit vectors (sin/cos) so overhead wrap flips
    #    interpolate the short arc, then Savitzky-Golay (win9, poly3)
    #    preserves peaks while removing residual shake. No box blur.
    # Face/torso layering, joints gap0, background, V1 untouched: as before.
    import numpy as np
    _lm = json.load(open(f"{W}/mocap-landmarks.json"))
    def _wrap(a):
        while a > 180: a -= 360
        while a < -180: a += 360
        return a
    def _ang(a,b): return _wrap(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) - 90)
    def _one_euro(v, fps=30.0, mincut=2.2, beta=0.025, dcut=1.0):
        def alpha(c):
            tau = 1/(2*math.pi*c); return 1/(1+tau*fps)
        out=[v[0]]; xp=v[0]; dxp=0.0
        for x in v[1:]:
            dx=(x-xp)*fps; ad=alpha(dcut); dxh=ad*dx+(1-ad)*dxp
            a=alpha(mincut+beta*abs(dxh)); xh=a*x+(1-a)*xp
            out.append(xh); xp,dxp=xh,dxh
        return out
    def _sg(v, win=5):
        x=np.arange(win)-win//2; A=np.vander(x,4,increasing=True)
        c=np.linalg.pinv(A)[0]
        return list(np.convolve(np.pad(v,win//2,mode='edge'), c[::-1], mode='valid'))
    def _vec_smooth(v):
        s=_sg(_one_euro([math.sin(math.radians(x)) for x in v], mincut=1.8, beta=0.02))
        c=_sg(_one_euro([math.cos(math.radians(x)) for x in v], mincut=1.8, beta=0.02))
        out=[math.degrees(math.atan2(s[i],c[i])) for i in range(len(v))]
        for i in range(1,len(out)):
            while out[i]-out[i-1]>180: out[i]-=360
            while out[i]-out[i-1]<-180: out[i]+=360
        return out
    # 1+2 landmark repair + One Euro
    _n=len(_lm); _pts={}
    for idx in (11,12,13,14,15,16,23,24,25,26):
        vis=[f["lm"][idx][2] for f in _lm]
        good=[i for i in range(_n) if vis[i]>=0.5] or list(range(_n))
        for c in range(2):
            v=[f["lm"][idx][c] for f in _lm]; vv=v[:]
            for i in range(_n):
                if vis[i]<0.5:
                    prev=max([g for g in good if g<i],default=good[0])
                    nxt=min([g for g in good if g>i],default=good[-1])
                    vv[i]=v[prev] if nxt==prev else v[prev]+(v[nxt]-v[prev])*(i-prev)/(nxt-prev)
            _pts[(idx,c)]=_one_euro(vv)
    _MAP = {"L":(12,14,16,24,26,28), "R":(11,13,15,23,25,27)}
    _series={k:{sd:[] for sd in "LR"} for k in ("arm_upper","arm_lower","leg_upper","leg_lower")}
    _bob=[]; _sway=[]
    for i in range(_n):
        L={idx:(_pts[(idx,0)][i],_pts[(idx,1)][i]) for idx in (11,12,13,14,15,16,23,24,25,26)}
        L[27]=tuple(_lm[i]["lm"][27][:2]); L[28]=tuple(_lm[i]["lm"][28][:2])
        for sd,(sh,el,wr,hip,knee,ank) in _MAP.items():
            _series["arm_upper"][sd].append(max(-175,min(175,_ang(L[sh],L[el]))))
            _series["arm_lower"][sd].append(max(-178,min(178,_ang(L[el],L[wr]))))
            _series["leg_upper"][sd].append(max(-38,min(38,_ang(L[hip],L[knee]))))
            _series["leg_lower"][sd].append(max(-42,min(42,_ang(L[knee],L[ank]))))
        hipx=(L[23][0]+L[24][0])/2; hipy=(L[23][1]+L[24][1])/2
        shx=(L[11][0]+L[12][0])/2
        _bob.append(max(-34,min(34,(hipy-0.80)*230)))
        _sway.append(max(-46,min(46,((hipx+shx)/2-0.5)*150)))
    # 3 vector angle smoothing; legs/bob/sway SG only (small range)
    for k in ("arm_upper","arm_lower"):
        for sd in "LR": _series[k][sd]=_vec_smooth(_series[k][sd])
    for k in ("leg_upper","leg_lower"):
        for sd in "LR": _series[k][sd]=_sg(_one_euro(_series[k][sd],mincut=1.8,beta=0.02))
    # Targeted despike ONLY glitchy parts (Mars 17:06: some parts not all):
    # Hampel-style, replace point only if >28deg from neighbour median.
    for k in ("arm_upper","arm_lower"):
        for sd in "LR":
            v=_series[k][sd][:]
            for i in range(2,len(v)-2):
                med=sorted([v[i-2],v[i-1],v[i+1],v[i+2]])[1:3]
                m=sum(med)/2
                if abs(v[i]-m)>28: v[i]=m
            _series[k][sd]=v
    _bob=_sg(_one_euro(_bob)); _sway=_sg(_one_euro(_sway))
    cfgs=[]
    for i in range(_n):
        o={k:{sd:_series[k][sd][i] for sd in "LR"} for k in _series}
        o["bob"]=int(round(_bob[i])); o["sway"]=int(round(_sway[i]))
        ph=math.sin(i/30*2*math.pi*1.55)
        o["leg_upper"]["L"]+=ph*9; o["leg_upper"]["R"]-=ph*9
        o["leg_lower"]["L"]-=max(0,ph)*10; o["leg_lower"]["R"]-=max(0,-ph)*10
        cfgs.append(o)
    # shake metrics vs previous box3 build
    _old=json.load(open(f"{W}/mocap-rig-angles-full-20261220.json"))
    for k in ("arm_upper","arm_lower"):
        for sd in "LR":
            for name,src in (("old",_old),("smooth",cfgs)):
                v=[x[k][sd] for x in src]
                acc=[abs(v[i]-2*v[i-1]+v[i-2]) for i in range(2,len(v))]
                step=sorted(abs(v[i]-v[i-1]) for i in range(1,len(v)))
                print(k,sd,name,"meanacc",round(sum(acc)/len(acc),2),
                      "p95step",round(step[int(.95*len(step))],1),"maxstep",round(step[-1],1),flush=True)
    json.dump(cfgs, open(f"{W}/mocap-rig-angles-V4-mix-20261220.json","w"), indent=1)
    frames_dir = "/var/tmp/frames-v4-mix"; os.makedirs(frames_dir, exist_ok=True)
    dur, n = 7.93, int(7.93*30)
    def render(i):
        if os.path.exists(f"{frames_dir}/{i:04d}.png"): return i,{}
        cfg = cfgs[min(len(cfgs)-1, int(i/30*30))]
        ch, joints = build(cfg)
        frame = bg()
        frame.alpha_composite(ch.resize((858, 1170), Image.LANCZOS), (360-429, 1240-1170))
        frame.convert("RGB").save(f"{frames_dir}/{i:04d}.png")
        if i in (0, n//4, n//2, 3*n//4, n-1):
            frame.convert("RGB").save(f"{W}/v4mix-check-{i}.png")
        return i, {k: ((round(v[0]), round(v[1])) if isinstance(v, tuple) else v)
                   for k, v in joints.items()}
    from multiprocessing import Pool
    with Pool(4) as pool:
        for i, joints in pool.imap_unordered(render, range(n)):
            if i in (0, n//4, n//2, 3*n//4, n-1): print(i, joints, flush=True)
    out = os.path.expanduser("~/workspace/tiktok-dance-v2-20261220/cape-jones-tiktok-dance-V4-mocap-mix-20261220.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", f"{frames_dir}/%04d.png",
                    "-i", f"{W}/source.mp4", "-map", "0:v", "-map", "1:a", "-t", str(dur),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-c:a", "aac",
                    "-movflags", "+faststart", out], check=True)
    print(out, os.path.getsize(out))
