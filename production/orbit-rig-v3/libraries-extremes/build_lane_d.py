#!/usr/bin/env python3
"""Lane D libraries/cast prep builder. Golden law: raw alpha, no square
crop/window, no crossfade, UNUSED blocklist enforced. New generated sheets
are CANDIDATES awaiting owner verdict -- never counted approved/drawn-locked.
Slicing = connected-component tight-alpha bbox (shaped alpha, rectangular
canvas only), never a square window cut from a turnaround.
— Muse Cape (complete rig lane D)"""
import hashlib, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "libraries-extremes")
PROOF = os.path.join(ROOT, "proof", "libraries")
os.makedirs(PROOF, exist_ok=True)
block = set(json.load(open(os.path.join(ROOT, "assets/UNUSED-BLOCKLIST.json")))["hashes"])

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

def key_magenta(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(int)
    # magenta dominance: R,B high, G low
    d = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]
    # hard key, original RGB untouched (smear multiples are drawn pink/white;
    # unmix/despill invented green -- rejected). Edge px keep drawn colour.
    alpha = np.where(d > 110, 0, 255).astype(np.uint8)
    out = np.dstack([np.asarray(im), alpha])
    return Image.fromarray(out, "RGBA")

def slice_sheet(raw, names, outdir):
    im = key_magenta(raw)
    mask = np.asarray(im)[..., 3] > 16
    lab, n = ndimage.label(mask)
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(xs) < 4000:  # specks / detached smear fragments merged by proximity below
            continue
        comps.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1, i, len(xs)))
    # assign each component to its 4x2 sheet cell by centroid (assignment only;
    # piece = tight alpha shape, never a square window cut)
    W,H=im.size; cells={}
    for x0,y0,x1,y1,i,area in comps:
        cx,cy=(x0+x1)//2,(y0+y1)//2
        key=(min(cy*2//H,1),min(cx*4//W,3))
        if key in cells:
            a=cells[key]; ids=a[4] if isinstance(a[4],list) else [a[4]]
            cells[key]=(min(a[0],x0),min(a[1],y0),max(a[2],x1),max(a[3],y1),ids+[i],a[5]+area)
        else: cells[key]=(x0,y0,x1,y1,i,area)
    comps=[cells[k] for k in sorted(cells)]
    comps.sort(key=lambda c: (c[1] // 400, c[0]))
    assert len(comps) == len(names), (raw, len(comps), comps)
    os.makedirs(outdir, exist_ok=True)
    arr = np.asarray(im).copy()
    entries = []
    for (x0, y0, x1, y1, ids, area), name in zip(comps, names):
        ids = ids if isinstance(ids, list) else [ids]
        keep = np.isin(lab, ids)
        piece = arr[y0:y1, x0:x1].copy()
        piece[..., 3] = np.where(keep[y0:y1, x0:x1], piece[..., 3], 0)
        pad = 8
        canvas = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
        canvas.paste(Image.fromarray(piece), (pad, pad))
        p = os.path.join(outdir, name + ".png"); canvas.save(p)
        h = sha(p); assert h not in block, name
        mag = int(((np.asarray(canvas)[..., 0].astype(int) > 180) &
                   (np.asarray(canvas)[..., 2].astype(int) > 180) &
                   (np.asarray(canvas)[..., 1].astype(int) < 90) &
                   (np.asarray(canvas)[..., 3] > 200)).sum())
        entries.append(dict(id=name, file=os.path.relpath(p, ROOT), size=list(canvas.size),
                            alpha_bbox=list(canvas.getbbox()), sha256=h,
                            magenta_residue_opaque_px=mag,
                            touches_sheet_edge=bool(x0 <= 2 or y0 <= 2 or
                                x1 >= im.width - 2 or y1 >= im.height - 2),
                            status="CANDIDATE-awaiting-owner-verdict"))
    return entries

EXTREMES = ["smear-speed-multiples", "impact-recoil", "squash-anticipation",
            "stretch-leap", "offmodel-scream", "offmodel-terror-take",
            "spin-tornado-smear", "impact-landing-held"]
HANDS = ["hand-front-face-reach", "hand-front-fist-camera", "hand-behind-head",
         "hand-front-torso-palm", "hand-behind-torso-peek", "hand-profile-reach",
         "hand-back3q-raised", "hand-topdown-reach"]
raw = sorted(os.listdir(os.path.join(LIB, "raw")))
ext_raw = [f for f in raw if f.startswith("media-generation-using-the-first-image-as")][0]
hand_raw = [f for f in raw if f.startswith("media-generation-using-the-first-image-for")][0]
bg_raw = [f for f in raw if f.startswith("media-generation-empty")][0]
ext = slice_sheet(os.path.join(LIB, "raw", ext_raw), EXTREMES, os.path.join(LIB, "extremes"))
hnd = slice_sheet(os.path.join(LIB, "raw", hand_raw), HANDS, os.path.join(LIB, "hand-depth"))

# --- live-action/photo bg comp: approved front raw alpha UNTOUCHED (native px,
# one placement, no resample of character beyond single comp scale), contact
# shadow + grain are comp-stage only, never baked into the piece.
bg = Image.open(os.path.join(LIB, "raw", bg_raw)).convert("RGB")
hero = Image.open(os.path.join(ROOT, "assets/directions/cape-jones-front.png")).convert("RGBA")
assert sha(os.path.join(ROOT, "assets/directions/cape-jones-front.png")) not in block
scale = 900 / hero.height
hero_c = hero.resize((round(hero.width * scale), 900), Image.LANCZOS)  # comp copy only
comp = bg.copy()
sh = Image.new("RGBA", comp.size, (0, 0, 0, 0))
ImageDraw.Draw(sh).ellipse([960 - 260, 1005, 960 + 260, 1060], fill=(0, 0, 0, 150))
comp.paste(Image.alpha_composite(comp.convert("RGBA"), sh.filter(ImageFilter.GaussianBlur(18))).convert("RGB"), (0, 0))
comp_rgba = comp.convert("RGBA")
comp_rgba.alpha_composite(hero_c, (960 - hero_c.width // 2, 1080 - 900 - 35))
comp_path = os.path.join(PROOF, "verdict-liveaction-photo-comp.png")
comp_rgba.convert("RGB").save(comp_path)

# --- verdict sheets: individual, checker = clean alpha shapes visible
def verdict(entries, title, out):
    cell_w, cell_h, cols = 520, 560, 4
    rows = (len(entries) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h + 60), (30, 30, 36))
    d = ImageDraw.Draw(sheet); d.text((16, 18), title, fill=(255, 255, 255))
    for i, e in enumerate(entries):
        im = Image.open(os.path.join(ROOT, e["file"]))
        im.thumbnail((cell_w - 30, cell_h - 70))
        x, y = (i % cols) * cell_w + 15, 60 + (i // cols) * cell_h
        for cy in range(y, y + cell_h - 60, 24):
            for cx in range(x, x + cell_w - 30, 24):
                if ((cx // 24) + (cy // 24)) % 2:
                    d.rectangle([cx, cy, cx + 23, cy + 23], fill=(70, 70, 80))
        sheet.paste(im, (x + (cell_w - 30 - im.width) // 2, y), im)
        d.text((x, y + cell_h - 52), e["id"], fill=(255, 220, 120))
        d.text((x, y + cell_h - 34), "CANDIDATE - owner verdict owed", fill=(200, 200, 200))
    sheet.save(os.path.join(PROOF, out))

verdict(ext, "LANE D EXTREMES (smear/impact/off-model) - CANDIDATES", "verdict-extremes.png")
verdict(hnd, "LANE D HAND DEPTH ALL ANGLES - CANDIDATES", "verdict-hand-depth.png")

json.dump(dict(lane="D libraries/cast prep", status="CANDIDATE-awaiting-owner-verdict",
               extremes=ext, hand_depth=hnd,
               comp=dict(file="proof/libraries/verdict-liveaction-photo-comp.png",
                         hero_source="assets/directions/cape-jones-front.png (raw alpha untouched; comp copy scaled once)",
                         bg="generated live-action photo plate, libraries-extremes/raw/" + bg_raw,
                         comp_stage_only=["contact shadow", "placement"], baked_into_piece=[]),
               laws=["no square crop/window", "no crossfade", "raw alpha untouched",
                     "UNUSED blocklist checked", "candidates never counted approved"]),
          open(os.path.join(LIB, "manifest.json"), "w"), indent=1)
print("extremes", len(ext), "hands", len(hnd), "magenta_max",
      max(e["magenta_residue_opaque_px"] for e in ext + hnd),
      "edge_touch", [e["id"] for e in ext + hnd if e["touches_sheet_edge"]])
print("comp", comp_path)
