#!/usr/bin/env python3
"""Tahoma2D scene ON TOP of approved Motorcycle Version 1 v4 placement.
Every column position/rotation is computed from the approved builders
(build_applied_clip.pose/limb constants + build_v2_v3 clean mouth +
build_v4_blink exact eye interiors). Tahoma adds xsheet/levels/pegbars
only; no guessed centres, no whole-arm/leg pieces, no sliced oval mouths.
Signs ROT_SIGN/DY_SIGN set empirically vs approved frame render.
"""
import os, sys, math, json
sys.path.insert(0, os.path.expanduser("~/workspace/cape-jones-rig/apply-donor-to-rigs-20261220"))
sys.path.insert(0, os.path.expanduser("~/workspace/cape-jones-rig/apply-donor-to-rigs-v2-20261220"))
sys.path.insert(0, os.path.expanduser("~/workspace/cape-jones-rig/wire-all-tools-20261220/tahoma-opentoonz"))
import build_applied_clip as v1
import build_v2_v3 as b23
import build_scene as bs
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from scipy import ndimage

bs.V = "/var/tmp/tahoma-fix"
FRAMES = 96
ROT_SIGN = float(os.environ.get("ROT_SIGN", "1"))
DY_SIGN = float(os.environ.get("DY_SIGN", "-1"))
PIECES = "/var/tmp/tahoma-fix/pieces"; os.makedirs(PIECES, exist_ok=True)

# --- generated exact pieces: background plate, skin cover, blink heads ---
bg = Image.new("RGBA", (1100, 1500), (52, 58, 72, 255))
ImageDraw.Draw(bg).rectangle((0, 1280, 1100, 1500), fill=(34, 38, 48, 255))
bg.save(f"{PIECES}/Background_Plate.png")
patch = Image.new("RGBA", (76, 44), (0, 0, 0, 0))
mask = Image.new("L", (76, 44), 0)
ImageDraw.Draw(mask).ellipse((2, 2, 74, 42), fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(6))
for y in range(44):
    t = y / 43; col = (int(242-4*t), int(170+4*t), int(122+8*t), 255)
    for x in range(76): patch.putpixel((x, y), col[:3] + (mask.getpixel((x, y)),))
patch.save(f"{PIECES}/Skin_Cover.png")
head = Image.open(os.path.join(v1.BASE, "Head_Front.png")).convert("RGBA")
ha = np.array(head); hrgb = ha[:, :, :3].astype(int); hal = ha[:, :, 3]
white = (hal > 200) & (hrgb.min(axis=2) > 180)
band = np.zeros_like(white); band[65:86, :] = white[65:86, :]
lab, n = ndimage.label(band); masks = []
for i in range(1, n+1):
    if (lab == i).sum() >= 40: masks.append(lab == i)
assert sorted(int(m.sum()) for m in masks) == [105, 108], [int(m.sum()) for m in masks]
for state, name in [(0, "Head_Open"), (1, "Head_HalfBlink"), (2, "Head_ClosedBlink")]:
    a = ha.copy()
    if state:
        for m in masks:
            yy, xx = np.where(m)
            for y, x in zip(yy, xx):
                if state == 2 or y <= 75: a[y, x] = (89, 37, 113, 255)
    Image.fromarray(a, "RGBA").save(f"{PIECES}/{name}.png")

def keys(centers):
    cx0, cy0 = centers[0]
    return ([(f, round(c[0]-cx0, 3)) for f, c in enumerate(centers)],
            [(f, round(DY_SIGN*(c[1]-cy0), 3)) for f, c in enumerate(centers)])

def make_col(name, levels, centers, scale, cells, rots=None):
    xk, yk = keys(centers)
    w, h = Image.open(next(iter(levels.values()))).size
    d = dict(name=name, levels=levels, cx=centers[0][0], top=centers[0][1]-h*scale/2,
             scale=scale, cells=cells, xkeys_px=xk, ykeys_px=yk)
    if rots: d["rotkeys"] = [(f, round(ROT_SIGN*r, 3)) for f, r in enumerate(rots)]
    return d

def paste_centers(top, bob_list, cx=550, scale=v1.SCALE, path=None):
    h = Image.open(path).size[1]*scale
    return [(cx, top+b+h/2) for b in bob_list]

def limb_centers(path, joints, angles, anchor):
    im = Image.open(path); w, h = im.size[0]*v1.SCALE, im.size[1]*v1.SCALE
    ax, ay = anchor[0]*v1.SCALE, anchor[1]*v1.SCALE
    out = []
    for (jx, jy), a in zip(joints, angles):
        c0 = (jx-ax+w/2, jy-ay+h/2)
        rv = v1.rot((c0[0]-jx, c0[1]-jy), a)
        out.append((jx+rv[0], jy+rv[1]))
    return out

cfgs = [v1.pose(f) for f in range(FRAMES)]
bobs = [c["bob"] for c in cfgs]
cols = []
def add_paste(name, path, top, scale=v1.SCALE, cells=None, levels=None):
    cols.append(make_col(name, levels or {name: path},
                         paste_centers(top, bobs, scale=scale, path=path), scale,
                         cells or [(0, FRAMES, name)]))

add_paste("Background_Plate", f"{PIECES}/Background_Plate.png", 0, scale=1.0)
# peg order exactly as approved: cape < legs < upper arms < pelvis/collar/
# torso/belt < lower arms snap slot < neck < head < skin cover < clean mouth
add_paste("Cape_Back_Main", os.path.join(v1.BASE, "Cape_Back_Main.png"), 410)
elbows = {"L": [], "R": []}
for side in ("L", "R"):
    ball, anch = v1.LEG[side]; up, low, cap = v1.LEG_PIECES[side]
    hips = [(v1.HIP[side][0], v1.HIP[side][1]+b) for b in bobs]
    angs = [c["leg_upper"][side] for c in cfgs]
    cols.append(make_col(f"Leg_{side}_Upper", {f"Leg_{side}_Upper": os.path.join(v1.CUT, up)},
                         limb_centers(os.path.join(v1.CUT, up), hips, angs, anch), v1.SCALE,
                         [(0, FRAMES, f"Leg_{side}_Upper")], rots=angs))
    knees = []
    for hip, a in zip(hips, angs):
        rv = v1.rot((ball[0]-anch[0], ball[1]-anch[1]), a)
        knees.append((hip[0]+rv[0]*v1.SCALE, hip[1]+rv[1]*v1.SCALE))
    angs2 = [c["leg_lower"][side] for c in cfgs]
    cols.append(make_col(f"Leg_{side}_Lower", {f"Leg_{side}_Lower": os.path.join(v1.CUT, low)},
                         limb_centers(os.path.join(v1.CUT, low), knees, angs2, (ball[0], 0)), v1.SCALE,
                         [(0, FRAMES, f"Leg_{side}_Lower")], rots=angs2))
    cols.append(make_col(f"Leg_{side}_Cap", {f"Leg_{side}_Cap": os.path.join(v1.CUT, cap)},
                         knees, v1.SCALE, [(0, FRAMES, f"Leg_{side}_Cap")]))
for side in ("L", "R"):
    ball, anch = v1.ARM[side]; up, _, _ = v1.ARM_PIECES[side]
    shs = [(v1.SHOULDER[side][0], v1.SHOULDER[side][1]+b) for b in bobs]
    angs = [c["arm_upper"][side] for c in cfgs]
    cols.append(make_col(f"Arm_{side}_Upper", {f"Arm_{side}_Upper": os.path.join(v1.CUT, up)},
                         limb_centers(os.path.join(v1.CUT, up), shs, angs, anch), v1.SCALE,
                         [(0, FRAMES, f"Arm_{side}_Upper")], rots=angs))
    for sh, a in zip(shs, angs):
        rv = v1.rot((ball[0]-anch[0], ball[1]-anch[1]), a)
        elbows[side].append((sh[0]+rv[0]*v1.SCALE, sh[1]+rv[1]*v1.SCALE))
add_paste("Pelvis", os.path.join(v1.BASE, "Pelvis.png"), 680)
add_paste("Cape_Collar", os.path.join(v1.BASE, "Cape_Collar.png"), 370)
add_paste("Torso_Chest", os.path.join(v1.BASE, "Torso_Chest.png"), 400)
add_paste("Belt_Overlay", os.path.join(v1.BASE, "Belt_Overlay.png"), 670)
for side in ("L", "R"):
    _, low, cap = v1.ARM_PIECES[side]; ball, _ = v1.ARM[side]
    angs = [c["arm_lower"][side] for c in cfgs]
    cols.append(make_col(f"Arm_{side}_Lower_SnapSlot", {f"Arm_{side}_Lower": os.path.join(v1.CUT, low)},
                         limb_centers(os.path.join(v1.CUT, low), elbows[side], angs, (ball[0], 0)), v1.SCALE,
                         [(0, FRAMES, f"Arm_{side}_Lower")], rots=angs))
    cols.append(make_col(f"Arm_{side}_Cap", {f"Arm_{side}_Cap": os.path.join(v1.CUT, cap)},
                         elbows[side], v1.SCALE, [(0, FRAMES, f"Arm_{side}_Cap")]))
add_paste("Neck", os.path.join(v1.BASE, "Neck.png"), 360, scale=1.05)
# head with blink substitution (exact interiors, two eyes always)
cells = []
for beat in range(4):
    base = beat*24
    cells += [(base, 21, "Head_Open"), (base+21, 1, "Head_HalfBlink"),
              (base+22, 1, "Head_ClosedBlink"), (base+23, 1, "Head_HalfBlink")]
add_paste("Head_Front_Blink", f"{PIECES}/Head_Open.png", 250, cells=cells,
          levels={"Head_Open": f"{PIECES}/Head_Open.png",
                  "Head_HalfBlink": f"{PIECES}/Head_HalfBlink.png",
                  "Head_ClosedBlink": f"{PIECES}/Head_ClosedBlink.png"})
add_paste("Skin_Cover", f"{PIECES}/Skin_Cover.png", 352, scale=1.0)
# clean mouth substitution: inner art only, transparent, widths from b23
mouth_levels = {}; mouth_cells = []
for i in range(0, FRAMES, 12):
    name = cfgs[i]["mouth"]; clean = name.replace(".png", "_Clean.png")
    mouth_levels[clean[:-4]] = os.path.join(b23.CLEAN, clean)
    mouth_cells.append((i, 12, clean[:-4]))
# mouth scale varies per level; Tahoma column scale is single -> pre-size pieces
for ln, p in list(mouth_levels.items()):
    orig = ln.replace("_Clean", ".png"); mw = b23.MWIDTH[orig]
    im = Image.open(p).convert("RGBA")
    im2 = im.resize((mw, max(1, int(im.size[1]*mw/im.size[0]))), Image.LANCZOS)
    # pad to common 48x32 canvas, centred, so one column scale=1 is exact
    canvas = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    canvas.alpha_composite(im2, ((48-mw)//2, (32-im2.size[1])//2))
    out = f"{PIECES}/{ln}_Sized.png"; canvas.save(out); mouth_levels[ln] = out
centers = [(550, 370+b) for b in bobs]
cols.append(make_col("Mouth_Clean_Substitution", mouth_levels, centers, 1.0, mouth_cells))

out = "/var/tmp/tahoma-fix/scene/motorcycle-version-1-tahoma-fixed-20261220.tnz"
bs.build(cols, out, frames=FRAMES, table_ykeys=None, table_sc=1.0)
json.dump({"columns": [c["name"] for c in cols], "frames": FRAMES,
           "rot_sign": ROT_SIGN, "dy_sign": DY_SIGN},
          open("/var/tmp/tahoma-fix/scene/columns.json", "w"), indent=1)
print(len(cols), "columns")
