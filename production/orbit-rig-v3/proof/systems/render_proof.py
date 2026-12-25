#!/usr/bin/env python3
"""Lane B systems proof: comp (shadow/rim/grain/parallax) + onion-skin
tints + spacing chart. Figure = approved base, raw alpha, one resample
for proof export only; masters untouched. No square crop/window."""
from PIL import Image, ImageDraw, ImageFilter
import random
ROOT = __file__.rsplit('/proof/', 1)[0]
fig = Image.open(f'{ROOT}/assets/banks/base-figure-front-clean-nopupils.png')
W, H = 1680, 940
canvas = Image.new('RGB', (W, H), (24, 24, 32))
d = ImageDraw.Draw(canvas, 'RGBA')
# parallax bg layers (far/mid silhouettes of skyline bars, blurred = DOF)
random.seed(11)
for depth, col, blur in [(0.15, (38, 40, 58), 6), (0.4, (52, 54, 76), 3)]:
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    x = int(60 * depth)
    while x < W:
        w = random.randint(70, 150); h = random.randint(180, 460)
        ld.rectangle([x, H - 140 - h, x + w, H - 140], fill=col + (255,))
        x += w + random.randint(8, 40)
    canvas.paste(Image.alpha_composite(canvas.convert('RGBA'),
                 layer.filter(ImageFilter.GaussianBlur(blur))).convert('RGB'), (0, 0))
d = ImageDraw.Draw(canvas, 'RGBA')
d.rectangle([0, H - 140, W, H], fill=(30, 30, 40, 255))  # ground plane
fh = 720; fw = int(fig.width * fh / fig.height)
small = fig.resize((fw, fh), Image.LANCZOS)  # one resample, proof only
def tinted(img, rgb, alpha):
    out = Image.new('RGBA', img.size, rgb + (0,))
    a = img.split()[3].point(lambda v: int(v * alpha))
    out.putalpha(a); return out
# onion skins: exact figure drawing tinted red (prev) / green (next)
canvas.paste(tinted(small, (255, 64, 64), 0.35), (1050, 90), tinted(small, (255, 64, 64), 0.35))
canvas.paste(tinted(small, (64, 255, 112), 0.35), (1230, 90), tinted(small, (64, 255, 112), 0.35))
canvas.paste(small, (1140, 90), small)
# comp hero: grounding shadow + rim silhouette + figure
cx, ground = 430, H - 120
for r in range(20, 0, -1):
    d.ellipse([cx - 150 * r / 20, ground - 24 * r / 20, cx + 150 * r / 20,
               ground + 24 * r / 20], fill=(0, 0, 0, int(10 * (21 - r) / 20 * 2.2)))
rim = tinted(small, (255, 217, 160), 0.55).filter(ImageFilter.GaussianBlur(3))
canvas.paste(rim, (cx - fw // 2 - 4, ground - fh - 2), rim)
canvas.paste(small, (cx - fw // 2, ground - fh), small)
# spacing chart (slow-in, 9 drawings) bottom strip
pos = [0, .0156, .0625, .1406, .25, .3906, .5625, .7656, 1.0]
y = H - 62
d.line([60, y, 760, y], fill=(120, 120, 140, 255), width=2)
for i, p in enumerate(pos):
    x = 60 + p * 700; r = 9 if i in (0, 8) else 6
    d.ellipse([x - r, y - r, x + r, y + r],
              fill=(255, 210, 63, 255) if i in (0, 8) else (127, 212, 255, 255))
# deterministic grain
px = canvas.load(); rnd = random.Random(11)
for _ in range(9000):
    x, yy = rnd.randrange(W), rnd.randrange(H); v = rnd.randint(-14, 14)
    r, g, b = px[x, yy]; px[x, yy] = (r + v, g + v, b + v)
canvas.save(f'{ROOT}/proof/systems/systems-proof.png')
print('saved proof/systems/systems-proof.png', canvas.size)
# — Muse Cape (complete rig lane B)
