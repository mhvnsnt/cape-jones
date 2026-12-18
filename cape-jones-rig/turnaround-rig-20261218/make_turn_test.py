#!/usr/bin/env python3
"""Turn test for the Cape Jones turnaround 2D rig: blink, eye scroll, head
turns on a still body, a full 360 body turn with the head leading, then a
settle on the 3/4 with a few drawn mouth shapes. 24 fps, drawn on twos. No captions in the picture.

Usage: python3 make_turn_test.py <out_dir> [A|B]
A = set A (round 1 pieces), B = set B (model-sheet pieces). Writes
<out_dir>/frames-<set>/, cape-jones-turn-test-<set>.mp4, angles-sheet-<set>.png,
eye-controls-sheet-<set>.png.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

import turnaround_rig as T

FPS = 24


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def track(keys, f):
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            return v0 + (v1 - v0) * ease((f - f0) / max(1, f1 - f0))
    return keys[-1][1]


def blink_at(f, starts):
    for s in starts:
        d = f - s
        if 0 <= d < 2:
            return 0.6
        if 2 <= d < 4:
            return 1.0
        if 4 <= d < 6:
            return 0.5
    return 0.0


NF = 336
# a short line of drawn mouth shapes on the 3/4 settle (round 4); the
# Blender lane plays the same run
MOUTH_RUN = [(300, "rest"), (312, "O"), (316, "E"), (320, "A"), (324, "halfsmile"),
             (328, "closed"), (330, "TH"), (332, "E"), (334, "rest")]


def mouth_at(f):
    cur = "rest"
    for s, m in MOUTH_RUN:
        if f >= s:
            cur = m
    return cur


def controls(f):
    body = track([(0, 0), (168, 0), (288, 360), (300, 405), (336, 405)], f)
    # head turns on the still body (C), then leads the body turn (D) by up to 25 deg
    head = track([(0, 0), (96, 0), (110, 85), (124, 85), (138, 0), (146, 0), (158, -85),
                  (166, -85), (172, 0)], f) if f < 172 else 0.0
    if 168 <= f < 300:
        head = 25 * ease((f - 168) / 12.0) * (1 - ease((f - 276) / 24.0))
    if f >= 300:
        head = track([(300, 0), (314, -40), (336, -40)], f)
    lx = track([(0, 0), (40, 0), (48, 1), (60, 1), (68, -1), (80, -1), (88, 0), (96, 0),
                (104, 1), (124, 1), (132, 0), (150, -1), (166, -1), (172, 0), (300, 0),
                (308, -1), (318, 0), (336, 0)], f)
    ly = track([(0, 0), (84, 0), (88, -1), (92, -1), (96, 0), (300, 0)], f)
    blink = blink_at(f, [20, 76, 136, 176, 322])
    return body, head, (lx, ly), blink


def main(out, rig_set="A"):
    T.use_set(rig_set)
    sfx = "-" + rig_set
    fr = os.path.join(out, "frames" + sfx)
    os.makedirs(fr, exist_ok=True)
    last = None
    for f in range(NF):
        if f % 2 == 0 or last is None:        # on twos
            body, head, look, blink = controls(f)
            m = mouth_at(f)
            fig = T.render(body, head, look=look, blink=blink, eyes="pupils",
                           mouth=None if m == "rest" else m)
            last = T.on_ground(fig).convert("RGB")
        last.save(os.path.join(fr, "f%04d.png" % f))
    mp4 = os.path.join(out, "cape-jones-turn-test%s.mp4" % sfx)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                    os.path.join(fr, "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", mp4], check=True)
    # proof sheets (debug labels allowed on proof sheets only)
    order = [0, 45, 90, 135, 180, -135, -90, -45]
    tiles = [T.on_ground(T.render(a), size=(420, 640), feet=(210, 612), h=560).convert("RGB") for a in order]
    sheet = Image.new("RGB", (420 * 4, 680 * 2), (40, 40, 46))
    d = ImageDraw.Draw(sheet)
    for i, (a, t) in enumerate(zip(order, tiles)):
        x, y = (i % 4) * 420, (i // 4) * 680
        sheet.paste(t, (x, y))
        d.text((x + 10, y + 648), "body %+d deg" % a, fill=(230, 230, 230))
    sheet.save(os.path.join(out, "angles-sheet%s.png" % sfx))
    heads = [("F", 0), ("Q", 45), ("S", 90), ("Q", -45)]
    looks = [dict(eyes="white"), dict(look=(0, 0)), dict(look=(1, 0)), dict(look=(-1, 0)),
             dict(look=(0, -1)), dict(blink=0.5), dict(blink=1.0)]
    cells = []
    for _, ang in heads:
        for kw in looks:
            fig = T.render(0, ang, **kw)
            info = {}
            T.render(0, ang, info=info, **kw)
            x, y, w, h = info["head_box"]
            cells.append(fig.crop((x - 20, y - 10, x + w + 20, y + h + 10)).resize((180, 220)))
    es = Image.new("RGB", (180 * len(looks), 220 * len(heads)), (70, 68, 78))
    for i, c in enumerate(cells):
        bg = Image.new("RGBA", c.size, (70, 68, 78, 255))
        bg.alpha_composite(c)
        es.paste(bg.convert("RGB"), ((i % len(looks)) * 180, (i // len(looks)) * 220))
    es.save(os.path.join(out, "eye-controls-sheet%s.png" % sfx))
    print("wrote", mp4)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/turntest",
         sys.argv[2] if len(sys.argv) > 2 else "A")
