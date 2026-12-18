"""Turn BROTHERMAN's horseshoe mustache back into hair (owner 2026-12-18 11:23 CT:
"Just because it's the shape of a horseshoe does not mean AI slop it up, bro ...
You gotta make it look like hair, you know, like the top of his mustache").

The concept painted the horseshoe part of the mustache (the outer arc and the two
drooping sides) as a literal pale metal horseshoe with nail holes and squared
heel ends. The horseshoe SHAPE is his look and stays. This fix, run on the
concept before the rig is cut, changes only what that shape is made of:

1. finds the pale plate (pale, low-saturation blond inside the mustache area)
   and fills its nail holes;
2. cuts off the two squared heel ends and paints the skin / jaw back under them
   (OpenCV Telea inpaint);
3. grows one hair lock per side where the heels were, so each side ends in
   one clean tapered point instead of a square block (round 2b: the first
   try's two locks per side read as torn ends);
4. paints the whole shape as hair in the top mustache's own colours, with
   strand texture made by line-integral convolution of noise along the
   shape's own flow (down the sides, round the arc), darker gold toward the
   mouth like the top's lower edge, light streaks on the outer side;
5. inks the new tips with the art's outline weight.

Everything this changes is returned as a mask so the gate can check it.
"""
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as ndi

S = 3                                   # supersample for strands and edges
BOX = (440, 380, 660, 540)              # x0, y0, x1, y1 in concept px
HAIR_X = (463, 627)                     # keep the long side hair out
INNER = (505, 424, 589, 520)            # mouth / chin, never plate
TOP_X = (503, 592)                      # the top band between the two arms stays as drawn
BASE = np.array([242, 195, 90.0])
SHADE = np.array([196, 146, 58.0])
DEEP = np.array([150, 104, 36.0])
LIGHT = np.array([253, 226, 146.0])
INK = np.array([20, 10, 6.0])
STROKE = np.array([128, 84, 28.0])   # drawn strand strokes, like the top band's        # the art's own warm black
# the upper ends of the two arms, where the nail heads sit tight against the top
# band and the pale test alone cannot find the plate (measured on the concept)
UPPER = {"R": [(467, 416), (478, 404), (499, 402), (500, 414), (492, 442), (470, 446)],
         "L": [(593, 410), (600, 400), (615, 402), (621, 440), (600, 442), (593, 426)]}
# heel ends to replace with hair tips: (box x0,y0,x1,y1), cut line y, locks
HEELS = {
    "R": dict(box=(458, 488, 514, 518), cut=488,
              locks=[(0.00, 1.00, 24, -0.8)]),
    "L": dict(box=(578, 484, 630, 516), cut=484,
              locks=[(0.00, 1.00, 24, 0.8)]),
}


def _plate(a):
    r, g, b = (a[..., k].astype(int) for k in range(3))
    H, W = r.shape
    yy, xx = np.mgrid[0:H, 0:W]
    x0, y0, x1, y1 = BOX
    area = (yy >= 388) & (yy <= y1 - 20) & (xx >= HAIR_X[0]) & (xx <= HAIR_X[1])
    ix0, iy0, ix1, iy1 = INNER
    area &= ~((xx > ix0) & (xx < ix1) & (yy > iy0) & (yy < iy1))
    area &= ~((xx > TOP_X[0]) & (xx < TOP_X[1]))    # the top of the mustache is already hair
    pale = area & (g > 170) & (r > 205) & (g - b > 30) & (b > 105)
    pale |= area & (yy < 450) & (r > 225) & (g > 205) & (b > 135)      # cream nail heads
    lab, n = ndi.label(pale)
    sizes = ndi.sum(pale, lab, range(1, n + 1))
    keep = np.isin(lab, 1 + np.where(sizes > 60)[0])
    plate = ndi.binary_fill_holes(ndi.binary_closing(keep, iterations=4)) & area
    # nail holes that touch the top band are not closed by the pale alone:
    # any ink speck fully inside the arm's pale hull goes too
    dark = (r + g + b) < 330
    hull = ndi.binary_dilation(plate, iterations=3) & area
    lab, n = ndi.label(dark & hull)
    for i in range(1, n + 1):
        comp = lab == i
        if comp.sum() < 90 and not (ndi.binary_dilation(comp, iterations=2) & ~hull & area).any():
            plate |= comp
    return plate


def _lic(mask, tang, rng, steps=40, sigma=1.3):
    h, w = mask.shape
    noise = rng.random((h, w))
    noise = ndi.gaussian_filter(noise, sigma)
    acc = np.zeros((h, w)); cnt = np.zeros((h, w))
    ys, xs = np.mgrid[0:h, 0:w].astype(float)
    for sgn in (1, -1):
        py, px = ys.copy(), xs.copy()
        for _ in range(steps):
            iy = np.clip(np.rint(py).astype(int), 0, h - 1)
            ix = np.clip(np.rint(px).astype(int), 0, w - 1)
            ty, tx = tang[0][iy, ix], tang[1][iy, ix]
            py += sgn * ty; px += sgn * tx
            v = ndi.map_coordinates(noise, [py, px], order=1, mode="nearest")
            acc += v; cnt += 1
    out = acc / cnt
    out = (out - out[mask].mean()) / (out[mask].std() + 1e-6)
    return out


def _streams(hair, tang, seeds, steps=400):
    """Ink strand strokes that start at the top of each side and run down the
    hair's own flow to the tip, thinning as they go (like the drawn strokes in
    the top of his mustache)."""
    h, w = hair.shape
    out = np.zeros((h, w), np.float32)
    for (sy, sx, wid) in seeds:
        py, px = float(sy), float(sx)
        pts = []
        for _ in range(steps):
            iy, ix = int(round(py)), int(round(px))
            if not (0 <= iy < h and 0 <= ix < w) or not hair[iy, ix]:
                break
            pts.append((px, py))
            py += tang[0][iy, ix]; px += tang[1][iy, ix]
        n = len(pts)
        for i in range(1, n):
            t = i / max(1, n - 1)
            th = max(1, int(round(wid * np.sin(np.pi * min(1.0, 0.15 + t)) * (1 - 0.6 * t))))
            a = (int(pts[i - 1][0]), int(pts[i - 1][1])); b = (int(pts[i][0]), int(pts[i][1]))
            cv2.line(out, a, b, 1.0, th, cv2.LINE_AA)
    return np.clip(out, 0, 1)


def _locks(cut, lx0, lx1, spec, x0, y0, big_w, big_h):
    m = np.zeros((big_h, big_w), np.uint8)
    wid = lx1 - lx0
    t = np.linspace(0, 1, 40)[:, None]
    for u0, u1, ln, lean in spec:
        a0 = lx0 + u0 * wid; a1 = lx0 + u1 * wid
        mid = 0.5 * (a0 + a1)
        tp = np.array([mid + lean * 3, cut + ln])
        ctl = np.array([mid + lean * 1.2, cut + ln * 0.6])
        c1 = np.array([a0, cut - 6.0]); c2 = np.array([a1, cut - 6.0])
        # lock edges bow out a little, then pull in to a point: a hair tip
        e1 = (1 - t) ** 2 * c1 + 2 * (1 - t) * t * np.array([a0 - 0.6, ctl[1]]) + t ** 2 * tp
        e2 = (1 - t) ** 2 * c2 + 2 * (1 - t) * t * np.array([a1 + 0.6, ctl[1]]) + t ** 2 * tp
        poly = np.concatenate([e1, e2[::-1]])
        cv2.fillPoly(m, [((poly - [x0, y0]) * S).astype(np.int32)], 1)
    return m > 0


def _paint_back(a, gone):
    """Paint skin and the jaw's ink back where the old heels were, as two
    layers so they stay crisp: the ink shapes are carried on as a mask and the
    skin is filled from skin only (one blended inpaint smears grey)."""
    lum = a.astype(int).sum(-1) / 3
    near = ndi.binary_dilation(gone, iterations=10)
    ink = (lum < 80) & ~gone
    # skin: fill from non-ink pixels only
    skin = cv2.inpaint(a, ((gone | (ink & near)) * 255).astype(np.uint8), 6, cv2.INPAINT_TELEA)
    # ink: carry the dark shapes on as a mask, then a clean anti-aliased edge
    p = cv2.inpaint((ink * 255).astype(np.uint8), (gone * 255).astype(np.uint8), 6, cv2.INPAINT_TELEA)
    p = ndi.gaussian_filter(p.astype(float) / 255.0, 0.6)
    al = np.clip((p - 0.4) / 0.2, 0, 1)[..., None]
    paint = skin.astype(float) * (1 - al) + np.array(INK, float) * al
    out = a.copy()
    out[gone] = np.clip(paint[gone], 0, 255).astype(np.uint8)
    return out


def fix(src, return_hair=False):
    """src: HxWx3 concept (uint8 or float). Returns (fixed uint8, changed mask),
    plus the new hair+outline mask when return_hair is set."""
    a = np.clip(src, 0, 255).astype(np.uint8).copy()
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    x0, y0, x1, y1 = BOX
    plate = _plate(a)
    r, g, b = (a[..., k].astype(int) for k in range(3))
    area = (yy >= 386) & (xx >= HAIR_X[0] - 4) & (xx <= HAIR_X[1] + 4) & ~((xx > TOP_X[0]) & (xx < TOP_X[1]))
    # the whole horseshoe with its own ink outline and nail holes
    full = ndi.binary_fill_holes(ndi.binary_dilation(plate, iterations=3) & area) & area
    # keep the long side hair: only grow into ink / plate-ish pixels, not blond side hair
    full &= ~((xx < HAIR_X[0]) | (xx > HAIR_X[1]))
    for poly in UPPER.values():
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.array(poly, np.int32)], 1)
        full |= (m > 0) & (r + g + b > 120)          # not the outer ink: that stays ink
    full = ndi.binary_fill_holes(full)

    big_w, big_h = (x1 - x0) * S, (y1 - y0) * S
    up = lambda m: np.array(Image.fromarray(m[y0:y1, x0:x1].astype(np.uint8) * 255)
                            .resize((big_w, big_h), Image.BILINEAR)) > 127
    full_big = up(full)
    shape_big = full_big.copy()
    locks_big = np.zeros_like(shape_big)
    for s, h in HEELS.items():
        cut = h["cut"]
        bx0, by0, bx1, by1 = h["box"]
        row = np.where(plate[cut - 2])[0]
        row = row[(row >= bx0) & (row <= bx1)]
        lx0, lx1 = row.min() - 2.5, row.max() + 3.5      # include the outline width
        shape_big[(cut - y0) * S:, (bx0 - x0) * S:(bx1 - x0) * S] = False
        locks_big |= _locks(cut, lx0, lx1, h["locks"], x0, y0, big_w, big_h)
    # smooth the traced edge so the new outline runs clean, keep the lock points
    shape_big = (ndi.gaussian_filter(shape_big.astype(float), 1.4 * S) > 0.5) | locks_big
    shape_big |= locks_big

    # what is left of the old heels gets the skin / jaw painted back
    gone_big = full_big & ~shape_big
    gone = np.zeros((H, W), bool)
    gone[y0:y1, x0:x1] = np.array(Image.fromarray(gone_big.astype(np.uint8) * 255)
                                  .resize((x1 - x0, y1 - y0), Image.BILINEAR)) > 40
    gone = ndi.binary_dilation(gone, iterations=3)
    a = _paint_back(a, gone)

    # hair inside, art-weight ink outline round it
    ink_w = int(round(2.8 * S))
    hair_big = ndi.binary_erosion(shape_big, iterations=ink_w)
    ring_big = shape_big & ~hair_big
    # where the shape meets the top of the mustache it is one mass of hair:
    # no outline there, and the new paint feathers into the old
    crop = a[y0:y1, x0:x1].astype(int)
    blond = (crop[..., 0] > 170) & (crop[..., 1] > 130) & (crop[..., 2] < 150) & (crop[..., 1] - crop[..., 2] > 50)
    blond_big = np.array(Image.fromarray(blond.astype(np.uint8) * 255).resize((big_w, big_h), Image.BILINEAR)) > 127
    yb = np.arange(big_h)[:, None].repeat(big_w, 1) + y0 * S
    band = blond_big & ~shape_big & (yb < 452 * S)
    d_band = ndi.distance_transform_edt(~band)
    seam = d_band <= ink_w + 1
    hair_big |= ring_big & seam
    ring_big &= ~seam
    feather = np.clip(d_band / (4.0 * S), 0, 1)

    D = ndi.distance_transform_edt(shape_big)
    Ds = ndi.gaussian_filter(D, 4 * S)
    gy, gx = np.gradient(Ds)
    ty, tx = gx, -gy
    flip = ty < 0
    ty = np.where(flip, -ty, ty); tx = np.where(flip, -tx, tx)
    ty = np.where(locks_big, 1.0, ty); tx = np.where(locks_big, 0.0, tx)
    nrm = np.hypot(ty, tx) + 1e-6
    ty = ndi.gaussian_filter(ty / nrm, 2 * S); tx = ndi.gaussian_filter(tx / nrm, 2 * S)
    nrm = np.hypot(ty, tx) + 1e-6
    lic = _lic(hair_big, (ty / nrm, tx / nrm), np.random.default_rng(11))

    cx = (np.mean([TOP_X[0], TOP_X[1]]) - x0) * S
    xs_big = np.arange(big_w)[None, :].repeat(big_h, 0)
    toward_mouth = (~shape_big) & (np.abs(xs_big - cx) < 46 * S)
    shade = np.clip(1 - ndi.distance_transform_edt(~toward_mouth) / (10 * S), 0, 1)
    col = BASE[None, None] * np.ones((big_h, big_w, 1))
    col = col * (1 - 0.6 * shade[..., None]) + SHADE * 0.6 * shade[..., None]
    # volume: each side is round, not a flat slab. Lighter down its middle,
    # darker toward both edges (the top band reads the same way)
    loc = ndi.maximum_filter(D, size=int(14 * S))
    vol = np.clip(D / np.maximum(loc, 1e-6), 0, 1)
    vol = ndi.gaussian_filter(vol, 1.5 * S)[..., None]
    col = col * (0.72 + 0.28 * vol) + SHADE * (0.28 * (1 - vol))
    ridge = np.clip((vol - 0.55) / 0.35, 0, 1) * (1 - shade[..., None])
    col = col * (1 - 0.35 * ridge) + LIGHT * 0.35 * ridge
    lo = np.clip(-lic - 0.5, 0, 1.5)[..., None]
    hi = np.clip(lic - 0.8, 0, 1.5)[..., None]
    col = col * (1 - 0.5 * lo) + DEEP * 0.5 * lo
    col = col * (1 - 0.55 * hi * (1 - shade[..., None])) + LIGHT * 0.55 * hi * (1 - shade[..., None])

    base_crop = np.array(Image.fromarray(a[y0:y1, x0:x1]).resize((big_w, big_h), Image.BICUBIC)).astype(float)
    out = base_crop.copy()
    f = feather[..., None]
    # near the top band, blend toward the band's own nearest colour (never the old plate)
    _, (iy, ix) = ndi.distance_transform_edt(~band, return_indices=True)
    band_fill = base_crop[iy, ix]
    # a few drawn strand strokes per side, from the top of the side to the tip
    seeds = []
    for xa, xb in ((HAIR_X[0], TOP_X[0]), (TOP_X[1], HAIR_X[1])):
        row = int((452 - y0) * S)
        cols = np.nonzero(hair_big[row, int((xa - x0) * S):int((xb - x0) * S)])[0]
        if len(cols):
            c0 = cols.min() + int((xa - x0) * S); c1 = cols.max() + int((xa - x0) * S)
            for u, wd in ((0.33, 2.2 * S / 3 * 2), (0.66, 1.8 * S / 3 * 2)):
                seeds.append((row, c0 + u * (c1 - c0), wd))
    strokes = _streams(hair_big, (ty / nrm, tx / nrm), seeds)[..., None]
    col = col * (1 - 0.75 * strokes) + STROKE * 0.75 * strokes
    out[hair_big] = (col * f + band_fill * (1 - f))[hair_big]
    out[ring_big] = INK
    small = np.array(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((x1 - x0, y1 - y0), Image.LANCZOS))
    changed = np.array(Image.fromarray(shape_big.astype(np.uint8) * 255)
                       .resize((x1 - x0, y1 - y0), Image.BILINEAR)) > 10
    changed = ndi.binary_dilation(changed, iterations=1)
    a[y0:y1, x0:x1][changed] = small[changed]
    region = gone.copy()
    region[y0:y1, x0:x1] |= changed
    if return_hair:
        hair = np.zeros((H, W), bool)
        hair[y0:y1, x0:x1] = np.array(Image.fromarray(shape_big.astype(np.uint8) * 255)
                                      .resize((x1 - x0, y1 - y0), Image.BILINEAR)) > 60
        return a, region, hair
    return a, region


def close_up(img, scale=5):
    """Close-up of the mouth/mustache area for proof and the gate."""
    return Image.fromarray(np.asarray(img)[372:536, 440:660]).resize((220 * scale, 164 * scale), Image.LANCZOS)
