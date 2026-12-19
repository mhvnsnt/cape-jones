#!/usr/bin/env python3
"""BROTHERMAN Rig Jones 3 flex / open / grab swaps (round 4).

No source drawing exists for a flexed arm, an open hand or a grab hand in the
owner's concepts (BROTHERMAN-2D-RIG-V3.md, "Not done yet"), so these swaps are
built from the accepted cut pieces themselves, never redrawn from scratch:

* Flex upper arm / forearm: the cut piece is rotated into the double-bicep
  flex pose, warped so the bicep peak rises and the forearm belly swells
  (the muscle shapes a flex drawing would have), ink separation lines added
  in the concept's ink, then rotated back into the rest frame. Same pivot,
  parent, plane and z as the piece it replaces; it only reads correctly in
  the flex pose it was authored for (angles in rig_v3.json).
* Open / grab hands: hand shapes follow the older brotheman-v2 Hand_Open /
  Hand_Fist reference shapes (shape reference only, that art is not used);
  the skin fill is the fist piece's own concept pixels, warped over the new
  silhouette, with the concept's ink weight for outline and creases.

Every swap is one solid clean-alpha shape, cropped to its alpha with a clear
border (no square crop, no invisible window). Rebuild:
  python3 make_flex_swaps_v3.py && python3 check_rig_v3.py
"""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rig_v3 import seg_angle

# double-bicep flex pose the flex swaps are authored for (aim() targets,
# degrees clockwise from straight down; see rig_v3.aim)
FLEX = {"UpperArmL": -82, "ForearmL": 165, "UpperArmR": 82, "ForearmR": -165}
INK = (43, 26, 22)          # concept ink, sampled off the fist outline
SS = 3                      # supersample for drawn hand shapes


def premul(im):
    a = np.array(im).astype(np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0
    return a


def unpremul(a):
    al = a[..., 3:4] / 255.0
    rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-6), 0)
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), a[..., 3:4]], -1).astype(np.uint8), "RGBA")


def place_on_canvas(piece_img, offset, canvas=(1120, 2240)):
    c = Image.new("RGBA", canvas, (0, 0, 0, 0))
    c.alpha_composite(piece_img, tuple(offset))
    return c


def rotate_about(im, deg, pivot):
    """Rotate RGBA image clockwise (screen) about pivot, premultiplied."""
    th = math.radians(deg); c, s = math.cos(th), math.sin(th)
    px, py = pivot
    # PIL AFFINE needs the inverse map: out -> in is rotation by -deg about pivot
    inv = (c, s, px - c * px - s * py, -s, c, py + s * px - c * py)
    pm = Image.fromarray(premul(im).astype(np.uint8), "RGBA")
    out = pm.transform(im.size, Image.AFFINE, inv, resample=Image.BICUBIC)
    return unpremul(np.array(out).astype(np.float32))


def warp_axis(im, a, b, top_sign, top_gain, top_u, top_w, under_tuck=0.0, under_u=0.15, taper0=0.0, axial_tuck=0.0):
    """Stretch the muscle side of a limb piece away from its a->b axis.
    top_sign: which side of the axis (CW perpendicular) is the muscle side."""
    full = premul(im)
    x0 = max(0, int(min(a[0], b[0])) - 460); x1 = min(full.shape[1], int(max(a[0], b[0])) + 460)
    y0 = max(0, int(min(a[1], b[1])) - 460); y1 = min(full.shape[0], int(max(a[1], b[1])) + 460)
    arr = full[y0:y1, x0:x1]
    H, W = arr.shape[:2]
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.array(b, float) - np.array(a, float); L = np.hypot(*d); d /= L
    perp = np.array([-d[1], d[0]])                    # CW perpendicular
    rel_x, rel_y = xx - a[0], yy - a[1]
    u = (rel_x * d[0] + rel_y * d[1]) / L
    v = rel_x * perp[0] + rel_y * perp[1]
    gauss = np.exp(-((u - top_u) / top_w) ** 2)
    factor = np.ones_like(v)
    muscle = v * top_sign > 0
    factor = np.where(muscle, 1.0 + top_gain * gauss, factor)
    if taper0:   # pull the cut corner at the joint end in, no trap/elbow spike
        factor = np.where(muscle, factor * (1.0 - taper0 * np.exp(-(u / 0.13) ** 2)), factor)
    if under_tuck:
        g2 = np.exp(-((u - under_u) / 0.22) ** 2)
        factor = np.where(~muscle, 1.0 - under_tuck * g2, factor)
    v_in = v / factor
    if axial_tuck:   # joint-end cut corners extend past the pivot; pull them in
        u = u + axial_tuck * np.exp(-(u / 0.09) ** 2)
    # back to image coords of the source pixel
    sx = a[0] + u * L * d[0] + v_in * perp[0]
    sy = a[1] + u * L * d[1] + v_in * perp[1]
    out = np.stack([ndi.map_coordinates(arr[..., k], [sy - y0, sx - x0], order=1, mode="constant")
                    for k in range(4)], -1)
    canvas = np.zeros_like(full); canvas[y0:y1, x0:x1] = out
    return unpremul(canvas), (u, v, d, perp, L)


def ink_stroke(im, pts, width=5, alpha=200, taper=True):
    """Draw a tapered ink curve (supersampled) onto RGBA im."""
    pad = width * 2 + 4
    ox = max(0, int(min(x for x, y in pts) - pad)); oy = max(0, int(min(y for x, y in pts) - pad))
    ex = min(im.size[0], int(max(x for x, y in pts) + pad)); ey = min(im.size[1], int(max(y for x, y in pts) + pad))
    big = Image.new("RGBA", ((ex - ox) * SS, (ey - oy) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    pts = [((x - ox) * SS, (y - oy) * SS) for x, y in pts]
    n = len(pts)
    for i in range(n - 1):
        t = i / max(1, n - 2)
        w = width * SS * (0.35 + 0.65 * math.sin(math.pi * min(1, max(0.02, t)))) if taper else width * SS
        d.line([pts[i], pts[i + 1]], fill=INK + (alpha,), width=max(1, round(w)))
        r = w / 2
        d.ellipse([pts[i][0] - r, pts[i][1] - r, pts[i][0] + r, pts[i][1] + r], fill=INK + (alpha,))
    small = big.resize((ex - ox, ey - oy), Image.LANCZOS)
    a = np.array(small).astype(np.float32)
    a[..., 3] *= (np.array(im)[oy:ey, ox:ex, 3] > 40)   # ink stays inside the piece
    out = im.copy(); out.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"), (ox, oy))
    return out


def clean_alpha(im, r=6):
    """Round off cut-corner spikes: morphological opening of the alpha,
    feathered, colours kept from the piece itself."""
    a = np.array(im).astype(np.float32)
    m = a[..., 3] > 60
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = xx ** 2 + yy ** 2 <= r ** 2
    opened = ndi.binary_opening(m, structure=disk)
    # only remove spike material, never grow the piece
    keep = ndi.gaussian_filter(opened.astype(np.float32), 1.6)
    a[..., 3] *= np.clip(keep * 1.6, 0, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def axis_point(a, d, perp, L, u, v):
    return (a[0] + u * L * d[0] + v * perp[0], a[1] + u * L * d[1] + v * perp[1])


def halfwidths(im, a, d, perp, L):
    """Alpha extent on each side of the axis, per u bin."""
    al = np.array(im)[..., 3] > 60
    ys, xs = np.nonzero(al)
    rel = np.stack([xs - a[0], ys - a[1]], 1).astype(float)
    u = rel @ d / L; v = rel @ perp
    bins = {}
    for uu, vv in zip(u, v):
        k = round(uu * 20) / 20
        lo, hi = bins.get(k, (0, 0)); bins[k] = (min(lo, vv), max(hi, vv))
    return bins


def flex_upper_arm(spec, side):
    piece = "UpperArm" + side
    p = spec["pieces"][piece]; J = spec["joints"]
    img = Image.open(os.path.join(HERE, p["file"])).convert("RGBA")
    canvas = place_on_canvas(img, p["offset"])
    rest = seg_angle(J["shoulder_" + side], J["elbow_" + side])
    rot = FLEX[piece] - rest
    flexed = rotate_about(canvas, rot, J["shoulder_" + side])
    th = math.radians(rot); c, s = math.cos(th), math.sin(th)
    def rp(pt):
        x, y = pt[0] - J["shoulder_" + side][0], pt[1] - J["shoulder_" + side][1]
        return (J["shoulder_" + side][0] + c * x - s * y, J["shoulder_" + side][1] + s * x + c * y)
    a, b = rp(J["shoulder_" + side]), rp(J["elbow_" + side])
    d = np.array(b) - np.array(a); d = d / np.hypot(*d)
    top_sign = -np.sign(d[0])          # bicep side is up in the flex pose
    gain = 0.78 if side == "R" else 0.52     # the right upper arm is cut smaller
    warped, (u, v, dd, perp, L) = warp_axis(flexed, a, b, top_sign,
                                            top_gain=gain, top_u=0.46, top_w=0.32,
                                            under_tuck=0.48, under_u=0.16, taper0=0.52, axial_tuck=0.055)
    warped = clean_alpha(warped, r=9)
    hw = halfwidths(warped, a, dd, perp, L)
    # bicep separation line under the peak + a vein over it
    pts, vein = [], []
    for uu in np.linspace(0.14, 0.86, 24):
        lo, hi = hw.get(round(uu * 20) / 20, (0, 0))
        top = hi if top_sign > 0 else lo
        pts.append(axis_point(a, dd, perp, L, uu, top * 0.52))
        vein.append(axis_point(a, dd, perp, L, uu, top * (0.80 + 0.05 * math.sin(uu * 22))))
    warped = ink_stroke(warped, pts, width=5, alpha=170)
    warped = ink_stroke(warped, vein[4:18], width=3.5, alpha=120)
    return rotate_about(warped, -rot, J["shoulder_" + side]), rot


def flex_forearm(spec, side):
    piece = "Forearm" + side
    p = spec["pieces"][piece]; J = spec["joints"]
    img = Image.open(os.path.join(HERE, p["file"])).convert("RGBA")
    canvas = place_on_canvas(img, p["offset"])
    rest = seg_angle(J["elbow_" + side], J["wrist_" + side])
    rot = FLEX[piece] - rest
    flexed = rotate_about(canvas, rot, J["elbow_" + side])
    th = math.radians(rot); c, s = math.cos(th), math.sin(th)
    def rp(pt):
        x, y = pt[0] - J["elbow_" + side][0], pt[1] - J["elbow_" + side][1]
        return (J["elbow_" + side][0] + c * x - s * y, J["elbow_" + side][1] + s * x + c * y)
    a, b = rp(J["elbow_" + side]), rp(J["wrist_" + side])
    d = np.array(b) - np.array(a); d = d / np.hypot(*d)
    outer_sign = -np.sign(d[0])        # forearm belly faces away from the head
    warped, (u, v, dd, perp, L) = warp_axis(flexed, a, b, outer_sign,
                                            top_gain=0.46 if side == 'R' else 0.34, top_u=0.38, top_w=0.34,
                                            under_tuck=0.10, under_u=0.5, taper0=0.64, axial_tuck=0.07)
    warped = clean_alpha(warped, r=13)
    hw = halfwidths(warped, a, dd, perp, L)
    pts = []
    for uu in np.linspace(0.10, 0.72, 20):
        lo, hi = hw.get(round(uu * 20) / 20, (0, 0))
        outer = hi if outer_sign > 0 else lo
        pts.append(axis_point(a, dd, perp, L, uu, outer * 0.45))
    warped = ink_stroke(warped, pts, width=4.5, alpha=150)
    return rotate_about(warped, -rot, J["elbow_" + side]), rot


# ---------------------------------------------------------------- hands
def capsule_mask(size, pts, width):
    """Thick polyline with round joints/caps, supersampled mask."""
    m = Image.new("L", (size[0] * SS, size[1] * SS), 0)
    d = ImageDraw.Draw(m)
    pts = [(x * SS, y * SS) for x, y in pts]
    d.line(pts, fill=255, width=round(width * SS), joint="curve")
    for x, y in pts:
        r = width * SS / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return m.resize(size, Image.LANCZOS)


def smooth_poly(pts, size):
    """Closed Catmull-Rom polygon mask, supersampled."""
    P = [np.array(p, float) for p in pts]
    out = []
    for i in range(len(P)):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for t in np.linspace(0, 1, 14, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    m = Image.new("L", (size[0] * SS, size[1] * SS), 0)
    ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in out], fill=255)
    return m.resize(size, Image.LANCZOS)


def skin_fill(size, fist_img):
    """The fist piece's own concept skin, spread over the new silhouette."""
    a = np.array(fist_img)
    skin = (a[..., 3] > 200) & (a[..., :3].sum(-1) > 330)   # skin, not ink/shadow
    ys, xs = np.nonzero(skin)
    crop = fist_img.crop((xs.min(), ys.min(), xs.max(), ys.max())).convert("RGB")
    # cover the hand box, mirror-tile so no hard seam, then soften
    scale = max(size[0] / crop.size[0], size[1] / crop.size[1]) * 1.6
    crop = crop.resize((round(crop.size[0] * scale), round(crop.size[1] * scale)), Image.BICUBIC)
    tex = Image.new("RGB", size)
    for yy in range(0, size[1], crop.size[1]):
        for xx in range(0, size[0], crop.size[0]):
            tex.paste(crop, (xx, yy))
    tex = tex.filter(ImageFilter.GaussianBlur(7))
    arr = np.array(tex).astype(np.float32)
    med = np.median(a[skin][:, :3], axis=0).astype(np.float32)
    arr = arr * 0.32 + med * 0.68          # concept skin tone, texture kept subtle
    arr = np.maximum(arr, med * 0.72)      # no ink/shadow patches from the fist crop
    # gentle form shading: light down the middle, darker at the edges
    gx = np.linspace(-1, 1, size[0])[None, :, None]
    gy = np.linspace(0, 1, size[1])[:, None, None]
    arr *= (1.04 - 0.13 * gx ** 2 - 0.05 * gy)
    return np.clip(arr, 0, 255)


def finish_hand(mask, fist_img, creases, nails, shadow_mask=None):
    """Texture + soft inner shadow + ink outline/creases over a silhouette."""
    size = mask.size
    m = ndi.gaussian_filter(np.array(mask).astype(np.float32) / 255.0, 2.2)
    m = np.clip((m - 0.32) / 0.36, 0, 1)
    rgb = skin_fill(size, fist_img)
    if shadow_mask is not None:      # fingers shadow the palm under them
        sh = np.array(shadow_mask.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255.0
        rgb *= (1 - 0.22 * sh[..., None])
    # edge shading just inside the outline (the concept's rim shade)
    inner = ndi.binary_erosion(m > 0.5, iterations=7)
    rim = (m > 0.5) & ~inner
    rgb[rim] *= 0.88
    out = np.concatenate([rgb, (m * 255)[..., None]], -1).astype(np.uint8)
    im = Image.fromarray(out, "RGBA")
    # ink outline: the silhouette's own edge band, concept ink weight
    edge = (ndi.binary_dilation(m > 0.5, iterations=2) & ~ndi.binary_erosion(m > 0.5, iterations=2))
    a = np.array(im).astype(np.float32)
    soft = ndi.gaussian_filter(edge.astype(np.float32), 1.1)
    a[..., :3] = a[..., :3] * (1 - soft[..., None]) + np.array(INK, np.float32) * soft[..., None]
    a[..., 3] = np.maximum(a[..., 3], soft * 255)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    for pts, w, al in creases:
        im = ink_stroke(im, pts, width=w, alpha=al)
    # nails: pale ovals with a thin ink rim
    big = Image.new("RGBA", (size[0] * SS, size[1] * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    for cx, cy, rx, ry, ang in nails:
        pts = [(cx + rx * math.cos(t) * math.cos(ang) - ry * math.sin(t) * math.sin(ang),
                cy + rx * math.cos(t) * math.sin(ang) + ry * math.sin(t) * math.cos(ang))
               for t in np.linspace(0, 2 * math.pi, 28)]
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=(238, 196, 168, 205),
                  outline=INK + (200,), width=round(1.6 * SS))
    im.alpha_composite(big.resize(size, Image.LANCZOS))
    return im


# canonical hand box: fingers up, wrist at (210, 470), left hand (thumb left)
BOX = (420, 500)
WRIST = (210, 470)


def tapered_finger(pts, w0, w1):
    """Finger silhouette tapering from base width w0 to tip width w1."""
    masks = []
    P = [np.array(p, float) for p in pts]
    # resample the polyline
    seg = [np.hypot(*(P[i + 1] - P[i])) for i in range(len(P) - 1)]
    total = sum(seg); samples = []
    for i in range(len(P) - 1):
        n = max(2, int(seg[i] / 14))
        for t in np.linspace(0, 1, n, endpoint=False):
            samples.append(P[i] + (P[i + 1] - P[i]) * t)
    samples.append(P[-1])
    acc = 0.0; prev = samples[0]
    for pt in samples:
        acc += np.hypot(*(pt - prev)); prev = pt
        w = w0 + (w1 - w0) * min(1.0, acc / total)
        masks.append(np.array(capsule_mask(BOX, [tuple(pt)], w)))
    return np.max(masks, 0)


def open_hand_mask():
    palm = smooth_poly([(152, 478), (132, 396), (120, 316), (130, 262), (168, 240),
                        (258, 238), (300, 258), (310, 322), (302, 404), (276, 478)], BOX)
    fingers = [  # (base x, tip x, tip y, width) index..pinky, thumb side first
        (152, 122, 96, 46), (200, 192, 54, 48), (248, 254, 74, 46), (290, 308, 128, 39)]
    masks = [np.array(palm)]
    for bx, tx, ty, w in fingers:
        mid = ((bx + tx) / 2, (262 + ty) / 2)
        masks.append(tapered_finger([(bx, 278), mid, (tx, ty + w * 0.30)], w, w * 0.78))
    masks.append(tapered_finger([(146, 378), (100, 316), (64, 248)], 56, 44))
    return Image.fromarray(np.max(masks, 0).astype(np.uint8), "L"), fingers


def _curve(pts, n=18):
    P = [np.array(p, float) for p in pts]
    if len(P) == 3:
        return [tuple((1 - t) ** 2 * P[0] + 2 * (1 - t) * t * P[1] + t ** 2 * P[2])
                for t in np.linspace(0, 1, n)]
    out = []
    for i in range(len(P) - 1):
        for t in np.linspace(0, 1, n // (len(P) - 1), endpoint=False):
            out.append(tuple(P[i] + (P[i + 1] - P[i]) * t))
    out.append(tuple(P[-1]))
    return out


def open_hand(fist_img):
    mask, fingers = open_hand_mask()
    creases = []
    for bx, tx, ty, w in fingers:
        for fy in (0.42, 0.68):
            y = ty + (252 - ty) * fy; x = tx + (bx - tx) * fy
            creases.append((_curve([(x - w * 0.30, y + 4), (x, y - 2), (x + w * 0.30, y + 4)]), 3.0, 140))
    for gx in (176, 224, 269):
        creases.append((_curve([(gx, 238), (gx + 2, 282), (gx, 318)]), 3.6, 180))
    creases += [(_curve([(148, 322), (204, 306), (272, 316)]), 3.4, 140),
                (_curve([(154, 374), (216, 362), (284, 374)]), 3.2, 120),
                (_curve([(138, 404), (172, 362), (198, 326)]), 3.6, 155),
                (_curve([(104, 330), (138, 356), (162, 398)]), 3.4, 150)]   # thumb edge
    # palm faces the viewer, so no fingernails show on an open hand
    return finish_hand(mask, fist_img, creases, [])


def grab_hand(fist_img):
    palm = smooth_poly([(148, 478), (124, 394), (114, 314), (128, 258), (170, 236),
                        (264, 234), (306, 256), (316, 326), (306, 408), (280, 478)], BOX)
    # curled fingers: up from the knuckles, bending down toward the viewer,
    # tips hooking in over the palm (a reaching grab, not a fist)
    fingers = [(150, 116, 150, 50), (200, 190, 126, 52), (250, 260, 134, 50), (292, 314, 172, 43)]
    masks = [np.array(palm)]; shadow = []
    for bx, tx, ty, w in fingers:
        seg = tapered_finger([(bx, 272), ((bx + tx) / 2, 196), (tx, ty + 30),
                              (tx + (210 - tx) * 0.16, ty + 58)], w, w * 0.80)
        masks.append(seg); shadow.append(seg)
    thumb = tapered_finger([(142, 404), (204, 366), (268, 350)], 58, 46)  # opposed across palm
    masks.append(thumb); shadow.append(thumb)
    mask = Image.fromarray(np.max(masks, 0).astype(np.uint8), "L")
    sh = Image.fromarray(np.max(shadow, 0).astype(np.uint8), "L")
    sh2 = Image.new("L", BOX, 0); sh2.paste(sh, (0, 30))
    creases = []
    for bx, tx, ty, w in fingers:
        creases.append((_curve([(tx - w * 0.34, ty + 56), (tx, ty + 46), (tx + w * 0.34, ty + 56)]), 3.8, 190))
        creases.append((_curve([(bx - w * 0.32, 258), (bx, 250), (bx + w * 0.32, 258)]), 3.4, 160))
    for gx in (175, 225, 271):
        creases.append((_curve([(gx, 232), (gx, 284)]), 3.6, 180))
    creases += [(_curve([(148, 428), (216, 412), (288, 424)]), 3.2, 120),
                (_curve([(146, 380), (208, 342), (270, 328)]), 3.8, 180),   # thumb top edge
                (_curve([(150, 428), (212, 390), (274, 372)]), 3.6, 165)]   # thumb lower edge
    nails = [(tx + (210 - tx) * 0.10, ty + 54, w * 0.20, 8, 0.0) for bx, tx, ty, w in fingers]
    nails.append((262, 350, 10, 8, 1.25))
    return finish_hand(mask, fist_img, creases, nails, shadow_mask=sh2)


def hand_to_rest(hand_img, spec, side):
    """Canonical fingers-up hand -> rest frame: fingers continue the forearm
    direction, palm base on the wrist pivot. Right hand is the mirror."""
    J = spec["joints"]
    if side == "R":
        hand_img = hand_img.transpose(Image.FLIP_LEFT_RIGHT)
    d = np.array(J["wrist_" + side], float) - np.array(J["elbow_" + side], float)
    d = d / np.hypot(*d)
    # canonical up (0,-1) -> d ; rotation clockwise on screen
    rot = math.degrees(math.atan2(d[0], -d[1])) * -1
    # check: rotating (0,-1) clockwise by rot gives (sin rot, -cos rot) == d
    rot = math.degrees(math.asin(max(-1, min(1, d[0]))))
    if d[1] > 0:
        rot = 180 - rot
    scale = 0.60
    scaled = hand_img.resize((round(BOX[0] * scale), round(BOX[1] * scale)), Image.LANCZOS)
    canvas = Image.new("RGBA", (1120, 2240), (0, 0, 0, 0))
    wx, wy = J["wrist_" + side]
    # palm base sits a little back over the wristband
    bx, by = wx - d[0] * 26, wy - d[1] * 26
    canvas.alpha_composite(scaled, (round(bx - WRIST[0] * scale), round(by - WRIST[1] * scale)))
    return rotate_about(canvas, rot, (bx, by)), rot, scale


def crop_alpha(im, pad=3):
    bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    bb = (max(0, bb[0] - pad), max(0, bb[1] - pad),
          min(im.size[0], bb[2] + pad), min(im.size[1], bb[3] + pad))
    return im.crop(bb), [bb[0], bb[1]]


def main():
    spec = json.load(open(os.path.join(HERE, "rig_v3.json")))
    os.makedirs(os.path.join(HERE, "swaps"), exist_ok=True)
    made = {}
    for side in "LR":
        for kind, fn in (("UpperArm", flex_upper_arm), ("Forearm", flex_forearm)):
            name = f"{kind}{side}_flex"
            im, rot = fn(spec, side)
            crop, off = crop_alpha(im)
            crop.save(os.path.join(HERE, "swaps", name + ".png"))
            made[name] = {"piece": kind + side, "file": f"swaps/{name}.png", "offset": off,
                          "source": f"parts/{kind}{side}.png warped in the flex pose "
                                    f"(make_flex_swaps_v3.py), no flex drawing in the concepts",
                          "flex_pose_deg": FLEX[kind + side], "turn_deg": round(rot, 1)}
            print(name, crop.size, off)
        fist = Image.open(os.path.join(HERE, spec["pieces"]["Hand" + side]["file"])).convert("RGBA")
        for kind, fn in (("open", open_hand), ("grab", grab_hand)):
            name = f"Hand{side}_{kind}"
            im, rot, scale = hand_to_rest(fn(fist), spec, side)
            crop, off = crop_alpha(im)
            crop.save(os.path.join(HERE, "swaps", name + ".png"))
            made[name] = {"piece": "Hand" + side, "file": f"swaps/{name}.png", "offset": off,
                          "source": "brotheman-v2 Hand_Open reference shape; skin/ink from "
                                    f"parts/Hand{side}.png (make_flex_swaps_v3.py)",
                          "turn_deg": round(rot, 1), "scale": scale}
            print(name, crop.size, off)
    spec.setdefault("swaps", {}).update(made)
    json.dump(spec, open(os.path.join(HERE, "rig_v3.json"), "w"), indent=1)
    print("rig_v3.json swaps:", sorted(spec["swaps"]))


if __name__ == "__main__":
    main()
