#!/usr/bin/env python3
"""Velvet golden extraction: whole-component flood-key, no crop boxes.
Border-connected near-white = background; shaped alpha; fringe decontaminated;
native scale; tight bbox + offset recorded; grey pivot dots measured then inpainted."""
import hashlib, json, os
import numpy as np
from PIL import Image
from scipy import ndimage

SRC = os.path.expanduser('~/workspace/user/files/6393_0_gc8c.jpg')
OUT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{OUT}/parts', exist_ok=True)

raw = open(SRC, 'rb').read()
sha = hashlib.sha256(raw).hexdigest()
im = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float64)
H, W, _ = im.shape

# --- flood key: border-connected near-white ---
white = im.min(axis=2) > 232
lab, _ = ndimage.label(white)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border))
fg = ~bg
# alpha: fg=1; bg edge band gets partial alpha from whiteness (AA), deep bg=0
whiteness = im.min(axis=2)
alpha = np.where(fg, 1.0, np.clip((252.0 - whiteness) / 95.0, 0, 0.92))
edge_fg = fg & (whiteness > 205) & ndimage.binary_dilation(bg, iterations=1)
alpha = np.where(edge_fg, np.clip((252.0 - whiteness) / 95.0, 0.05, 0.92), alpha)
alpha[ndimage.binary_erosion(bg, iterations=2)] = 0.0
# fringe decontaminate: unmultiply assumed white backing where alpha<1
a = alpha[..., None]
rgb = np.where(a > 0.02, np.clip((im - (1 - a) * 255.0) / np.maximum(a, 0.02), 0, 255), 0)

# --- whole components ---
lab2, _ = ndimage.label(fg)
objs = ndimage.find_objects(lab2)
comps = []
for i, sl in enumerate(objs, 1):
    area = int((lab2[sl] == i).sum())
    if area < 1500:
        continue
    comps.append(dict(id=i, x=sl[1].start, y=sl[0].start,
                      w=sl[1].stop - sl[1].start, h=sl[0].stop - sl[0].start, area=area))

# expected piece centres measured from sheet layout (label positions)
EXPECT = {
 'back_hair': (511, 338), 'front_hair': (965, 313), 'head': (1318, 329), 'neck': (1593, 333),
 'upper_torso': (213, 694), 'lower_torso': (473, 715),
 'upper_arm_L': (700, 724), 'upper_arm_R': (834, 724),
 'forearm_L': (1011, 727), 'forearm_R': (1154, 727),
 'thigh_L': (1339, 689), 'thigh_R': (1525, 689),
 'calf_L': (1724, 574), 'calf_R': (1869, 574),
 'shoe_L': (1708, 816), 'shoe_R': (1885, 815),
 'hand_relaxed': (171, 1036), 'hand_open': (319, 1042), 'hand_fist': (455, 1040),
 'hand_point': (609, 1038), 'hand_grip': (760, 1041), 'hand_gesture': (918, 1037),
 'mouth_rest': (1172, 1042), 'mouth_A': (1313, 1042), 'mouth_E': (1455, 1042),
 'mouth_O': (1596, 1043), 'mouth_U': (1737, 1044), 'mouth_FV': (1878, 1041),
}
used = set(); pieces = {}
for name, (cx, cy) in EXPECT.items():
    best = min((c for c in comps if c['id'] not in used),
               key=lambda c: (c['x'] + c['w'] / 2 - cx) ** 2 + (c['y'] + c['h'] / 2 - cy) ** 2)
    d = ((best['x'] + best['w'] / 2 - cx) ** 2 + (best['y'] + best['h'] / 2 - cy) ** 2) ** .5
    assert d < 90, (name, d, best)
    used.add(best['id']); pieces[name] = best

# --- grey pivot dots: low saturation, mid value; small round blobs inside pieces ---
r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
sat = im.max(axis=2) - im.min(axis=2)
dotmask = (sat < 30) & (r > 85) & (r < 195) & (b >= r - 10) & fg
dlab, _ = ndimage.label(dotmask)
dots = []
for i, sl in enumerate(ndimage.find_objects(dlab), 1):
    m = dlab[sl] == i; area = int(m.sum())
    w, h = sl[1].stop - sl[1].start, sl[0].stop - sl[0].start
    if 12 <= area <= 90 and 4 <= w <= 11 and 4 <= h <= 11:
        ys, xs = np.where(m)
        dots.append((float(xs.mean() + sl[1].start), float(ys.mean() + sl[0].start)))
print('dots measured:', [(round(x), round(y)) for x, y in dots])

# inpaint dots (dilated) by iterative neighbour diffusion on rgb
hole = np.zeros((H, W), bool)
yy, xx = np.mgrid[0:H, 0:W]
for dx, dy in dots:
    hole |= (xx - dx) ** 2 + (yy - dy) ** 2 <= 8.5 ** 2
hole &= fg
work = rgb.copy()
for dx, dy in dots:
    x0,x1=int(max(0,dx-14)),int(min(W,dx+15)); y0,y1=int(max(0,dy-14)),int(min(H,dy+15))
    sub=work[y0:y1,x0:x1].copy(); known=~hole[y0:y1,x0:x1]
    for _ in range(80):
        if known.all(): break
        sm=np.zeros_like(sub); c=np.zeros(known.shape)
        for ddy,ddx in ((1,0),(-1,0),(0,1),(0,-1)):
            sh=np.roll(sub,(ddy,ddx),(0,1)); kh=np.roll(known,(ddy,ddx),(0,1))
            sm+=sh*kh[...,None]; c+=kh
        fill=(~known)&(c>0); sub[fill]=sm[fill]/c[fill][:,None]; known|=fill
    work[y0:y1,x0:x1]=sub
rgb = work

meta = {'source': '6393_0_gc8c.jpg', 'source_sha256': sha, 'source_size': [W, H],
        'dots_measured_sheet_xy': [[round(x, 1), round(y, 1)] for x, y in dots], 'pieces': {}}
for name, c in pieces.items():
    # tight bbox of this component's alpha (pad 2 for AA), shaped alpha only
    m = (lab2 == c['id'])
    am = np.where(m, alpha, 0.0)
    # include AA band: bg pixels adjacent to component
    band = ndimage.binary_dilation(m, iterations=2) & ~m
    am = np.where(band, np.minimum(alpha, 0.85), am)
    ys, xs = np.where(am > 0.02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    rgba[..., :3] = np.clip(rgb[y0:y1, x0:x1], 0, 255)
    rgba[..., 3] = (am[y0:y1, x0:x1] * 255).astype(np.uint8)
    Image.fromarray(rgba).save(f'{OUT}/parts/{name}.png')
    pdots = [[round(dx - x0, 1), round(dy - y0, 1)] for dx, dy in dots
             if x0 <= dx < x1 and y0 <= dy < y1]
    meta['pieces'][name] = dict(file=f'parts/{name}.png', offset=[int(x0), int(y0)],
                                size=[int(x1 - x0), int(y1 - y0)], area_px=c['area'],
                                pivot_dots_local= pdots)
    print(f"{name:14s} off=({x0},{y0}) size={x1-x0}x{y1-y0} area={c['area']} dots={pdots}")
json.dump(meta, open(f'{OUT}/extract-meta.json', 'w'), indent=1)
print('source sha256', sha)
