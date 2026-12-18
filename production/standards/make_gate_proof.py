#!/usr/bin/env python3
"""Draws a proof sheet of the influence gate on a cut: frames + motion + colour key over time."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import influence_gate as g

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def panel(path, title, W=1600):
    F = g.frames(path); n = len(F)
    m = g.measure(path); R = g.gate(m, {"format": "test-cut"}, "picture", g.load_floor() if "--floor" in sys.argv else {"tracks": {}})
    d = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2, 3))
    w = np.array([d[max(0, i - 2): i + 1].max() for i in range(len(d))])
    ch = np.array([g.chroma(f) for f in F])
    H = 560; im = Image.new("RGB", (W, H), (18, 14, 24)); dr = ImageDraw.Draw(im)
    dr.text((20, 12), title, fill=(240, 240, 240), font=font(26))
    # frames strip
    idx = np.linspace(0, n - 1, 8).astype(int); tw = (W - 40) // 8
    for k, i in enumerate(idx):
        fr = Image.fromarray(F[i].astype(np.uint8)).resize((tw - 6, int((tw - 6) * 9 / 16)))
        im.paste(fr, (20 + k * tw, 52)); dr.text((22 + k * tw, 52 + fr.height + 2), f"{i/24:.1f}s", fill=(200, 200, 200), font=font(14))
    # motion graph
    y0, gh = 230, 120; x = lambda i: 20 + int((W - 40) * i / max(1, n - 1))
    dr.text((20, y0 - 22), "IS-01 alive (green) / dead (red), frame by frame", fill=(220, 220, 220), font=font(16))
    for i, v in enumerate(w):
        col = (60, 200, 90) if v >= g.DEAD_DIFF else ((70, 70, 70) if F[i].mean() < g.BLACK_LUMA else (220, 60, 60))
        dr.line([(x(i), y0 + gh), (x(i), y0 + gh - min(gh, int(np.log1p(v * 40) * 22)))], fill=col)
    # colour key graph
    y1 = y0 + gh + 50
    dr.text((20, y1 - 22), "IS-03 colour key over time (frame's mean colour)", fill=(220, 220, 220), font=font(16))
    for i in range(n):
        c = tuple(int(v) for v in F[i].reshape(-1, 3).mean(0)); dr.line([(x(i), y1), (x(i), y1 + 40)], fill=c)
    # verdicts
    yv = y1 + 60
    for r in [r for r in R if r["standard"] in ("IS-01", "IS-02", "IS-03", "IS-04")]:
        col = (90, 220, 110) if r["status"] == "PASS" else (240, 80, 80)
        dr.text((20, yv), f"{r['status']}  {r['standard']}  {r['detail']}", fill=col, font=font(17)); yv += 24
    return im

if __name__ == "__main__":
    out = sys.argv[1]; pairs = sys.argv[2:]
    pairs = [p for p in pairs if p != "--floor"]
    ims = [panel(pairs[i], pairs[i + 1]) for i in range(0, len(pairs), 2)]
    sheet = Image.new("RGB", (ims[0].width, sum(i.height for i in ims)), (0, 0, 0)); y = 0
    for i in ims: sheet.paste(i, (0, y)); y += i.height
    sheet.save(out); print(out)
