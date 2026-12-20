#!/usr/bin/env python3
"""Clean mouth extraction — Mars rule 2026-12-20:
NEVER put a black outline / crop box / oval around a swapped mouth.
Sliced mouth pieces are skin oval patches with a black outline ring.
Keep ONLY the inner mouth art (lips/teeth/tongue/mouth line), transparent
background, no skin patch, no outer ring, no extra line or shape.
Method: tight inner box inside the outer ring + colour keep-list
(black/dark, dark-red lips, white teeth, tongue pink). Skin and
grey-brown shading are dropped. Originals untouched.
"""
from PIL import Image
import os

ROOT = os.path.expanduser("~/workspace/cape-jones-rig")
SRC = os.path.join(ROOT, "sliced")
OUT = os.path.join(ROOT, "apply-donor-to-rigs-v2-20261220", "mouths-clean")
os.makedirs(OUT, exist_ok=True)

# inner box (x0,y0,x1,y1) inside the black oval ring, from grid inspection
BOXES = {
    "Mouth_Closed.png": (13, 20, 88, 44),
    "Mouth_Smile.png":  (8, 11, 88, 50),
    "Mouth_Open.png":   (33, 35, 71, 61),
    "Mouth_Teeth.png":  (14, 7, 86, 36),
    "Mouth_Shout.png":  (18, 11, 71, 70),
}

def keep(r, g, b, a):
    if a < 128:
        return False
    if max(r, g, b) < 95:                      # black / dark mouth line
        return True
    if r > 175 and g > 175 and b > 175:        # white teeth
        return True
    if r < 175 and r > g + 18 and g < 115:     # dark-red lips / mouth interior
        return True
    if r > 150 and 80 < g < 165 and b > g - 15 and r - g > 35:  # tongue pink (b~g, skin b<<g)
        return True
    return False  # skin, grey-brown shading, outer ring gradient -> dropped

def clean(name):
    im = Image.open(os.path.join(SRC, name)).convert("RGBA")
    box = BOXES[name]
    crop = im.crop(box)
    px = crop.load()
    # exclusion zones (original coords): outer-ring shading in top corners
    EXCLUDE = {"Mouth_Smile.png": lambda x,y: y<23 and (x<24 or x>66),
               "Mouth_Teeth.png": lambda x,y: y<13 and (x<30 or x>70)}
    excl = EXCLUDE.get(name, lambda x,y: False)
    for y in range(crop.size[1]):
        for x in range(crop.size[0]):
            r, g, b, a = px[x, y]
            if excl(x+box[0], y+box[1]) or not keep(r, g, b, a):
                px[x, y] = (0, 0, 0, 0)
    # drop small speckles + corner ring fragments (components touching a
    # corner of the inner box, or <40px). Main mouth/chin lines are kept.
    w,h=crop.size; seen=[[False]*w for _ in range(h)]
    for yy in range(h):
        for xx in range(w):
            if px[xx,yy][3]>0 and not seen[yy][xx]:
                q=[(xx,yy)]; seen[yy][xx]=True; pts=[]
                while q:
                    cx,cy=q.pop(); pts.append((cx,cy))
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        nx,ny=cx+dx,cy+dy
                        if 0<=nx<w and 0<=ny<h and px[nx,ny][3]>0 and not seen[ny][nx]:
                            seen[ny][nx]=True; q.append((nx,ny))
                xs=[a for a,_ in pts]; ys=[b for _,b in pts]
                corner = (min(xs)<=1 or max(xs)>=w-2) and (min(ys)<=1 or max(ys)>=h-2)
                if len(pts)<40 or (corner and len(pts)<400):
                    for a,b in pts: px[a,b]=(0,0,0,0)
    # trim fully transparent borders (not a square crop of art: alpha bbox only)
    bbox = crop.getchannel("A").getbbox()
    if bbox:
        crop = crop.crop(bbox)
    out = os.path.join(OUT, name.replace(".png", "_Clean.png"))
    crop.save(out)
    return out, crop.size

if __name__ == "__main__":
    for n in BOXES:
        print(clean(n))
