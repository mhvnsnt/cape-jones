"""BROTHERMAN Rig Jones 3 face swaps: blinks and a drawn mouth set.

Swaps are drawn onto the Head piece in the concept's own line style (no lips
or eyelid pieces pasted on top; owner rule 2026-12-18 for Cape Jones' mouth,
applied here too). The painted grin is the rest shape. For any other shape
the painted mouth is covered with the head's own skin (nearest skin pixel,
softened), the new shape is drawn with the art's ink, and the blond
horseshoe mustache stays on top because the drawing is masked by the
mustache's own pixels.

All coordinates are concept px (brotherman-v3-exact-bald-top.webp), the same
space as rig_v3.json. Head.png sits at its offset in that space.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

INK = (24, 20, 26, 255)
GUM = (70, 18, 24, 255)
TONGUE = (196, 92, 92, 255)
TEETH = (250, 247, 240, 255)
SS = 4

# measured on the concept at 4x (grid crops in the process doc)
MOUTH_C = (543.0, 427.0)          # centre of the painted grin
MOUTH_ZONE = [(493, 418), (594, 418), (594, 448), (570, 462), (515, 462), (493, 448)]
EYES = {"R": {"c": (489.0, 344.0), "rx": 26, "ry": 13, "tilt": 0.0},
        "L": {"c": (577.0, 335.0), "rx": 23, "ry": 12, "tilt": -0.12}}
MOUTHS = ("rest", "closed", "smile", "A", "E", "O", "TH")
EYELIDS = ("open", "half", "closed")


def _q(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [i / n for i in range(n + 1)]]


def _blond(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (r > 170) & (g > 140) & (b < 150) & (g - b > 50) & (r - g < 70)


def _hairish(a):
    """Blond hair and its gold shading strokes (the mustache's lower edge, the
    repainted sides). Skin has r-g above ~75; hair stays below."""
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (r > 120) & (r - g < 66) & (g - b > 38) & (a[..., 3] > 200)


def _line(a):
    return a[..., :3].astype(int).sum(-1) < 200


def _skin_fill(a, zone, keep):
    """Fill `zone` (minus `keep`) with the nearest skin pixel outside it, softened."""
    r, g, b = (a[..., k].astype(int) for k in range(3))
    skin = ((a[..., 3] > 200) & ~zone & ~_blond(a) & (r > 190) & (g > 110) & (g < 185)
            & (b < 150) & (r - b > 70) & (r - g > 62))
    _, (iy, ix) = ndimage.distance_transform_edt(~skin, return_indices=True)
    fill = a[iy, ix, :3].astype(float)
    soft = np.stack([ndimage.gaussian_filter(fill[..., k], 5) for k in range(3)], -1)
    # feathered edge: full cover inside the zone, blended over 3px outside it
    w = np.clip(ndimage.gaussian_filter(zone.astype(float), 1.5) * 2.0, 0, 1)
    w[zone] = 1.0
    w[keep] = 0.0
    a[..., :3] = (a[..., :3] * (1 - w[..., None]) + soft * w[..., None]).astype(np.uint8)
    return a


def _mask(size, poly, off):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([(x - off[0], y - off[1]) for x, y in poly], fill=255)
    return np.array(m) > 0


def mouth_shape(name):
    """(open polygon or None, ink polylines), relative to MOUTH_C, concept px."""
    sx, sy = 2.1, 1.25
    def S(seq):
        return [(x * sx, y * sy) for x, y in seq]
    poly, lines = None, []
    if name == "closed":
        lines = [S(_q((-15, 4), (0, 7.5), (15, 4))), S(_q((-7, 18), (0, 19.5), (7, 18)))]
    elif name == "smile":
        lines = [S(_q((-16, 1), (0, 11), (16, 1))), S([(-14.5, -0.5), (-17.5, 3)]),
                 S([(14.5, -0.5), (17.5, 3)]), S([(-6, 19), (7, 19)])]
    elif name == "A":
        top = _q((-15, -4), (0, -6), (15, -4)); bot = _q((15, -4), (0, 36), (-15, -4))
        poly = S(top + bot); lines = [poly + [poly[0]]]
    elif name == "E":
        top = _q((-17, -4), (0, -5), (17, -4)); bot = _q((17, -4), (0, 20), (-17, -4))
        poly = S(top + bot); lines = [poly + [poly[0]]]
    elif name == "O":
        top = _q((-9, -3), (0, -10), (9, -3)); bot = _q((9, -3), (0, 30), (-9, -3))
        poly = S(top + bot); lines = [poly + [poly[0]]]
    elif name == "TH":
        top = _q((-14, -4), (0, -5), (14, -4)); bot = _q((14, -4), (0, 13), (-14, -4))
        poly = S(top + bot); lines = [poly + [poly[0]], S([(-8, 16), (9, 16)])]
    return poly, lines


_MUS = {}


def _mustache_sides(size, off):
    """The mustache sides as repainted by mustache_v3.py (work/mustache_hair.png),
    in Head piece coordinates. Mouth shapes never paint over them."""
    import os
    key = (size, tuple(off))
    if key not in _MUS:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work", "mustache_hair.png")
        m = np.zeros((size[1], size[0]), bool)
        if os.path.exists(p):
            full = np.array(Image.open(p)) > 127
            x0, y0 = off
            m = full[y0:y0 + size[1], x0:x0 + size[0]]
        _MUS[key] = m
    return _MUS[key]


def apply(head, off, mouth="rest", eyes="open"):
    """Return a copy of the Head piece (RGBA, at concept offset `off`) with the
    mouth shape and eyelid state drawn."""
    if mouth in (None, "rest") and eyes in (None, "open"):
        return head
    a = np.array(head.convert("RGBA")).copy()
    over = Image.new("RGBA", (head.size[0] * SS, head.size[1] * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    W = max(2, round(2.6 * SS))
    # the mustache and its own ink outline stay as drawn, on top of everything
    keep = ndimage.binary_dilation(_blond(a), iterations=5) & (_blond(a) | _line(a))
    keep = ndimage.binary_fill_holes(keep) & ~_mask(head.size, MOUTH_ZONE, off) | _blond(a)
    keep |= _mustache_sides(head.size, off)          # the repainted hair sides, strands and ink
    hair = ndimage.binary_opening(_hairish(a), iterations=1)
    keep |= hair | (ndimage.binary_dilation(hair, iterations=3) & _line(a))

    def P(seq, c=(0, 0)):
        return [((c[0] + x - off[0]) * SS, (c[1] + y - off[1]) * SS) for x, y in seq]

    if mouth not in (None, "rest"):
        zone = _mask(head.size, MOUTH_ZONE, off)
        a = _skin_fill(a, zone, keep)
        poly, lines = mouth_shape(mouth)
        if poly:
            d.polygon(P(poly, MOUTH_C), fill=GUM)
            inner = Image.new("L", over.size, 0)
            ImageDraw.Draw(inner).polygon(P(poly, MOUTH_C), fill=255)
            det = Image.new("RGBA", over.size, (0, 0, 0, 0))
            dd = ImageDraw.Draw(det)
            ys = [y for _, y in poly]; yt, yb = min(ys), max(ys)
            if mouth in ("A", "E", "TH"):
                dd.rectangle(P([(-40, yt - 2), (40, yt + (yb - yt) * (0.28 if mouth == "A" else 0.45))], MOUTH_C), fill=TEETH)
            if mouth in ("A", "O"):
                dd.ellipse(P([(-12, yb - 9), (12, yb + 6)], MOUTH_C), fill=TONGUE)
            if mouth == "TH":
                dd.ellipse(P([(-8, yt + 4), (8, yb + 5)], MOUTH_C), fill=TONGUE)
            det.putalpha(Image.fromarray(np.minimum(np.array(det.getchannel("A")), np.array(inner))))
            over.alpha_composite(det)
        for ln in lines:
            d.line(P(ln, MOUTH_C), fill=INK, width=W, joint="curve")

    if eyes in ("half", "closed"):
        for s, e in EYES.items():
            cx, cy = e["c"]; rx, ry = e["rx"], e["ry"]
            ell = [(cx + rx * np.cos(t), cy + ry * np.sin(t) + e["tilt"] * rx * np.cos(t))
                   for t in np.linspace(0, 2 * np.pi, 48)]
            zone = _mask(head.size, ell, off)
            if eyes == "half":
                yy = np.arange(head.size[1])[:, None] + off[1]
                zone &= yy < cy + 1
            a = _skin_fill(a, zone, keep)
            yl = cy + (ry * 0.55 if eyes == "closed" else 0.0)
            lid = [(cx - rx - 2, cy + e["tilt"] * -rx), (cx, yl + (5 if eyes == "closed" else -3)),
                   (cx + rx + 2, cy + e["tilt"] * rx)]
            d.line(P(_q(*lid)), fill=INK, width=W, joint="curve")
            if eyes == "closed":   # lash crease under the lid, the art's crow's-feet weight
                d.line(P(_q((cx - rx * 0.6, yl + 8), (cx, yl + 11), (cx + rx * 0.6, yl + 8))),
                       fill=(24, 20, 26, 150), width=max(1, round(1.4 * SS)), joint="curve")

    over = over.resize(head.size, Image.LANCZOS)
    oa = np.array(over)
    oa[..., 3] = np.where(keep, 0, oa[..., 3])         # mustache stays on top
    out = Image.fromarray(a)
    out.alpha_composite(Image.fromarray(oa))
    return out
