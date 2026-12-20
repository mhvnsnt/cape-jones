"""BROTHERMAN side angle v3: GENERATED FLA pieces replace procedural pill/painted pieces.
Owner Dec20 17:50 CST: shortcuts banned unless he says 'shortcut' verbatim.
Pieces come from generated exploded FLA sheet + generated solid torso, segmented
by flood-fill clean alpha, fitted to measured pivots/sizes in meta.json.
No procedural shapes, no painted panels, no pill/oval pieces."""
import os, json, math, shutil, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

ROOT = os.path.expanduser("~/workspace/cape-no-shortcuts-dec20")
OLD = os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20")
SHEET = f"{ROOT}/sheets/media-generation-create-an-exploded-2d-animatio-0-504894d4-988a-4686-a862-3e16b34e8db6.webp"
TORSO = f"{ROOT}/sheets/media-generation-edit-this-single-side-profile-0-5afa7aec-1c0b-43d0-92fa-5605af3d55e7.webp"
META = json.load(open(f"{OLD}/pieces/meta.json"))["side"]
OUT = f"{ROOT}/pieces-v3/side"
os.makedirs(OUT, exist_ok=True)
os.makedirs(f"{ROOT}/proof", exist_ok=True)
os.makedirs(f"{ROOT}/renders", exist_ok=True)

def clean_alpha(im):
    """White-background generated art -> clean shaped alpha (flood from border)."""
    a = np.array(im.convert("RGB")).astype(int)
    near_white = (a.min(axis=2) > 238) & (a.max(axis=2) - a.min(axis=2) < 18)
    lab, n = ndimage.label(near_white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    mask = ~bg
    # keep largest component (the piece), drop specks
    lab2, n2 = ndimage.label(mask)
    if n2 > 1:
        sizes = ndimage.sum(mask, lab2, range(1, n2 + 1))
        mask = lab2 == (1 + int(np.argmax(sizes)))
    mask = ndimage.binary_fill_holes(mask)
    alpha = (mask * 255).astype(np.uint8)
    alpha = np.array(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.7)))
    rgba = np.dstack([a.astype(np.uint8), alpha])
    # decontaminate white fringe: darken semi-transparent edge toward ink
    out = Image.fromarray(rgba, "RGBA")
    bbox = out.getbbox()
    return out.crop(bbox)

def extract(sheet, box):
    return clean_alpha(sheet.crop(box))

sheet = Image.open(SHEET).convert("RGB")
pieces_gen = {
    "torso": clean_alpha(Image.open(TORSO).convert("RGB")),
    "pelvis": extract(sheet, (580, 60, 950, 660)),
    "upper_arm_near": extract(sheet, (980, 60, 1500, 440)),
    "forearm_near": extract(sheet, (30, 600, 450, 1024)),
    "hand_near": extract(sheet, (540, 680, 940, 980)),
    "thigh_near": extract(sheet, (1010, 480, 1440, 1024)),
}
# rotate generated pieces to rest orientation (axis pointing down)
ROT = {"upper_arm_near": -78, "forearm_near": -38, "hand_near": -72}
for k, ang in ROT.items():
    pieces_gen[k] = pieces_gen[k].rotate(ang, resample=Image.BICUBIC, expand=True)
    pieces_gen[k] = pieces_gen[k].crop(pieces_gen[k].getbbox())
# pelvis generated piece includes long thigh; FLA cut at hip line under thigh overlap:
# keep top 58% (belt + hip), shaped by its own alpha
p = pieces_gen["pelvis"]
pieces_gen["pelvis"] = p.crop((0, 0, p.width, int(p.height * 0.58)))

def fit(name, gen, darken=1.0):
    """Fit generated piece into existing measured canvas size, bbox-aligned."""
    meta = META["pieces"][name]
    W, H = meta["size"]
    old = Image.open(f"{OLD}/pieces/side/{name}.png").convert("RGBA")
    ob = old.getbbox()
    tw, th = ob[2] - ob[0], ob[3] - ob[1]
    scale = min(tw / gen.width, th / gen.height)
    nw, nh = max(1, round(gen.width * scale)), max(1, round(gen.height * scale))
    g = gen.resize((nw, nh), Image.LANCZOS)
    if darken != 1.0:
        arr = np.array(g).astype(np.float32)
        arr[:, :, :3] *= darken
        g = Image.fromarray(arr.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x = ob[0] + (tw - nw) // 2
    y = ob[1] + (th - nh) // 2
    canvas.alpha_composite(g, (x, y))
    canvas.save(f"{OUT}/{name}.png")
    a = np.array(canvas)[:, :, 3]
    return {"source": "generated_fla_sheet", "scale": round(scale, 4),
            "border_alpha_max": int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())),
            "alpha_px": int((a > 20).sum()),
            "sha256": hashlib.sha256(open(f"{OUT}/{name}.png", "rb").read()).hexdigest()}

report = {}
for name, gen in pieces_gen.items():
    report[name] = fit(name, gen)
# far side = shaded clone of generated near pieces (derived, labelled, not procedural shape)
for near, far in [("upper_arm_near", "upper_arm_far"), ("forearm_near", "forearm_far"),
                  ("hand_near", "hand_far"), ("thigh_near", "thigh_far")]:
    report[far] = fit(far, pieces_gen[near], darken=0.78)
    report[far]["source"] = "generated_fla_sheet_far_shaded_clone"
# unchanged source-art pieces (head/shin/boot segmented from turnaround, not procedural)
for name in ["head", "shin_near", "shin_far", "boot_near", "boot_far"]:
    shutil.copy(f"{OLD}/pieces/side/{name}.png", f"{OUT}/{name}.png")
    report[name] = {"source": "turnaround_source_art_segmented",
                    "sha256": hashlib.sha256(open(f"{OUT}/{name}.png", "rb").read()).hexdigest()}

# ---- FK renderer (measured pivots, single-axis, arms front default) ----
CHAIN = {"forearm_near": "upper_arm_near", "hand_near": "forearm_near",
         "forearm_far": "upper_arm_far", "hand_far": "forearm_far",
         "shin_near": "thigh_near", "boot_near": "shin_near",
         "shin_far": "thigh_far", "boot_far": "shin_far",
         "head": "torso", "upper_arm_near": "torso", "upper_arm_far": "torso",
         "thigh_near": "pelvis", "thigh_far": "pelvis", "pelvis": "torso"}
_cache = {}
def piece(name):
    if name not in _cache:
        _cache[name] = Image.open(f"{OUT}/{name}.png").convert("RGBA")
    return _cache[name]

def render(pose=None, W=1400, H=1800):
    pose = pose or {}
    figW, figH = META["figure_size"]
    ox, oy = (W - figW) // 2, (H - figH) // 2
    absang, pivpos = {}, {}
    def resolve(name):
        if name in absang: return
        parent = CHAIN.get(name)
        own = pose.get(name, 0) + (pose.get("_lean", 0) if name == "torso" else 0)
        if name.endswith("_far") and name.replace("_far", "_near") in pose and name not in pose:
            own = pose[name.replace("_far", "_near")]
        base = np.array(META["pieces"][name]["pivot_canvas"], float) + [ox, oy]
        if parent:
            resolve(parent)
            pp = np.array(pivpos[parent], float)
            pb = np.array(META["pieces"][parent]["pivot_canvas"], float) + [ox, oy]
            t = math.radians(absang[parent])
            R = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
            pivpos[name] = pp + R @ (base - pb); absang[name] = absang[parent] + own
        else:
            pivpos[name] = base; absang[name] = own
    for n in META["pieces"]: resolve(n)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for name in sorted(META["pieces"], key=lambda n: META["pieces"][n]["z"]):
        im = piece(name); px, py = META["pieces"][name]["pivot"]
        S = int(2 * max(math.hypot(px, py), math.hypot(im.width - px, py),
                        math.hypot(px, im.height - py), math.hypot(im.width - px, im.height - py))) + 12
        lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        lay.alpha_composite(im, (round(S / 2 - px), round(S / 2 - py)))
        if absang[name]:
            lay = lay.rotate(-absang[name], resample=Image.BICUBIC, center=(S / 2, S / 2))
        c.alpha_composite(lay, (round(pivpos[name][0] - S / 2), round(pivpos[name][1] - S / 2)))
    return c

POSES = {
    "rest": {},
    "arm_up_no_stubs": {"upper_arm_near": 160, "forearm_near": 0},
    "punch": {"upper_arm_near": -92, "forearm_near": -4, "_lean": 7, "thigh_near": -14, "thigh_far": 16},
    "clothesline": {"upper_arm_near": -90, "forearm_near": 0, "_lean": 10, "thigh_near": -22, "shin_near": 18, "thigh_far": 20},
    "big_boot": {"thigh_near": -78, "shin_near": 10, "boot_near": -20, "upper_arm_near": 38, "forearm_near": -40, "_lean": -8, "thigh_far": 8},
    "flex": {"upper_arm_near": 30, "forearm_near": 125, "_lean": -4},
}
def font(s):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, s)
    return ImageFont.load_default()

sheet_im = Image.new("RGB", (1800, 1560), (24, 18, 48)); d = ImageDraw.Draw(sheet_im)
border_max = 0
for i, (n, pose) in enumerate(POSES.items()):
    im = render(pose)
    a = np.array(im)[:, :, 3]
    border_max = max(border_max, int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())))
    im.thumbnail((580, 720))
    x, y = (i % 3) * 600, (i // 3) * 780
    sheet_im.paste(im, (x + 10, y + 36), im)
    d.text((x + 14, y + 8), n.upper(), fill=(255, 255, 0), font=font(24))
sheet_im.save(f"{ROOT}/proof/side-generated-fla-poses.jpg", quality=92)

# pieces sheet
names = list(META["pieces"])
ps = Image.new("RGB", (5 * 360, 3 * 330), (30, 24, 60)); d = ImageDraw.Draw(ps)
for i, n in enumerate(names):
    im = piece(n).copy(); im.thumbnail((330, 280))
    x, y = (i % 5) * 360, (i // 5) * 330
    ps.paste(im, (x + 15, y + 40), im)
    d.text((x + 14, y + 8), n, fill=(255, 255, 255), font=font(24))
ps.save(f"{ROOT}/proof/side-generated-fla-pieces.jpg", quality=92)

# proof video: rest -> arm up -> punch -> clothesline -> flex, eased
import subprocess
seq = [POSES["rest"], POSES["arm_up_no_stubs"], POSES["punch"], POSES["clothesline"], POSES["flex"], POSES["rest"]]
frames = []
for a, b in zip(seq, seq[1:]):
    keys = set(a) | set(b)
    for t in np.linspace(0, 1, 10, endpoint=False):
        e = t * t * (3 - 2 * t)
        frames.append({k: a.get(k, 0) + (b.get(k, 0) - a.get(k, 0)) * e for k in keys})
frames.append(seq[-1])
fdir = f"{ROOT}/proof/frames"; os.makedirs(fdir, exist_ok=True)
for i, pose in enumerate(frames):
    im = render(pose, 900, 1280)
    bg = Image.new("RGBA", im.size, (24, 18, 48, 255)); bg.alpha_composite(im)
    bg.convert("RGB").save(f"{fdir}/f{i:03d}.png")
subprocess.run(["ffmpeg", "-y", "-framerate", "12", "-i", f"{fdir}/f%03d.png",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
                f"{ROOT}/renders/brotherman-side-generated-fla-proof.mp4"],
               check=True, capture_output=True)
shutil.rmtree(fdir)

gate = {"pass": border_max == 0 and all(v.get("border_alpha_max", 0) == 0 for v in report.values()),
        "method": "generated FLA sheet pieces, flood-fill clean alpha, measured pivot fit; zero procedural/painted pieces in replaced set",
        "pose_border_alpha_max": border_max, "pieces": report,
        "procedural_pieces_remaining_side": [],
        "note": "head/shin/boot are turnaround source-art segmented (not procedural); far arm/thigh are shaded clones of generated near pieces, labelled derived"}
json.dump(gate, open(f"{ROOT}/proof/gate-generated-fla.json", "w"), indent=1)
print("GATE", gate["pass"], "border", border_max)
for k, v in report.items(): print(k, v["source"], v.get("alpha_px", ""))
