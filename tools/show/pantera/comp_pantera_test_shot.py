"""Pantera test shot 01: 3D Pantera in the 2D Purple Lot beside 2D Cape Jones.

The Gumball way: the 2D cast and the 2D background stay 2D (Cape Jones comes
only from his 2D rig, render_clean_rig_cut.figure(), layer order intact), and
Pantera is his real 3D rig, rendered in Blender with the lot's light and
composited in with an ink outline and a grade so he sits in the same picture.

Beat (8 s, 24 fps, 192 frames, no dialogue, no on-screen text):
  A  f1-96    Pantera in his default Classic attire does his intro and drops
              into his fighting stance. Cape Jones stands, idle.
  B1 f97-130  Hard cut, same framing: Pantera is suddenly in Leopard King,
              holds his stance and starts his win pose.
  B2 f131-160 Cut in on Cape Jones: smug look, then a slow pupil roll at the
              new outfit ("you look different" / "I changed clothes" gag,
              picture only).
  B3 f161-192 Back to the two-shot: Pantera finishes the win pose, Jones's
              half smile.

python comp_pantera_test_shot.py <renders_dir> <out_dir> [first last] [--grade purple|sodium]
  renders_dir holds shotA/ and shotB/ from render_pantera.py (on twos).

Grade (round 3): purple by default. The shot takes place after the click, so
the whole lot, Cape Jones AND Pantera go through the approved Purple Lot v4
colour key (production/2d-parking-lot/clean-rig-cut/color_key.py): keyed
plate + lamp bloom, key_figure() on both figures, the purple rim, then the
Level 5 finish. Pantera is rendered toon (cel bands + ink, neutral white
light) so the key tints him exactly the way it tints the 2D cast.
"--grade sodium" keeps the round 2 look (orange lot, PBR-lit Pantera).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "production", "2d-parking-lot", "clean-rig-cut"))
import render_clean_rig_cut as cj  # noqa: E402  (2D Cape Jones rig of record)
import color_key as CK             # noqa: E402  (approved Purple Lot v4 colour key)

GRADE = sys.argv[sys.argv.index("--grade") + 1] if "--grade" in sys.argv else "purple"
POST_CLICK = 300                   # colour-key frame offset: lamp on and humming

W, H = cj.W, cj.H
NF = 192
CAM = (1185, 700, 1.55)            # two-shot on the 2048x1152 plate
CAM_JONES = (1000, 640, 3.4)        # reaction close-up on Jones (Pantera off frame)


def cam_for(f):
    """B2 (f131-160) cuts in on Jones for the smug look and the pupil roll."""
    return CAM_JONES if 131 <= f <= 160 else CAM
P_FEET = (1455, 898)               # Pantera's ground point on the plate
P_PLATE_PX_PER_M = 210.0           # 1.75 m Pantera ~ 370 plate px standing (Jones 360)
SODIUM = cj.SODIUM


def pantera_frame(f):
    """(shot dir, file) for output frame f, Pantera on twos."""
    if f <= 96:
        if f <= 60:
            return "shotA", "intro_a_%04d.png" % (f - ((f - 1) % 2))
        g = ((f - 61) % 24) + 1
        return "shotA", "neutral_%04d.png" % (g - ((g - 1) % 2))
    g = f - 96
    if g <= 24:
        return "shotB", "neutral_%04d.png" % (g - ((g - 1) % 2))
    g -= 24
    g = min(g, 59)
    return "shotB", "win_a_%04d.png" % (g - ((g - 1) % 2))


def jones_pose(f):
    p = cj.pose_at(1 + (f - 1) % 60)       # his idle: breath + soft knees, remote down
    p["remote"] = False
    if f >= 97:
        g = f - 96
        p["eyes"] = "smug" if g < 40 else "pupil"
        p["pupil_roll"] = cj.track([(40, 0.0), (64, 1.0)], g)
        p["head_x"] = cj.track([(1, 0), (10, 5), (96, 5)], g)   # leans toward Pantera
        if g >= 70:
            p["mouth"] = "halfsmile"
    return p


def ink_outline(img, px=2, color=(18, 8, 14)):
    """2D-style contour so the 3D figure reads in the drawn world."""
    a = img.getchannel("A")
    solid = a.point(lambda v: 255 if v > 140 else 0)
    grown = solid.filter(ImageFilter.MaxFilter(px * 2 + 1))
    line = Image.new("RGBA", img.size, color + (0,))
    line.putalpha(grown)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(line)
    out.alpha_composite(img)
    return out


def grade(img):
    """Pull the render into the plate's night: lift blacks to the lot's blue,
    keep the sodium warmth, a touch of desaturation."""
    arr = np.asarray(img, np.float32)
    rgb = arr[..., :3] / 255.0
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    rgb = rgb * 0.88 + lum[..., None] * 0.12
    night = np.array([0.035, 0.04, 0.08], np.float32)
    rgb = night + np.clip(rgb * 1.18, 0, 1) * (1 - night)
    arr[..., :3] = np.clip(rgb * 255, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


_anchor = {}


def place_pantera(out, renders, f, x0, y0, k):
    sd, name = pantera_frame(f)
    path = os.path.join(renders, sd, name)
    if sd not in _anchor:
        _anchor[sd] = json.load(open(os.path.join(renders, sd, "anchor.json")))
    an = _anchor[sd]
    im = Image.open(path).convert("RGBA")
    s = P_PLATE_PX_PER_M / an["px_per_m"] * k
    im = im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)
    if GRADE == "purple":
        im = cj.rim(CK.key_figure(im, POST_CLICK + f), cj.PURPLE, 1.0, side=-1)
        im = ink_outline(im, px=2)
    else:
        im = ink_outline(grade(im), px=2)
    ox, oy = an["origin_px"][0] * s, an["origin_px"][1] * s
    fx, fy = (P_FEET[0] - x0) * k, (P_FEET[1] - y0) * k
    # 2D contact shadow under his stance, as the 2D cast gets
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((fx - 120 * k, fy - 16 * k, fx + 120 * k, fy + 16 * k), fill=(0, 0, 0, 130))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(2, 9 * k))))
    out.alpha_composite(im, (round(fx - ox), round(fy - oy)))


def render(f, renders):
    cam = cam_for(f)
    x0, y0, w, h = cj.cam_rect(cam)
    k = W / w
    full = CK.plate_for(cj.plate(0.0), POST_CLICK + f) if GRADE == "purple" else cj.plate(0.0)
    out = full.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((W, H), Image.LANCZOS)
    out = out.convert("RGBA")
    # Jones: contact shadow + 2D rig, exactly as the approved Purple Lot cut
    fx, fy = (cj.FEET[0] - x0) * k, (cj.FEET[1] - y0) * k
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((fx - 95 * k, fy - 14 * k, fx + 95 * k, fy + 14 * k), fill=(0, 0, 0, 120))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(2, 8 * k))))
    fig = cj.figure(jones_pose(f - ((f - 1) % 2)))
    if GRADE == "purple":
        fig = cj.rim(CK.key_figure(fig, POST_CLICK + f), cj.PURPLE, 1.0, side=-1)
    else:
        fig = cj.rim(fig, SODIUM, 0.55, side=-1)
    # Pantera stands a step further back than Jones: draw him first
    if cam is CAM:
        place_pantera(out, renders, f, x0, y0, k)
    cj.place_fig(out, fig, k, x0, y0)
    if GRADE == "purple":
        return CK.finish(out.convert("RGB"), POST_CLICK + f)
    return out.convert("RGB")


def main():
    renders, outd = sys.argv[1], sys.argv[2]
    pos = [x for i, x in enumerate(sys.argv) if not x.startswith("--") and sys.argv[i - 1] != "--grade"]
    a = int(pos[3]) if len(pos) > 3 else 1
    b = int(pos[4]) if len(pos) > 4 else NF
    os.makedirs(outd, exist_ok=True)
    for f in range(a, b + 1):
        render(f, renders).save(os.path.join(outd, "f%04d.png" % f))
        if f % 24 == 0:
            print("frame", f, flush=True)


if __name__ == "__main__":
    main()
