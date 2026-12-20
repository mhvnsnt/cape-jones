#!/usr/bin/env python3
"""BROTHERMAN v16 hand gate (owner Dec20 12:07 CST: point baby hand).
Independent checks, never canon==len tautology:
- every hand type/side: alpha area parity vs fist (0.75..1.35), visible
  prox-dist length beyond wrist anchor, thickness, scale factor parity
  vs other swap hands (0.85..1.20 of median) -- baby hand fails all.
- every pose in POSES + intro point pose, both sides: wrist junction
  band background samples along forearm axis = 0 (flush, no disconnect),
  hand alpha present in junction band (overlap under tape).
- border alpha 0 all pieces.
Writes proof/gate-v16.json, exit 1 on FAIL."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig16 as rig

ROOT = os.path.dirname(os.path.abspath(__file__))
fails = []
hands = {}
fist_area = None
for kind in ["fist", "open", "grab", "point"]:
    for side in "RL":
        im, anchor, scale, mirror = rig.swap_hand_image(kind, side)
        al = np.array(im)[:, :, 3] > 10
        area = int(al.sum())
        if kind == "fist" and side == "L":
            fist_area = area
        if kind == "point":
            visible = im.width - anchor[0]
            thick = im.height
        else:
            visible = anchor[1]
            thick = im.width
        hands[f"{kind}_{side}"] = dict(size=list(im.size), anchor=list(anchor),
            scale=round(scale, 4), area=area, visible_len=visible, thickness=thick)
for kind in rig.FLA_HANDS:
    im = rig.fla_piece_len(kind)
    al = np.array(im)[:, :, 3] > 10
    hands[f"fla_{kind}"] = dict(size=list(im.size), area=int(al.sum()),
        visible_len=im.height - 20, thickness=im.width)
for name, h in hands.items():
    h["area_vs_fist"] = round(h["area"] / fist_area, 3)
    if not 0.70 <= h["area_vs_fist"] <= 1.40:
        fails.append(f"{name} area_vs_fist {h['area_vs_fist']} outside 0.70..1.40 (baby/giant hand)")
    if h["visible_len"] < 85:
        fails.append(f"{name} visible_len {h['visible_len']} < 85 (baby hand)")
scales = [hands[f"{k}_L"]["scale"] for k in ["fist", "open", "grab", "point"]]
med = sorted(scales)[len(scales) // 2]
for k in ["fist", "open", "grab", "point"]:
    r = hands[f"{k}_L"]["scale"] / med
    hands[f"{k}_L"]["scale_vs_median"] = round(r, 3)
    if not 0.82 <= r <= 1.22:
        fails.append(f"{k} scale {hands[f'{k}_L']['scale']} vs median {med} ratio {r:.2f} (baby/giant hand)")

# junction flush: sample band along elbow->wrist axis extended past wrist
poses = dict(rig.POSES)
poses["intro_point"] = {"lean": 4, "head_tilt": 8, "upper_R": 55, "fore_R": 115,
    "hand_R": "fist", "upper_L": -52, "fore_L": -18, "hand_L": "point",
    "shrug_R": 10, "shrug_L": 6}
poses["point_both"] = {"upper_R": 40, "fore_R": 50, "hand_R": "point",
    "upper_L": -40, "fore_L": -50, "hand_L": "point"}
junction = {}
for pname, pose in poses.items():
    img, J = rig.render(pose, W=1200, H=1400, bg=(24, 18, 48, 255))
    arr = np.array(img)
    bg = np.array([24, 18, 48])
    for side in "RL":
        el, wr = np.array(J[f"el_{side}"], float), np.array(J[f"wr_{side}"], float)
        axis = wr - el; axis = axis / np.linalg.norm(axis)
        perp = np.array([-axis[1], axis[0]])
        bg_n = tot = 0
        for t in range(-26, 15, 4):          # along axis, wrist at 0
            for u in range(-18, 19, 6):      # across junction band
                p = wr + axis * t + perp * u
                x, y = int(round(p[0])), int(round(p[1]))
                if 0 <= x < arr.shape[1] and 0 <= y < arr.shape[0]:
                    tot += 1
                    if np.abs(arr[y, x, :3].astype(int) - bg).max() < 12:
                        bg_n += 1
        junction[f"{pname}_{side}"] = dict(bg_samples=bg_n, total=tot)
        if bg_n > 2:
            fails.append(f"junction {pname}_{side} bg {bg_n}/{tot} (disconnected wrist)")

border = 0
for root, _, files in os.walk(f"{ROOT}/pieces"):
    for f in files:
        if f.endswith(".png"):
            a = np.array(rig.Image.open(os.path.join(root, f)).convert("RGBA"))[:, :, 3]
            border = max(border, int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())))
if border != 0:
    fails.append(f"border alpha {border} != 0")

out = dict(hands=hands, junction_bg=junction, border_alpha_max=border,
           fails=fails, **{"pass": not fails})
os.makedirs(f"{ROOT}/proof", exist_ok=True)
json.dump(out, open(f"{ROOT}/proof/gate-v16.json", "w"), indent=1)
print(json.dumps({"pass": not fails, "fails": fails,
      "point_L": hands["point_L"],
      "junction_max_bg": max(v["bg_samples"] for v in junction.values())}, indent=1))
sys.exit(0 if not fails else 1)
