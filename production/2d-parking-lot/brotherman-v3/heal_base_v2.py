#!/usr/bin/env python3
"""Golden v2 base heal (owner Dec19 13:28 CST: square crops still visible).
Legacy partition pieces carried background rectangles inside alpha:
ThighL/R dark bg corners, Torso brown neck square + side bg strips +
belt tabs, Pelvis tie-dye spike + square belt ends, UpperArmL tab.
Remove bg-like components (low saturation, dark) in partition zones,
taper belt ends, trim tabs. Approved art pixels untouched; only
background/tab alpha removed. Then AA alpha edge 1px."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))

def load(n):
    return np.array(Image.open(os.path.join(HERE, "parts", n + ".png")).convert("RGBA")).astype(float)

def save(n, a):
    # 1px AA on alpha edge
    m = a[..., 3] > 128
    aa = ndi.gaussian_filter(m.astype(float), 0.8)
    a[..., 3] = np.clip((aa - 0.25) / 0.5, 0, 1) * 255
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").save(
        os.path.join(HERE, "parts", n + ".png"))
    print(n, "saved")

def bg_comps(a):
    rgb = a[..., :3]; mx = rgb.max(-1); mn = rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    bg = (a[..., 3] > 128) & (sat < 0.35) & (mx < 170)
    lab, _ = ndi.label(bg)
    return lab, np.bincount(lab.ravel())

def remove_bg(a, zone, min_size=150):
    """zone: boolean mask; remove bg comps mostly inside zone."""
    lab, sizes = bg_comps(a)
    removed = 0
    for i in range(1, len(sizes)):
        if sizes[i] < min_size:
            continue
        comp = lab == i
        if (comp & zone).sum() > 0.7 * sizes[i]:
            a[comp, 3] = 0; removed += sizes[i]
    print(" removed bg px", removed)
    return a

def zones(a):
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    return yy, xx

# Thighs: bg corners in top 55% and side strips full height
for n in ("ThighL", "ThighR"):
    a = load(n); yy, xx = zones(a); H, W = a.shape[:2]
    zone = (yy < H * 0.55) | (xx < 40) | (xx > W - 40)
    a = remove_bg(a, zone)
    # leftover ink rectangle border: ink-colour px far from saturated art
    rgb = a[..., :3]; mx = rgb.max(-1); mn = rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    art = (a[..., 3] > 128) & (sat > 0.35)
    dist = ndi.distance_transform_edt(~art)
    ink = (a[..., 3] > 128) & (np.abs(rgb - [24, 20, 26]).sum(-1) < 16)
    a[ink & (dist > 6), 3] = 0
    # keep largest component only (drop bg scraps)
    lab, num = ndi.label(a[..., 3] > 128)
    sizes = np.bincount(lab.ravel()); sizes[0] = 0
    a[lab != sizes.argmax(), 3] = 0
    save(n, a)

# Torso: neck square (top centre), side bg strips, bottom side tabs
a = load("Torso"); yy, xx = zones(a); H, W = a.shape[:2]
zone = ((yy < 130) & (xx > 150) & (xx < 420)) | (xx < 90) | (xx > W - 110) | ((yy > H - 90) & ((xx < 140) | (xx > W - 140)))
a = remove_bg(a, zone)
# hard-erase any remaining opaque in neck-square rect above shirt neckline
a[(yy < 62) & (xx > 170) & (xx < 370), 3] = 0
# bottom side tabs below shirt hem
a[(yy > H - 62) & ((xx < 120) | (xx > W - 120)), 3] = 0
# shoulder skin spikes: skin px outside shirt silhouette top corners
lab, num = ndi.label(a[..., 3] > 128)
sizes = np.bincount(lab.ravel()); sizes[0] = 0
a[(lab != sizes.argmax()) & (sizes[lab] < 3000), 3] = 0
save("Torso", a)

# Pelvis: erase spike below belt, taper square belt ends
a = load("Pelvis"); yy, xx = zones(a); H, W = a.shape[:2]
# belt occupies roughly y 20..185; below that only buckle bottom curve centre
a[(yy > 195) & ~((xx > 170) & (xx < 320) & (yy < 215)), 3] = 0
# taper ends: for x within 55px of each opaque end, shrink y-range elliptically
m = a[..., 3] > 128
cols = np.where(m.any(0))[0]; x0, x1 = cols.min(), cols.max()
for x in range(x0, x1 + 1):
    d = min(x - x0, x1 - x)
    if d < 55:
        rows = np.where(m[:, x])[0]
        if len(rows) < 10: continue
        cy = (rows.min() + rows.max()) / 2; half = (rows.max() - rows.min()) / 2
        keep = half * np.sqrt(max(0.12, 1 - ((55 - d) / 55) ** 2 * 0.85))
        a[(np.abs(yy[:, x] - cy) > keep), x, 3] = 0
save("Pelvis", a)

# UpperArmL partition tab on left
a = load("UpperArmL"); yy, xx = zones(a)
a[(xx < 42) & (yy > 95) & (yy < 185), 3] = 0
save("UpperArmL", a)
print("done")
