#!/usr/bin/env python3
"""Intro v5 fast build: enumerate distinct character poses, render each
layer once in parallel (full-canvas alpha, border gate asserted in
build_scene layer functions), cache to disk, composite frames."""
import os, sys, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import build_scene as bs
from PIL import Image, ImageDraw

CACHE = f"{bs.LANE}/layer-cache"
os.makedirs(CACHE, exist_ok=True)
os.makedirs(f"{bs.LANE}/frames", exist_ok=True)

def key(kind, d):
    return kind + "-" + hashlib.sha1(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:16]

# 1) enumerate poses with blank layers
bro_poses, afro_kws = {}, {}
orig_bro, orig_afro = bs.bro_layer, bs.afro_layer
def rec_bro(pose):
    bro_poses[key("bro", pose)] = pose
    return Image.new("RGBA", (10, 10), (0, 0, 0, 0))
def rec_afro(kw):
    afro_kws[key("afro", kw)] = kw
    return Image.new("RGBA", (10, 10), (0, 0, 0, 0))
bs.bro_layer, bs.afro_layer = rec_bro, rec_afro
n = int(bs.T_END * bs.FPS // 2)
for f in range(n):
    bs.frame((f * 2) / bs.FPS)
bs.bro_layer, bs.afro_layer = orig_bro, orig_afro
print("distinct bro", len(bro_poses), "afro", len(afro_kws), flush=True)

def render_layer(item):
    kind, k, d = item
    p = f"{CACHE}/{k}.png"
    if os.path.exists(p):
        return k
    img = bs.bro_layer(d) if kind == "bro" else bs.afro_layer(d)
    img.save(p)
    return k

if __name__ == "__main__":
    items = [("bro", k, v) for k, v in bro_poses.items()] + \
            [("afro", k, v) for k, v in afro_kws.items()]
    with ProcessPoolExecutor(4) as ex:
        done = list(ex.map(render_layer, items))
    print("layers rendered", len(done), flush=True)

    # 2) composite frames from cache (border gate already asserted at render)
    def cached_bro(pose):
        return Image.open(f"{CACHE}/{key('bro', pose)}.png").convert("RGBA")
    def cached_afro(kw):
        return Image.open(f"{CACHE}/{key('afro', kw)}.png").convert("RGBA")
    bs.bro_layer, bs.afro_layer = cached_bro, cached_afro
    for f in range(n):
        p = f"{bs.LANE}/frames/f{f:04d}.png"
        bs.frame((f * 2) / bs.FPS).save(p)
    print("frames", n, flush=True)

    beats = [0.5, bs.T_L1 + 1.0, bs.T_L2 + 1.2, bs.T_SONG + 1.2, bs.T_SONG + 3.4, bs.T_L3 + 0.8]
    sheet = Image.new("RGB", (1280, 720), (10, 10, 20))
    for i, bt in enumerate(beats):
        im = bs.frame(bt).resize((426, 240), Image.LANCZOS)
        sheet.paste(im, ((i % 3) * 426, (i // 3) * 360))
        ImageDraw.Draw(sheet).text(((i % 3) * 426 + 10, (i // 3) * 360 + 248),
                                   f"{bt:.1f}s", fill=(255, 255, 120))
    sheet.save(f"{bs.LANE}/proof-contact-sheet.jpg", quality=92)
    json.dump({"durs": [bs.D1, bs.D2, bs.D3], "t_title": bs.T_TITLE, "t_line1": bs.T_L1,
               "t_line2": bs.T_L2, "t_song": [bs.T_SONG, bs.T_SONGE], "t_line3": bs.T_L3,
               "t_end": bs.T_END, "lines": bs.LINES, "chain": "ON whole scene",
               "title_card": "Cape Jones (name only)",
               "rigs": "BROTHERMAN v16 point-hand scale/wrist + AfroBeatz v7 wrist-flush Jerome standard, permanent-lock gate",
               "no_crop_window": "full-canvas alpha layers, border alpha 0 gate, scene frame only bounds",
               "voices": "BROTHERMAN locked approved funny voice; AfroBeatz owner vocal draft song mix v3 snippet"},
              open(f"{bs.LANE}/timeline.json", "w"), indent=1)
    # border gate evidence: re-check every cached layer file border alpha
    import numpy as np
    layers = []
    for fn in sorted(os.listdir(CACHE)):
        a = np.array(Image.open(f"{CACHE}/{fn}").convert("RGBA"))[:, :, 3]
        b = int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()))
        layers.append({"layer": fn, "border_alpha": b})
        assert b == 0, f"NO-CROP GATE FAIL {fn} {b}"
    json.dump({"gate": "no crop/clip window, full-canvas alpha, border alpha 0",
               "layers": layers, "pass": True},
              open(f"{bs.LANE}/gate-nocrop.json", "w"), indent=1)
    print("gate layers", len(layers), "border max 0", flush=True)
