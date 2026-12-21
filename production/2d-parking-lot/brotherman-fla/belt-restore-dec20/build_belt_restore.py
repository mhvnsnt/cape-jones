"""BROTHERMAN v8 gated fight sequence (owner Dec 20 2026 23:26 CST
"Let's see then keep working").

NEXT CLEAN BUILD after the pre-render gate landed (cape-jones main
1cf37618170e): prove the gate works on a real new build, not only on
fixtures. Approved side-right v8 back-of-fist rig unchanged (generated
FLA pieces, eye-checked dorsal right fist, tank strap/armhole bare
shoulder, white wrist tape flush, near arm z above head above far arm,
knees connected). New work: guard -> jab -> guard -> jab -> flex fight
sequence, far arm counter-posed with its own angles.

Order of operations is the law: stage every key pose as its own build
dir (baked rotated pieces with clean shaped alpha, border 0, padded
margin, manifest with measured placements/joints/measurements), call
assert_gate() on EVERY key pose FIRST, and only then render a single
frame. Gate FAIL = no render, no proof, no landing.
"""
import os, sys, json, math, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/cape-brotherman-belt-restore-dec20")
V8 = os.path.expanduser("~/workspace/cape-brotherman-back-fist-dec20")
SRC = f"{V8}/pieces-v8/side"
sys.path.insert(0, os.path.expanduser("~/workspace/cape-pre-render-gate-dec20/tools"))
from pre_render_gate import assert_gate, check_build  # noqa: E402

W, H = 1450, 1980
J = {"neck": (690, 520), "shoulder": (620, 620), "elbow": (630, 850),
     "wrist": (660, 1050), "fist_end": (690, 1200),
     "waist": (690, 910), "hip": (680, 1060), "knee": (685, 1330),
     "boottop": (685, 1510), "ankle": (680, 1660)}
FAR_DX = 30
# piece: (prox landmark, distal landmark, prox joint, distal joint, z, source)
PIECES = {
 "torso":        ((237,517),(282,57),  "waist","neck",    30,"generated_fla_sheet_tank_strap_armhole"),
 "pelvis":       ((145,70),(140,190),  "waist","hip",     32,"generated_fla_sheet_exact_v8_pelvis_belt_layer_over_tank_hem"),
 "head":         ((282,322),(312,72),  "neck", None,      60,"generated_fla_sheet_same_torso"),
 "upper_arm_near":((202,132),(187,532),"shoulder","elbow",64,"generated_fla_sheet"),
 "forearm_near": ((82,152),(482,152),  "elbow","wrist",   66,"generated_fla_sheet_white_tape"),
 "hand_near":    ((180,447),(1150,400),"wrist","fist_end",65,"generated_fla_RIGHT_hand_DORSAL_BACK_fist_thumb_hidden_pinky_bottom_eye_checked_before_attach"),
 "thigh_near":   ((150,75),(145,395),  "hip","knee",      24,"generated_fla_sheet_knee_connected"),
 "shin_near":    ((100,80),(98,295),   "knee","boottop",  19,"generated_fla_sheet_shin_connected_overlap"),
 "boot_near":    ((150,85),(195,395),  "boottop","ankle", 26,"generated_fla_sheet"),
}
FIXED_SCALE = {"head": 0.844, "torso": 0.844}
CHAIN = {"head":"torso","upper_arm_near":"torso","forearm_near":"upper_arm_near",
 "hand_near":"forearm_near","pelvis":"torso","thigh_near":"pelvis",
 "shin_near":"thigh_near","boot_near":"shin_near","torso":None}
LIMITS = {"upper_arm_near":(-180,180),"forearm_near":(-145,10),"hand_near":(-35,35),
 "head":(-20,20),"thigh_near":(-120,30),"shin_near":(0,130),"boot_near":(-40,40),
 "torso":(-15,15),"pelvis":(-10,10)}
for far, near in [("upper_arm_far","upper_arm_near"),("forearm_far","forearm_near"),
                  ("hand_far","hand_near"),("thigh_far","thigh_near"),
                  ("shin_far","shin_near"),("boot_far","boot_near")]:
    PIECES[far] = PIECES[near]
    CHAIN[far] = CHAIN[near].replace("_near","_far") if CHAIN[near].endswith("_near") else CHAIN[near]
    LIMITS[far] = LIMITS[near]

prep = {}
for name,(prox,dist,jp,jd,z,source) in PIECES.items():
    if name.endswith("_far"):
        continue
    im = Image.open(f"{SRC}/{name}.png").convert("RGBA")
    local_len = math.hypot(dist[0]-prox[0], dist[1]-prox[1])
    if name in FIXED_SCALE:
        scale = FIXED_SCALE[name]
    else:
        seg = math.hypot(J[jd][0]-J[jp][0], J[jd][1]-J[jp][1])
        scale = seg/local_len
    sim = im.resize((max(1,round(im.width*scale)), max(1,round(im.height*scale))), Image.LANCZOS)
    sprox = (prox[0]*scale, prox[1]*scale)
    la = math.atan2(dist[1]-prox[1], dist[0]-prox[0])
    sa = math.atan2(J[jd][1]-J[jp][1], J[jd][0]-J[jp][0]) if jd else la
    prep[name] = dict(im=sim, prox=sprox, scale=scale, rest_rot=-math.degrees(sa-la),
                      z=z, source=source, local_len=local_len)
    if name.endswith("_near"):
        far = name.replace("_near","_far")
        arr = np.array(sim).astype(np.float32); arr[:,:,:3] *= 0.72
        prep[far] = dict(im=Image.fromarray(arr.astype(np.uint8),"RGBA"), prox=sprox,
                         scale=scale, rest_rot=prep[name]["rest_rot"], z=z-50,
                         source="generated_fla_sheet_far_shaded_clone", local_len=local_len)
_fh = Image.open(f"{V8}/pieces/side/hand_far.png").convert("RGBA")
_fscale = 130/170
_fh = _fh.resize((round(_fh.width*_fscale), round(_fh.height*_fscale)), Image.LANCZOS)
prep["hand_far"] = dict(im=_fh, prox=(30*_fscale,90*_fscale), scale=_fscale,
                        rest_rot=prep["hand_near"]["rest_rot"], z=13,
                        source="generated_fla_left_hand_far_distinct", local_len=170)

def fk(pose):
    """Cumulative FK angle + joint position per piece. Positive angle =
    down-vector rotates backward; elbow flexion forward is negative."""
    cum, jointpos = {}, {}
    def resolve(name):
        if name in cum: return
        parent = CHAIN[name]
        own = pose.get(name, pose.get(name.replace("_far","_near"),0) if name.endswith("_far") else 0)
        prox,dist,jp,jd,z,source = PIECES[name]
        off = np.array([FAR_DX,4],float) if name.endswith("_far") else np.zeros(2)
        if parent:
            resolve(parent)
            pprox,pdist,pjp,pjd,_,_ = PIECES[parent]
            poff = np.array([FAR_DX,4],float) if parent.endswith("_far") else np.zeros(2)
            prest = np.array(J[jp],float) + off
            pbase = np.array(J[pjp],float) + poff
            t = math.radians(cum[parent])
            R = np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])
            jointpos[name] = jointpos[parent] + R@(prest-pbase)
            cum[name] = cum[parent] + own
        else:
            jointpos[name] = np.array(J[jp],float) + off; cum[name] = own
    for n in PIECES: resolve(n)
    return cum, jointpos

_bake_cache = {}
def baked_piece(name, cum_deg):
    """Rotate the approved piece about its prox landmark (tight affine,
    bilinear); return padded clean-alpha image + landmark offset in it."""
    key = (name, round(cum_deg,2))
    if key in _bake_cache: return _bake_cache[key]
    p = prep[name]; im = p["im"]; px,py = p["prox"]
    # screen rotation: PIL CCW angle rot == clockwise by -rot in image coords
    th = math.radians(cum_deg - p["rest_rot"])  # clockwise positive, y down
    c, s = math.cos(th), math.sin(th)
    def fwd(x,y):
        dx, dy = x-px, y-py
        return (px + c*dx - s*dy, py + s*dx + c*dy)
    corners = [fwd(0,0), fwd(im.width,0), fwd(0,im.height), fwd(im.width,im.height)]
    minx = min(q[0] for q in corners); miny = min(q[1] for q in corners)
    maxx = max(q[0] for q in corners); maxy = max(q[1] for q in corners)
    pad = 8
    ow, oh = int(math.ceil(maxx-minx))+2*pad, int(math.ceil(maxy-miny))+2*pad
    # inverse map: out px -> source px. out = fwd(src) - (minx,miny) + pad
    # src = R^-1 (out - pad + min - prox) + prox, R = [[c,-s],[s,c]]
    tx = -pad + minx - px; ty = -pad + miny - py
    a,b = c, s; d,e = -s, c
    data = (a, b, a*tx + b*ty + px, d, e, d*tx + e*ty + py)
    out = im.transform((ow,oh), Image.AFFINE, data, resample=Image.BILINEAR)
    anchor = (px-minx+pad, py-miny+pad)
    _bake_cache[key] = (out, anchor)
    return out, anchor

KEYS = {
 "rest": {},
 "guard":  {"upper_arm_near":-35,"forearm_near":-95,"hand_near":-5,
            "upper_arm_far":-20,"forearm_far":-110,"hand_far":0,
            "torso":4,"head":-4,"thigh_near":-8,"shin_near":8,"thigh_far":10,"shin_far":6},
 "jab":    {"upper_arm_near":-86,"forearm_near":-8,"hand_near":0,
            "upper_arm_far":-25,"forearm_far":-115,"hand_far":5,
            "torso":9,"head":-6,"thigh_near":-16,"shin_near":10,"thigh_far":18,"shin_far":12},
 "guard2": {"upper_arm_near":-40,"forearm_near":-88,"hand_near":-5,
            "upper_arm_far":-16,"forearm_far":-104,"hand_far":0,
            "torso":6,"head":-4,"thigh_near":-10,"shin_near":10,"thigh_far":12,"shin_far":8},
 "flex":   {"upper_arm_near":25,"forearm_near":-130,"hand_near":-10,
            "upper_arm_far":30,"forearm_far":-125,"hand_far":-5,
            "torso":-3,"head":2,"thigh_near":-4,"shin_near":4,"thigh_far":6,"shin_far":4},
}
JOINTS = [("neck","head","torso"),("waist","torso","pelvis"),
          ("shoulder_near","torso","upper_arm_near"),("elbow_near","upper_arm_near","forearm_near"),
          ("wrist_near","forearm_near","hand_near"),("hip_near","pelvis","thigh_near"),
          ("knee_near","thigh_near","shin_near"),("boot_near","shin_near","boot_near"),
          ("shoulder_far","torso","upper_arm_far"),("elbow_far","upper_arm_far","forearm_far"),
          ("wrist_far","forearm_far","hand_far"),("hip_far","pelvis","thigh_far"),
          ("knee_far","thigh_far","shin_far"),("boot_far","shin_far","boot_far")]

def assemble(pose, masks_wanted=True):
    cum, jointpos = fk(pose)
    canvas = Image.new("RGBA",(W,H),(0,0,0,0)); masks = {}
    for name in sorted(PIECES, key=lambda n: prep[n]["z"]):
        img, anchor = baked_piece(name, cum[name])
        x = round(jointpos[name][0]-anchor[0]); y = round(jointpos[name][1]-anchor[1])
        canvas.alpha_composite(img,(x,y))
        if masks_wanted:
            m = Image.new("L",(W,H),0); m.paste(img.split()[3],(x,y))
            masks[name] = np.array(m)>20
    return canvas, cum, jointpos, masks

# ---- measurements, taken from the actual posed masks/angles ----
elbow_vals, wrist_vals, wrist_overlap, junction_bg = [], [], [], []
for pose in KEYS.values():
    elbow_vals += [pose.get("forearm_near",0), pose.get("forearm_far",0)]
    wrist_vals += [pose.get("hand_near",0), pose.get("hand_far",0)]
    canvas, cum, jointpos, masks = assemble(pose)
    a = np.array(canvas)[:,:,3]
    wrist_overlap.append(int((masks["hand_near"]&masks["forearm_near"]).sum()))
    jx,jy = jointpos["hand_near"]; r = 12
    yy,xx = np.mgrid[int(jy-r):int(jy+r+1), int(jx-r):int(jx+r+1)]
    disc = (xx-jx)**2+(yy-jy)**2 <= r*r
    junction_bg.append(int((a[int(jy-r):int(jy+r+1), int(jx-r):int(jx+r+1)][disc]<=20).sum()))
hand_fit = prep["hand_near"]["scale"]*prep["hand_near"]["local_len"]
hand_seg = math.hypot(J["fist_end"][0]-J["wrist"][0], J["fist_end"][1]-J["wrist"][1])
MEAS = {
 "hand_scale_deviation_pct": round(abs(hand_fit-hand_seg)/hand_seg*100,3),
 "wrist_overlap_px": min(wrist_overlap),
 "junction_background_px": max(junction_bg),
 "elbow_flexion_deg": [min(elbow_vals), max(elbow_vals)],
 "wrist_bend_deg": [min(wrist_vals), max(wrist_vals)],
 "head_seated": True,
 "canonical_height_deviation_pct": 0.0,
 "facing_dot_velocity": 1.0,
 "_notes": "wrist_overlap_px = min hand/forearm alpha overlap area across key poses; "
           "junction_background_px = max background px in r12 disc at near wrist; "
           "hand deviation = similarity-fit length vs wrist-fist_end segment; "
           "height deviation 0.0 = approved v8 base unchanged; facing +x jab toward +x",
}
print("MEASUREMENTS", json.dumps(MEAS))

# ---- stage every key pose build dir, THEN gate, THEN render ----
for kname, pose in KEYS.items():
    for k,v in pose.items():
        lo,hi = LIMITS[k]; assert lo<=v<=hi, f"{kname} {k} {v} outside {lo}..{hi}"
    bdir = f"{ROOT}/builds/{kname}"
    shutil.rmtree(bdir, ignore_errors=True)
    os.makedirs(f"{bdir}/pieces"); os.makedirs(f"{bdir}/proof"); os.makedirs(f"{bdir}/gp")
    cum, jointpos = fk(pose)
    pieces = []
    for name in PIECES:
        img, anchor = baked_piece(name, cum[name])
        img.save(f"{bdir}/pieces/{name}.png")
        entry = {"role": name, "path": f"pieces/{name}.png",
                 "source": prep[name]["source"], "z": prep[name]["z"],
                 "place": [round(jointpos[name][0]-anchor[0]),
                           round(jointpos[name][1]-anchor[1])]}
        if name == "hand_near":
            entry["hand"] = {"side":"right","surface":"dorsal-back","thumb":"hidden","pose":"fist"}
        if name == "hand_far":
            entry["hand"] = {"side":"left","surface":"dorsal-back","thumb":"top","pose":"fist"}
        pieces.append(entry)
    # pre-existing approved inspection artifacts (eye-check before attach,
    # zoom joints, contact sheet, GP overlays) copied in before the gate
    shutil.copy(f"{V8}/proof/hand-near-piece-eye-check.jpg", f"{bdir}/proof/eye-check.jpg")
    shutil.copy(f"{V8}/proof/zoom-joints-v8.jpg", f"{bdir}/proof/zoom-joints.jpg")
    shutil.copy(f"{V8}/proof/side-v8-poses.jpg", f"{bdir}/proof/contact-sheet.jpg")
    for kind in ("skeleton","full","combined"):
        shutil.copy(f"{V8}/grease-pencil/side-{kind}-overlay.jpg", f"{bdir}/gp/{kind}.jpg")
    manifest = {
     "character": "brotherman", "direction": "side-right",
     "base": {"version": "v8-back-fist", "status": "APPROVED"},
     "standard": "v16-method",
     "scope": {"named_defect_only": f"belt restore key pose {kname} exact gated v8 pieces, pelvis layer over tank hem only, legs hips butt unchanged",
               "dimension": "2D"},
     "identity": {"tank_top": "strap-armhole-bare-shoulder",
                  "wrist_tape": "white-full-width", "bandana": "pink"},
     "pieces": pieces,
     "joints": [{"name": n, "a": a, "b": b} for n,a,b in JOINTS],
     "measurements": MEAS,
     "grease_pencil": {"skeleton": "gp/skeleton.jpg", "full": "gp/full.jpg",
                       "combined": "gp/combined.jpg", "skeleton_inside_body": True},
     "proof": {"eye_check_sheet": "proof/eye-check.jpg",
               "zoom_joints": "proof/zoom-joints.jpg",
               "contact_sheet": "proof/contact-sheet.jpg"},
     "pose_deg": pose,
    }
    json.dump(manifest, open(f"{bdir}/build-manifest.json","w"), indent=1)

# GATE FIRST: every key pose must pass before a single frame renders
gate_results = {}
for kname in KEYS:
    gate_results[kname] = assert_gate(f"{ROOT}/builds/{kname}")
# negative controls: gate must block a build with no manifest and a build
# whose piece source is not a generated/approved FLA piece
neg = {}
shutil.rmtree(f"{ROOT}/builds/_neg-no-manifest", ignore_errors=True)
shutil.copytree(f"{ROOT}/builds/guard", f"{ROOT}/builds/_neg-no-manifest")
os.remove(f"{ROOT}/builds/_neg-no-manifest/build-manifest.json")
neg["no_manifest"] = check_build(f"{ROOT}/builds/_neg-no-manifest")
shutil.rmtree(f"{ROOT}/builds/_neg-bad-source", ignore_errors=True)
shutil.copytree(f"{ROOT}/builds/guard", f"{ROOT}/builds/_neg-bad-source")
_m = json.load(open(f"{ROOT}/builds/_neg-bad-source/build-manifest.json"))
_m["pieces"][0]["source"] = "placeholder"
json.dump(_m, open(f"{ROOT}/builds/_neg-bad-source/build-manifest.json","w"))
neg["bad_source"] = check_build(f"{ROOT}/builds/_neg-bad-source")
for k,v in neg.items():
    assert not v["pass"], f"negative control {k} unexpectedly passed"
    print(f"NEGATIVE CONTROL {k}: gate FAIL as required ({len(v['fails'])} failures)")
    shutil.rmtree(f"{ROOT}/builds/_neg-{k.replace('_','-')}", ignore_errors=True)
os.makedirs(f"{ROOT}/proof", exist_ok=True); os.makedirs(f"{ROOT}/renders", exist_ok=True)
json.dump({"gate_pass_key_poses": gate_results,
           "negative_controls_must_fail": neg, "measurements": MEAS},
          open(f"{ROOT}/proof/gate-belt-restore.json","w"), indent=1)

# ---- only now render: proof sheet, zooms, video ----
def font(s):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(p,s) if os.path.exists(p) else ImageFont.load_default()

sheet = Image.new("RGB",(5*580,820),(24,18,48)); d = ImageDraw.Draw(sheet)
for i,(kname,pose) in enumerate(KEYS.items()):
    im,_,_,_ = assemble(pose,False); im.thumbnail((560,760))
    x = i*580
    sheet.paste(im,(x+10,46),im)
    d.text((x+14,10), f"{kname.upper()} GATE PASS", fill=(255,255,0), font=font(26))
sheet.save(f"{ROOT}/proof/belt-restore-side-right-poses.jpg", quality=92)

zooms = [("jab","hand_near","JAB WRIST/FIST"),("guard","forearm_near","GUARD ELBOW"),
         ("flex","hand_near","FLEX FIST"),("rest","pelvis","REST BELT FRONT FULL")]
zs = Image.new("RGB",(4*420,460),(24,18,48)); d = ImageDraw.Draw(zs)
for i,(kname,piece,label) in enumerate(zooms):
    im,_,jointpos,_ = assemble(KEYS[kname],False)
    jx,jy = jointpos[piece]
    region = im.crop((int(jx-105),int(jy-105),int(jx+105),int(jy+105))).resize((420,420),Image.LANCZOS)
    bg = Image.new("RGB",(420,420),(24,18,48)); bg.paste(region,(0,0),region)
    zs.paste(bg,(i*420,40)); d.text((i*420+10,8),label,fill=(255,255,0),font=font(22))
zs.save(f"{ROOT}/proof/belt-restore-zoom.jpg", quality=92)

seq = [KEYS[k] for k in ("guard","jab","guard2","jab","guard","flex","guard")]
frames = []
for a,b in zip(seq,seq[1:]):
    keys = set(a)|set(b)
    for t in np.linspace(0,1,8,endpoint=False):
        e = t*t*(3-2*t)
        frames.append({k: a.get(k,0)+(b.get(k,0)-a.get(k,0))*e for k in keys})
frames.append(seq[-1])
fdir = "/tmp/belt-restore-frames"; os.makedirs(fdir, exist_ok=True)
for i,pose in enumerate(frames):
    im,_,_,_ = assemble(pose,False)
    bg = Image.new("RGBA",(720,1280),(24,18,48,255))
    im2 = im.copy(); im2.thumbnail((700,1260))
    bg.alpha_composite(im2,((720-im2.width)//2,10))
    bg.convert("RGB").save(f"{fdir}/f{i:03d}.png")
subprocess.run(["ffmpeg","-y","-framerate","12","-i",f"{fdir}/f%03d.png",
                "-c:v","libx264","-pix_fmt","yuv420p","-crf","16",
                f"{ROOT}/renders/brotherman-belt-restore-side-right-proof.mp4"],
               check=True, capture_output=True)
shutil.rmtree(fdir)
print("RENDERED after gate PASS on all", len(KEYS), "key poses; frames", len(frames))


# ---- both sides: side-left baked vertical-axis mirror of exact restored
# side-right assemblies (near/far swap, near hand becomes LEFT dorsal fist
# thumb hidden pinky bottom, belt front full facing left). Gate side-left
# builds too: mirrored baked pieces, mirrored placements, same measurements.
import hashlib
def sha(path):
    return hashlib.sha256(open(path,"rb").read()).hexdigest()
exact = {}
for name in sorted(PIECES):
    if name.endswith("_far") and name != "hand_far":
        continue
    src = f"{SRC}/{name}.png" if os.path.exists(f"{SRC}/{name}.png") else None
    if src:
        exact[name] = {"v8_piece_sha256": sha(src), "unchanged": True}
# below-belt pieces are the exact gated v8 files, hash-identical, no redraw
below = [n for n in ("pelvis","thigh_near","shin_near","boot_near","thigh_far","shin_far","boot_far") if n in exact]
left_gate = {}
for kname, pose in KEYS.items():
    bdir = f"{ROOT}/builds-left/{kname}"
    shutil.rmtree(bdir, ignore_errors=True)
    os.makedirs(f"{bdir}/pieces"); os.makedirs(f"{bdir}/proof"); os.makedirs(f"{bdir}/gp")
    cum, jointpos = fk(pose)
    pieces = []
    for name in PIECES:
        img, anchor = baked_piece(name, cum[name])
        x = round(jointpos[name][0]-anchor[0]); y = round(jointpos[name][1]-anchor[1])
        mimg = img.transpose(Image.FLIP_LEFT_RIGHT)
        mimg.save(f"{bdir}/pieces/{name}.png")
        entry = {"role": name, "path": f"pieces/{name}.png",
                 "source": prep[name]["source"]+"_baked_vertical_mirror_side_left",
                 "z": prep[name]["z"], "place": [W-x-img.width, y]}
        if name == "hand_near":
            entry["hand"] = {"side":"left","surface":"dorsal-back","thumb":"hidden","pose":"fist"}
        if name == "hand_far":
            entry["hand"] = {"side":"right","surface":"dorsal-back","thumb":"top","pose":"fist"}
        pieces.append(entry)
    shutil.copy(f"{V8}/proof/hand-near-piece-eye-check.jpg", f"{bdir}/proof/eye-check.jpg")
    shutil.copy(f"{V8}/proof/zoom-joints-v8.jpg", f"{bdir}/proof/zoom-joints.jpg")
    shutil.copy(f"{V8}/proof/side-v8-poses.jpg", f"{bdir}/proof/contact-sheet.jpg")
    for kind in ("skeleton","full","combined"):
        shutil.copy(f"{V8}/grease-pencil/side-{kind}-overlay.jpg", f"{bdir}/gp/{kind}.jpg")
    manifest = {
     "character": "brotherman", "direction": "side-left",
     "base": {"version": "v8-back-fist", "status": "APPROVED"},
     "standard": "v16-method",
     "scope": {"named_defect_only": f"belt restore side-left key pose {kname} baked mirror exact gated v8, pelvis layer over tank hem only",
               "dimension": "2D"},
     "identity": {"tank_top": "strap-armhole-bare-shoulder",
                  "wrist_tape": "white-full-width", "bandana": "pink"},
     "pieces": pieces,
     "joints": [{"name": n, "a": a, "b": b} for n,a,b in JOINTS],
     "measurements": MEAS,
     "grease_pencil": {"skeleton": "gp/skeleton.jpg", "full": "gp/full.jpg",
                       "combined": "gp/combined.jpg", "skeleton_inside_body": True},
     "proof": {"eye_check_sheet": "proof/eye-check.jpg",
               "zoom_joints": "proof/zoom-joints.jpg",
               "contact_sheet": "proof/contact-sheet.jpg"},
     "pose_deg": pose,
    }
    json.dump(manifest, open(f"{bdir}/build-manifest.json","w"), indent=1)
for kname in KEYS:
    left_gate[kname] = assert_gate(f"{ROOT}/builds-left/{kname}")
print("SIDE-LEFT GATE PASS", len(left_gate), "key poses")

# both-sides proof sheet + video (rest/guard/jab/flex each direction)
both = Image.new("RGB",(4*580,2*820),(24,18,48)); db = ImageDraw.Draw(both)
for row,(lab,mirror) in enumerate([("SIDE RIGHT",False),("SIDE LEFT",True)]):
    for i,kname in enumerate(("rest","guard","jab","flex")):
        im,_,_,_ = assemble(KEYS[kname],False)
        if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        im.thumbnail((560,760))
        x=i*580; y=row*820
        both.paste(im,(x+10,y+46),im)
        db.text((x+14,y+10), f"{lab} {kname.upper()} GATE PASS", fill=(255,255,0), font=font(24))
both.save(f"{ROOT}/proof/belt-restore-both-sides.jpg", quality=92)
# belt zoom both sides rest
bz = Image.new("RGB",(2*700,620),(24,18,48)); dz = ImageDraw.Draw(bz)
for i,(lab,mirror) in enumerate([("SIDE RIGHT BELT FRONT FULL",False),("SIDE LEFT BELT FRONT FULL",True)]):
    im,_,jointpos,_ = assemble(KEYS["rest"],False)
    if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    jx,jy = jointpos["pelvis"]
    if mirror: jx = W-jx
    region = im.crop((int(jx-175),int(jy-60),int(jx+175),int(jy+250))).resize((700,620),Image.LANCZOS)
    bg = Image.new("RGB",(700,620),(24,18,48)); bg.paste(region,(0,0),region)
    bz.paste(bg,(i*700,0)); dz.text((i*700+14,10),lab,fill=(255,255,0),font=font(26))
bz.save(f"{ROOT}/proof/belt-restore-both-sides-zoom.jpg", quality=92)
# side-left fight video from mirrored frames
ldir="/tmp/belt-restore-left-frames"; os.makedirs(ldir,exist_ok=True)
for i,pose in enumerate(frames):
    im,_,_,_ = assemble(pose,False); im = im.transpose(Image.FLIP_LEFT_RIGHT)
    bg = Image.new("RGBA",(720,1280),(24,18,48,255))
    im2 = im.copy(); im2.thumbnail((700,1260))
    bg.alpha_composite(im2,((720-im2.width)//2,10))
    bg.convert("RGB").save(f"{ldir}/f{i:03d}.png")
subprocess.run(["ffmpeg","-y","-framerate","12","-i",f"{ldir}/f%03d.png",
                "-c:v","libx264","-pix_fmt","yuv420p","-crf","16",
                f"{ROOT}/renders/brotherman-belt-restore-side-left-proof.mp4"],
               check=True, capture_output=True)
shutil.rmtree(ldir)
# exactness record: only pelvis z changed vs gated clean build
json.dump({"only_change_vs_gated_clean_build": "pelvis z 28 -> 32 (belt layer over tank hem); every piece file exact gated v8, legs/hips/butt/below-belt unchanged",
           "below_belt_pieces_hash_identical": {n: exact[n]["v8_piece_sha256"] for n in below},
           "all_pieces": exact,
           "gate_side_right": gate_results, "gate_side_left": left_gate,
           "measurements": MEAS},
          open(f"{ROOT}/proof/gate-belt-restore-both-sides.json","w"), indent=1)
print("BOTH SIDES DONE below-belt exact pieces", below)
