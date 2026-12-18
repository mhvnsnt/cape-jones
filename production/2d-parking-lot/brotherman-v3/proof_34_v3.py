#!/usr/bin/env python3
"""Proof sheet for the 3/4 kit: concept | rest pose rebuilt from the pieces |
pose tests (head turn, near-arm swing, far arm lowered, fist up).
Writes proof/rj3-34-kit.jpg and prints the rest-pose numbers the gate uses."""
import os, json, numpy as np
from PIL import Image, ImageDraw
from rig_v3 import Rig
HERE = os.path.dirname(os.path.abspath(__file__))
R = Rig(os.path.join(HERE, "view34", "rig_34.json"))
W, H = R.spec["canvas"]
WAIST = R.spec["joints"]["waist"]
BOX = (200, 20, 1230, 1270)

POSES = [
    ("rest (concept pose)", {}),
    ("head turn + tilt", {"Head": -9}),
    ("near arm swing fwd", {"UpperArmNear": -28, "ForearmNear": -35, "HandNear": -10}),
    ("far arm lowered", {"UpperArmFar": 25, "ForearmFar": 45, "HandFar": 10}),
    ("fist up, head back", {"UpperArmNear": -15, "ForearmNear": -95, "HandNear": -5, "Head": 6}),
]

def render(pose):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return R.draw(c, pose, at=WAIST)

def on_bg(im):
    bg = Image.new("RGBA", im.size, (30, 26, 44, 255))
    bg.alpha_composite(im)
    return bg.convert("RGB")

def rest_numbers():
    src = np.array(Image.open(os.path.join(HERE, "view34", R.spec["source"])).convert("RGB")).astype(np.float32)
    m = np.array(Image.open(os.path.join(HERE, "work", "v4bald_matte_isnet.png")).convert("L")) > 127
    r = np.array(render({})).astype(np.float32)
    a = r[..., 3] > 127
    both = a & m
    diff = np.abs(r[..., :3] - src)[both].mean() / 255.0
    cover = (a & m).sum() / max(m[:, :1200].sum(), 1)
    return diff, cover

if __name__ == "__main__":
    src = Image.open(os.path.join(HERE, "view34", R.spec["source"])).convert("RGB")
    tiles = [("his concept", src.crop(BOX))]
    for name, p in POSES:
        tiles.append((name, on_bg(render(p)).crop(BOX)))
    tw = 360; th = int(tw * (BOX[3]-BOX[1]) / (BOX[2]-BOX[0]))
    sheet = Image.new("RGB", (tw * 3, (th + 34) * 2), (14, 12, 20))
    d = ImageDraw.Draw(sheet)
    for i, (name, t) in enumerate(tiles):
        x, y = (i % 3) * tw, (i // 3) * (th + 34)
        sheet.paste(t.resize((tw, th), Image.LANCZOS), (x, y + 34))
        d.text((x + 8, y + 10), name, fill=(235, 235, 235))
    os.makedirs(os.path.join(HERE, "proof"), exist_ok=True)
    sheet.save(os.path.join(HERE, "proof", "rj3-34-kit.jpg"), quality=90)
    diff, cover = rest_numbers()
    print(json.dumps({"rest_diff": round(float(diff), 4), "rest_cover": round(float(cover), 4)}))
