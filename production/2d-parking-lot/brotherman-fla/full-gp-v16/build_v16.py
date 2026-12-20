#!/usr/bin/env python3
"""BROTHERMAN v16: point hand scale/wrist fix (owner Dec20 12:07 CST).
Renders poses + zoom point + proof video, runs gate_v16 checks inline
(junction from same renders)."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import rig16 as rig

INTRO = {"lean": 4, "head_tilt": 8, "upper_R": 55, "fore_R": 115,
         "hand_R": "fist", "upper_L": -52, "fore_L": -18, "hand_L": "point",
         "shrug_R": 10, "shrug_L": 6}
POINT_BOTH = {"upper_R": 40, "fore_R": 50, "hand_R": "point",
              "upper_L": -40, "fore_L": -50, "hand_L": "point"}
POSES = dict(rig.POSES); POSES["intro_point"] = INTRO; POSES["point_both"] = POINT_BOTH

def render_one(item):
    name, pose = item
    im, J = rig.render(pose, W=1200, H=1400, bg=(24, 18, 48, 255))
    p = f"/tmp/bm16-{name}.png"; im.convert("RGB").save(p)
    return name, p, {k: list(v) for k, v in J.items()}

def junction(im, J):
    arr = np.array(im); bg = np.array([24, 18, 48]); out = {}
    for side in "RL":
        el = np.array(J[f"el_{side}"], float); wr = np.array(J[f"wr_{side}"], float)
        axis = (wr - el) / np.linalg.norm(wr - el); perp = np.array([-axis[1], axis[0]])
        miss = tot = 0
        for t in range(-26, 15, 4):
            for u in range(-18, 19, 6):
                p = wr + axis * t + perp * u; x, y = int(round(p[0])), int(round(p[1]))
                if 0 <= x < arr.shape[1] and 0 <= y < arr.shape[0]:
                    tot += 1
                    if np.abs(arr[y, x, :3].astype(int) - bg).max() < 12: miss += 1
        out[side] = dict(bg_samples=miss, total=tot)
    return out

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/proof", exist_ok=True); os.makedirs(f"{ROOT}/renders", exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        results = dict((n, (p, J)) for n, p, J in ex.map(render_one, list(POSES.items())))
    print("rendered", len(results), flush=True)

    # --- gate: independent hand checks + junction from renders ---
    fails = []; hands = {}
    for kind in ["fist", "open", "grab", "point"]:
        for side in "RL":
            im, anchor, scale, mirror = rig.swap_hand_image(kind, side)
            al = np.array(im)[:, :, 3] > 10
            hands[f"{kind}_{side}"] = dict(size=list(im.size), anchor=list(anchor),
                scale=round(scale, 4), area=int(al.sum()),
                visible_len=(im.width - anchor[0]) if kind == "point" else anchor[1],
                thickness=im.height if kind == "point" else im.width)
    for kind in rig.FLA_HANDS:
        im = rig.fla_piece_len(kind); al = np.array(im)[:, :, 3] > 10
        hands[f"fla_{kind}"] = dict(size=list(im.size), area=int(al.sum()),
            visible_len=im.height - 20, thickness=im.width)
    fist_area = hands["fist_L"]["area"]
    for name, h in hands.items():
        h["area_vs_fist"] = round(h["area"] / fist_area, 3)
        if not 0.70 <= h["area_vs_fist"] <= 1.40:
            fails.append(f"{name} area_vs_fist {h['area_vs_fist']} baby/giant hand")
        if h["visible_len"] < 85:
            fails.append(f"{name} visible_len {h['visible_len']} baby hand")
    scales = sorted(hands[f"{k}_L"]["scale"] for k in ["fist", "open", "grab", "point"])
    med = scales[len(scales) // 2]
    for k in ["fist", "open", "grab", "point"]:
        r = hands[f"{k}_L"]["scale"] / med
        hands[f"{k}_L"]["scale_vs_median"] = round(r, 3)
        if not 0.82 <= r <= 1.22:
            fails.append(f"{k} scale ratio {r:.2f} baby/giant hand")
    junc = {}
    for name, (p, J) in results.items():
        im = Image.open(p)
        for side, v in junction(im, J).items():
            junc[f"{name}_{side}"] = v
            if v["bg_samples"] > 2:
                fails.append(f"junction {name}_{side} bg {v['bg_samples']} disconnected wrist")
    border = 0
    for root, _, files in os.walk(f"{ROOT}/pieces"):
        for f in files:
            if f.endswith(".png"):
                a = np.array(Image.open(os.path.join(root, f)).convert("RGBA"))[:, :, 3]
                border = max(border, int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())))
    if border != 0: fails.append(f"border alpha {border}")
    gate = dict(hands=hands, junction_bg=junc, border_alpha_max=border,
                fails=fails, **{"pass": not fails})
    json.dump(gate, open(f"{ROOT}/proof/gate-v16.json", "w"), indent=1)
    print("GATE", "PASS" if not fails else fails, flush=True)

    # --- poses sheet ---
    names = list(POSES)
    sheet = Image.new("RGB", (1920, 2100), (24, 18, 48))
    for i, n in enumerate(names):
        t = Image.open(results[n][0]).resize((480, 560))
        d = ImageDraw.Draw(t); d.text((8, 8), n, fill=(255, 255, 0))
        sheet.paste(t, ((i % 4) * 480, (i // 4) * 525))
    sheet.save(f"{ROOT}/proof/poses-v16.jpg", quality=90)

    # --- zoom point wrists + fist compare ---
    zooms = []
    for n, side in [("intro_point", "L"), ("intro_point", "R"), ("grab_point", "L"),
                    ("point_both", "R"), ("point_both", "L"), ("flex", "L")]:
        p, J = results[n]; im = Image.open(p); wr = J[f"wr_{side}"]
        box = (max(0, int(wr[0] - 280)), max(0, int(wr[1] - 280)),
               min(im.width, int(wr[0] + 280)), min(im.height, int(wr[1] + 280)))
        z = im.crop(box).resize((560, 560)); d = ImageDraw.Draw(z)
        d.text((8, 8), f"{n} wrist_{side}", fill=(255, 255, 0)); zooms.append(z)
    zsheet = Image.new("RGB", (1680, 1120), (24, 18, 48))
    for i, z in enumerate(zooms): zsheet.paste(z, ((i % 3) * 560, (i // 3) * 560))
    zsheet.save(f"{ROOT}/proof/zoom-point-v16.jpg", quality=92)

    # --- proof video: pose sequence held, full res pipeline ---
    seq = ["idle", "intro_point", "grab_point", "point_both", "flex",
           "laugh_open", "shrug_tilt", "walk_right", "walk_left", "intro_point"]
    os.makedirs("/tmp/bm16vid", exist_ok=True)
    for i, n in enumerate(seq):
        im = Image.open(results[n][0]).resize((960, 1120))
        d = ImageDraw.Draw(im); d.text((16, 16), n, fill=(255, 255, 0))
        im.save(f"/tmp/bm16vid/f{i:03d}.png")
    subprocess.run(["ffmpeg", "-y", "-framerate", "1", "-i", "/tmp/bm16vid/f%03d.png",
                    "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", "-r", "24",
                    f"{ROOT}/renders/brotherman-full-gp-rig-v16-proof.mp4"],
                   check=True, capture_output=True)
    print("video done", flush=True)
