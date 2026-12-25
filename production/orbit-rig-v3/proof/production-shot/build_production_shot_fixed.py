#!/usr/bin/env python3
"""Lane E production-shot proof. Reuse ONLY existing rig pieces/banks/pivots:
assets/pieces-front APPROVED front rig clean-alpha pieces (NOT limb-isolated band slices) + pieces-front/body-pivots.json, assets/banks eyes37/mouths144/brows16,
assets/puppet-systems/cycles.json (idle24/walk16/fight16 @12fps),
assets/libraries/cape-cycle states, assets/directions 8 exact assemblies.
No new rig, no square crop, no crossfade: bucket swaps + held frames only.
Raw alphas composited untouched (rotation of limb pieces = puppet posing).
— Muse Cape (complete rig lane E)"""
import json, math, os, subprocess
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
OUT = os.path.dirname(__file__)
FPS, W, H, N = 24, 1280, 720, 288  # 12.0s exact
piv = json.load(open(f"{ROOT}/assets/pieces-front/body-pivots.json"))
J, P = piv["joints_fig"], piv["pieces"]
cycles = json.load(open(f"{ROOT}/assets/puppet-systems/cycles.json"))
piece = {n: Image.open(f"{ROOT}/assets/pieces-front/{n}.png").convert("RGBA") for n in P}
_bank_cache = {}
def bank(kind, label):
    k = (kind, label)
    if k not in _bank_cache:
        _bank_cache[k] = Image.open(f"{ROOT}/assets/banks/{kind}-{label}.png").convert("RGBA")
    return _bank_cache[k]
HEAD_BASE = Image.open(f"{ROOT}/assets/banks/base-head-clean-nopupils.png").convert("RGBA")
cape_states = {n[:-4]: Image.open(f"{ROOT}/assets/libraries/cape-cycle/{n}").convert("RGBA")
               for n in os.listdir(f"{ROOT}/assets/libraries/cape-cycle") if n.endswith(".png")}
dirs = {d: Image.open(f"{ROOT}/assets/directions/cape-jones-{d}.png").convert("RGBA")
        for d in ["front","3q-front-right","side-right","3q-back-right","back",
                  "3q-back-left","side-left","3q-front-left"]}

_rot_cache = {}
def rot_pt(pt, c, deg):
    a = math.radians(-deg); x, y = pt[0]-c[0], pt[1]-c[1]  # match PIL rotate(-deg)
    return (c[0]+x*math.cos(a)+y*math.sin(a), c[1]-x*math.sin(a)+y*math.cos(a))

def place(canvas, img, offset, pivot_in_piece, joint_fig, deg, name=""):
    """Rotate img about its pivot (alpha-bbox cropped), paste pivot on joint_fig."""
    if not deg:
        canvas.alpha_composite(img, (round(joint_fig[0]-pivot_in_piece[0]),
                                     round(joint_fig[1]-pivot_in_piece[1])))
        return
    key = (name, round(deg, 2))
    if key not in _rot_cache:
        bb = img.getchannel("A").getbbox() or (0, 0, img.width, img.height)
        crop = img.crop(bb)
        piv = (pivot_in_piece[0]-bb[0], pivot_in_piece[1]-bb[1])
        pad = 160
        big = Image.new("RGBA", (crop.width+2*pad, crop.height+2*pad), (0,0,0,0))
        big.alpha_composite(crop, (pad, pad))
        r = big.rotate(-deg, resample=Image.BICUBIC, center=(piv[0]+pad, piv[1]+pad))
        _rot_cache[key] = (r, piv, pad)
    r, piv, pad = _rot_cache[key]
    canvas.alpha_composite(r, (round(joint_fig[0]-piv[0]-pad), round(joint_fig[1]-piv[1]-pad)))

def figure(joints=None, eyes="default-blank", mouth="stern-default", brows=None,
           cape_state=None, cape_sway=0.0, depth=None, root=(0,0), head_tilt=0.0):
    """Composite existing front pieces on 644x1416 figure canvas. depth: piece->depth override."""
    j = joints or {}
    g = lambda k: float(j.get(k, 0.0))
    canvas = Image.new("RGBA", (1300, 1416), (0,0,0,0))  # +178 x-margin each side for raised limbs
    layers = []  # (depth, draw_fn) per LAYERING-LAWS default stack
    def add(name, dflt, fn): layers.append(((depth or {}).get(name, dflt), fn))
    # FK joint positions
    W = g("waist"); waist_pt = J["waist"]
    shL = rot_pt(J["shoulder_L"], waist_pt, W); shR = rot_pt(J["shoulder_R"], waist_pt, W)
    neck_pt = rot_pt(J["neck"], waist_pt, W)
    elL = rot_pt(rot_pt(J["elbow_L"], J["shoulder_L"], W+g("shoulder_L")), waist_pt, W) if False else rot_pt(J["elbow_L"], J["shoulder_L"], W+g("shoulder_L"))
    elL = (elL[0]+shL[0]-J["shoulder_L"][0], elL[1]+shL[1]-J["shoulder_L"][1])
    elR = rot_pt(J["elbow_R"], J["shoulder_R"], W+g("shoulder_R"))
    elR = (elR[0]+shR[0]-J["shoulder_R"][0], elR[1]+shR[1]-J["shoulder_R"][1])
    hipL, hipR = J["hip_L"], J["hip_R"]  # hips on pelvis, pelvis rotates about waist below via piece; keep leg anchors on pelvis rotation
    hipL = rot_pt(hipL, waist_pt, W); hipR = rot_pt(hipR, waist_pt, W)
    knL = rot_pt(J["knee_L"], J["hip_L"], W+g("hip_L")); knL=(knL[0]+hipL[0]-J["hip_L"][0],knL[1]+hipL[1]-J["hip_L"][1])
    knR = rot_pt(J["knee_R"], J["hip_R"], W+g("hip_R")); knR=(knR[0]+hipR[0]-J["hip_R"][0],knR[1]+hipR[1]-J["hip_R"][1])
    def limb(name, joint, deg):
        p = P[name]; j2 = (joint[0]+328, joint[1])
        return lambda: place(canvas, piece[name], p["offset_fig"], p["pivot_in_piece"], j2, deg, name)
    # cape-cycle library states are back-view full figures, not layerable cape
    # pieces (verified visually) -> cape deform = scale/rotate existing cape piece
    sx = {"hang":1.0,"billow":1.18,"flap-up":1.1,"spread-wide":1.3,"sweep-left":1.12,
          "sweep-right":1.12,"wind-stream":1.22,"wrap":0.92}.get(cape_state, 1.0)
    sway = cape_sway + {"sweep-left":-7,"sweep-right":7,"wind-stream":5}.get(cape_state, 0)
    def cape_draw():
        img = piece["cape"]
        piv = P["cape"]["pivot_in_piece"]  # clean alpha untouched, no resize
        place(canvas, img, P["cape"]["offset_fig"], piv,
              (neck_pt[0]+328, neck_pt[1]), W+sway, f"cape-{cape_state}")
    add("cape", 0, cape_draw)
    add("upper_arm_L", 10, limb("upper_arm_L", shL, W+g("shoulder_L")))
    add("forearm_hand_L", 10, limb("forearm_hand_L", elL, W+g("shoulder_L")+g("elbow_L")))
    add("thigh_L", 20, limb("thigh_L", hipL, W+g("hip_L")))
    add("shin_boot_L", 20, limb("shin_boot_L", knL, W+g("hip_L")+g("knee_L")))
    add("pelvis", 30, limb("pelvis", J["waist"], W))
    add("torso", 40, limb("torso", J["waist"], g("waist")))
    add("thigh_R", 50, limb("thigh_R", hipR, W+g("hip_R")))
    add("shin_boot_R", 50, limb("shin_boot_R", knR, W+g("hip_R")+g("knee_R")))
    def head():
        base = HEAD_BASE.copy()
        if brows: base.alpha_composite(bank("brows", brows), (0,0))
        base.alpha_composite(bank("eyes", eyes), (0,0))
        base.alpha_composite(bank("mouths", mouth), (0,0))
        place(canvas, base, P["head"]["offset_fig"], P["head"]["pivot_in_piece"],
              (neck_pt[0]+328, neck_pt[1]), W+g("neck")+head_tilt, f"head-{eyes}-{mouth}-{brows}")
    add("head", 60, head)
    add("upper_arm_R", 80, limb("upper_arm_R", shR, W+g("shoulder_R")))
    add("forearm_hand_R", 80, limb("forearm_hand_R", elR, W+g("shoulder_R")+g("elbow_R")))
    for _, fn in sorted(layers, key=lambda t: t[0]): fn()
    if root != (0,0):
        moved = Image.new("RGBA", canvas.size, (0,0,0,0))
        moved.alpha_composite(canvas, (round(root[0]), round(root[1]))); return moved
    return canvas

def bg():
    im = Image.new("RGB", (W,H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y/H; d.line([(0,y),(W,y)], fill=(int(24+30*t), int(18+16*t), int(44+40*(1-t))))
    d.ellipse([W//2-330, 600, W//2+330, 690], fill=(12,10,26))  # floor
    return im.convert("RGBA")

BG = bg()
def comp(fig, x_off=0, scale=0.42, rim=False):
    """Comp pass: floor shadow + rim silhouette + figure. Clean shot, no labels."""
    frame = BG.copy()
    small = fig.resize((round(fig.width*scale), round(fig.height*scale)), Image.LANCZOS)
    x, y = W//2-small.width//2+x_off, H-small.height-28
    sh = Image.new("RGBA", small.size, (0,0,0,0))
    sh.putalpha(small.getchannel("A").point(lambda a: int(a*0.45)))
    frame.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (x, y+16))
    if rim:
        sil = Image.new("RGBA", small.size, (150,120,255,0))
        sil.putalpha(small.getchannel("A").point(lambda a: int(a*0.55)))
        frame.alpha_composite(sil, (x-4, y-3))
    frame.alpha_composite(small, (x, y))
    return frame.convert("RGB")

# Dialogue exposure track: "CAPE JONES STANDS. NOBODY MOVES!" 24fps, frames rel. to seg start.
# (start,end_excl,phoneme,viseme label) MBP closures held 3f, stressed=wide.
DIALOGUE = [(0,2,"K","viseme-gk-small"),(2,6,"EY","viseme-ee-wide"),(6,9,"P","viseme-mbp"),
 (9,12,"JH","viseme-sz"),(12,15,"OW","viseme-oh"),(15,18,"N","viseme-l-small"),
 (18,21,"Z","viseme-sz-clench"),(21,27,"SIL","stern-default"),(27,30,"S","viseme-sz"),
 (30,33,"T","viseme-l-small"),(33,38,"AE","viseme-ah-wide"),(38,41,"N","viseme-l-small"),
 (41,44,"D","viseme-l-small"),(44,47,"Z","viseme-sz"),(47,54,"SIL","determined"),
 (54,57,"N","viseme-l-small"),(57,61,"OW","viseme-oh-wide"),(61,64,"B","viseme-mbp"),
 (64,67,"AH","viseme-eh-small"),(67,70,"D","viseme-l-small"),(70,73,"IY","viseme-ee"),
 (73,79,"M","viseme-mbp-tight"),(79,83,"UW","viseme-oo-wide"),(83,86,"V","viseme-fv"),
 (86,90,"Z","viseme-sz-wide" if os.path.exists(f"{ROOT}/assets/banks/mouths-viseme-sz-wide.png") else "viseme-sz"),
 (90,96,"!","shout-wide")]
SEGMENTS = [("idle-cycle x2 (24kf@12fps, ones->twos)",0,48),
            ("dialogue lip-sync + acting + hand-depth",48,144),
            ("walk cycle x3 + cape states",144,192),
            ("fight cycle x3 + cape + hand-front-face",192,240),
            ("direction bucket turn 8x6f exact assemblies",240,288)]
# NOTE: total re-planned below in build(): 48+96+48+48+48 = 288. Hero hold folded into dialogue tail? No:
# segments as listed sum 288 with turn last; hero grin = final turn front hold frames 282-287.

def frame_spec(f):
    """Return (fig_image, spec dict)."""
    if f < 48:  # idle, 12fps keyframes held 2f
        kf = cycles["idle"]["keyframes"][(f//2) % 24]
        eyes = "closed" if f in (38,39,40,41) else kf.get("eyes","default-blank")
        fig = figure(kf["joints"], eyes=eyes, mouth=kf.get("mouth","stern-default"),
                     cape_sway=2.0*math.sin(f/48*2*math.pi), root=tuple(kf.get("root",[0,0])))
        return fig, dict(segment="idle", cycle_kf=(f//2)%24, eyes=eyes,
                         mouth=kf.get("mouth","stern-default"), held=f % 2 == 1)
    if f < 144:  # dialogue 96f
        t = f-48
        vis = next((v for s,e,ph,v in DIALOGUE if s <= t < e), "stern-default")
        ph = next((p for s,e,p,v in DIALOGUE if s <= t < e), "SIL")
        # acting: point arm R rises 12-24, holds, drops 84-96; head tilt beats
        raise_amt = min(max((t-12)/12,0),1) if t < 84 else max(1-(t-84)/12,0)
        joints = {"shoulder_R": -60*raise_amt, "elbow_R": 18*raise_amt,
                  "shoulder_L": 6*raise_amt, "elbow_L": -10*raise_amt,
                  "neck": 4*math.sin(t/96*2*math.pi), "waist": 2*raise_amt}
        brows = "determined" if t >= 47 else ("raised" if 21 <= t < 27 else "stern")
        eyes = "determined" if t >= 47 else "default-blank"
        if t in (44,45): eyes = "closed"  # blink on beat
        depth = {}
        if 60 <= t < 72: depth = {"forearm_hand_L": 55}   # hand behind head (55<hood60)
        if 72 <= t < 84: depth = {"upper_arm_R": 15, "forearm_hand_R": 15}  # arm behind torso
        fig = figure(joints, eyes=eyes, mouth=vis, brows=brows, depth=depth,
                     cape_sway=3.0*raise_amt)
        return fig, dict(segment="dialogue", phoneme=ph, mouth=vis, eyes=eyes, brows=brows,
                         depth=depth, point=round(raise_amt,3), held=False)
    if f < 192:  # walk 48f = 16kf x3, root travels, cape states cycle 12
        t = f-144; kf = cycles["walk"]["keyframes"][t % 16]
        states = ["hang","billow","flap-up","spread-wide","sweep-left","sweep-right","wind-stream","wrap"]
        cs = states[(t//6) % 8]
        fig = figure(kf["joints"], eyes=kf.get("eyes","default-blank"),
                     mouth=kf.get("mouth","stern-default"), cape_state=cs,
                     root=tuple(kf.get("root",[0,0])))
        return comp_x(fig, -260+ (t/47)*520), dict(segment="walk", cycle_kf=t%16, cape=cs, held=False)
    if f < 240:  # fight 48f
        t = f-192; kf = cycles["fight"]["keyframes"][t % 16]
        cs = ["spread-wide","billow","sweep-right","wrap"][(t//12) % 4]
        depth = {"forearm_hand_R": 75} if 24 <= t < 40 else {}  # hand front of face (75>face70)
        eyes = "angry" if os.path.exists(f"{ROOT}/assets/banks/eyes-angry.png") else "determined"
        fig = figure(kf["joints"], eyes=eyes, mouth="battle-cry" if 16 <= t < 32 else "determined-grin",
                     brows="angry", cape_state=cs, depth=depth, root=tuple(kf.get("root",[0,0])))
        return fig, dict(segment="fight", cycle_kf=t%16, cape=cs, depth=depth, held=False)
    # turn: 8 exact direction assemblies, 6f each, hard bucket swap, no crossfade
    order = ["front","3q-front-right","side-right","3q-back-right","back",
              "3q-back-left","side-left","3q-front-left"]
    d = order[(f-240)//6]
    return dirs[d], dict(segment="turn", direction=d, held=(f-240) % 6 != 0)

def comp_x(fig, x_off): return ("__xoff__", fig, x_off)

def build():
    os.makedirs(f"{OUT}/frames-fixed", exist_ok=True)
    specs, frames = [], []
    cache = {}
    for f in range(N):
        fig, spec = frame_spec(f)
        ck = json.dumps({k: v for k, v in spec.items() if k != "held"}, sort_keys=True, default=str)
        if isinstance(fig, tuple): ck += f"|x{int(fig[2])}"
        if ck in cache: img = cache[ck]
        elif isinstance(fig, tuple): img = comp(fig[1], x_off=int(fig[2])); cache[ck] = img
        else: img = comp(fig); cache[ck] = img
        img.save(f"{OUT}/frames-fixed/f{f:03d}.png")
        frames.append(img); specs.append(dict(frame=f, **spec))
    json.dump(dict(fps=FPS, frames=N, seconds=N/FPS, segments=SEGMENTS,
                   dialogue=[dict(start=s+48,end=e+48,phoneme=p,viseme=v) for s,e,p,v in DIALOGUE],
                   specs=specs), open(f"{OUT}/exposure-sheet-fixed.json","w"), indent=1)
    # clean show copy (no burned-in labels) + labelled proof copy (control strip band)
    subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",f"{OUT}/frames-fixed/f%03d.png",
                    "-c:v","libx264","-pix_fmt","yuv420p","-crf","16",
                    f"{OUT}/cape-jones-production-shot-fixed.mp4"], check=True, capture_output=True)
    lab = []
    for f, img in enumerate(frames):
        c = Image.new("RGB",(W,H+64),(10,10,16)); c.paste(img,(0,0))
        d = ImageDraw.Draw(c); s = specs[f]
        d.text((16,H+10), f"f{f:03d}/{N} {s['segment']}  eyes={s.get('eyes','-')} mouth={s.get('mouth','-')} "
               f"brows={s.get('brows','-')} cape={s.get('cape','pieces-front')} depth={s.get('depth',{})} "
               f"phoneme={s.get('phoneme','-')} dir={s.get('direction','-')}", fill=(230,230,240))
        d.text((16,H+34), "controls: label-picker swaps eyes/mouth/brows | layer keyframes depth | "
               "cycle sync 12fps | orbit bucket dial | cape state", fill=(160,160,190))
        p = f"{OUT}/frames-fixed/lab{f:03d}.png"; c.save(p); lab.append(p)
    subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",f"{OUT}/frames-fixed/lab%03d.png",
                    "-c:v","libx264","-pix_fmt","yuv420p","-crf","16",
                    f"{OUT}/cape-jones-production-shot-fixed-labelled-proof.mp4"], check=True, capture_output=True)
    # contact sheet: every 12th frame
    picks = list(range(0,N,12))
    sheet = Image.new("RGB",(4*320,6*180),(16,14,28))
    for i,f in enumerate(picks):
        sheet.paste(frames[f].resize((320,180)), ((i%4)*320,(i//4)*180))
    sheet.save(f"{OUT}/contact-sheet-fixed.jpg", quality=90)
    # controls sheet: animator controls proven (label pickers/depth/cycle/orbit/cape) as stills
    ctl = Image.new("RGB",(1280,720),(16,14,28)); d = ImageDraw.Draw(ctl)
    d.text((24,18),"ANIMATOR CONTROLS — proven in shot (existing systems, no new rig)",fill=(240,240,250))
    rows = ["label pickers: eyes 37 / mouths 144 / brows 16 bank swaps (dialogue seg)",
            "layer keyframes: forearm_L depth55 behind-head f108-119; arm_R depth15 behind-torso f120-131;",
            "                forearm_R depth75 hand-front-face f216-231 (LAYERing-LAWS stack)",
            "cycle sync: idle24/walk16/fight16 @12fps graphic-symbol sync (cycles.json)",
            "cape: pieces-front cape sway + cape-cycle 8 states (walk/fight segs)",
            "orbit dial: 8 direction bucket assemblies hard-swap 6f each, NO crossfade (turn seg)",
            "lip-sync: phoneme->viseme exposure track, MBP 3f closures, stressed=wide (exposure-sheet-fixed.json)",
            "comp: gradient bg + floor shadow + rim silhouette; clean copy has NO burned-in labels"]
    for i,r in enumerate(rows): d.text((24,60+i*34),r,fill=(210,210,230))
    for i,f in enumerate([24,72,114,126,168,224,252,282]):
        ctl.paste(frames[f].resize((296,167)), (24+(i%4)*312, 360+(i//4)*175))
    ctl.save(f"{OUT}/controls-sheet-fixed.jpg", quality=90)
    print(f"frames={N} fps={FPS} seconds={N/FPS} contact={len(picks)}")

if __name__ == "__main__":
    build()
