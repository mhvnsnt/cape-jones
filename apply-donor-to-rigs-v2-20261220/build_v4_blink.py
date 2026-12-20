#!/usr/bin/env python3
"""Motorcycle Version 1 (Cape Jones Applied Dance v1) — v4 blink fix.

Mars rejected v3: extra Eye_White pieces pasted at guessed (526/574,336)
over/near baked eyes = four eyes. v4 uses NO extra eye pieces.

Placement system (existing, approved perfect 2026-10-31, Robin-eyes refit):
exact eye interiors extracted from sliced/Head_Front.png (119x172) by
connected components of Cape's own white pixels in eye band y65:86:
  left  108px bbox x25-45 y72-80
  right 105px bbox x73-92 y72-80
Blink modifies ONLY pixels inside those exact masks (clip to mask, zero
overflow, same rule as refit). Open frames = v2 perfect head unchanged.
Half blink = top half of interior recoloured cowl purple; closed = whole
interior cowl purple, black outline untouched. Two eyes in every frame.
Dance/mouth/cape = v2 exactly (pose(), clean mouth, no cape stretch).
Donor adds timing/structure only; no donor art, no guessed offsets.
"""
from PIL import Image, ImageDraw
import os, sys, json, subprocess, hashlib
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.expanduser("~/workspace/cape-jones-rig/apply-donor-to-rigs-v2-20261220"))
import build_v2_v3 as b23
import build_applied_clip as v1

ROOT = os.path.expanduser("~/workspace/cape-jones-rig")
OUT = os.environ.get("V4_OUT", os.path.join(ROOT, "apply-donor-to-rigs-v2-20261220"))
COWL = (89, 37, 113, 255)  # sampled from Head_Front cowl beside eyes

# --- exact approved eye-interior masks (refit method, verbatim criteria) ---
head = Image.open(os.path.join(v1.BASE, "Head_Front.png")).convert("RGBA")
ha = np.array(head); hrgb = ha[:, :, :3].astype(int); hal = ha[:, :, 3]
white = (hal > 200) & (hrgb.min(axis=2) > 180)
band = np.zeros_like(white); band[65:86, :] = white[65:86, :]
lab, n = ndimage.label(band)
masks = {}
for i in range(1, n + 1):
    yy, xx = np.where(lab == i)
    if len(yy) >= 40:
        masks['left' if xx.mean() < 60 else 'right'] = (lab == i)
assert set(masks) == {'left', 'right'}, masks.keys()
for side, m in masks.items():
    yy, xx = np.where(m)
    print(side, int(m.sum()), "bbox x", int(xx.min()), int(xx.max()),
          "y", int(yy.min()), int(yy.max()))
    assert int(m.sum()) in (108, 105)

def blink_head(state):
    """state: 0 open (original), 1 half, 2 closed. Native-res head, scaled
    exactly as v1.load does (0.95). Only mask pixels change."""
    if state == 0:
        return v1.load(os.path.join(v1.BASE, "Head_Front.png"))
    a = ha.copy()
    for m in masks.values():
        yy, xx = np.where(m)
        for y, x in zip(yy, xx):
            if state == 2 or y <= 75:  # closed: all; half: top half (y72-75)
                a[y, x] = COWL
    im = Image.fromarray(a, "RGBA")
    return im.resize((max(1, int(im.size[0] * v1.SCALE)),
                      max(1, int(im.size[1] * v1.SCALE))), Image.LANCZOS)

STATE = {0: 0}
_orig_load = v1.load
def patched_load(p, scale=v1.SCALE):
    if os.path.basename(p) == "Head_Front.png" and STATE[0]:
        return blink_head(STATE[0])
    return _orig_load(p, scale)
v1.load = patched_load
b23.v1.load = patched_load

def blink_state(f):
    # same blink frames as rejected v3 (21-23 of each 24f beat) so the fix
    # is directly comparable; placement is the approved mask, not v3 offsets
    return {21: 1, 22: 2, 23: 1}.get(f % 24, 0)

def build():
    fr = os.path.join(OUT, "frames-v4"); os.makedirs(fr, exist_ok=True)
    mp4 = os.path.join(OUT, "motorcycle-version-1-clean-mouth-blink-v4-20261220.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-framerate", "24", "-f", "image2pipe",
        "-vcodec", "png", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-crf", "18", "-movflags", "+faststart", mp4],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log = []
    for f in range(96):
        STATE[0] = blink_state(f)
        im, cfg = b23.frame(f, 4)
        # relabel header honestly (frame() wrote generic v4 text)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 700, 78), fill=(52, 58, 72))
        d.text((24, 24), "MOTORCYCLE VERSION 1 - clean mouth + blink v4", fill=(255, 255, 255))
        d.text((24, 48), "blink inside exact eye interiors only, two eyes always",
               fill=(200, 210, 225))
        if f in (0, 20, 21, 22, 23, 24, 36, 48, 72):
            im.save(os.path.join(fr, f"f{f:03d}.png"))
        im.save(ff.stdin, "PNG")
        log.append({"frame": f, "mouth": cfg["mouth"], "bob": cfg["bob"],
                    "blink_state": STATE[0]})
    json.dump(log, open(os.path.join(OUT, "applied-clip-log-v4.json"), "w"), indent=1)
    ff.stdin.close(); ff.wait(); assert ff.returncode == 0, ff.returncode
    # contact sheet incl. blink frames
    sheet = Image.new("RGB", (1100, 1000), (20, 20, 20))
    for i, f in enumerate([0, 20, 21, 22, 23, 24]):
        sheet.paste(Image.open(os.path.join(fr, f"f{f:03d}.png")).resize((366, 500)),
                    ((i % 3) * 366, (i // 3) * 500))
    sheet.save(os.path.join(OUT, "contact-sheet-v4-20261220.png"))
    # eye zoom: face crop, open/half/closed/half/open, nearest-neighbour
    zoom = Image.new("RGB", (1000, 560), (20, 20, 20))
    for i, f in enumerate([20, 21, 22, 23, 24]):
        crop = Image.open(os.path.join(fr, f"f{f:03d}.png")).crop((480, 260, 620, 400))
        zoom.paste(crop.resize((200, 200), Image.NEAREST), (i * 200, 0))
        crop2 = Image.open(os.path.join(fr, f"f{f:03d}.png")).crop((480, 290, 620, 430))
        zoom.paste(crop2.resize((200, 200), Image.NEAREST), (i * 200, 220))
        ImageDraw.Draw(zoom).text((i * 200 + 8, 430),
                                  f"f{f} blink={blink_state(f)}", fill=(255, 255, 0))
    zoom = zoom.crop((0, 0, 1000, 470))
    zoom.save(os.path.join(OUT, "eye-zoom-v4-20261220.png"))
    print(mp4, os.path.getsize(mp4),
          hashlib.md5(open(mp4, "rb").read()).hexdigest())

if __name__ == "__main__":
    build()
