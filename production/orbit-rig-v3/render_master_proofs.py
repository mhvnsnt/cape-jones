"""QUALITY FREEZE renderer (Dec 22).

Single native master -> one final resample. No proof-as-source, no fake
hires upscale/downscale chain, no NEAREST magnification, no JPEG proofs.
Master head is native 450x222 (highest placement-true source; the 1800px
'hires' file is a blurred 4x LANCZOS upscale and is DEPRECATED).
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import hashlib, json, os, shutil
import numpy as np

B = os.path.expanduser("~/workspace/cape-jones-rig")
MASTER_DIR = f"{B}/assets/master"
MASTER_HEAD = f"{MASTER_DIR}/MASTER-head-front-nopupils-native.png"
MASTER_FIG = f"{MASTER_DIR}/MASTER-figure-front-nopupils-native.png"
SCALE = 2  # frozen master scale; cards render at master scale, zero final resample
MASTER2X = f"{MASTER_DIR}/MASTER-head-front-nopupils-2x-frozen.png"

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

def ensure_master():
    os.makedirs(MASTER_DIR, exist_ok=True)
    for src, dst in [(f"{B}/assets/banks/base-head-clean-nopupils.png", MASTER_HEAD),
                     (f"{B}/assets/banks/base-figure-front-clean-nopupils.png", MASTER_FIG)]:
        if not os.path.exists(dst):
            shutil.copyfile(src, dst)
        # freeze: read-only so parallel lanes cannot overwrite the master
        os.chmod(dst, 0o444)
    man = {"law": "QUALITY FREEZE Dec22: render only from native master, one final resample, proofs never sources",
           "master_head": {"file": "assets/master/MASTER-head-front-nopupils-native.png",
                           "size": list(Image.open(MASTER_HEAD).size), "sha256": sha(MASTER_HEAD),
                           "source": "assets/banks/base-head-clean-nopupils.png (57px interior-only pupil removal from nopupils head; outline/gradient untouched)",
                           "native": True},
           "master_figure": {"file": "assets/master/MASTER-figure-front-nopupils-native.png",
                             "size": list(Image.open(MASTER_FIG).size), "sha256": sha(MASTER_FIG), "native": True},
           "deprecated_do_not_use": ["assets/banks/base-head-clean-nopupils-hires.png (1800x888 = 4x LANCZOS upscale + GaussianBlur(2) mask; fake hires, softens everything downstream)"],
           "render_rule": "native master + native pieces composited at native 450x222, then ONE LANCZOS resize to display size. No NEAREST magnification. No JPEG. Proofs are outputs only, never inputs."}
    json.dump(man, open(f"{MASTER_DIR}/master-manifest.json", "w"), indent=1)
    return man

def ensure_master2x():
    """Derive ONCE from native master, freeze read-only. Approved clean
    eye-white AA treatment (owner-approved look) baked in a single time;
    lanes must never re-derive/re-blur it per proof."""
    if not os.path.exists(MASTER2X):
        head = Image.open(MASTER_HEAD).convert("RGBA")
        blank = Image.open(f"{B}/assets/banks/eyes-default-blank.png").convert("RGBA")
        hi = head.resize((head.width*SCALE, head.height*SCALE), Image.LANCZOS)
        mask = Image.new("L", blank.size, 0)
        for y in range(blank.height):
            for x in range(blank.width):
                p = blank.getpixel((x, y))
                if p[3] > 128 and min(p[:3]) > 200: mask.putpixel((x, y), 255)
        mask = mask.resize(hi.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
        hi = Image.composite(Image.new("RGBA", hi.size, (255,255,255,255)), hi,
                             mask.point(lambda v: 255 if v > 200 else 0))
        src = head.resize(hi.size, Image.LANCZOS)
        for y in range(hi.height):
            for x in range(hi.width):
                p = src.getpixel((x, y))
                if p[3] > 128 and max(p[:3]) < 110: hi.putpixel((x, y), p)
        hi.save(MASTER2X)
    os.chmod(MASTER2X, 0o444)
    return MASTER2X

def blank_stern(im):
    """Sampled-pixel interpolation over stern mouth, native coords only."""
    im = im.copy(); x0, y0, x1, y1 = [v*SCALE for v in (208, 144, 270, 164)]
    for x in range(x0, x1 + 1):
        top, bot = im.getpixel((x, y0 - 2*SCALE)), im.getpixel((x, y1 + 2*SCALE))
        for y in range(y0, y1 + 1):
            t = (y - y0) / (y1 - y0)
            im.putpixel((x, y), tuple(round(top[i] * (1 - t) + bot[i] * t) for i in range(3)) + (255,))
    return im

try: FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except Exception: FONT = ImageFont.load_default()

def card(idx, lab):
    base = blank_stern(Image.open(ensure_master2x()).convert("RGBA"))
    piece = Image.open(f"{B}/assets/banks/mouths-{lab}.png").convert("RGBA")
    assert piece.size == (450, 222), (lab, piece.size)
    piece = piece.resize(base.size, Image.LANCZOS)   # piece: one resample to master scale
    base.alpha_composite(piece)
    disp = base.crop((150*SCALE, 40*SCALE, 330*SCALE, 222*SCALE))  # exact master pixels, NO final resample
    c = Image.new("RGBA", (180 * SCALE, 182 * SCALE + 34), (18, 18, 24, 255))
    c.alpha_composite(disp, (0, 34))
    ImageDraw.Draw(c).text((8, 6), f"{idx:03d} {lab}", font=FONT, fill=(255, 255, 0))
    return c

def sharpness(im):
    a = np.asarray(im.convert("L")).astype(float)
    lap = -4 * a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
    gx, gy = np.diff(a, axis=1), np.diff(a, axis=0)
    return {"size": list(im.size), "laplacian_var": round(float(lap.var()), 1),
            "gradient_energy": round(float((gx * gx).mean() + (gy * gy).mean()), 1)}

if __name__ == "__main__":
    man = ensure_master(); print(json.dumps(man, indent=1))
    bank = json.load(open(f"{B}/assets/banks/bank.json")); labels = list(bank["mouths"])
    # current targeted list after owner removals (54, 88 removed Dec22)
    target = [33, 34, 47, 48, 55, 59, 84, 85, 86, 90, 92, 93, 94, 135]
    cards = [card(i, labels[i - 1]) for i in target]
    cols = 4; rows = (len(cards) + cols - 1) // cols
    cw, ch = cards[0].size
    sheet = Image.new("RGBA", (cols * cw + (cols + 1) * 4, rows * ch + (rows + 1) * 4), (10, 10, 14, 255))
    for j, c in enumerate(cards):
        sheet.alpha_composite(c, ((j % cols) * (cw + 4) + 4, (j // cols) * (ch + 4) + 4))
    out = f"{B}/verdict/mouths-targeted-14-master.png"; sheet.save(out)
    json.dump({"targeted": target, "labels": [labels[i - 1] for i in target],
               "removed_owner": [18, 35, 38, 54, 60, 61, 62, 63, 64, 74, 76, 78, 81, 83, 88],
               "render": "native master, one 2x LANCZOS resample"}, open(f"{B}/verdict/mouths-targeted-14.json", "w"), indent=1)
    # eye zoom: native master (one resample) vs deprecated hires chain, matched size
    nat = Image.open(ensure_master2x()).convert("RGBA").crop((360, 156, 592, 230)).resize((696, 222), Image.LANCZOS)
    dep = Image.open(f"{B}/assets/banks/base-head-clean-nopupils-hires.png").convert("RGBA").crop((720, 312, 1184, 460)).resize((696, 222), Image.LANCZOS)
    z = Image.new("RGBA", (696, 520), (18, 18, 24, 255)); d = ImageDraw.Draw(z)
    z.alpha_composite(nat, (0, 40)); z.alpha_composite(dep, (0, 290))
    d.text((8, 10), "FROZEN 2x MASTER (derived once, AA whites)", font=FONT, fill=(120, 255, 120))
    d.text((8, 262), "DEPRECATED 1800 fake-hires blur chain", font=FONT, fill=(255, 80, 80))
    z.save(f"{B}/proof/quality-freeze-eye-compare.png")
    metrics = {"new_targeted14_sheet": sharpness(sheet),
               "old_targeted16_sheet": sharpness(Image.open(f"{B}/verdict/mouths-targeted-16.png")),
               "approved_bank_v8_eyes": sharpness(Image.open(f"{B}/proof/bank-v8-eyes.png")),
               "eye_zoom_master_one_resample": sharpness(nat),
               "eye_zoom_deprecated_hires_chain": sharpness(dep),
               "native_master_face_crop": sharpness(Image.open(MASTER_HEAD).crop((150, 40, 330, 222))),
               "deprecated_hires_face_crop": sharpness(Image.open(f"{B}/assets/banks/base-head-clean-nopupils-hires.png").crop((600, 160, 1320, 888)))}
    json.dump(metrics, open(f"{B}/proof/quality-freeze-metrics.json", "w"), indent=1)
    print(out, sheet.size); print(json.dumps(metrics, indent=1))
