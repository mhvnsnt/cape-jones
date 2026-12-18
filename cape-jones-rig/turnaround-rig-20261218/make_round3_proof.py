#!/usr/bin/env python3
"""Round 3 proof for the turnaround rig (proof sheets may carry labels).

- head-turn-round1-vs-fixed.png/.mp4: the approved round 1 head turn
  (approved/round1-head-turn/), set A now, set B now, same frames.
- proportion-audit.png: front vs back of each set with the shoulder line,
  arm span, stance and skull width marked.
- centre-line-audit-<set>.png: every body angle with the neck axis drawn.

Usage: python3 make_round3_proof.py <out_dir>
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

import turnaround_rig as T

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "approved", "round1-head-turn")
BOX = (250, 0, 850, int(T.NECK + 120))
BG = (64, 62, 72, 255)


def flat(im):
    bg = Image.new("RGBA", im.size, BG)
    bg.alpha_composite(im)
    return bg.convert("RGB")


def head_frame(rig_set, h):
    T.use_set(rig_set)
    return flat(T.render(0, h, eyes="pupils").crop(BOX))


def head_turn(out):
    angles = list(range(-100, 101, 5))
    frames = os.path.join(out, "_ht")
    os.makedirs(frames, exist_ok=True)
    W, H = BOX[2] - BOX[0], BOX[3] - BOX[1]
    for i, h in enumerate(angles + angles[::-1]):
        ref = flat(Image.open(os.path.join(REF, "head_%+04d.png" % h)).convert("RGBA"))
        tiles = [ref, head_frame("A", h), head_frame("B", h)]
        c = Image.new("RGB", (W * 3, H + 40), (40, 40, 46))
        d = ImageDraw.Draw(c)
        for k, (t, lab) in enumerate(zip(tiles, ("round 1 (approved)", "set A now", "set B now"))):
            c.paste(t, (k * W, 0))
            d.text((k * W + 10, H + 12), "%s   head %+d" % (lab, h), fill=(235, 235, 235))
        c.save(os.path.join(frames, "f%04d.png" % i))
        if h in (-85, -45, 0, 45, 85) and i < len(angles):
            c.save(os.path.join(frames, "still_%+04d.png" % h))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i",
                    os.path.join(frames, "f%04d.png"), "-vf", "scale=1200:-2", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "20",
                    os.path.join(out, "head-turn-round1-vs-fixed.mp4")], check=True)
    rows = [Image.open(os.path.join(frames, "still_%+04d.png" % h)) for h in (-85, -45, 0, 45, 85)]
    sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
    sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(
        os.path.join(out, "head-turn-round1-vs-fixed.png"))
    for f in os.listdir(frames):
        os.remove(os.path.join(frames, f))
    os.rmdir(frames)


def proportion_audit(out):
    tiles = []
    for s in "AB":
        T.use_set(s)
        for slot in (0, 180):
            fig = T.render(slot, 0, eyes="pupils")
            im = flat(fig)
            d = ImageDraw.Draw(im)
            p = T.proportions(T.view(slot)["body"])
            hn = "F" if slot == 0 else "B"
            p["skull_w"] = T._skull_w(hn) * T.head_scale(hn)
            sh = p["shoulder"]
            d.line((0, sh, T.CW, sh), fill=(255, 210, 60), width=3)
            d.line((T.AXIS, 0, T.AXIS, T.CH), fill=(90, 220, 255), width=2)
            d.line((0, T.FEET, T.CW, T.FEET), fill=(120, 255, 120), width=2)
            info = {}
            T.render(slot, 0, info=info)
            l, t, w, h = info["head_box"]
            d.rectangle((l, t, l + w, t + h), outline=(255, 120, 200), width=2)
            y = 1360
            d.text((170, y), "set %s  body %d" % (s, slot), fill=(255, 255, 255))
            for k, v in p.items():
                y += 16
                d.text((170, y), "%s: %s" % (k, v if not isinstance(v, float) else round(v, 1)),
                       fill=(230, 230, 230))
            tiles.append(im.crop((150, 80, 950, 1500)).resize((400, 710), Image.LANCZOS))
    sheet = Image.new("RGB", (400 * 4, 710), (40, 40, 46))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * 400, 0))
    sheet.save(os.path.join(out, "proportion-audit.png"))


def centre_audit(out):
    for s in "AB":
        T.use_set(s)
        order = [0, 45, 90, 135, 180, -135, -90, -45]
        sheet = Image.new("RGB", (300 * 8, 470), (40, 40, 46))
        d0 = ImageDraw.Draw(sheet)
        for i, a in enumerate(order):
            im = flat(T.render(a, 0, eyes="pupils"))
            d = ImageDraw.Draw(im)
            d.line((T.AXIS, 0, T.AXIS, T.CH), fill=(90, 220, 255), width=3)
            d.line((0, T.NECK, T.CW, T.NECK), fill=(255, 120, 200), width=2)
            d.line((0, T.FEET, T.CW, T.FEET), fill=(120, 255, 120), width=2)
            sheet.paste(im.crop((150, 40, 950, 1400)).resize((300, 450), Image.LANCZOS), (i * 300, 0))
            d0.text((i * 300 + 10, 454), "set %s body %+d" % (s, a), fill=(235, 235, 235))
        sheet.save(os.path.join(out, "centre-line-audit-%s.png" % s))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/r3proof"
    os.makedirs(out, exist_ok=True)
    head_turn(out)
    proportion_audit(out)
    centre_audit(out)
    T.use_set("A")
    print("wrote", out)
