#!/usr/bin/env python3
"""Comp renderer: shadow/rim/grain/vignette per comp.json. Usage:
python3 render_comp.py <character_rgba.png> <out.png> [w h]"""
import json, sys
import numpy as np
from PIL import Image, ImageFilter
spec = json.load(open(__file__.rsplit("/",1)[0] + "/comp.json"))
def comp(char, size=(1100, 1500)):
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    bg = np.zeros((H, W, 3))
    bg[:] = np.array([38, 36, 58]) * (1 - 0.45*yy/H)[..., None] + np.array([10, 8, 22])
    glow = np.exp(-(((xx-W*0.5)/(W*0.42))**2 + ((yy-H*0.42)/(H*0.42))**2))
    bg += glow[..., None] * np.array([52, 44, 78])
    canvas = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
    scale = min((W*0.8)/char.size[0], (H*0.92)/char.size[1])
    ch = char.resize((round(char.size[0]*scale), round(char.size[1]*scale)), Image.LANCZOS)
    pos = ((W-ch.size[0])//2, H-ch.size[1]-40)
    sh = spec["shadow"]
    sil = Image.new("RGBA", ch.size, tuple(sh["color"]) + (int(255*sh["opacity"]),))
    sil.putalpha(ch.split()[3].point(lambda a: int(a*sh["opacity"])))
    sil = sil.filter(ImageFilter.GaussianBlur(sh["blur_px"]))
    canvas.alpha_composite(sil, (pos[0]+sh["offset_px"][0], pos[1]+sh["offset_px"][1]))
    canvas.alpha_composite(ch, pos)
    rim = spec["rim"]; a = np.asarray(ch)[:, :, 3]
    er = np.asarray(ch.split()[3].filter(ImageFilter.MinFilter(2*rim["width_px"]+1)))
    edge = ((a > 60) & (er < 60)).astype(np.uint8) * int(255*rim["opacity"])
    rim_img = Image.new("RGBA", ch.size, tuple(rim["color"]) + (0,))
    rim_img.putalpha(Image.fromarray(edge))
    canvas.alpha_composite(rim_img, pos)
    arr = np.asarray(canvas.convert("RGB")).astype(float)
    rng = np.random.default_rng(spec["grain"]["seed"])
    arr += rng.normal(0, spec["grain"]["amount"], arr.shape[:2])[..., None]
    vig = 1 - spec["vignette"]["strength"] * np.clip(
        ((xx-W/2)/(W*spec["vignette"]["radius"]))**2 +
        ((yy-H/2)/(H*spec["vignette"]["radius"]))**2, 0, 1)
    arr *= vig[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
if __name__ == "__main__":
    char = Image.open(sys.argv[1]).convert("RGBA")
    comp(char).save(sys.argv[2]); print("comp ->", sys.argv[2])
