#!/usr/bin/env python3
"""BROTHERMAN Rig Jones 3 round-4 proof: assembled character performing
flex -> laugh (open hands) -> grab (claw hands) -> flex, 6.5 s silent, 24 fps.

Uses only Rig Jones 3 pieces and the round-4 swaps (make_flex_swaps_v3.py):
flex upper-arm/forearm swaps in the double-bicep pose, HandL/R_open for the
laugh, HandL/R_grab for the grab. Swap changes crossfade over 8 frames while
the arms are moving, the way a swap drawing is covered in cutout animation.
Outputs renders/brotherman-golden-v2-flex-laugh-grab.mp4 and
proof/golden-v2-flex-laugh-grab-sheet.jpg.
"""
import os, sys, math, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rig_v3 import Rig, aim, seg_angle, CHAINS
import face_v3 as F

FPS, N = 24, 156
CW, CH, SC = 900, 1124, 0.50
rig = Rig()
J = rig.spec["joints"]
REST = {p: seg_angle(J[a], J[b]) for ch in CHAINS.values() for p, a, b in ch}
FLEX = {"UpperArmL": -82, "ForearmL": 165, "UpperArmR": 82, "ForearmR": -165}
LAUGH = {"UpperArmL": -48, "ForearmL": 210, "UpperArmR": 48, "ForearmR": -210}  # 210 = -150, kept continuous from flex
GRAB = {"UpperArmL": -58, "ForearmL": 228, "UpperArmR": 58, "ForearmR": -228}
OUT = {"UpperArmL": -68, "ForearmL": -55, "UpperArmR": 68, "ForearmR": 55}
FLEX_SW = {p: p + "_flex" for p in FLEX}
OPEN_SW = {"HandL": "HandL_open", "HandR": "HandR_open"}
GRAB_SW = {"HandL": "HandL_grab", "HandR": "HandR_grab"}

# (frame, limb targets, base pose, swap set, mouth, lids)
KEYS = [
    (0,   {},    {},                          {},      "rest",  "open"),
    (14,  {},    {},                          {},      "rest",  "open"),
    (30,  OUT,   {"Torso": -1, "Head": -2},   {},      "smile", "open"),
    (46,  FLEX,  {"Torso": -2, "Head": -3},   FLEX_SW, "smile", "open"),
    (68,  FLEX,  {"Torso": 1, "Head": 3},     FLEX_SW, "smile", "open"),
    (92,  LAUGH, {"Torso": -3, "Head": -7},   OPEN_SW, "A",     "closed"),
    (104, LAUGH, {"Torso": -2, "Head": -5},   OPEN_SW, "A",     "closed"),
    (122, GRAB,  {"Torso": 4, "Head": 5},     GRAB_SW, "O",     "open"),
    (132, GRAB,  {"Torso": 4, "Head": 4},     GRAB_SW, "smile", "open"),
    (146, FLEX,  {"Torso": -2, "Head": -3},   FLEX_SW, "smile", "open"),
    (156, FLEX,  {"Torso": -1, "Head": -1},   FLEX_SW, "smile", "open"),
]
_head_off = tuple(rig.spec["pieces"]["Head"]["offset"])
_faces = {}


def face(mouth, lids):
    if (mouth, lids) not in _faces:
        _faces[(mouth, lids)] = F.apply(rig.img["Head"], _head_off, mouth, lids)
    return _faces[(mouth, lids)]


def ease(t):
    return t * t * (3 - 2 * t)


def background():
    bg = Image.new("RGB", (CW, CH))
    px = np.zeros((CH, CW, 3), np.float32)
    top, mid, bot = np.array([16, 18, 44]), np.array([38, 30, 66]), np.array([24, 22, 40])
    for y in range(CH):
        t = y / CH
        px[y, :] = top * (1 - t) + mid * t if t < 0.72 else mid * (1 - (t - 0.72) / 0.28) + bot * ((t - 0.72) / 0.28)
    bg = Image.fromarray(px.astype(np.uint8))
    d = ImageDraw.Draw(bg, "RGBA")
    d.ellipse([-220, CH - 210, CW + 220, CH + 130], fill=(30, 28, 52, 255))       # lot
    d.ellipse([CW * 0.16, CH - 128, CW * 0.84, CH - 58], fill=(10, 10, 22, 160))  # contact shadow
    for x in (90, CW - 90):                                                        # lamp glow
        glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([x - 130, 30, x + 130, 290], fill=(255, 176, 92, 70))
        bg.paste(Image.alpha_composite(bg.convert("RGBA"),
                                       glow.filter(ImageFilter.GaussianBlur(48))).convert("RGB"), (0, 0))
        d = ImageDraw.Draw(bg, "RGBA")
        d.ellipse([x - 9, 138, x + 9, 156], fill=(255, 205, 140, 255))
    return bg.convert("RGBA")


BG = background()


def frame_at(f):
    for (f0, t0, b0, s0, m0, l0), (f1, t1, b1, s1, m1, l1) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            u = ease((f - f0) / max(1, f1 - f0))
            tg = {p: t0.get(p, REST[p]) + (t1.get(p, REST[p]) - t0.get(p, REST[p])) * u for p in REST}
            base = {k: b0.get(k, 0) + (b1.get(k, 0) - b0.get(k, 0)) * u
                    for k in set(b0) | set(b1)}
            # life: flex pump, laugh shake, grab claw wiggle
            if 46 <= f <= 68:
                pump = math.sin((f - 46) / 22 * math.pi * 4) * 3
                tg["ForearmL"] += pump; tg["ForearmR"] -= pump
            if 92 <= f <= 104:
                base["Head"] = base.get("Head", 0) + math.sin(f * 2.4) * 1.6
                base["Torso"] = base.get("Torso", 0) + math.sin(f * 2.4) * 0.8
            if 122 <= f <= 132:
                wig = math.sin((f - 122) / 10 * math.pi * 3) * 4
                tg["ForearmL"] += wig; tg["ForearmR"] -= wig
            pose = aim(rig, tg, base)
            mouth, lids = (m1, l1) if u > 0.55 else (m0, l0)
            if f in (8, 9, 152):
                lids = "closed"
            bob = -6 * math.sin(min(1, max(0, (f - 14) / 32)) * math.pi) if 14 <= f <= 46 else 0
            scale = SC * (1.035 if 112 <= f <= 132 else 1.0)
            # swap crossfade centred on the move's midpoint
            def render(swaps):
                c = BG.copy()
                rig.draw(c, pose, at=(CW / 2, 560 + bob), scale=scale,
                         swaps={**swaps, "Head": face(mouth, lids)})
                return c
            if s0 is s1 or s0 == s1:
                return render(s1)
            k = min(1, max(0, (u - 0.44) / 0.18))
            a, b = render(s0), render(s1)
            return Image.blend(a, b, ease(k))
    return BG.copy()


def main():
    out_dir = os.path.join(HERE, "renders"); os.makedirs(out_dir, exist_ok=True)
    proof_dir = os.path.join(HERE, "proof"); os.makedirs(proof_dir, exist_ok=True)
    tmp = os.path.join(HERE, "work", "flex_proof_frames")
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    sheet_frames = [(8, "rest (accepted rig)"), (57, "FLEX swaps"), (98, "LAUGH open hands"),
                    (127, "GRAB claw hands")]
    sheet = Image.new("RGB", (CW * 2, 640), (18, 18, 34))
    d = ImageDraw.Draw(sheet)
    for f in range(N):
        im = frame_at(f)
        im.convert("RGB").save(os.path.join(tmp, "f%04d.png" % f))
        for i, (sf, label) in enumerate(sheet_frames):
            if f == sf:
                thumb = im.convert("RGB"); thumb.thumbnail((440, 600))
                sheet.paste(thumb, (i * 450 + 5, 34)); d.text((i * 450 + 12, 10), label, fill=(255, 255, 255))
    sheet.save(os.path.join(proof_dir, "golden-v2-flex-laugh-grab-sheet.jpg"), quality=88)
    mp4 = os.path.join(out_dir, "brotherman-golden-v2-flex-laugh-grab.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(tmp, "f%04d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "18", mp4], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("wrote", mp4, "and proof sheet")


if __name__ == "__main__":
    main()
