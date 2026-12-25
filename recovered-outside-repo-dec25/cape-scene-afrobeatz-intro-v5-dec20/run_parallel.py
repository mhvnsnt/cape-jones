#!/usr/bin/env python3
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import build_scene as bs
from PIL import Image, ImageDraw

def one(f):
    p = f"{bs.LANE}/frames/f{f:04d}.png"
    if not os.path.exists(p):
        bs.frame((f * 2) / bs.FPS).save(p)
    return f

if __name__ == "__main__":
    os.makedirs(f"{bs.LANE}/frames", exist_ok=True)
    n = int(bs.T_END * bs.FPS // 2)
    with ProcessPoolExecutor(4) as ex:
        done = list(ex.map(one, range(n), chunksize=4))
    print("frames", len(done), flush=True)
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
    json.dump({"gate": "no crop/clip window, full-canvas alpha, border alpha 0",
               "layers": bs.GATE, "pass": all(g["border_alpha"] == 0 for g in bs.GATE)},
              open(f"{bs.LANE}/gate-nocrop.json", "w"), indent=1)
    print("gate layers", len(bs.GATE), "border max",
          max(g["border_alpha"] for g in bs.GATE) if bs.GATE else None, flush=True)
