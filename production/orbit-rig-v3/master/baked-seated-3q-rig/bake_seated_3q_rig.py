#!/usr/bin/env python3
"""Bake seated 3Q rig-34 V6 joints/pivots/placement exactly where placed sitting.
Authority: cape-jones-rig/rig-34-locked-neck-v6-cape-collar-20261101/build_cape_collar_v6.py
(owner-approved official V6 2026-11-01) + OFFICIAL-V6-20261101.md.
BAKED hash-locked: 19 pieces byte-identical, render sizes, pivot fractions,
seated placements/rotations, layer order, cape collar warp params, breathing/
idle preset params (toggleable runtime switch, params baked).
RUNTIME free: preset on/off, pose offsets/rotations from baked base, stand pose.
Stand attempt renders from baked pieces/pivots; bent thigh pieces are chair-bent
art — honest flag in doc, verdict owed.
— Muse Cape (bake seated 3Q lane)"""
import os, json, hashlib, zipfile, shutil, subprocess, math
from PIL import Image, ImageDraw
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))          # production/orbit-rig-v3
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))          # repo root
PIECES = os.path.join(HERE, "pieces")
PROOF = os.path.join(ROOT, "proof", "baked-seated-3q-rig")
W, H = 1400, 1600
P34 = "cape-jones-rig/sitting-rig-34-20261101/pieces"
PDW = "cape-jones-rig/rig-34-disassembled-wired-20261101/pieces"
PV7 = "cape-jones-rig/cut-limbs-v7c"

# id, source path in repo, render size, pivot fraction, seated xy, seated rot, flip
DEFS = [
    ("cape",       f"{P34}/cape_back.png",            (514,900), (0.5,0.5),  (360,330), 0,   False),
    ("upperArmL",  f"{P34}/upper_arm_L_socket.png",   (125,237), (0.5,0),    (490,390), 5,   False),
    ("thighR",     f"{P34}/thigh_bent_R.png",         (218,299), (0.5,0),    (590,750), 6,   False),
    ("thighL",     f"{P34}/thigh_bent_L.png",         (230,267), (0.5,0),    (400,710), 2,   False),
    ("forearmL",   f"{PDW}/forearm_no_fist_L.png",    (145,275), (0.39,0.11),(455,580), -15, False),
    ("pelvis",     f"{P34}/pelvis_belt.png",          (218,181), (0.5,0.5),  (565,650), 0,   False),
    ("kneeL",      f"{P34}/knee_ball_spare.png",      (74,94),   (0.5,0.5),  (380,885), 0,   False),
    ("elbowCapL",  f"{PV7}/Arm_Front_Cap.png",        (63,63),   (0.5,0.5),  (465,580), 0,   False),
    ("shinL",      f"{P34}/shin_boot_L.png",          (244,410), (0.5,0),    (225,945), 0,   False),
    ("shinR",      f"{P34}/shin_boot_mid.png",        (256,415), (0.5,0),    (395,985), -10, False),
    ("kneeR",      f"{P34}/knee_ball_spare.png",      (74,94),   (0.5,0.5),  (560,950), 0,   False),
    ("torso",      f"{P34}/torso.png",                (291,315), (0.5,0),    (550,370), 0,   False),
    ("upperArmR",  f"{P34}/upper_arm_R.png",          (112,256), (0.5,0),    (805,420), 15,  False),
    ("forearmR",   f"{PDW}/forearm_no_fist_R.png",    (150,274), (0.63,0.11),(685,650), 45,  False),
    ("elbowCapR",  f"{PV7}/Arm_Back_Cap.png",         (63,63),   (0.5,0.5),  (775,610), 0,   False),
    ("neck",       "cape-jones-rig/sliced/Neck.png",  (137,87),  (0.5,0.5),  (632,339), 0,   False),
    ("head",       f"{P34}/head_cowl.png",            (130,196), (0.5,0.5),  (635,195), 0,   False),
    ("handL",      f"{P34}/hand_spare_L.png",         (117,170), (0.5,0.5),  (530,740), -46, False),
    ("handR",      f"{P34}/hand_spare_L.png",         (117,170), (0.5,0.5),  (565,755), 70,  True),
]
TORSO_GROUP = ["torso","upperArmL","upperArmR","forearmL","forearmR",
               "elbowCapL","elbowCapR","handL","handR"]
CAPE_WARP = {"collar_dx": -10, "collar_dy": 20, "full_zone_y_max": 450,
             "pinned_zone_y_min": 950, "gradient": "smoothstep 450-950",
             "seated_bottom_pinned": True,
             "rule": "collar/top moves with shoulders (torso_dy), seated bottom pinned (sitting on it)"}
BREATHING = {"name": "breathing_idle", "toggleable": True, "default": "on",
             "fps": 24, "frames": 48, "loop": True,
             "bob_px": "round(3*sin(2*pi*f/48))", "bob_amplitude_px": 3,
             "head_tilt_deg": "round(2*sin(2*pi*f/48))", "head_tilt_amplitude_deg": 2,
             "moves": TORSO_GROUP + ["neck", "head"],
             "cape": "collar follows torso_dy via baked warp; seated bottom pinned",
             "static": ["cape_bottom", "pelvis", "thighL", "thighR", "kneeL", "kneeR",
                        "shinL", "shinR"],
             "off_state": "exact baked seated pose, zero offset every frame",
             "source": "V6 sit-idle approved 2026-11-01 (48f@24fps)"}

def sha_bytes(b): return hashlib.sha256(b).hexdigest()

def extract_pieces():
    os.makedirs(PIECES, exist_ok=True)
    pieces = {}
    for pid, src, size, pivot, xy, rot, flip in DEFS:
        data = subprocess.check_output(["git", "-C", REPO, "show", f"HEAD:{src}"])
        dst = os.path.join(PIECES, pid + ".png")
        open(dst, "wb").write(data)  # byte-identical, raw alpha untouched
        im = Image.open(dst)
        pieces[pid] = {
            "file": f"pieces/{pid}.png", "source_path": src, "sha256": sha_bytes(data),
            "source_size": list(im.size), "render_size": list(size),
            "pivot_fraction": list(pivot),
            "pivot_px_render": [round(pivot[0]*size[0], 2), round(pivot[1]*size[1], 2)],
            "seated_xy": list(xy), "seated_rot_deg": rot, "flip_x": flip,
            "pivot_world_seated": [round(xy[0]+pivot[0]*size[0], 2),
                                   round(xy[1]+pivot[1]*size[1], 2)],
        }
    return pieces

# ---- render (same paste math as V6 builder) ----
_IMG = {}
def paste_piece(canvas, pid, size, pivot, rot, xy, flip=False):
    ox, oy = pivot; x, y = xy
    if pid not in _IMG:
        _IMG[pid] = Image.open(os.path.join(PIECES, pid + ".png")).convert("RGBA").resize(size, Image.LANCZOS)
    im = _IMG[pid]
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    tmp = Image.new("RGBA", (size[0]*3, size[1]*3), (0, 0, 0, 0))
    tmp.alpha_composite(im, (size[0], size[1]))
    px, py = size[0]+ox*size[0], size[1]+oy*size[1]
    rot_im = tmp.rotate(-rot, resample=Image.BICUBIC, center=(px, py))
    canvas.alpha_composite(rot_im, (int(round(x+ox*size[0]-px)),
                                     int(round(y+oy*size[1]-py))))

_CAPE = {}
def cape_layer(torso_dy=0.0, dx=0.0, dy=0.0, seated_pin=True):
    key = (round(torso_dy, 2), round(dx, 2), round(dy, 2), seated_pin)
    if key in _CAPE: return _CAPE[key].copy()
    out = _cape_layer(torso_dy, dx, dy, seated_pin)
    _CAPE[key] = out
    return out.copy()

def _cape_layer(torso_dy=0.0, dx=0.0, dy=0.0, seated_pin=True):
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste_piece(base, "cape", (514, 900), (0.5, 0.5), 0, (360+dx, 330+dy))
    a = np.array(base).astype(np.float32)
    ys = np.arange(H, dtype=np.float32)
    if seated_pin:
        u = np.clip((ys-450)/500.0, 0, 1); w = 1-(u*u*(3-2*u))
    else:
        w = np.ones(H, dtype=np.float32)  # standing: whole cape moves, no seated pin
    shift_y = (torso_dy + CAPE_WARP["collar_dy"]) * w
    shift_x = CAPE_WARP["collar_dx"] * w
    src_y = (ys-shift_y)[:, None] * np.ones((1, W), dtype=np.float32)
    src_x = np.ones((H, 1), dtype=np.float32) * (np.arange(W, dtype=np.float32)[None, :] - shift_x[:, None])
    y0 = np.clip(np.floor(src_y).astype(int), 0, H-1); y1 = np.clip(y0+1, 0, H-1); fy = (src_y-y0)[:, :, None]
    x0 = np.clip(np.floor(src_x).astype(int), 0, W-1); x1 = np.clip(x0+1, 0, W-1); fx = (src_x-x0)[:, :, None]
    out = a[y0, x0]*(1-fx)*(1-fy) + a[y0, x1]*fx*(1-fy) + a[y1, x0]*(1-fx)*fy + a[y1, x1]*fx*fy
    return Image.fromarray(out.astype(np.uint8), "RGBA")

def render(pose=None, torso_dy=0.0, cape_dx=0.0, cape_dy=0.0, seated_pin=True):
    """pose: {pid: (dx, dy, drot)} offsets from baked seated placement."""
    pose = pose or {}
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(cape_layer(torso_dy, cape_dx, cape_dy, seated_pin))
    for pid, src, size, pivot, xy, rot, flip in DEFS:
        if pid == "cape": continue
        dx, dy, dr = pose.get(pid, (0, 0, 0))
        paste_piece(canvas, pid, size, pivot, rot+dr, (xy[0]+dx, xy[1]+dy), flip)
    return canvas

def grey(canvas):
    bg = Image.new("RGBA", (W, H), (126, 126, 126, 255)); bg.alpha_composite(canvas)
    return bg.convert("RGB")

def breathing_pose(f, on=True):
    if not on: return {}, 0
    bob = int(round(3*math.sin(2*math.pi*f/48)))
    tilt = int(round(2*math.sin(2*math.pi*f/48)))
    pose = {p: (0, bob, 0) for p in TORSO_GROUP}
    pose["neck"] = (0, bob, 0); pose["head"] = (0, bob, tilt)
    return pose, bob

# Stand-straight attempt from baked base: body group rises, legs straighten
# vertical under pelvis, arms hang. Offsets are runtime pose, baked base untouched.
STAND = {  # pid: (dx, dy, drot) from seated
    "torso": (0, -190, 0), "neck": (0, -190, 0), "head": (0, -190, 0),
    "upperArmL": (-25, -185, -8), "upperArmR": (25, -185, -12),
    "forearmL": (-35, -140, 15), "forearmR": (115, -170, -45),
    "elbowCapL": (-5, -150, 0), "elbowCapR": (70, -145, 0),
    "handL": (-100, -60, 46), "handR": (250, -55, -70),
    "pelvis": (0, -175, 0),
    "thighL": (20, -150, -35), "thighR": (20, -185, -30),
    "kneeL": (173, -132, 0), "kneeR": (158, -182, 0),
    "shinL": (175, -115, 0), "shinR": (170, -140, 10),
}
def stand_pose(t):
    """t 0=seated baked, 1=stand straight; smoothstep, exact frames, no crossfade."""
    s = t*t*(3-2*t)
    return {p: (dx*s, dy*s, dr*s) for p, (dx, dy, dr) in STAND.items()}, s

def main():
    pieces = extract_pieces()
    joints = {pid: pieces[pid]["pivot_world_seated"] for pid in pieces}
    manifest = {
        "name": "cape-jones-baked-seated-3q-rig-34-v6", "version": "2026-12-25",
        "owner_base": "rig-34 V6 official/default owner-approved 2026-11-01 08:17 CST; "
                      "owner 2026-12-25: perfect 3Q rig, bake joints/pivots where placed "
                      "sitting before stand/move; breathing/idle preset toggleable",
        "law": "GOLDEN-RIG-METHOD-LAW: approved pieces only, raw alpha untouched, "
               "no square/band/partition, no crossfade, default eyes all-white no pupils",
        "canvas": [W, H], "figure_bbox_seated": [225, 195, 901, 1410],
        "baked": {
            "pieces": pieces,
            "layer_order_back_to_front": [d[0] for d in DEFS],
            "joints_pivot_world_seated": joints,
            "cape_warp": CAPE_WARP,
            "breathing_idle_preset": BREATHING,
            "joint_rule": "every piece rotates/translates from its baked pivot at baked "
                          "seated placement; runtime pose is offset from baked base only",
        },
        "runtime": {
            "breathing_idle": "toggle on/off; params baked above, switch runtime",
            "pose": "per-piece (dx,dy,drot) offsets from baked seated base",
            "stand": "stand-straight pose offsets in bake script STAND; candidate, verdict owed",
            "cape_pin": "seated_pin true seated, false standing (whole cape moves)",
        },
        "regression_gate": "gate_baked_seated_3q_rig.py: hashes, blocklist, placements vs "
                           "V6 constants, seated render diff vs approved V6 pose, preset "
                           "on/off diff, FLA entries",
        "signature": "— Muse Cape (bake seated 3Q lane)",
    }
    json.dump(manifest, open(os.path.join(HERE, "baked-seated-3q-rig.json"), "w"), indent=1)

    # FLA/XFL symbols registration at baked pivot (render px), baked pieces only
    fla = os.path.join(HERE, "fla", "cape-jones-baked-seated-3q")
    shutil.rmtree(os.path.join(HERE, "fla"), ignore_errors=True)
    os.makedirs(os.path.join(fla, "LIBRARY", "media")); os.makedirs(os.path.join(fla, "META-INF"))
    media = ""; symbols = ""
    for pid in sorted(pieces):
        f = pid + ".png"; shutil.copy(os.path.join(PIECES, f), os.path.join(fla, "LIBRARY", "media", f))
        media += f'<DOMBitmapItem name="media/{f}" href="media/{f}"/>'
        ax, ay = pieces[pid]["pivot_px_render"]
        sym = (f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMSymbolItem xmlns="http://ns.adobe.com/xfl/2008/" '
               f'name="pieces/{pid}" symbolType="graphic"><timeline><DOMTimeline name="pieces/{pid}"><layers>'
               f'<DOMLayer name="art"><frames><DOMFrame index="0" duration="1" name="{pid}" labelType="name"><elements>'
               f'<DOMBitmapInstance libraryItemName="media/{f}"><matrix><Matrix tx="{-ax}" ty="{-ay}"/></matrix>'
               f'</DOMBitmapInstance></elements></DOMFrame></frames></DOMLayer></layers></DOMTimeline></timeline></DOMSymbolItem>')
        open(os.path.join(fla, "LIBRARY", pid + ".xml"), "w").write(sym)
        symbols += f'<Include href="{pid}.xml"/>'
    dom = (f'<?xml version="1.0" encoding="UTF-8"?>\n<DOMDocument xmlns="http://ns.adobe.com/xfl/2008/" '
           f'width="{W}" height="{H}" frameRate="24" backgroundColor="#7e7e7e"><media>{media}</media>'
           f'<symbols>{symbols}</symbols><timelines><DOMTimeline name="cape-jones-baked-seated-3q"><layers>'
           f'<DOMLayer name="rig"><frames><DOMFrame index="0" duration="1"/></frames></DOMLayer></layers>'
           f'</DOMTimeline></timelines></DOMDocument>')
    open(os.path.join(fla, "DOMDocument.xml"), "w").write(dom)
    open(os.path.join(fla, "META-INF", "mimetype"), "w").write("application/vnd.adobe.xfl")
    with zipfile.ZipFile(os.path.join(HERE, "cape-jones-baked-seated-3q.fla"), "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(fla):
            for f in files: z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), fla))

    # ---- proof renders from baked manifest pieces ----
    os.makedirs(PROOF, exist_ok=True)
    seated = render()
    seated.save(os.path.join(PROOF, "seated-baked.png"))
    grey(seated).save(os.path.join(PROOF, "seated-baked-on-grey.jpg"), quality=90)
    # breathing ON 48f + OFF check frame
    frames_dir = "/tmp/baked-seated-3q-frames"; shutil.rmtree(frames_dir, ignore_errors=True)
    os.makedirs(frames_dir)
    for f in range(48):
        pose, bob = breathing_pose(f, on=True)
        grey(render(pose, torso_dy=bob)).resize((700, 800)).save(f"{frames_dir}/b{f:03d}.png")
    pose_off, _ = breathing_pose(12, on=False)
    grey(render(pose_off)).save(os.path.join(PROOF, "breathing-off-frame12.jpg"), quality=90)
    pose_on, bob12 = breathing_pose(12, on=True)
    grey(render(pose_on, torso_dy=bob12)).save(os.path.join(PROOF, "breathing-on-frame12.jpg"), quality=90)
    # stand straight + sit-to-stand 72f (hold seated 12, rise 48, hold stand 12)
    spose, _ = stand_pose(1.0)
    stand = render(spose, cape_dy=-190, seated_pin=False)
    grey(stand).save(os.path.join(PROOF, "stand-straight.jpg"), quality=90)
    stand.save(os.path.join(PROOF, "stand-straight.png"))
    for f in range(72):
        t = 0 if f < 12 else 1 if f >= 60 else (f-12)/48.0
        p, s = stand_pose(t)
        grey(render(p, cape_dy=round(-190*s/10)*10, seated_pin=(t == 0))).resize((700, 800)).save(f"{frames_dir}/s{f:03d}.png")
    for name, pat in [("breathing-idle-toggle-on.mp4", "b%03d.png"),
                      ("sit-to-stand-straight.mp4", "s%03d.png")]:
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-framerate", "24",
                               "-i", f"{frames_dir}/{pat}", "-c:v", "libx264",
                               "-pix_fmt", "yuv420p", os.path.join(PROOF, name)])
    # contact sheet: seated / breathing on / stand (no burned labels)
    imgs = [grey(seated), grey(render(pose_on, torso_dy=bob12)), grey(stand)]
    sheet = Image.new("RGB", (1050, 800), (126, 126, 126))
    for i, im in enumerate(imgs):
        sheet.paste(im.resize((350, 400)), (i*350, 0))
        sheet.paste(im.crop((300, 150, 1000, 950)).resize((350, 400)), (i*350, 400))
    sheet.save(os.path.join(PROOF, "baked-seated-3q-contact-sheet.jpg"), quality=90)
    print("pieces", len(pieces), "fla", os.path.getsize(os.path.join(HERE, "cape-jones-baked-seated-3q.fla")))
    print("proof", sorted(os.listdir(PROOF)))

if __name__ == "__main__":
    main()
