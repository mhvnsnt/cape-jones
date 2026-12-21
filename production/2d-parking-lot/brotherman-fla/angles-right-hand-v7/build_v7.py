"""BROTHERMAN side rig v4 MEASURED rebuild (owner Dec20 18:10 CST).
Root causes fixed vs angles-generated-v3:
1. v3 fit() bbox-centred generated pieces into old canvases: pivots were NOT on
   sensed joints (elbow pivot 46px above generated distal, wrist off tape axis,
   head pivot below neck) -> arms/wrists not flush, head floating.
2. v3 flex pose forearm +125deg: in this FK sign convention positive rotates the
   down-vector BACKWARD, so elbow bent backwards. Elbow flexion is NEGATIVE
   (forward), gated -145..+10, never backwards.
3. Grease Pencil skeleton dots were wrong (elbow mid-upper-arm, wrist at tape
   top). Landmarks re-measured on source concept grid + alpha sensing per piece.
Method (v15/v16 front standard applied to side): every generated FLA piece is
similarity-fit (uniform scale + rotation + translation, NO distortion) mapping
its sensed proximal landmark -> skeleton joint and distal landmark -> next
joint. Wrist pivot at tape centre sensed from alpha, hand under tape overlap.
Head pivot at neck base, seated into torso trap/strap overlap. Dual GP overlays
skeleton + full linework separate + combined. Zoom gate every joint/pose:
junction disc coverage, parent/child overlap, border alpha 0, joint limits.
No procedural pieces, no square crop, no crop window, approved v16 front untouched.
"""
import os, json, math, shutil, hashlib, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.expanduser("~/workspace/cape-brotherman-right-hand-dec20")
SRC = os.path.expanduser("~/workspace/cape-brotherman-right-hand-dec20/pieces-v7/side")
CANON = os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20/pieces/side/_figure-canonical.png")
os.makedirs(f"{ROOT}/proof", exist_ok=True); os.makedirs(f"{ROOT}/renders", exist_ok=True)
os.makedirs(f"{ROOT}/pieces/side", exist_ok=True); os.makedirs(f"{ROOT}/grease-pencil", exist_ok=True)
W, H = 1450, 1980

# Skeleton joints measured on source concept (281x1200 grid) scaled to canvas,
# segment lengths matched to generated piece proportions (uniform scale only).
J = {  # rest joints
 "neck": (690, 520), "shoulder": (620, 620), "elbow": (630, 850),
 "wrist": (660, 1050), "fist_end": (690, 1200),
 "waist": (690, 910), "hip": (680, 1060), "knee": (685, 1330),
 "boottop": (685, 1510), "ankle": (680, 1660),
}
FAR_DX = 30  # far limbs offset behind torso, paired angles, never hanging

# piece: (prox landmark in piece px, distal landmark, prox joint, distal joint, z, source)
# landmarks sensed from alpha rows/centroids + visual grid (see gate landmarks)
PIECES = {
 "torso":        ((237,517),(282,57),  "waist","neck",    30,"generated_fla_sheet_tank_strap_armhole"),
 "pelvis":       ((145,70),(140,190),  "waist","hip",     28,"generated_fla_sheet"),
 "head":         ((282,322),(312,72),  "neck", None,      60,"generated_fla_sheet_same_torso"),
 "upper_arm_near":((202,132),(187,532),"shoulder","elbow",64,"generated_fla_sheet"),
 "forearm_near": ((82,152),(482,152),  "elbow","wrist",   66,"generated_fla_sheet_white_tape"),
 "hand_near":    ((300,568),(1700,545),  "wrist","fist_end",65,"generated_fla_RIGHT_hand_back_fist_thumb_TOP_pinky_bottom"),
 "thigh_near":   ((150,75),(145,395),  "hip","knee",      24,"generated_fla_sheet_knee_connected"),
 "shin_near":    ((100,80),(98,295),   "knee","boottop",  19,"generated_fla_sheet_shin_connected_overlap"),
 "boot_near":    ((150,85),(195,395),  "boottop","ankle", 26,"generated_fla_sheet"),
}
# head/boot fixed canonical scale (distal only sets axis), others scale to segment
FIXED_SCALE = {"head": 0.844, "torso": 0.844}
CHAIN = {"head":"torso","upper_arm_near":"torso","forearm_near":"upper_arm_near",
 "hand_near":"forearm_near","pelvis":"torso","thigh_near":"pelvis",
 "shin_near":"thigh_near","boot_near":"shin_near","torso":None}
# joint limits deg, FK sign: positive = down-vector rotates BACKWARD (toward -x,
# character faces +x). Elbow flexion forward = negative. Knee flexion = positive.
LIMITS = {"upper_arm_near":(-180,180),"forearm_near":(-145,10),"hand_near":(-35,35),
 "head":(-20,20),"thigh_near":(-120,30),"shin_near":(0,130),"boot_near":(-40,40),
 "torso":(-15,15),"pelvis":(-10,10)}

def load(name):
    im = Image.open(f"{SRC}/{name}.png").convert("RGBA")
    arr = np.array(im).astype(int)
    return Image.fromarray(arr.astype(np.uint8),"RGBA")

# precompute scaled pieces + prox landmark in scaled coords + rest rotation
prep = {}
for name,(prox,dist,jp,jd,z,source) in PIECES.items():
    im = load(name)
    local_len = math.hypot(dist[0]-prox[0], dist[1]-prox[1])
    if name in FIXED_SCALE:
        scale = FIXED_SCALE[name]
    else:
        seg = math.hypot(J[jd][0]-J[jp][0], J[jd][1]-J[jp][1])
        scale = seg/local_len
    nw, nh = max(1,round(im.width*scale)), max(1,round(im.height*scale))
    sim = im.resize((nw,nh), Image.LANCZOS)
    sprox = (prox[0]*scale, prox[1]*scale)
    # rest rotation: PIL rotate angle CCW positive; we need local axis -> segment axis
    la = math.atan2(dist[1]-prox[1], dist[0]-prox[0])
    if jd:
        sa = math.atan2(J[jd][1]-J[jp][1], J[jd][0]-J[jp][0])
    else:
        sa = la  # head axis as authored
    rest_rot = -math.degrees(sa-la)  # PIL CCW
    prep[name] = dict(im=sim, prox=sprox, scale=scale, rest_rot=rest_rot, z=z,
                      source=source, local_len=local_len)
    sim.save(f"{ROOT}/pieces/side/{name}.png")
    # far clones for limbs (shaded, labelled derived)
    if name.endswith("_near"):
        far = name.replace("_near","_far")
        arr = np.array(sim).astype(np.float32); arr[:,:,:3] *= 0.72
        fim = Image.fromarray(arr.astype(np.uint8),"RGBA")
        prep[far] = dict(im=fim, prox=sprox, scale=scale, rest_rot=rest_rot,
                         z=z-50, source="generated_fla_sheet_far_shaded_clone",
                         local_len=local_len)
        fim.save(f"{ROOT}/pieces/side/{far}.png")

# far hand distinct LEFT hand piece, shaded, fitted wrist->fist_end
_fh=Image.open(os.path.expanduser("~/workspace/cape-brotherman-tank-tape-dec20/pieces/side/hand_far.png")).convert("RGBA")
_fscale=130/170; _fh=_fh.resize((round(_fh.width*_fscale),round(_fh.height*_fscale)),Image.LANCZOS)
prep["hand_far"]=dict(im=_fh,prox=(30*_fscale,90*_fscale),scale=_fscale,rest_rot=prep["hand_near"]["rest_rot"],z=13,source="generated_fla_left_hand_far_distinct",local_len=170)
_fh.save(f"{ROOT}/pieces/side/hand_far.png")
for far,near in [("upper_arm_far","upper_arm_near"),("forearm_far","forearm_near"),
                 ("hand_far","hand_near"),("thigh_far","thigh_near"),
                 ("shin_far","shin_near"),("boot_far","boot_near")]:
    PIECES[far] = PIECES[near]; CHAIN[far] = CHAIN[near].replace("_near","_far") if CHAIN[near].endswith("_near") else CHAIN[near]
    LIMITS[far] = LIMITS[near]

def render(pose=None, layers=False):
    pose = pose or {}
    # cumulative FK angle per piece (deg, positive=backward) and joint positions
    cum, jointpos = {}, {}
    def resolve(name):
        if name in cum: return
        parent = CHAIN[name]
        own = pose.get(name, pose.get(name.replace("_far","_near"),0) if name.endswith("_far") else 0)
        prox,dist,jp,jd,z,source = PIECES[name]
        base = np.array(J[jp],float) + ([FAR_DX,4] if name.endswith("_far") else [0,0])
        if parent:
            resolve(parent)
            # joint rides parent segment: parent prox joint + rotated rest offset
            pprox,pdist,pjp,pjd,_,_ = PIECES[parent]
            prest = np.array(J[jp],float) + ([FAR_DX,4] if name.endswith("_far") else [0,0])
            pbase = np.array(J[pjp],float) + ([FAR_DX,4] if parent.endswith("_far") else [0,0])
            t = math.radians(cum[parent])
            R = np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]])
            jointpos[name] = jointpos[parent] + R@(prest-pbase)
            cum[name] = cum[parent] + own
        else:
            jointpos[name] = base; cum[name] = own
    for n in PIECES: resolve(n)
    canvas = Image.new("RGBA",(W,H),(0,0,0,0))
    layer_masks = {}
    for name in sorted(PIECES, key=lambda n: prep[n]["z"]):
        p = prep[name]; im = p["im"]; px,py = p["prox"]
        S = int(2*max(math.hypot(px,py),math.hypot(im.width-px,py),
                      math.hypot(px,im.height-py),math.hypot(im.width-px,im.height-py)))+16
        lay = Image.new("RGBA",(S,S),(0,0,0,0))
        lay.alpha_composite(im,(round(S/2-px),round(S/2-py)))
        # pose cum positive=backward = clockwise on screen = PIL rotate negative
        rot = p["rest_rot"] - cum[name]
        if rot: lay = lay.rotate(rot,resample=Image.BICUBIC,center=(S/2,S/2))
        bb=lay.getbbox(); lay2=lay.crop(bb)
        x,y = round(jointpos[name][0]-S/2)+bb[0], round(jointpos[name][1]-S/2)+bb[1]
        canvas.alpha_composite(lay2,(x,y))
        if layers:
            m = Image.new("L",(W,H),0); m.paste(lay2.split()[3],(x,y))
            layer_masks[name] = np.array(m)>20
    if layers: return canvas, jointpos, cum, layer_masks
    return canvas

POSES = {
 "rest": {},
 "flex": {"upper_arm_near":25,"forearm_near":-130,"hand_near":-10},
 "punch": {"upper_arm_near":-88,"forearm_near":-5,"torso":7,"thigh_near":-14,"thigh_far":16,"shin_far":10},
 "clothesline": {"upper_arm_near":-90,"forearm_near":0,"torso":10,"thigh_near":-22,"shin_near":18,"thigh_far":20},
 "arm_up": {"upper_arm_near":-162,"forearm_near":-10},
 "big_boot": {"thigh_near":-78,"shin_near":12,"boot_near":-18,"upper_arm_near":38,"forearm_near":-40,"torso":-8},
 "ear_cup": {"upper_arm_near":-55,"forearm_near":-125,"hand_near":15},
}
def font(s):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(p,s) if os.path.exists(p) else ImageFont.load_default()

# ---- gate: limits, border, junction coverage/overlap, head seat ----
gate_poses = {}
for pname,pose in POSES.items():
    for k,v in pose.items():
        lo,hi = LIMITS[k]; assert lo<=v<=hi, f"{pname} {k} {v} outside {lo}..{hi} (elbow backwards?)"
    im,jointpos,cum,masks = render(pose,layers=True)
    a = np.array(im)[:,:,3]
    border = int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max()))
    checks = {}
    for child,parent in [("forearm_near","upper_arm_near"),("hand_near","forearm_near"),
                         ("upper_arm_near","torso"),("head","torso"),("thigh_near","pelvis"),
                         ("shin_near","thigh_near"),("boot_near","shin_near"),
                         ("shin_far","thigh_far"),("boot_far","shin_far"),("hand_far","forearm_far")]:
        jx,jy = jointpos[child]; r=26
        x0,x1,y0,y1=int(jx-r),int(jx+r+1),int(jy-r),int(jy+r+1)
        yy,xx=np.mgrid[y0:y1,x0:x1]; disc=(xx-jx)**2+(yy-jy)**2<=r*r
        cover=float((a[y0:y1,x0:x1][disc]>20).mean())
        overlap = int((masks[child]&masks[parent]).sum())
        checks[child] = {"junction_disc_coverage":round(cover,3),"overlap_px_with_parent":overlap}
    gate_poses[pname] = {"border_alpha_max":border,"joints":checks,
                         "cum_deg":{k:round(v,1) for k,v in cum.items() if not k.endswith("_far")}}
    print(pname,"border",border,{k:(v["junction_disc_coverage"],v["overlap_px_with_parent"]) for k,v in checks.items()})

layer_ok = prep["upper_arm_near"]["z"]>prep["head"]["z"] and prep["forearm_near"]["z"]>prep["head"]["z"] and prep["hand_near"]["z"]>prep["head"]["z"] and prep["upper_arm_far"]["z"]<prep["head"]["z"] and prep["forearm_far"]["z"]<prep["head"]["z"] and prep["hand_far"]["z"]<prep["head"]["z"] and prep["hand_near"]["z"]<prep["forearm_near"]["z"]
print("LAYER near>head>far, hand under tape:",layer_ok, {n:prep[n]["z"] for n in ["upper_arm_far","forearm_far","hand_far","head","upper_arm_near","hand_near","forearm_near"]})
gate_pass = layer_ok and all(v["border_alpha_max"]==0 and
                all(c["junction_disc_coverage"]>0.55 and c["overlap_px_with_parent"]>200
                    for c in v["joints"].values()) for v in gate_poses.values())
gate = {"pass":bool(gate_pass),
 "method":"similarity-fit generated FLA pieces sensed prox/distal landmarks -> measured skeleton; elbow flexion forward negative gated; head pivot neck base seated; dual GP overlays; zoom joint gate",
 "skeleton_joints":J,"limits_deg":LIMITS,
 "pieces":{n:{"source":prep[n]["source"],"scale":round(prep[n]["scale"],4),
              "prox_landmark":PIECES[n][0],"distal_landmark":PIECES[n][1],
              "sha256":hashlib.sha256(open(f"{ROOT}/pieces/side/{n}.png","rb").read()).hexdigest()}
           for n in PIECES},
 "poses":gate_poses,
 "layer_order":{"far_arm":[prep[n]["z"] for n in ["upper_arm_far","forearm_far","hand_far"]],"head":prep["head"]["z"],"near_arm":[prep[n]["z"] for n in ["upper_arm_near","hand_near","forearm_near"]],"rule":"near RIGHT arm chain TOP layer above head/torso; far LEFT arm beneath head; hand under wrist tape"},
 "hand_anatomy":"near=RIGHT back-of-fist, thumb along TOP of fist across index/middle, pinky side at BOTTOM, no thumb below (thumb-underneath = left hand, impossible for near right); far=distinct LEFT hand",
 "elbow_sign":"flexion NEGATIVE (forward, character faces +x); positive hyperextension capped +10; v3 flex +125 backwards superseded"}
json.dump(gate,open(f"{ROOT}/proof/gate-side-v7.json","w"),indent=1)
print("GATE",gate_pass)

# ---- proof sheets ----
sheet = Image.new("RGB",(1800,1560),(24,18,48)); d=ImageDraw.Draw(sheet)
for i,(n,pose) in enumerate(POSES.items()):
    if i>=6: break
    im = render(pose); im.thumbnail((580,720))
    x,y=(i%3)*600,(i//3)*780
    sheet.paste(im,(x+10,y+36),im); d.text((x+14,y+8),n.upper(),fill=(255,255,0),font=font(24))
sheet.save(f"{ROOT}/proof/side-v7-poses.jpg",quality=92)

# zoom joints: shoulder/elbow/wrist/head in rest/flex/punch/arm_up
zooms = [("arm_up","neck"),("rest","wrist"),("punch","wrist"),("flex","wrist"),
         ("arm_up","wrist"),("rest","knee"),("big_boot","knee"),("ear_cup","neck")]
zs = Image.new("RGB",(4*420,2*460),(24,18,48)); d=ImageDraw.Draw(zs)
for i,(pname,jname) in enumerate(zooms):
    im,jointpos,_,_ = render(POSES[pname],layers=True)
    jx,jy = jointpos[{"neck":"head","shoulder":"upper_arm_near","elbow":"forearm_near","wrist":"hand_near","knee":"shin_near","boottop":"boot_near"}[jname]]
    box=(int(jx-105),int(jy-105),int(jx+105),int(jy+105))
    crop = im.crop(box).resize((420,420),Image.LANCZOS)
    bg = Image.new("RGB",(420,420),(24,18,48)); bg.paste(crop,(0,0),crop)
    x,y=(i%4)*420,(i//4)*460
    zs.paste(bg,(x,y+40)); d.text((x+10,y+8),f"{pname} {jname} zoom2x",fill=(255,255,0),font=font(22))
    d.ellipse([x+204,y+244,x+216,y+256],outline=(255,0,0),width=3)
zs.save(f"{ROOT}/proof/zoom-joints-v7.jpg",quality=92)

# GP overlays on rest: skeleton, full linework (edges), combined
rest,jointpos,_,_ = render({},layers=True)
def overlay(kind):
    bg = Image.new("RGB",(W,H),(24,18,48)); bg.paste(rest,(0,0),rest)
    if kind in ("full","combined"):
        a = np.array(rest)[:,:,3]
        edge = (a>20) & ~np.array(Image.fromarray((a>20).astype(np.uint8)*255).filter(ImageFilter.MinFilter(5)))>0
        arr = np.array(bg); arr[edge]=[0,255,255]; bg=Image.fromarray(arr)
    if kind in ("skeleton","combined"):
        d=ImageDraw.Draw(bg)
        bones=[("neck","shoulder"),("shoulder","elbow"),("elbow","wrist"),("wrist","fist_end"),
               ("neck","waist"),("waist","hip"),("hip","knee"),("knee","boottop"),("boottop","ankle")]
        for a1,b1 in bones: d.line([J[a1],J[b1]],fill=(255,0,255),width=5)
        for n,(x,y) in J.items():
            d.ellipse([x-9,y-9,x+9,y+9],fill=(255,255,0),outline=(0,0,0))
            d.text((x+12,y-8),n,fill=(255,255,255),font=font(20))
    bg.thumbnail((560,1000)); return bg
ov = Image.new("RGB",(1680,1040),(10,8,30)); d=ImageDraw.Draw(ov)
for i,kind in enumerate(["skeleton","full","combined"]):
    ov.paste(overlay(kind),(i*560,40)); d.text((i*560+10,8),kind.upper()+" GP GUIDE",fill=(255,255,0),font=font(24))
ov.save(f"{ROOT}/grease-pencil/side-v7-overlays.jpg",quality=92)
for kind in ["skeleton","full","combined"]:
    overlay(kind).save(f"{ROOT}/grease-pencil/side-{kind}-overlay.jpg",quality=92)

# pieces sheet
names=list(PIECES)
ps=Image.new("RGB",(5*360,3*360),(30,24,60)); d=ImageDraw.Draw(ps)
for i,n in enumerate(names):
    im=prep[n]["im"].copy(); im.thumbnail((330,300))
    x,y=(i%5)*360,(i//5)*360
    ps.paste(im,(x+15,y+44),im); d.text((x+14,y+8),n,fill=(255,255,255),font=font(22))
ps.save(f"{ROOT}/proof/side-v7-pieces.jpg",quality=92)

import os as _os
if _os.environ.get('SKIP_VIDEO'):
    print('skip video'); raise SystemExit
# video rest->flex->punch->clothesline->arm_up->rest eased, big in frame
seq=[POSES[k] for k in ["rest","flex","punch","clothesline","arm_up","rest"]]
frames=[]
for a,b in zip(seq,seq[1:]):
    keys=set(a)|set(b)
    for t in np.linspace(0,1,7,endpoint=False):
        e=t*t*(3-2*t); frames.append({k:a.get(k,0)+(b.get(k,0)-a.get(k,0))*e for k in keys})
frames.append(seq[-1])
fdir=f"{ROOT}/proof/frames"; os.makedirs(fdir,exist_ok=True)
for i,pose in enumerate(frames):
    im=render(pose)
    bg=Image.new("RGBA",(720,1280),(24,18,48,255))
    im2=im.copy(); im2.thumbnail((700,1260)); bg.alpha_composite(im2,((720-im2.width)//2,10))
    bg.convert("RGB").save(f"{fdir}/f{i:03d}.png")
subprocess.run(["ffmpeg","-y","-framerate","12","-i",f"{fdir}/f%03d.png","-c:v","libx264",
 "-pix_fmt","yuv420p","-crf","14",f"{ROOT}/renders/brotherman-side-v7-right-hand-proof.mp4"],
 check=True,capture_output=True)
shutil.rmtree(fdir)
print("done")
