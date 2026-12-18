"""Purple Lot colour key + lighting pass (CJ-PL-05 "LIGHTING SHIFT").

Owner 2026-12-18: when he hits the button the purple streetlight has to
colour-key, hue-shift and relight the WHOLE lot and everything in it, not a
slight tint on the background. This module is that pass, built from the
repo's own colour-key / lighting system, in its compositing order
(cape-jones-rig/COLOR-KEY-VFX-STACK-10.md):

  Background -> colour key -> character -> rim -> glow/bloom -> volumetric
  cone -> LUT -> delivery

Lighting level (cape-jones-rig/LIGHTING-LEVELS-0-5.md, Marq's own 0-3 plus
the 4-5 extension): the purple state is graded at colored Level 5, the
sodium state at colored Level 2.

- COLOUR KEY: the owner's own colour-key sheet,
  cape-jones-rig/showcase/color-key-lighting-conditions.jpg. Panel 4
  (purple) is the target: suit lilac, room deep violet. The key-light colour
  is MEASURED from that sheet (suit in the purple panel / suit in the
  daylight panel), not picked by eye. Panel 2 (night city) gives the
  pre-click night key; the sodium lamp adds amber on its side.
- BACKGROUND RELIGHT: the plate is gradient-mapped through the key ramp
  (every colour in the lot, sky, cars, ground, lines and the old orange
  puddles takes the key's hue), then the light pool, the volumetric cone
  under the lamp (god rays: Level 3) and the lamp bloom are added from the
  plate's own light layers (purple-lot-layered-v2/light/).
- CHARACTER: the figure is lit by the measured key light (multiply in
  linear light), stronger on the lamp side, with a purple light wrap (colour
  bleed) on the lamp edge before the rim.
- LUT: the approved base LUT set (cape-jones-rig/showcase/luts-30, approved
  30/30 on 2026-10-31): lut-04-purple after the click, lut-08-warm-lamp
  before it, as a partial mix (Level 1 is in every level above it).
- THE CLICK: the broken streetlight stutters on (two flickers on twos), then
  holds with a slow hum.

Nothing here opens any Cartoon Network file.
"""
import math
import os

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
LIGHT = os.path.join(REPO, "production", "2d-parking-lot", "purple-lot-layered-v2", "light")
KEY_SHEET = os.path.join(REPO, "cape-jones-rig", "showcase", "color-key-lighting-conditions.jpg")
LUTS = os.path.join(REPO, "cape-jones-rig", "showcase", "luts-30")

LAMP_HEAD = (1653, 212)          # broken streetlight head on the 2048x1152 plate
LAMP_GROUND = (1700, 760)        # centre of its pool on the ground


def srgb_to_lin(x):
    x = np.asarray(x, np.float32) / 255.0
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055) * 255.0


# ------------------------------------------------------------- the key
_key = {}


def measured_keys():
    """Key-light colours measured from the owner's colour-key sheet: the
    white suit's thigh in each panel over the same spot in daylight."""
    if _key:
        return _key
    a = np.asarray(Image.open(KEY_SHEET).convert("RGB"), np.float32)
    panels = [2, 362, 720, 1077, 1437]          # panel x on the 1792-wide sheet

    def thigh(i):
        x0 = panels[i]
        return a[560:600, x0 + 140:x0 + 160].reshape(-1, 3).mean(0)

    def patch(i, y0, y1, dx0, dx1):
        x0 = panels[i]
        return a[y0:y1, x0 + dx0:x0 + dx1].reshape(-1, 3).mean(0)
    day = srgb_to_lin(thigh(0))
    _key["purple"] = srgb_to_lin(thigh(3)) / day       # suit lilac under the purple key
    _key["night"] = srgb_to_lin(thigh(1)) / day        # suit under the night-city key
    _key["warm"] = srgb_to_lin(thigh(2)) / day         # suit under the warm-lamp key
    _key["purple_bg"] = patch(3, 200, 260, 10, 60)     # deep violet room
    _key["purple_floor"] = patch(3, 740, 780, 20, 80)  # lit purple floor
    return _key


def ramp(L, stops):
    """Gradient map: L (0..1) through [(pos, rgb)] stops, rgb in sRGB."""
    pos = np.array([p for p, _ in stops], np.float32)
    cols = np.array([c for _, c in stops], np.float32)
    out = np.empty(L.shape + (3,), np.float32)
    for i in range(3):
        out[..., i] = np.interp(L, pos, cols[:, i])
    return out


def purple_stops():
    k = measured_keys()
    bg, floor = k["purple_bg"], k["purple_floor"]
    lilac = lin_to_srgb(k["purple"] * 0.92)            # the suit's lilac, lit
    return [(0.00, (6, 1, 16)), (0.10, tuple(bg)), (0.30, tuple(floor * 1.25)),
            (0.55, (122, 70, 205)), (0.80, tuple(lilac)), (1.00, (246, 232, 255))]


# ------------------------------------------------------------- LUTs
_luts = {}


def load_cube(name):
    if name not in _luts:
        rows, n = [], None
        for line in open(os.path.join(LUTS, name)):
            s = line.strip()
            if not s or s.startswith("#") or s.startswith("DOMAIN"):
                continue
            if s.startswith("LUT_3D_SIZE"):
                n = int(s.split()[1])
                continue
            rows.append([float(v) for v in s.split()[:3]])
        _luts[name] = np.array(rows, np.float32).reshape(n, n, n, 3)    # [b][g][r]
    return _luts[name]


def apply_lut(rgb, name, amount):
    """Trilinear .cube lookup on sRGB 0..255, mixed by amount."""
    lut = load_cube(name)
    n = lut.shape[0]
    x = np.clip(rgb / 255.0, 0, 1) * (n - 1)
    i0 = np.floor(x).astype(np.int32)
    i1 = np.minimum(i0 + 1, n - 1)
    f = x - i0
    r0, g0, b0 = i0[..., 0], i0[..., 1], i0[..., 2]
    r1, g1, b1 = i1[..., 0], i1[..., 1], i1[..., 2]
    fr, fg, fb = f[..., 0:1], f[..., 1:2], f[..., 2:3]
    c = (lut[b0, g0, r0] * (1 - fr) + lut[b0, g0, r1] * fr) * (1 - fg) + \
        (lut[b0, g1, r0] * (1 - fr) + lut[b0, g1, r1] * fr) * fg
    d = (lut[b1, g0, r0] * (1 - fr) + lut[b1, g0, r1] * fr) * (1 - fg) + \
        (lut[b1, g1, r0] * (1 - fr) + lut[b1, g1, r1] * fr) * fg
    out = (c * (1 - fb) + d * fb) * 255.0
    return rgb * (1 - amount) + out * amount


# ------------------------------------------------------------- the plate
def _layer(name):
    a = np.asarray(Image.open(os.path.join(LIGHT, name)).convert("RGBA"), np.float32)
    return a[..., :3], a[..., 3:] / 255.0


def cone_mask(size):
    """Volumetric cone from the lamp head to the ground (god rays)."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hx, hy = LAMP_HEAD
    t = np.clip((yy - hy) / (900.0 - hy), 0, 1)
    half = 30 + 520 * t
    cx = hx + (LAMP_GROUND[0] - hx) * t
    m = np.clip(1 - np.abs(xx - cx) / half, 0, 1) ** 1.6 * (yy > hy)
    m *= (1 - 0.55 * t)                                 # fades toward the ground
    img = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))
    return np.asarray(img, np.float32)[..., None] / 255.0


_plates = {}


def keyed_plate(base_sodium, state):
    """The relit 2048x1152 plate for 'sodium' or 'purple' (cached)."""
    if state in _plates:
        return _plates[state]
    src = np.asarray(base_sodium.convert("RGB"), np.float32)
    if state == "sodium":
        out = src.copy()
        rgb, a = _layer("light_pool_sodium.png")
        out = out + rgb * a * 0.45                      # pool reads on the ground
        out = apply_lut(np.clip(out, 0, 255), "lut-08-warm-lamp.cube", 0.20)
    else:
        lin = srgb_to_lin(src)
        L = (0.2126 * lin[..., 0] + 0.7152 * lin[..., 1] + 0.0722 * lin[..., 2])
        L = np.clip(L, 0, 1) ** (1 / 2.2)               # perceptual
        lo, hi = np.percentile(L, 1.0), np.percentile(L, 99.7)
        L = np.clip((L - lo) / (hi - lo), 0, 1) ** 0.85  # keep the plate's detail under the key
        keyed = ramp(L, purple_stops())
        out = src * 0.10 + keyed * 0.90                 # whole lot takes the key
        # sky block purple (board CJ-PL-05): top of frame washed to the key
        h = out.shape[0]
        sky = np.clip(1 - np.arange(h, dtype=np.float32) / 420.0, 0, 1)[:, None, None]
        out = out * (1 - 0.35 * sky) + np.array([58, 18, 118], np.float32) * 0.35 * sky
        rgb, a = _layer("light_pool_purple.png")        # the pool, from the plate's own layer
        pool = a * 2.6
        out = out + (np.array([190, 120, 255], np.float32) - out * 0.25) * np.clip(pool, 0, 1) * 0.75
        out = out + np.array([150, 90, 255], np.float32) * cone_mask((src.shape[1], src.shape[0])) * 0.33
        out = apply_lut(np.clip(out, 0, 255), "lut-04-purple.cube", 0.30)
    _plates[state] = np.clip(out, 0, 255)
    return _plates[state]


def lamp_glow(state, strength):
    """Lamp bloom from the plate's own glow layer, plus a hot core."""
    key = ("glow", state)
    if key not in _plates:
        rgb, a = _layer("lamp_glow_%s.png" % state)
        w, h = a.shape[1], a.shape[0]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt((xx - LAMP_HEAD[0]) ** 2 + ((yy - LAMP_HEAD[1]) * 1.6) ** 2)
        core = np.exp(-(d / 26.0) ** 2)[..., None]
        halo = np.exp(-(d / 140.0) ** 2)[..., None]
        col = np.array([255, 170, 90] if state == "sodium" else [175, 110, 255], np.float32)
        _plates[key] = rgb * a * 1.4 + col * halo * 0.55 + np.array([255, 245, 255], np.float32) * core * 0.9
    return _plates[key] * strength


def lamp_level(f):
    """The click (f206): the broken lamp stutters on, then hums."""
    if f < 206:
        return 0.0, 1.0
    seq = {206: 1.0, 207: 1.0, 208: 0.25, 209: 0.25, 210: 1.15, 211: 1.15, 212: 0.55, 213: 0.55}
    level = seq.get(f, 1.0)
    hum = 1.0 + 0.04 * math.sin(2 * math.pi * f / 9.0)
    return level, hum


def plate_for(base_sodium, f):
    """Full relit plate for frame f (before the camera crop)."""
    level, hum = lamp_level(f)
    sod = keyed_plate(base_sodium, "sodium")
    if level <= 0:
        return Image.fromarray(np.clip(sod + lamp_glow("sodium", 0.6), 0, 255).astype(np.uint8))
    pur = keyed_plate(base_sodium, "purple")
    t = min(1.0, level)
    out = sod * (1 - t) + pur * t + lamp_glow("purple", level * hum)
    if level > 1:
        out = out * (1 + 0.12 * (level - 1) / 0.15)    # over-bright flash
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# ------------------------------------------------------------- the character
def key_figure(fig, f):
    """Light the figure canvas with the key: multiply by the measured key
    light (linear), stronger on the lamp side (screen right), plus the
    purple light wrap on the lamp edge."""
    level, hum = lamp_level(f)
    k = measured_keys()
    arr = np.asarray(fig, np.float32)
    a = arr[..., 3:] / 255.0
    lin = srgb_to_lin(arr[..., :3])
    w = arr.shape[1]
    ys, xs = np.nonzero(arr[..., 3] > 0)
    if len(xs) == 0:
        return fig
    x0, x1 = xs.min(), xs.max()
    side = np.clip((np.arange(w, dtype=np.float32) - x0) / max(1, x1 - x0), 0, 1)[None, :, None]
    night = k["night"]
    sod_light = night * (0.78 + 0.22 * side) + np.array([0.30, 0.17, 0.05]) * side   # amber from the lamp side
    pur_light = k["purple"] * (0.80 + 0.20 * side) * hum
    t = min(1.0, level)
    light = sod_light * (1 - t) + pur_light * t
    if level > 1:
        light = light * (1 + 0.10 * (level - 1) / 0.15)
    out = lin * light
    # light wrap / colour bleed (Level 2): edge band on the lamp side only
    alpha = Image.fromarray((a[..., 0] * 255).astype(np.uint8))
    inner = np.asarray(alpha.filter(ImageFilter.MinFilter(7)), np.float32) / 255.0
    band = np.clip(a[..., 0] - inner, 0, 1)[..., None] * side
    wrap = srgb_to_lin(np.array([200, 130, 255]) if t > 0 else np.array([255, 170, 90]))
    out = out * (1 - band * 0.45) + wrap * band * 0.45 * (0.6 + 0.4 * t)
    res = np.concatenate([lin_to_srgb(out), arr[..., 3:]], axis=-1)
    return Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), "RGBA")


def finish(frame_rgb, f):
    """Level 5 finishing on the composited frame: highlight bloom after the
    click (the purple light blooms off the suit and the lamp)."""
    level, _ = lamp_level(f)
    if level <= 0:
        return frame_rgb
    arr = np.asarray(frame_rgb, np.float32)
    lum = arr.max(-1, keepdims=True)
    hi = np.clip((lum - 170) / 85.0, 0, 1) * arr
    bloom = np.asarray(Image.fromarray(hi.astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32)
    tint = np.array([0.85, 0.6, 1.0], np.float32)
    out = 255 - (255 - arr) * (255 - bloom * tint * 0.55 * min(1.0, level)) / 255.0   # screen
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
