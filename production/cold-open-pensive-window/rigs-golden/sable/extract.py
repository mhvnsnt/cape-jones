#!/usr/bin/env python3
"""Golden extraction (Velvet method): whole-component flood-key, no crop boxes.
Border-connected near-white = background; shaped alpha; fringe decontaminated;
native scale; tight bbox + offset per part. Joint dots (Roxie) measured by
circle fit on the dot ring; joint crosses (Sable) by dark-pixel centroid;
marks then inpainted out. Mouth/eye swap patches get feathered shaped alpha
(distance ramp) so no square patch edge can show. Sable L upper-arm/forearm
touch through a thin JPEG bridge on the sheet: that one component is split
on the bisector between the two expected centres (cut passes only through
the bridge/gap, never through art)."""
import hashlib, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

CHAR = os.environ.get('CHAR', 'roxie')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), CHAR) \
    if os.path.basename(os.path.dirname(os.path.abspath(__file__))) != CHAR \
    else os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{OUT}/parts', exist_ok=True)

CONFIG = {
 'roxie': dict(
  src='6391_2_xfct.jpg',
  expect={
   'back_hair': (212, 376), 'front_hair': (505, 250), 'head': (505, 530),
   'neck': (211, 786), 'necklace': (505, 810),
   'upper_torso': (819, 320), 'lower_torso': (818, 711),
   'upper_arm_L': (1179, 338), 'upper_arm_R': (1283, 338),
   'forearm_L': (1154, 568), 'forearm_R': (1308, 568),
   'thigh_L': (1622, 306), 'thigh_R': (1820, 306),
   'calf_L': (1627, 594), 'calf_R': (1815, 594),
   'shoe_L': (1602, 796), 'shoe_R': (1839, 796),
   'hand_relaxed': (121, 1042), 'hand_fist': (265, 1042),
   'hand_point': (418, 1038), 'hand_grip': (573, 1042),
   'hand_open': (732, 1038), 'hand_gesture': (902, 1040),
   'mouth_rest': (1141, 1039), 'mouth_smile': (1298, 1039),
   'mouth_A': (1456, 1039), 'mouth_O': (1612, 1039),
   'mouth_E': (1768, 1038), 'mouth_FV': (1925, 1039)},
  # joint marks: (piece, approx sheet xy) ring-dot circle fits
  marks={
   'upper_torso': [(695, 270), (941, 270)],
   'neck': [(211, 732)],
   'upper_arm_L': [(1182, 260), (1162, 429)],
   'upper_arm_R': [(1279, 260), (1297, 426)],
   'forearm_L': [(1157, 482), (1145, 660)],
   'forearm_R': [(1305, 481), (1316, 660)],
   'thigh_L': [(1634, 193), (1623, 430)],
   'thigh_R': [(1807, 193), (1818, 430)],
   'calf_L': [(1623, 495)], 'calf_R': [(1818, 495)],
   'shoe_L': [(1625, 745)], 'shoe_R': [(1816, 745)]},
  mark_kind='dot', feather=['mouth_'], white_pocket=['back_hair', 'front_hair', 'lower_torso'],
  fade_bottom={'lower_torso': (815, 863), 'upper_torso': (455, 484)}),  # sheet-y
 'sable': dict(
  src='6392_1_gu8r.jpg',
  expect={
   'back_hair': (724, 376), 'head': (1024, 367), 'front_hair': (1319, 372),
   'neck': (1023, 562),
   'upper_torso': (724, 760), 'straps': (1023, 765), 'lower_torso': (1319, 760),
   'upper_arm_L': (355, 310), 'forearm_L': (270, 480),
   'upper_arm_R': (1702, 315), 'forearm_R': (1780, 477),
   'thigh_L': (476, 489), 'thigh_R': (1572, 489),
   'calf_L': (481, 722), 'calf_R': (1567, 722),
   'shoe_L': (464, 890), 'shoe_R': (1584, 890),
   'hand_relaxed': (104, 1078), 'hand_fist': (207, 1081),
   'hand_point': (310, 1078), 'hand_grip': (428, 1076),
   'hand_open': (538, 1077), 'hand_gesture': (651, 1080),
   'eye_open': (846, 1074), 'eye_closed': (965, 1074),
   'eye_wink': (1083, 1074), 'eye_side': (1201, 1074),
   'mouth_rest': (1396, 1074), 'mouth_A': (1506, 1074),
   'mouth_O': (1616, 1074), 'mouth_E': (1725, 1074),
   'mouth_U': (1835, 1074), 'mouth_FV': (1944, 1073)},
  marks={
   'upper_torso': [(632, 698), (816, 698)],
   'neck': [(1023, 524)],
   'upper_arm_L': [(390, 262), (322, 385)],
   'forearm_L': [(290, 422)],
   'upper_arm_R': [(1657, 262), (1725, 385)],
   'forearm_R': [(1757, 422)],
   'thigh_L': [(497, 395), (476, 605)],
   'thigh_R': [(1551, 395), (1572, 605)],
   'calf_L': [(481, 640)], 'calf_R': [(1567, 640)],
   'shoe_L': [(476, 842)], 'shoe_R': [(1572, 842)]},
  mark_kind='cross', feather=['mouth_', 'eye_'], fade_bottom={},
  white_pocket=['back_hair', 'front_hair', 'straps']),
}
CFG = CONFIG[CHAR]
SRC = os.path.expanduser(f"~/workspace/user/files/{CFG['src']}")
raw = open(SRC, 'rb').read(); sha = hashlib.sha256(raw).hexdigest()
im = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float64)
H, W, _ = im.shape

# --- flood key: border-connected near-white (Velvet) ---
white = im.min(axis=2) > 232
lab, _ = ndimage.label(white)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border)); fg = ~bg
whiteness = im.min(axis=2)
alpha = np.where(fg, 1.0, np.clip((252.0 - whiteness) / 95.0, 0, 0.92))
edge_fg = fg & (whiteness > 205) & ndimage.binary_dilation(bg, iterations=1)
alpha = np.where(edge_fg, np.clip((252.0 - whiteness) / 95.0, 0.05, 0.92), alpha)
alpha[ndimage.binary_erosion(bg, iterations=2)] = 0.0
a = alpha[..., None]
rgb = np.where(a > 0.02, np.clip((im - (1 - a) * 255.0) / np.maximum(a, 0.02), 0, 255), 0)
interior = alpha > 0.92
_, _idx = ndimage.distance_transform_edt(~interior, return_indices=True)
_edge = (~interior) & (alpha > 0.02)
rgb[_edge] = rgb[_idx[0][_edge], _idx[1][_edge]]

lab2, _ = ndimage.label(fg)
comps = []
for i, sl in enumerate(ndimage.find_objects(lab2), 1):
    area = int((lab2[sl] == i).sum())
    if area < 700:
        continue
    comps.append(dict(id=i, x=sl[1].start, y=sl[0].start,
                      w=sl[1].stop - sl[1].start, h=sl[0].stop - sl[0].start, area=area))
pieces = {}; used = {}
for name, (cx, cy) in CFG['expect'].items():
    best = min(comps, key=lambda c: (c['x'] + c['w'] / 2 - cx) ** 2 + (c['y'] + c['h'] / 2 - cy) ** 2)
    d = ((best['x'] + best['w'] / 2 - cx) ** 2 + (best['y'] + best['h'] / 2 - cy) ** 2) ** .5
    # split-bridge pieces: centre is off component centre, allow larger d
    assert d < 130, (name, d, best)
    mask = (lab2 == best['id'])
    if best['id'] in used:  # JPEG bridge: erode to seeds, nearest-seed assign
        other, (ox, oy) = used[best['id']]
        seeds = ndimage.binary_erosion(mask, iterations=3)
        slab, ns = ndimage.label(seeds)
        assert ns >= 2, ('bridge seeds', ns)
        def seed_at(px, py):
            sub = slab[max(0, py - 60):py + 61, max(0, px - 60):px + 61]
            ids, counts = np.unique(sub[sub > 0], return_counts=True)
            return ids[np.argmax(counts)]
        mine_id, other_id = seed_at(cx, cy), seed_at(ox, oy)
        _, idx = ndimage.distance_transform_edt(slab == 0, return_indices=True)
        nearest = slab[idx[0], idx[1]]
        pieces[other]['mask'] = mask & (nearest == other_id)
        pieces[other]['area'] = int(pieces[other]['mask'].sum())
        mask = mask & (nearest == mine_id)
        print(f'bridge split: {other} / {name} share component {best["id"]}, seeds {ns}')
    used[best['id']] = (name, (cx, cy))
    pieces[name] = dict(mask=mask, area=int(mask.sum()))

# --- measure joint marks, then inpaint them out ---
dark = im.max(axis=2) < 145
def fit_dot(cx, cy):
    best = None
    for oy in range(-6, 7, 2):
        for ox in range(-6, 7, 2):
            px, py = cx + ox, cy + oy
            ys, xs = np.where(dark[py - 10:py + 11, px - 10:px + 11])
            xs = xs + px - 10; ys = ys + py - 10
            d = np.hypot(xs - px, ys - py); m = (d > 2.5) & (d < 9)
            xs, ys = xs[m].astype(float), ys[m].astype(float)
            if len(xs) < 12:
                continue
            A = np.c_[2 * xs, 2 * ys, np.ones_like(xs)]; b = xs ** 2 + ys ** 2
            sol, *_ = np.linalg.lstsq(A, b, rcond=None)
            ccx, ccy, c = sol; r = np.sqrt(max(c + ccx ** 2 + ccy ** 2, 0))
            if not (3.0 < r < 8.0) or abs(ccx - cx) > 9 or abs(ccy - cy) > 9:
                continue
            resid = np.abs(np.hypot(xs - ccx, ys - ccy) - r)
            score = (int((resid < 1.6).sum()), -float(resid.mean()))
            if best is None or score > best[0]:
                best = (score, float(ccx), float(ccy), float(r))
    assert best, ('dot fit failed', cx, cy)
    return best[1], best[2], best[3]

def fit_cross(cx, cy):
    ys, xs = np.where(dark[cy - 11:cy + 12, cx - 11:cx + 12])
    xs = xs + cx - 11; ys = ys + cy - 11
    d = np.hypot(xs - cx, ys - cy); m = d < 10
    xs, ys = xs[m].astype(float), ys[m].astype(float)
    assert len(xs) >= 8, ('cross fit failed', cx, cy, len(xs))
    # robust centroid: two passes trimming far pixels (cap outline arcs)
    for _ in range(2):
        mx, my = xs.mean(), ys.mean()
        keep = np.hypot(xs - mx, ys - my) < 8
        xs, ys = xs[keep], ys[keep]
    return float(xs.mean()), float(ys.mean()), 6.0

marks = {}
for piece, pts in CFG['marks'].items():
    marks[piece] = []
    for (cx, cy) in pts:
        fx, fy, r = fit_dot(cx, cy) if CFG['mark_kind'] == 'dot' else fit_cross(cx, cy)
        if (fx - cx) ** 2 + (fy - cy) ** 2 > 4.5 ** 2:
            print(f'  fit deviates, using approx {(cx, cy)} over ({fx:.1f},{fy:.1f})')
            fx, fy = float(cx), float(cy)
        marks[piece].append([round(fx, 1), round(fy, 1), round(r, 1)])
        print(f'mark {piece} approx {(cx, cy)} -> ({fx:.1f},{fy:.1f}) r={r:.1f}')

hole = np.zeros((H, W), bool)
yy, xx = np.mgrid[0:H, 0:W]
for pts in marks.values():
    for dx, dy, _r in pts:
        d2 = (xx - dx) ** 2 + (yy - dy) ** 2
        hole |= d2 <= 9.0 ** 2
        hole |= dark & (d2 <= 15.0 ** 2)
hole = ndimage.binary_dilation(hole, iterations=1) & fg
work = rgb.copy()
for pts in marks.values():
    for dx, dy, _r in pts:
        x0, x1 = int(max(0, dx - 22)), int(min(W, dx + 23))
        y0, y1 = int(max(0, dy - 22)), int(min(H, dy + 23))
        sub = work[y0:y1, x0:x1].copy(); known = ~hole[y0:y1, x0:x1]
        for _ in range(200):
            if known.all():
                break
            sm = np.zeros_like(sub); c = np.zeros(known.shape)
            for ddy, ddx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sh = np.roll(sub, (ddy, ddx), (0, 1)); kh = np.roll(known, (ddy, ddx), (0, 1))
                sm += sh * kh[..., None]; c += kh
            fill = (~known) & (c > 0); sub[fill] = sm[fill] / c[fill][:, None]; known |= fill
        work[y0:y1, x0:x1] = sub
rgb = work

meta = {'char': CHAR, 'source': CFG['src'], 'source_sha256': sha,
        'source_size': [W, H], 'mark_kind': CFG['mark_kind'], 'pieces': {}}
for name, p in pieces.items():
    m = p['mask']
    am = np.where(m, alpha, 0.0)
    band = ndimage.binary_dilation(m, iterations=2) & ~m
    am = np.where(band, np.minimum(alpha, 0.85), am)
    if name in CFG.get('white_pocket', []):
        # enclosed near-white pockets (between strands / inside strap X) are
        # background, not art: shaped alpha keyed on whiteness for these pieces
        am = am * np.clip((245.0 - whiteness) / 25.0, 0, 1)
    if name in CFG.get('fade_bottom', {}):
        # skin cut edge (pelvis thigh stumps / midriff bottom) feathers into
        # the piece beneath instead of a hard straight line across the limb
        fy0, fy1 = CFG['fade_bottom'][name]
        ramp = np.clip((fy1 - np.arange(H)) / max(fy1 - fy0, 1), 0, 1)
        am = am * np.where(np.arange(H) > fy0, ramp, 1.0)[:, None]
    if any(name.startswith(f) for f in CFG['feather']):
        dist = ndimage.distance_transform_edt(m)
        am = am * np.clip(dist / 14.0, 0, 1)
    ys, xs = np.where(am > 0.02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    rgba[..., :3] = np.clip(rgb[y0:y1, x0:x1], 0, 255)
    rgba[..., 3] = (am[y0:y1, x0:x1] * 255).astype(np.uint8)
    Image.fromarray(rgba).save(f'{OUT}/parts/{name}.png')
    pmarks = [[round(dx - x0, 1), round(dy - y0, 1)] for dx, dy, _ in marks.get(name, [])]
    meta['pieces'][name] = dict(file=f'parts/{name}.png', offset=[int(x0), int(y0)],
                                size=[int(x1 - x0), int(y1 - y0)],
                                area_px=int(m.sum()), pivot_marks_local=pmarks)
    print(f"{name:14s} off=({x0},{y0}) size={x1-x0}x{y1-y0} area={int(m.sum())} marks={pmarks}")
json.dump(meta, open(f'{OUT}/extract-meta.json', 'w'), indent=1)
print('source sha256', sha)
