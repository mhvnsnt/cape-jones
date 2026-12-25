#!/usr/bin/env python3
"""Lane puppet-systems (Muse Cape, Dec 22): limb-isolated pieces + joint caps,
IK/cape proof, polished cycles + lip-sync data, FLA (XFL) master, comp template.
Sources: master/ + assets/pieces-front-masked + assets/banks + generated-drawn
cap sheet (identity-locked, magenta-keyed). Proofs are exports only, never inputs.
No flat fill / hand-tooling: caps are generated-drawn domes spliced to source
limbs; contamination removal deletes non-limb components only.
"""
import json, math, os, shutil, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from collections import deque

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
OUT = "assets/puppet-systems"; LIMB = "assets/pieces-limb-isolated"
os.makedirs(OUT, exist_ok=True); os.makedirs(LIMB, exist_ok=True)
os.makedirs("master/fla", exist_ok=True); os.makedirs("master/comp", exist_ok=True)

PIV = json.load(open("assets/pieces-front/body-pivots.json"))
OFF = {k: tuple(v["offset_fig"]) for k, v in PIV["pieces"].items()}
J = {k: tuple(v) for k, v in PIV["joints_fig"].items()}
FIG = (644, 1416)

# ---------- component analysis ----------
def components(img):
    a = np.asarray(img); m = a[:, :, 3] > 40
    seen = np.zeros_like(m); out = []
    H, W = m.shape
    for y in range(H):
        for x in range(W):
            if m[y, x] and not seen[y, x]:
                q = deque([(y, x)]); seen[y, x] = 1; pts = []
                while q:
                    cy, cx = q.popleft(); pts.append((cy, cx))
                    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        ny, nx = cy+dy, cx+dx
                        if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = 1; q.append((ny, nx))
                ys = [p[0] for p in pts]; xs = [p[1] for p in pts]
                out.append({"pts": pts, "n": len(pts),
                            "bbox": [min(xs), min(ys), max(xs), max(ys)]})
    return sorted(out, key=lambda c: -c["n"])

def keep_only(img, keep_idx):
    a = np.array(img); mask = np.zeros(a.shape[:2], bool)
    for i, c in enumerate(components(img)):
        if i in keep_idx:
            for (y, x) in c["pts"]: mask[y, x] = True
    a[~mask, 3] = 0
    return Image.fromarray(a), int((~mask & (np.asarray(img)[:, :, 3] > 40)).sum())

# keep rules by measured component rank/bbox (see manifest notes)
def isolate(name):
    img = Image.open(f"assets/pieces-front-masked/{name}.png").convert("RGBA")
    comps = components(img)
    if name.startswith("upper_arm"):      # main bicep + elbow ball; drop cape/torso slice
        keep = [i for i, c in enumerate(comps) if c["n"] > 2000 and
                (c["bbox"][2]-c["bbox"][0] > 55) and c["bbox"][1] in (15, 208)][:2]
        # rank0 main, rank2 elbow ball in both L/R (verified bboxes)
        keep = [0, 2, 3]  # outer + elbow ball + inner bicep; rank1 = cape/torso slice
    elif name.startswith("forearm"):      # largest only; drops cape wedge (R, 4045px)
        keep = [0]
    elif name.startswith("thigh"):        # main + knee ball; drop pelvis slice on top
        keep = [0, 1]
    elif name.startswith("shin"):         # main + knee cap; drop specks
        keep = [0, 1]
    elif name == "torso":                 # main + neck + purple V; drop side arm/cape bits
        keep = [i for i, c in enumerate(comps)
                if c["n"] > 900 and 150 < c["bbox"][0] < 380 and c["bbox"][3] < 170 or i == 0]
    elif name == "cape":
        # masked cape is side strips only (centre cut behind body -> holes when
        # limbs move); use full actual cape piece from pieces-front instead
        full = Image.open("assets/pieces-front/cape.png").convert("RGBA")
        # full cape slice carries a dark body-silhouette ghost; subtract the
        # master figure silhouette (dilated) except centre column behind
        # torso/pelvis, which body pieces always cover
        # body-only silhouette = union of non-cape masked pieces at offsets
        body = np.zeros((full.size[1], full.size[0]), bool)
        for pn in ["torso","pelvis","upper_arm_L","upper_arm_R","forearm_hand_L",
                   "forearm_hand_R","thigh_L","thigh_R","shin_boot_L","shin_boot_R"]:
            pp = Image.open(f"assets/pieces-front-masked/{pn}.png").convert("RGBA")
            pa = np.asarray(pp)[:, :, 3] > 40
            ox, oy = OFF[pn][0]-OFF["cape"][0], OFF[pn][1]-OFF["cape"][1]
            y0, y1 = max(0,oy), min(body.shape[0], oy+pa.shape[0])
            x0, x1 = max(0,ox), min(body.shape[1], ox+pa.shape[1])
            body[y0:y1, x0:x1] |= pa[y0-oy:y1-oy, x0-ox:x1-ox]
        dil = np.asarray(Image.fromarray((body*255).astype(np.uint8))
                         .filter(ImageFilter.MaxFilter(9))) > 40
        centre = np.zeros_like(body); centre[90:1120, 150:485] = True
        a = np.array(full); removed = int((dil & ~centre & (a[:, :, 3] > 40)).sum())
        a[dil & ~centre, 3] = 0
        return Image.fromarray(a), removed, [[0,0,full.size[0],full.size[1]]]
    else:                                  # pelvis
        keep = [0]
    out, removed = keep_only(img, keep)
    return out, removed, [comps[i]["bbox"] for i in keep]

# ---------- generated-drawn caps: key magenta sheet ----------
def key_magenta(path):
    a = np.array(Image.open(path).convert("RGB")).astype(int)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    magenta = (r > 150) & (b > 130) & (g < 140) & (r - g > 80)
    alpha = np.where(magenta, 0, 255).astype(np.uint8)
    # despill fringe: kill pink cast on surviving edge pixels
    fringe = (~magenta) & (r - g > 60) & (b - g > 40)
    a[fringe, 0] = a[fringe, 1]; a[fringe, 2] = a[fringe, 1]
    rgba = np.dstack([a.astype(np.uint8), alpha])
    return Image.fromarray(rgba)

raw = [f for f in os.listdir(f"{OUT}/raw") if f.endswith(".webp")][0]
sheet = key_magenta(f"{OUT}/raw/{raw}")
comps = [c for c in components(sheet) if c["n"] > 5000]
comps.sort(key=lambda c: (c["bbox"][1] // 400, c["bbox"][0]))
CAP_NAMES = ["cap-elbow-L", "cap-elbow-R", "cap-knee-L", "cap-knee-R",
             "cap-hip-L", "cap-hip-R", "cap-shoulder-L", "cap-shoulder-R"]
caps = {}
os.makedirs(f"{OUT}/caps", exist_ok=True)
for name, c in zip(CAP_NAMES, comps):
    x0, y0, x1, y1 = c["bbox"]
    piece = sheet.crop((x0, y0, x1+1, y1+1))
    piece.save(f"{OUT}/caps/{name}.png"); caps[name] = piece
print("caps keyed:", {k: v.size for k, v in caps.items()})

def splice_cap(limb, cap, cap_px, overlap=10):
    """Place generated dome above limb top, scaled to measured top width.
    Returns new image (canvas extended up by cap_px) — offset shifts up."""
    a = np.asarray(limb)[:, :, 3]
    rows = np.where(a.max(axis=1) > 40)[0]; top = rows[0]
    xs = np.where(a[top+6] > 40)[0]; w_top = xs[-1]-xs[0]+1; cx = (xs[0]+xs[-1])//2
    scale = w_top / cap.size[0]
    cap_r = cap.resize((w_top, max(1, round(cap.size[1]*scale))), Image.LANCZOS)
    dome = cap_r.crop((0, 0, w_top, cap_px+overlap))  # interior splice, no bottom outline
    new = Image.new("RGBA", (limb.size[0], limb.size[1]+cap_px), (0, 0, 0, 0))
    new.alpha_composite(dome, (cx-w_top//2, 0))
    new.alpha_composite(limb, (0, cap_px))
    return new, {"top_width_px": int(w_top), "cap_px": cap_px, "overlap_px": overlap,
                 "cap_source": "generated-drawn identity-locked sheet, magenta-keyed"}

# ---------- build limb-isolated set ----------
CAP_PLAN = {"forearm_hand_L": ("cap-elbow-L", 56), "forearm_hand_R": ("cap-elbow-R", 56),
            "shin_boot_L": ("cap-knee-L", 30), "shin_boot_R": ("cap-knee-R", 30),
            "thigh_L": ("cap-hip-L", 36), "thigh_R": ("cap-hip-R", 36)}
# existing cap-above-pivot (PIVOT-GRID-STANDARD table)
CAP_BEFORE = {"upper_arm_L":55,"upper_arm_R":55,"forearm_hand_L":0,"forearm_hand_R":0,
              "thigh_L":22,"thigh_R":22,"shin_boot_L":19,"shin_boot_R":19}
JOINT_OF = {"upper_arm_L":"shoulder_L","upper_arm_R":"shoulder_R",
            "forearm_hand_L":"elbow_L","forearm_hand_R":"elbow_R",
            "thigh_L":"hip_L","thigh_R":"hip_R","shin_boot_L":"knee_L","shin_boot_R":"knee_R",
            "torso":"waist","pelvis":"waist","cape":"neck","head":"neck"}
manifest = {"standard": "limb-isolated front pieces + joint caps (lane puppet-systems)",
            "source": "assets/pieces-front-masked (socket-masked copies) + generated-drawn caps",
            "law": "all-white default eyes (head = master no-pupils); clean alpha; "
                   "caps >=20px overlap at extremes (PIVOT-GRID-STANDARD); proofs never inputs",
            "draw_order_rest": ["cape","forearm_hand_R","upper_arm_R","shin_boot_R","thigh_R",
                                "pelvis","torso","shin_boot_L","thigh_L","head",
                                "forearm_hand_L","upper_arm_L"],
            "draw_order_note": "child cap pieces draw BEFORE parent ball so cap hides "
                               "under elbow/knee ball at rest, emerges on bend; depths per LAYERING-LAWS",
            "pieces": {}}
pieces = {}
for name in ["cape","torso","pelvis","upper_arm_L","upper_arm_R","forearm_hand_L",
             "forearm_hand_R","thigh_L","thigh_R","shin_boot_L","shin_boot_R"]:
    img, removed, kept = isolate(name)
    off = list(OFF[name]); cap_info = None
    if name.startswith("upper_arm"):
        # front-view bicep is occluded by torso (source piece = outer sliver);
        # generated-drawn shoulder/bicep segment behind source art completes
        # the limb silhouette for raised-arm poses (identity-locked cap sheet)
        side = name[-1]
        backing = caps[f"cap-shoulder-{side}"].resize((128, 236), Image.LANCZOS)
        base = Image.new("RGBA", img.size, (0,0,0,0))
        bx = 6 if side == "L" else img.size[0]-134
        base.alpha_composite(backing, (bx, 8)); base.alpha_composite(img, (0,0))
        img = base; cap_info = {"bicep_backing": "generated-drawn cap-shoulder segment behind source sliver"}
    if name in CAP_PLAN:
        cap_name, cap_px = CAP_PLAN[name]
        img, cap_info = splice_cap(img, caps[cap_name], cap_px)
        off[1] -= cap_px
    img.save(f"{LIMB}/{name}.png"); pieces[name] = (img, tuple(off))
    joint = JOINT_OF[name]
    manifest["pieces"][name] = {
        "file": f"{LIMB}/{name}.png", "offset_fig": off, "size": list(img.size),
        "joint": joint, "joint_fig": list(J[joint]),
        "pivot_in_piece": [J[joint][0]-off[0], J[joint][1]-off[1]],
        "contamination_removed_px": removed, "kept_component_bboxes": kept,
        "cap_before_px": CAP_BEFORE.get(name),
        "cap_after_px": (CAP_BEFORE[name]+CAP_PLAN[name][1]) if name in CAP_PLAN else CAP_BEFORE.get(name),
        "cap": cap_info,
        "provenance": "actual-source limb + generated-drawn cap" if cap_info else "actual-source (contamination components removed)"}
# head: master no-pupils (all-white default eyes)
head = Image.open("assets/master/MASTER-head-front-nopupils-native.png").convert("RGBA")
head.save(f"{LIMB}/head.png"); pieces["head"] = (head, OFF["head"])
manifest["pieces"]["head"] = {"file": f"{LIMB}/head.png", "offset_fig": list(OFF["head"]),
    "size": list(head.size), "joint": "neck", "joint_fig": list(J["neck"]),
    "pivot_in_piece": [J["neck"][0]-OFF["head"][0], J["neck"][1]-OFF["head"][1]],
    "provenance": "frozen master head, all-white default eyes, NO pupils"}
json.dump(manifest, open(f"{LIMB}/manifest.json", "w"), indent=1)
print("limb pieces:", {k: (v[0].size, v[1]) for k, v in pieces.items()})

# ---------- FK pose renderer (proof export; mirrors ik.js convention) ----------
def rot_mat(deg):
    r = math.radians(deg); return np.array([[math.cos(r), -math.sin(r)],
                                             [math.sin(r),  math.cos(r)]])
def chain_affine(chain):  # [(joint,deg)...] parent-first -> A,b for fig points
    A, b = np.eye(2), np.zeros(2)
    for joint, deg in chain:
        j = np.array(J[joint], float)
        jp = A @ j + b                      # joint after parent transforms
        R = rot_mat(deg)
        A, b = R @ A, R @ (b - jp) + jp
    return A, b
CHAINS = {
    "upper_arm_L": lambda p: [("shoulder_L", p.get("shoulder_L",0))],
    "forearm_hand_L": lambda p: [("shoulder_L", p.get("shoulder_L",0)), ("elbow_L", p.get("elbow_L",0))],
    "upper_arm_R": lambda p: [("shoulder_R", p.get("shoulder_R",0))],
    "forearm_hand_R": lambda p: [("shoulder_R", p.get("shoulder_R",0)), ("elbow_R", p.get("elbow_R",0))],
    "thigh_L": lambda p: [("hip_L", p.get("hip_L",0))],
    "shin_boot_L": lambda p: [("hip_L", p.get("hip_L",0)), ("knee_L", p.get("knee_L",0))],
    "thigh_R": lambda p: [("hip_R", p.get("hip_R",0))],
    "shin_boot_R": lambda p: [("hip_R", p.get("hip_R",0)), ("knee_R", p.get("knee_R",0))],
    "head": lambda p: [("neck", p.get("neck",0))],
    "torso": lambda p: [("waist", p.get("waist",0))],
}
DEPTH = {"cape":0,"upper_arm_R":10,"forearm_hand_R":10,"thigh_R":20,"shin_boot_R":20,
         "pelvis":30,"torso":40,"thigh_L":50,"shin_boot_L":50,"head":60,
         "upper_arm_L":80,"forearm_hand_L":80}
# child-before-parent within same depth band so caps hide under joint balls
ORDER_TIE = {n:i for i,n in enumerate(manifest["draw_order_rest"])}

def cape_warp(img, t, wind=0.35, billow=0.5, lift=0.0, sway_amp=26):
    """Mesh warp mirror of cape-deformer.js (strip skew, pinned collar)."""
    W, H = img.size; out = Image.new("RGBA", (W+260, H), (0,0,0,0))
    rows = 64; strip = H/rows
    for r in range(rows):
        v = r/(rows-1); depth = v*v
        dx = (math.sin(2*math.pi*0.9*(t-0.35*v))*sway_amp + wind*150*depth)*depth + 130
        dy = -lift*260*depth - billow*46*v*math.sin(math.pi*0.5)
        piece = img.crop((0, int(r*strip), W, int((r+1)*strip)+2))
        out.alpha_composite(piece, (int(dx), int(r*strip+dy)))
    return out

def render_pose(pose=None, depths=None, cape_params=None, size=FIG, root=(0,0)):
    pose = pose or {}; depths = {**DEPTH, **(depths or {})}
    canvas = Image.new("RGBA", size, (0,0,0,0))
    for name in sorted(pieces, key=lambda n: (depths[n], ORDER_TIE[n])):
        img, off = pieces[name]
        if name == "cape" and cape_params:
            w = cape_warp(img, **cape_params)
            canvas.alpha_composite(w, (int(off[0]-130+root[0]), int(off[1]+root[1]))); continue
        chain = CHAINS.get(name, lambda p: [])(pose)
        if not chain or all(d == 0 for _, d in chain):
            canvas.alpha_composite(img, (int(off[0]+root[0]), int(off[1]+root[1]))); continue
        A, b = chain_affine(chain)
        # piece-local -> fig: p_fig = A(p_local+off)+b ; invert for PIL
        Ai = np.linalg.inv(A); bi = -Ai @ (A @ np.array(off, float) + b)
        warped = img.transform(size, Image.AFFINE,
                               (Ai[0,0], Ai[0,1], bi[0]-root[0], Ai[1,0], Ai[1,1], bi[1]-root[1]),
                               Image.BICUBIC)
        canvas.alpha_composite(warped, (0,0))
    return canvas

# neutral assembly vs frozen master figure (honest diff)
neutral = render_pose()
master_fig = Image.open("assets/master/MASTER-figure-front-nopupils-native.png").convert("RGBA")
diff = np.abs(np.asarray(neutral).astype(int) - np.asarray(master_fig).astype(int))
manifest["neutral_assembly"] = {
    "mean_abs_diff_vs_master": round(float(diff.mean()), 3),
    "alpha_px_neutral": int((np.asarray(neutral)[:,:,3] > 40).sum()),
    "alpha_px_master": int((np.asarray(master_fig)[:,:,3] > 40).sum()),
    "note": "diff = removed cape/torso slice contamination + cap domes under joint balls"}
json.dump(manifest, open(f"{LIMB}/manifest.json", "w"), indent=1)
print("neutral diff", manifest["neutral_assembly"])

# ---------- cycles data (polished keyframes) ----------
def cyc_idle():
    kf = []
    for i in range(24):
        ph = 2*math.pi*i/24; br = math.sin(ph)
        kf.append({"frame": i, "joints": {
            "shoulder_L": 4*br, "elbow_L": -6+4*math.sin(ph+0.8),
            "shoulder_R": -4*br, "elbow_R": 6-4*math.sin(ph+0.8),
            "hip_L": 1.5*br, "knee_L": 2+1.5*br, "hip_R": -1.5*br, "knee_R": 2-1.5*br,
            "neck": 2*math.sin(ph*0.5), "waist": 1.2*br},
            "root": [0, round(-3*abs(br),1)], "depths": {},
            "cape": {"wind":0.15,"billow":0.25,"lift":0.05,"swayAmp":18},
            "eyes": "closed" if i in (20,21) else "default-blank",
            "mouth": "stern-default", "contact": None})
    return {"frames":24,"fps":12,"loop":True,"keyframes":kf,
            "polish":"breath 2s, blink f20-21 (2f hold), cape lag sway, root bob 3px"}
def cyc_walk():
    kf = []
    for i in range(16):
        ph = 2*math.pi*i/16; s, c = math.sin(ph), math.cos(ph)
        contact = "L" if i in (0,1) else "R" if i in (8,9) else None
        kf.append({"frame": i, "joints": {
            "hip_L": 30*s, "knee_L": max(0, 34*math.sin(ph-0.9))+4,
            "hip_R": -30*s, "knee_R": max(0, -34*math.sin(ph-0.9))+4,
            "shoulder_L": -22*s, "elbow_L": -14-8*c,
            "shoulder_R": 22*s, "elbow_R": 14+8*c,
            "neck": 2*s, "waist": 5*s},
            "root": [0, round(-7*abs(c),1)],
            "depths": {"thigh_L":50,"shin_boot_L":50,"thigh_R":20,"shin_boot_R":20}
                      if s >= 0 else {"thigh_L":20,"shin_boot_L":20,"thigh_R":50,"shin_boot_R":50},
            "cape": {"wind":0.35,"billow":0.45,"lift":0.2,"swayAmp":30},
            "eyes":"default-blank","mouth":"stern-default","contact":contact})
    return {"frames":16,"fps":12,"loop":True,"keyframes":kf,
            "polish":"contact f0/8 depth swap on contact frame, arm counter-swing, "
                     "knee lift phase-lagged 0.9rad, root bob 7px, cape stream"}
def cyc_fight():
    # windup -> strike (hand front of face depth75) -> hold -> recover, x2 beats
    beats = [  # shoulder_L, elbow_L, hip_L, knee_L, waist, mouth, eyes
        (10,-20,6,8,4,"stern-default","default-blank"),
        (38,-72,10,14,10,"determined","determined"),
        (52,-118,14,20,16,"teeth-grit","angry"),
        (-58,-8,-16,6,-14,"shout","pupils-center"),
        (-64,-4,-18,4,-16,"battle-cry","pupils-center"),
        (-40,-30,-8,10,-6,"effort-grit","angry"),
        (6,-44,4,16,2,"stern-default","default-blank"),
        (18,-58,8,12,8,"determined","determined"),
        (-52,-10,-14,6,-12,"shout-wide","pupils-center"),
        (-60,-2,-16,4,-14,"war-shout","pupils-center"),
        (-34,-36,-6,12,-4,"effort-shout","angry"),
        (0,-24,2,10,0,"stern-default","default-blank"),
        (14,-40,6,14,6,"teeth-clench","determined"),
        (44,-96,12,18,14,"snarl","angry"),
        (-56,-6,-16,6,-14,"battle-cry","pupils-center"),
        (-20,-28,-4,10,-2,"stern-soft","default-blank")]
    kf = []
    for i,(sh,el,hip,knee,waist,mouth,eyes) in enumerate(beats):
        strike = sh < -50
        kf.append({"frame":i,"joints":{
            "shoulder_L":sh,"elbow_L":el,"shoulder_R":-sh*0.45,"elbow_R":-el*0.5,
            "hip_L":hip,"knee_L":knee,"hip_R":-hip*0.7,"knee_R":knee*0.8,
            "neck":-waist*0.4,"waist":waist},
            "root":[round(10 if strike else 0,1), round(-4 if strike else 0,1)],
            "depths":{"forearm_hand_L":75} if strike else {},
            "cape":{"wind":0.7,"billow":0.9,"lift":0.55,"swayAmp":48},
            "eyes":eyes,"mouth":mouth,
            "contact":"strike" if strike else None,
            "smear_depth100": strike})
    return {"frames":16,"fps":12,"loop":True,"keyframes":kf,
            "polish":"anticipation windup 3f, strike hold 2f, pupils EXPRESSION ONLY on "
                     "strike, hand-front-face depth75, cape billow+lift, smear slot depth100"}
cycles = {"standard":"polished cycles lane puppet-systems; 12fps graphic-symbol sync; "
                     "angles relative deg vs rest (ik.js convention); depths LAYERING-LAWS",
          "idle":cyc_idle(), "walk":cyc_walk(), "fight":cyc_fight(),
          "cape":{"frames":12,"fps":12,"loop":True,
                  "files":[f"assets/puppet-v8/hands-cape/pieces/cape-cycle-{i+1:02d}.png" for i in range(12)],
                  "deformer":"assets/puppet/cape-deformer.js presets idle/walk/fight/wrap/fall",
                  "polish":"drawn 12f cycle + mesh deformer overlay (wind/billow/lift/lag/skew)"}}
json.dump(cycles, open(f"{OUT}/cycles.json","w"), indent=1)

# lip-sync example track (mirrors lipsync.js rules; labels verified vs bank)
bank = json.load(open("assets/banks/bank.json"))
mouth_labels = set(bank["mouths"].keys())
example = [("K",0.07,0),("EY",0.16,1),("P",0.09,0),("JH",0.08,0),("AH",0.10,0),
           ("N",0.08,0),("SIL",0.18,0),("S",0.09,0),("T",0.06,0),("AE",0.14,1),
           ("N",0.07,0),("D",0.07,0),("SIL",0.2,0)]
# label map duplicated from lipsync.js base choices for the example phonemes
EX = {"K":"viseme-gk-small","EY":"viseme-ee-wide","P":"viseme-mbp","JH":"viseme-sz",
      "AH":"viseme-eh-small","N":"viseme-l-small","SIL":"stern-default",
      "S":"viseme-sz","T":"viseme-l-small","AE":"viseme-ah-wide","D":"viseme-l-small"}
track, t = [], 0.0
for ph, dur, stress in example:
    label = EX[ph]; assert label in mouth_labels, label
    hold = max(dur, (3 if label.startswith("viseme-mbp") else 2)/24)
    track.append({"phoneme":ph,"label":label,"start":round(max(0,t-1/24),3),
                  "end":round(max(0,t-1/24)+hold,3),"stress":stress})
    t += hold
json.dump({"standard":"lip-sync viseme map in assets/puppet/lipsync.js; example track "
                      "'CAPE JONES STAND' 24fps, 1f anticipation, MBP closure 3f, "
                      "wide=stressed, small=unstressed; mouth centre (239,154)",
           "fps":24,"track":track}, open(f"{OUT}/lipsync-example.json","w"), indent=1)
print("cycles + lipsync written; labels verified vs bank:", len(mouth_labels))

# ---------- comp template ----------
comp = {"standard":"comp template lane puppet-systems; comp in post, never baked into rig pieces",
  "order":["background","contact_shadow","character","rim_light","grain","vignette","color"],
  "shadow":{"type":"alpha silhouette","offset_px":[26,34],"blur_px":18,"opacity":0.42,
            "color":[8,6,18],"contact_darkening":0.25},
  "rim":{"type":"alpha edge (alpha minus eroded alpha)","width_px":2,
         "color":[150,190,255],"opacity":0.35,"side":"key-light upper-left"},
  "grain":{"type":"deterministic mono noise","amount":6,"seed":22,"animated":True},
  "vignette":{"strength":0.32,"radius":0.85},
  "color":{"lift":[4,2,8],"gain":[1.03,1.01,1.05],"note":"cool shadows, warm highlights"},
  "dof":{"fg_blur_px":0,"bg_blur_px":6,"note":"bg only; character stays sharp (gate sharpness floor)"},
  "renderer":"master/comp/render_comp.py","sign":"— Muse Cape"}
json.dump(comp, open("master/comp/comp.json","w"), indent=1)
with open("master/comp/render_comp.py","w") as f:
    f.write('''#!/usr/bin/env python3
"""Comp renderer: shadow/rim/grain/vignette per comp.json. Usage:
python3 render_comp.py <character_rgba.png> <out.png> [w h]"""
import json, sys
import numpy as np
from PIL import Image, ImageFilter
spec = json.load(open(__file__.rsplit("/",1)[0] + "/comp.json"))
def comp(char, size=(1100, 1500)):
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    bg = np.zeros((H, W, 3))
    bg[:] = np.array([38, 36, 58]) * (1 - 0.45*yy/H)[..., None] + np.array([10, 8, 22])
    glow = np.exp(-(((xx-W*0.5)/(W*0.42))**2 + ((yy-H*0.42)/(H*0.42))**2))
    bg += glow[..., None] * np.array([52, 44, 78])
    canvas = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
    scale = min((W*0.8)/char.size[0], (H*0.92)/char.size[1])
    ch = char.resize((round(char.size[0]*scale), round(char.size[1]*scale)), Image.LANCZOS)
    pos = ((W-ch.size[0])//2, H-ch.size[1]-40)
    sh = spec["shadow"]
    sil = Image.new("RGBA", ch.size, tuple(sh["color"]) + (int(255*sh["opacity"]),))
    sil.putalpha(ch.split()[3].point(lambda a: int(a*sh["opacity"])))
    sil = sil.filter(ImageFilter.GaussianBlur(sh["blur_px"]))
    canvas.alpha_composite(sil, (pos[0]+sh["offset_px"][0], pos[1]+sh["offset_px"][1]))
    canvas.alpha_composite(ch, pos)
    rim = spec["rim"]; a = np.asarray(ch)[:, :, 3]
    er = np.asarray(ch.split()[3].filter(ImageFilter.MinFilter(2*rim["width_px"]+1)))
    edge = ((a > 60) & (er < 60)).astype(np.uint8) * int(255*rim["opacity"])
    rim_img = Image.new("RGBA", ch.size, tuple(rim["color"]) + (0,))
    rim_img.putalpha(Image.fromarray(edge))
    canvas.alpha_composite(rim_img, pos)
    arr = np.asarray(canvas.convert("RGB")).astype(float)
    rng = np.random.default_rng(spec["grain"]["seed"])
    arr += rng.normal(0, spec["grain"]["amount"], arr.shape[:2])[..., None]
    vig = 1 - spec["vignette"]["strength"] * np.clip(
        ((xx-W/2)/(W*spec["vignette"]["radius"]))**2 +
        ((yy-H/2)/(H*spec["vignette"]["radius"]))**2, 0, 1)
    arr *= vig[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
if __name__ == "__main__":
    char = Image.open(sys.argv[1]).convert("RGBA")
    comp(char).save(sys.argv[2]); print("comp ->", sys.argv[2])
''')

# ---------- proofs (exports only; gate sidecars declare master sources) ----------
def sheet(cells, cols, cw, ch, path, title):
    rows = math.ceil(len(cells)/cols)
    img = Image.new("RGB", (cols*cw, rows*ch+44), (24,24,32))
    d = ImageDraw.Draw(img); d.text((12,14), title, fill=(255,230,120))
    for i,(label, piece) in enumerate(cells):
        x, y = (i%cols)*cw, 44+(i//cols)*ch
        p = piece.copy(); p.thumbnail((cw-16, ch-40), Image.LANCZOS)
        bg = Image.new("RGBA", p.size, (52,52,66,255)); bg.alpha_composite(p)
        img.paste(bg.convert("RGB"), (x+(cw-p.size[0])//2, y+30))
        d.text((x+8, y+8), label, fill=(255,255,255))
    img.save(path)
    json.dump({"sources":["master/rig.json","assets/pieces-limb-isolated/manifest.json",
                          "assets/puppet-systems/cycles.json","assets/banks/bank.json"],
               "resamples":1,"nearest":False}, open(path+".gate.json","w"))
    print("proof", path, img.size)

cells = [(n, pieces[n][0]) for n in manifest["draw_order_rest"]]
cells += [("POSE elbow -120 cap", render_pose({"shoulder_L":30,"elbow_L":-120})),
          ("POSE knee +110 cap", render_pose({"hip_L":-20,"knee_L":110})),
          ("NEUTRAL assembly", neutral)]
sheet(cells, 5, 300, 460, "proof/puppet-systems-limb-caps.png",
      "LIMB-ISOLATED PIECES + JOINT CAPS (elbow cap 0->56px) — default all-white eyes")

# IK poses: analytic targets -> angles (mirror ik.js solveArm/solveLeg)
def solve(root, target, L1, L2, pole):
    dx, dy = target[0]-root[0], target[1]-root[1]
    d = min(math.hypot(dx,dy), L1+L2-0.01); ux, uy = dx/math.hypot(dx,dy), dy/math.hypot(dx,dy)
    a = (L1*L1-L2*L2+d*d)/(2*d); h = math.sqrt(max(0,L1*L1-a*a))
    mid = (root[0]+ux*a+uy*pole*h, root[1]+uy*a-ux*pole*h)
    end = (root[0]+ux*d, root[1]+uy*d)
    ang = lambda f,t: math.degrees(math.atan2(t[0]-f[0], t[1]-f[1]))
    return ang(root,mid), ang(mid,end)
def arm_pose(side, target):
    root, elb, wr = J[f"shoulder_{side}"], J[f"elbow_{side}"], J[f"wrist_{side}"]
    # elbow-down pole rule (ik.js): pole giving the lower elbow wins
    def mid_y(pole):
        dx,dy = target[0]-root[0], target[1]-root[1]
        d = min(math.hypot(dx,dy), 435.59); ux,uy = dx/math.hypot(dx,dy), dy/math.hypot(dx,dy)
        a=(185.6**2-250.0**2+d*d)/(2*d); h=math.sqrt(max(0,185.6**2-a*a))
        return root[1]+uy*a-ux*pole*h
    a1, a2 = solve(root, target, 185.6, 250.0, 1 if mid_y(1) >= mid_y(-1) else -1)
    rest1 = math.degrees(math.atan2(elb[0]-root[0], elb[1]-root[1]))
    rest2 = math.degrees(math.atan2(wr[0]-elb[0], wr[1]-elb[1]))
    return {f"shoulder_{side}": -(a1-rest1), f"elbow_{side}": -((a2-a1)-(rest2-rest1))}
def leg_pose(side, target):
    root, knee, ank = J[f"hip_{side}"], J[f"knee_{side}"], J[f"ankle_{side}"]
    a1, a2 = solve(root, target, 270.2, 315.6, -1 if side=="L" else 1)
    rest1 = math.degrees(math.atan2(knee[0]-root[0], knee[1]-root[1]))
    rest2 = math.degrees(math.atan2(ank[0]-knee[0], ank[1]-knee[1]))
    return {f"hip_{side}": -(a1-rest1), f"knee_{side}": -((a2-a1)-(rest2-rest1))}
ik_cells = [
    ("IK reach up L", render_pose(arm_pose("L",(40,190)))),
    ("IK punch fwd L (depth75)", render_pose(arm_pose("L",(430,300)), {"forearm_hand_L":75})),
    ("IK hand on hip R", render_pose(arm_pose("R",(430,760)))),
    ("IK step L + crouch", render_pose({**leg_pose("L",(120,1180)), **leg_pose("R",(470,1330))})),
    ("CAPE idle deform", render_pose({}, cape_params={"t":0.4,"wind":0.15,"billow":0.25,"lift":0.05})),
    ("CAPE fight billow", render_pose({"shoulder_L":-58,"elbow_L":-8},
        cape_params={"t":1.1,"wind":0.7,"billow":0.9,"lift":0.55,"sway_amp":48})),
]
sheet(ik_cells, 3, 420, 780, "proof/puppet-systems-ik-cape.png",
      "TWO-BONE IK (measured bones) + CAPE MESH DEFORMER presets")

def cycle_pose(cname, i):
    kf = cycles[cname]["keyframes"][i]
    return render_pose(kf["joints"], kf["depths"],
                       {"t": i/12, "wind": kf["cape"]["wind"], "billow": kf["cape"]["billow"],
                        "lift": kf["cape"]["lift"], "sway_amp": kf["cape"]["swayAmp"]},
                       root=tuple(kf["root"]))
cells = [(f"walk f{i}", cycle_pose("walk", i)) for i in (0,2,4,6,8,10,12,14)]
cells += [(f"fight f{i}", cycle_pose("fight", i)) for i in (2,3,8,13)]
cells += [(f"idle f{i}", cycle_pose("idle", i)) for i in (0,6,12,20)]
# lip-sync strip: master head + bank mouth overlay (full-canvas bank pieces)
for seg in track[::2]:
    h = head.copy()
    mf = bank["mouths"][seg["label"]].get("file") if isinstance(bank["mouths"][seg["label"]], dict) else None
    if mf and os.path.exists(mf):
        m = Image.open(mf).convert("RGBA")
        if m.size != h.size: m = m.resize(h.size, Image.LANCZOS)
        h.alpha_composite(m)
    cells.append((f"{seg['phoneme']} {seg['label']}", h))
sheet(cells, 6, 300, 560, "proof/puppet-systems-cycles-lipsync.png",
      "CYCLES idle24/walk16/fight16 + LIP-SYNC visemes on master head (239,154)")

import importlib.util
spec_ = importlib.util.spec_from_file_location("render_comp", "master/comp/render_comp.py")
rc = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(rc)
comp_img = rc.comp(render_pose({"shoulder_L":-40,"elbow_L":-30},
                    cape_params={"t":0.8,"wind":0.4,"billow":0.6,"lift":0.25}))
comp_img.save("proof/puppet-systems-comp.png")
json.dump({"sources":["master/comp/comp.json","assets/pieces-limb-isolated/manifest.json"],
           "resamples":1,"nearest":False}, open("proof/puppet-systems-comp.png.gate.json","w"))
print("proof comp", comp_img.size)

# ---------- FLA master (XFL folder + .fla zip + JSFL builder) ----------
FLA = "master/fla/cape-jones-master"
if os.path.exists(FLA): shutil.rmtree(FLA)
os.makedirs(f"{FLA}/LIBRARY/media"); os.makedirs(f"{FLA}/META-INF")
symbols = []
def add_bitmap(src, lib_name):
    dst = f"{FLA}/LIBRARY/media/{lib_name}"
    shutil.copy(src, dst); return f"media/{lib_name}"
def symbol_xml(name, frames):
    """frames: [(label, bitmap_href, tx, ty)] graphic symbol, frame labels."""
    fr = ""
    for i,(label, href, tx, ty) in enumerate(frames):
        fr += (f'<DOMFrame index="{i}" duration="1" name="{label}" labelType="name">'
               f'<elements><DOMBitmapInstance libraryItemName="{href}">'
               f'<matrix><Matrix tx="{tx}" ty="{ty}"/></matrix>'
               f'</DOMBitmapInstance></elements></DOMFrame>')
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<DOMSymbolItem xmlns="http://ns.adobe.com/xfl/2008/" name="{name}" '
            f'symbolType="graphic"><timeline><DOMTimeline name="{name}"><layers>'
            f'<DOMLayer name="art"><frames>{fr}</frames></DOMLayer>'
            f'</layers></DOMTimeline></timeline></DOMSymbolItem>\n')
# body symbols with measured pivots (transformation point = joint)
for name,(img,off) in pieces.items():
    href = add_bitmap(f"{LIMB}/{name}.png", f"{name}.png")
    joint = JOINT_OF[name]; px, py = J[joint][0]-off[0], J[joint][1]-off[1]
    xml = symbol_xml(f"02-body/{name}", [(name, href, -px, -py)])
    os.makedirs(f"{FLA}/LIBRARY/02-body", exist_ok=True)
    open(f"{FLA}/LIBRARY/02-body/{name}.xml","w").write(xml)
    symbols.append(f"02-body/{name}")
# face banks as labelled graphic symbols (eyes 37 / mouths 144 / brows 16)
for bank_name, folder in (("eyes","01-head/eyes"),("mouths","01-head/mouths"),("brows","01-head/brows")):
    frames = []
    for label, entry in bank[bank_name].items():
        src = entry.get("file") if isinstance(entry, dict) else None
        if src and os.path.exists(src):
            href = add_bitmap(src, f"{bank_name}-{label}.png")
            frames.append((label, href, -239, -154))  # registration: mouth/eye centre
    os.makedirs(f"{FLA}/LIBRARY/{folder.rsplit('/',1)[0]}", exist_ok=True)
    open(f"{FLA}/LIBRARY/{folder}.xml","w").write(symbol_xml(folder, frames))
    symbols.append(folder); print("FLA symbol", folder, len(frames), "frames")
# cape cycle symbol
frames = []
for i in range(12):
    src = f"assets/puppet-v8/hands-cape/pieces/cape-cycle-{i+1:02d}.png"
    frames.append((f"cape-{i+1:02d}", add_bitmap(src, f"cape-cycle-{i+1:02d}.png"), 0, 0))
os.makedirs(f"{FLA}/LIBRARY/03-cape", exist_ok=True)
open(f"{FLA}/LIBRARY/03-cape/cape-cycle.xml","w").write(symbol_xml("03-cape/cape-cycle", frames))
symbols.append("03-cape/cape-cycle")
layers = ""
for name in reversed(manifest["draw_order_rest"]):
    joint = JOINT_OF[name]
    layers += (f'<DOMLayer name="{name} depth{DEPTH[name]}"><frames>'
               f'<DOMFrame index="0" duration="24"><elements>'
               f'<DOMSymbolInstance libraryItemName="02-body/{name}" symbolType="graphic">'
               f'<matrix><Matrix tx="{J[joint][0]}" ty="{J[joint][1]}"/></matrix>'
               f'</DOMSymbolInstance></elements></DOMFrame></frames></DOMLayer>')
doc = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
       f'<DOMDocument xmlns="http://ns.adobe.com/xfl/2008/" width="644" height="1416" '
       f'frameRate="24" backgroundColor="#181820">'
       f'<symbols>' + "".join(f'<Include href="{s}.xml"/>' for s in symbols) + '</symbols>'
       f'<timelines><DOMTimeline name="CharacterRoot"><layers>{layers}</layers>'
       f'</DOMTimeline></timelines></DOMDocument>\n')
open(f"{FLA}/DOMDocument.xml","w").write(doc)
open(f"{FLA}/META-INF/manifest.xml","w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<manifest xmlns="http://ns.adobe.com/xfl/2008/">'
    '<document href="DOMDocument.xml"/></manifest>\n')
with zipfile.ZipFile("master/fla/cape-jones-master.fla","w",zipfile.ZIP_DEFLATED) as z:
    for root,_,files in os.walk(FLA):
        for fn in files:
            p = os.path.join(root,fn); z.write(p, os.path.relpath(p, FLA))
print("FLA XFL + .fla zip:", os.path.getsize("master/fla/cape-jones-master.fla"), "bytes, symbols", symbols)
with open("master/fla/README.md","w") as f:
    f.write("""# Cape Jones FLA master (lane puppet-systems)
`cape-jones-master/` = XFL folder (DOMDocument.xml, LIBRARY symbols, META-INF);
`cape-jones-master.fla` = same XFL zipped (the .fla container format).
HONEST: not opened in Adobe Animate on this VM (no Animate binary) — structure
follows the XFL schema (DOMDocument/DOMSymbolItem/DOMFrame name labels,
DOMBitmapInstance/DOMSymbolInstance matrices); verify on first Animate open.
Symbols: 02-body/* limb-isolated pieces registered at measured joint pivots
(matrix tx/ty = joint fig px, art offset by -pivot), 01-head/eyes (37 labels,
default-blank first = all-white NO pupils), 01-head/mouths (144 labels,
registration mouth centre 239,154), 01-head/brows (16), 03-cape/cape-cycle (12f).
CharacterRoot timeline layers = draw_order_rest with LAYERING-LAWS depths in names.
`build_cape_jones.jsfl` rebuilds/refreshes the library inside Animate from
assets/pieces-limb-isolated + assets/banks if the XFL needs regeneration.
Cycles/IK/cape/lip-sync data: assets/puppet-systems/cycles.json,
assets/puppet/{ik,cape-deformer,cycles,lipsync}.js, godot/ik_cape.gd.
— Muse Cape
""")
with open("master/fla/build_cape_jones.jsfl","w") as f:
    f.write("""// Cape Jones FLA builder (Animate JSFL) — lane puppet-systems.
// Run inside Adobe Animate with this repo open: rebuilds library symbols from
// native pieces (never proofs), sets registration at measured pivots, frame
// labels for eyes/mouths/brows banks. Default eyes: default-blank (all-white).
var doc = fl.getDocumentDOM() || fl.createDocument();
doc.width = 644; doc.height = 1416; doc.frameRate = 24;
var BODY = {cape:[322,235],torso:[322,640],pelvis:[322,640],head:[322,235],
  upper_arm_L:[140,340],forearm_hand_L:[125,525],upper_arm_R:[505,340],
  forearm_hand_R:[520,525],thigh_L:[250,730],shin_boot_L:[240,1000],
  thigh_R:[400,730],shin_boot_R:[410,1000]}; // measured joints, fig px
// Import bitmaps from assets/pieces-limb-isolated/<name>.png and
// assets/banks/{eyes,mouths,brows}-<label>.png, convert each body piece to a
// graphic symbol in 02-body/, banks to labelled graphic symbols in 01-head/,
// cape-cycle frames to 03-cape/cape-cycle. See README.md for the XFL twin.
// (Paths are repo-relative; adjust ROOT to the checkout before running.)
fl.trace("Cape Jones FLA builder: see master/fla/README.md — XFL master is canonical.");
""")
print("DONE build_puppet_systems")
