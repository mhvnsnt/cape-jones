#!/usr/bin/env python3
"""Cape Jones movement test assets from locked T-pose v8 layout.
Canvas 550x750 (half of locked 1100x1500). 12 frames, bob+cape sway+arm raise.
Originals in ../../sliced untouched; transformed arms written to synfig/assets.
"""
import json, math, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SLICED = os.path.normpath(os.path.join(HERE, "..", "..", "sliced"))
LAYERS = [  # bottom->top, locked-default-tpose.json v8 (cx, top in 1100x1500)
    ("Cape_Back_Main.png", 550, 410, 0.95, "cape"),
    ("Leg_Front.png", 460, 705, 0.95, "body"),
    ("Leg_Back_GRAFTED.png", 640, 705, 0.95, "body"),
    ("Arm_Front.png", 300, 380, 0.95, "arm_left"),
    ("Arm_Front.png", 800, 380, 0.95, "arm_right"),
    ("Pelvis.png", 550, 680, 0.95, "body"),
    ("Cape_Collar.png", 550, 370, 0.95, "cape"),
    ("Torso_Chest.png", 550, 400, 0.95, "body"),
    ("Belt_Overlay.png", 550, 670, 0.95, "body"),
    ("Neck.png", 550, 360, 1.05, "head"),
    ("Head_Front.png", 550, 250, 0.95, "head"),
]
S = 0.5  # canvas scale

def load_piece(name, scale, kind):
    im = Image.open(os.path.join(SLICED, name)).convert("RGBA")
    im = im.resize((int(im.size[0]*scale), int(im.size[1]*scale)), Image.LANCZOS)
    if kind == "arm_left":
        im = im.transpose(Image.FLIP_TOP_BOTTOM).rotate(90, expand=True).transpose(Image.FLIP_TOP_BOTTOM)
    elif kind == "arm_right":
        im = im.rotate(90, expand=True).transpose(Image.FLIP_TOP_BOTTOM)
    return im.resize((max(1,int(im.size[0]*S)), max(1,int(im.size[1]*S))), Image.LANCZOS)

def offsets(frame, n=12):
    t = frame / n * 2 * math.pi
    bob = -7 * math.sin(t)          # whole body, px at half scale
    return {
        "body": (0, bob),
        "cape": (5 * math.sin(t - 0.7), bob * 0.7),
        "head": (2 * math.sin(t), bob - 3 * math.sin(t)),
        "arm_left": (0, bob + 4 * math.sin(t)),
        "arm_right": (3 * math.sin(t), bob - 14 * (0.5 - 0.5 * math.cos(t))),  # raise
    }

def placements():
    out = []
    for name, cx, top, scale, kind in LAYERS:
        im = load_piece(name, scale, kind)
        x = cx * S - im.size[0] / 2
        y = top * S
        out.append(dict(name=name, kind=kind, im=im, x=x, y=y, w=im.size[0], h=im.size[1]))
    return out

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "synfig", "assets"), exist_ok=True)
    pls = placements()
    # transformed arms for Synfig/Pencil import (other pieces imported from sliced/)
    for p in pls:
        if p["kind"] in ("arm_left", "arm_right"):
            p["im"].save(os.path.join(HERE, "synfig", "assets", p["kind"] + ".png"))
    meta = [{k: p[k] for k in ("name", "kind", "x", "y", "w", "h")} for p in pls]
    json.dump(meta, open(os.path.join(HERE, "placements.json"), "w"), indent=1)
    for f in range(12):
        canvas = Image.new("RGBA", (550, 750), (128, 128, 128, 255))
        off = offsets(f)
        for p in pls:
            dx, dy = off[p["kind"]]
            canvas.alpha_composite(p["im"], (int(p["x"] + dx), int(p["y"] + dy)))
        canvas.convert("RGB").save(os.path.join(HERE, "frames", f"cape_{f:02d}.png"))
    print("frames 12, placements", len(pls))
    for p in pls: print(p["kind"], p["name"], round(p["x"],1), round(p["y"],1), p["w"], p["h"])
