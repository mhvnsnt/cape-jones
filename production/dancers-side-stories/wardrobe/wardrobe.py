#!/usr/bin/env python3
"""Dancers wardrobe: different CUTS, moving Chowder texture, outfit trope.
Owner Dec 20 14:50 CST: moving Chowder patterns/textures on clothes, outfit
consistent per scene, changes off-camera as a trope (one/two/all change,
matching or similar-colorway sets, never random), different cuts/vibes/
colours/textures swapped in the rigs (not same cut recolored), texture
always moves behind linework and shadows. Character language.

How it works
- Approved rigs only (Velvet/Roxie golden, Sable only rig). Outfit pieces
  swap INTO the rig's own slots (same pivot/parent/z/scale/pegging) or are
  overlay pieces pegged to a slot transform (coat/skirt/gown) at a written
  z. Anatomy, body linework and cel shadows are preserved: only outfit
  fill is recoloured, luminance-mapped with baked print median-cleaned.
- Cuts change the SILHOUETTE: spy catsuit covers legs (pants pieces),
  detective trench adds a flared coat overlay + collar, disco dress adds a
  pleated mini skirt overlay, evening gown adds a long skirt overlay,
  varsity cheer crops the top to a midriff and adds a pleated skirt.
- Chowder Unmoving Plaid: her identity print (Velvet cheetah spots, Roxie
  tiger stripes, Sable snow-leopard spots, seed 19) is sampled in FINAL
  FRAME coordinates, masked to outfit fill only, shaded by the outfit's
  own luminance so shadows sit over it; ink linework is never patterned.
  Body dances through the pattern: pattern fixed to screen, clothes move.
- Trope state machine (scene.py): outfit_state is constant inside a beat;
  changes happen only on a cut (off camera), who changes is written per
  beat (one / two / all), matching and similar-colorway sets are named.
"""
import importlib.util, json, math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.dirname(os.path.abspath(__file__))
# canonical rigs: repo layout first, then local mask lane, then old lane
for _cand in (os.path.join(ROOT, '..', '..', 'cold-open-pensive-window', 'rigs-golden'),
              os.path.join(ROOT, '..', 'rigs'),
              os.path.expanduser('~/workspace/cape-dancers-chowder-mask-dec20/rigs'),
              os.path.expanduser('~/workspace/cape-dancers-chowder-dec20')):
    if os.path.exists(os.path.join(_cand, 'velvet', 'rig.py')):
        RIGROOT = os.path.normpath(_cand); break
GIRLS = ('velvet', 'roxie', 'sable')

def load_rig(name):
    spec = importlib.util.spec_from_file_location(name + '_rig', f'{RIGROOT}/{name}/rig.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

RIGS = {n: load_rig(n) for n in GIRLS}
INK_LUM = 70

# VISIBLE-OUTFIT MASK LAW (owner Dec20 15:56 CST): pattern/masking lives
# BEHIND/WITHIN clothing only, never covering rig/body parts. Owner map
# stamped in z-order as pieces composite: 1 = outfit fill is topmost
# visible surface, 2 = body/hair/hand/ink/other is topmost. Mask is
# owner==1 minus dilated ink, so an arm/hand/hair over the outfit is
# never spotted. Union-of-torso mask + post-composite stamp is banned.
def _stamp_owner(owner, layer, outfit_sub=None):
    if layer is None: return owner
    lay, (x0, y0, x1, y1) = layer
    vis = lay[..., 3] > 128
    sub = owner[y0:y1, x0:x1]
    sub[vis] = 2
    if outfit_sub is not None:
        sub[vis & outfit_sub] = 1
    owner[y0:y1, x0:x1] = sub
    return owner

def _visible_outfit_mask(base, owner):
    mask = owner == 1
    a = base[..., 3] / 255.0
    rgb = np.where(a[..., None] > 0.05, base[..., :3] / np.maximum(a[..., None], 0.05), 0)
    ink = (rgb.mean(axis=2) < 70) & (a > 0.5)
    if ink.any():
        mask &= ~ndimage.binary_dilation(ink, iterations=1)
    return mask


# cut definitions: kind drives silhouette construction; colors per girl are
# her own colourway; 'matching' colourway is the similar/matching set used
# when the trope beat says matching (same family, per-girl tint).
CUTS = {
 'spy-catsuit': dict(kind='catsuit', detail='zipper+belt+pants',
   colors={'velvet': (16, 132, 92), 'roxie': (190, 28, 56), 'sable': (104, 56, 184)},
   matching={'velvet': (14, 128, 128), 'roxie': (20, 140, 140), 'sable': (10, 116, 124)},
   trim=(240, 220, 120)),
 'detective-trench': dict(kind='trench', detail='coat overlay+collar+belt+buttons',
   colors={'velvet': (172, 136, 88), 'roxie': (146, 114, 80), 'sable': (192, 160, 112)},
   matching={'velvet': (168, 132, 86), 'roxie': (158, 124, 82), 'sable': (178, 142, 94)},
   trim=(70, 48, 30)),
 'disco-dress': dict(kind='disco', detail='pleated mini skirt overlay+sash',
   colors={'velvet': (216, 38, 156), 'roxie': (18, 166, 186), 'sable': (238, 176, 28)},
   matching={'velvet': (196, 40, 170), 'roxie': (214, 52, 164), 'sable': (226, 66, 150)},
   trim=(255, 245, 220)),
 'evening-gown': dict(kind='gown', detail='long skirt overlay+slit+sash',
   colors={'velvet': (96, 20, 120), 'roxie': (140, 16, 44), 'sable': (20, 60, 140)},
   matching={'velvet': (84, 24, 128), 'roxie': (96, 30, 122), 'sable': (72, 36, 134)},
   trim=(240, 220, 150)),
 'varsity-cheer': dict(kind='cheer', detail='cropped top midriff+pleated skirt+stripes',
   colors={'velvet': (240, 200, 30), 'roxie': (220, 40, 40), 'sable': (40, 90, 220)},
   matching={'velvet': (238, 238, 240), 'roxie': (244, 244, 246), 'sable': (232, 234, 238)},
   trim=(30, 30, 60)),
}
MARK = {'cheetah': (62., 34, 12), 'tiger': (38., 20, 10), 'snow-leopard': (102., 108, 116)}

def outfit_pixels(mod, img):
    rgb = img[..., :3]; a = img[..., 3] > 128
    kind = mod.SPEC['chowder_outfit']['pattern']
    if kind == 'tiger':
        m = (rgb[..., 0] > 150) & (rgb[..., 1] > 70) & (rgb[..., 1] < 175) & (rgb[..., 2] < 125)
    elif kind == 'snow-leopard':
        m = (rgb.min(axis=2) > 145) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 70)
    else:
        m = (rgb[..., 0] > 170) & (rgb[..., 1] > 110) & (rgb[..., 2] < 110)
    return m & a

def skin_sample(mod, girl):
    """Median skin tone from her forearm piece (non-ink opaque)."""
    src = np.asarray(Image.open(f'{RIGROOT}/{girl}/parts/forearm_L.png').convert('RGBA')).astype(float)
    m = (src[..., 3] > 200) & (src[..., :3].mean(axis=2) > INK_LUM)
    return np.median(src[..., :3][m], axis=0)

def recolor(src, mask, base):
    """Luminance-mapped recolor of mask pixels; baked print median-cleaned
    out of the shade map so cel shadow stays, print does not double."""
    out = src.copy()
    lum = src[..., :3].mean(axis=2)
    ref = np.median(lum[mask]) if mask.any() else 128.0
    shade = ndimage.median_filter(np.clip(lum / max(ref, 1), 0.3, 1.4), size=9)
    ink = lum < INK_LUM
    m = mask & ~ink
    out[..., :3][m] = np.clip(np.array(base, float)[None, :] * shade[m][:, None], 0, 255)
    return out, m

def torso_piece(mod, girl, piece, cut, colorway='own'):
    src = np.asarray(Image.open(f'{RIGROOT}/{girl}/parts/{piece}.png').convert('RGBA')).astype(float)
    mask = outfit_pixels(mod, src)
    base = CUTS[cut][colorway if colorway == 'matching' else 'colors'][girl]
    out, fill = recolor(src, mask, base)
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    ys, xs = np.where(mask)
    trim = CUTS[cut]['trim'] + (255,); kind = CUTS[cut]['kind']
    if len(xs):
        cx = int(np.median(xs)); y0, y1 = int(ys.min()), int(ys.max())
        x0, x1 = int(xs.min()), int(xs.max())
        if piece == 'upper_torso' and kind in ('catsuit', 'trench'):
            d.line([(cx, y0 + 6), (cx, y1 - 4)], fill=trim, width=5)
            for yy in range(y0 + 16, y1 - 8, 18):
                d.ellipse([cx - 4, yy, cx + 4, yy + 8], fill=(30, 30, 40, 255))
        if piece == 'upper_torso' and kind == 'trench':
            lap = tuple(int(c*0.62) for c in CUTS[cut]['colors'][girl]) + (255,)
            d.polygon([(x0+8, y0+10), (cx-6, y0+int((y1-y0)*0.42)), (cx-26, y1-6), (x0+16, y1-6)], fill=lap)
            d.polygon([(x1-8, y0+10), (cx+6, y0+int((y1-y0)*0.42)), (cx+26, y1-6), (x1-16, y1-6)], fill=lap)
            d.line([(x0+8, y0+10), (cx-6, y0+int((y1-y0)*0.42))], fill=(38,20,14,255), width=4)
            d.line([(x1-8, y0+10), (cx+6, y0+int((y1-y0)*0.42))], fill=(38,20,14,255), width=4)
        if piece == 'upper_torso' and kind == 'gown':
            d.polygon([(x0, y0+int((y1-y0)*0.55)), (x1, y0+int((y1-y0)*0.30)),
                       (x1, y0+int((y1-y0)*0.48)), (x0, y0+int((y1-y0)*0.73))], fill=trim)
        if piece == 'upper_torso' and kind == 'cheer':
            # cropped top: lower band becomes skin (midriff), stripe hem above
            skin = skin_sample(mod, girl)
            arr = np.asarray(im).astype(float)
            crop_y = y0 + int((y1 - y0) * 0.62)
            band = mask.copy(); band[:crop_y] = False
            lum = src[..., :3].mean(axis=2); ink = lum < INK_LUM
            shade = ndimage.median_filter(np.clip(lum / max(np.median(lum[mask]), 1), 0.55, 1.15), size=9)
            m = band & ~ink
            arr[..., :3][m] = np.clip(skin[None, :] * shade[m][:, None], 0, 255)
            im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
            d.rectangle([x0, crop_y - 12, x1, crop_y], fill=trim)
            fill = fill.copy(); fill[crop_y - 12:] = False
            d.line([(x0, crop_y), (x1, crop_y)], fill=(38, 20, 14, 255), width=4)
        if piece == 'lower_torso' and kind in ('catsuit', 'trench', 'gown'):
            by = y0 + int((y1 - y0) * 0.16)
            d.rectangle([x0, by, x1, by + 16], fill=(35, 28, 24, 255))
            d.rectangle([cx - 16, by + 1, cx + 16, by + 15], outline=trim, width=4)
            fill[by:by + 16] = False
        if piece == 'lower_torso' and kind in ('disco', 'cheer'):
            by = y0 + int((y1 - y0) * 0.12)
            d.rectangle([x0, by, x1, by + 13], fill=trim); fill[by:by + 13] = False
    out = np.asarray(im).astype(float)
    out[..., 3] = src[..., 3]
    outside = ~mask
    out[..., :3][outside] = src[..., :3][outside]
    # pattern behind linework/details too: zipper/buttons/lapels/sash/hem
    # pixels drawn over the fill are not pattern fill
    pre = recolor(src, mask, base)[0]
    changed = (np.abs(out[..., :3] - pre[..., :3]).max(axis=2) > 12) & mask
    if changed.any():
        fill = fill & ~ndimage.binary_dilation(changed, iterations=1)
    return out, fill & (src[..., 3] > 128)

def leg_piece(mod, girl, piece, cut, colorway='own'):
    """Catsuit pants: thigh/calf skin becomes outfit fill, ink/shadow kept."""
    src = np.asarray(Image.open(f'{RIGROOT}/{girl}/parts/{piece}.png').convert('RGBA')).astype(float)
    mask = src[..., 3] > 128
    base = CUTS[cut][colorway if colorway == 'matching' else 'colors'][girl]
    out, fill = recolor(src, mask, base)
    out[..., 3] = src[..., 3]
    return out, fill

def overlay_piece(mod, girl, cut, colorway='own'):
    """Coat/skirt/gown overlay in lower_torso local coords (extended canvas,
    original piece origin at (pad,0)); pegged to lower_torso transform."""
    kind = CUTS[cut]['kind']
    if kind not in ('trench', 'disco', 'gown', 'cheer'):
        return None
    lt = mod.SPEC['pieces']['lower_torso']; piv = lt['pivot']
    src = np.asarray(Image.open(f'{RIGROOT}/{girl}/parts/lower_torso.png').convert('RGBA'))
    mask = outfit_pixels(mod, src.astype(float))
    ys, xs = np.where(mask)
    cx = float(np.median(xs)); waist_y = float(ys.min()); hip_y = float(piv[1])
    half_top = max((xs.max() - xs.min()) / 2 * (0.72 if kind=='trench' else 0.86), 30)
    cfg = {'trench': dict(length=330, flare=1.75, pleats=0),
           'disco': dict(length=150, flare=1.85, pleats=9),
           'gown': dict(length=560, flare=1.45, pleats=5),
           'cheer': dict(length=135, flare=1.9, pleats=11)}[kind]
    hem_y = hip_y + cfg['length']; half_hem = half_top * cfg['flare']
    pad = int(half_hem + 30)
    W = int(pad * 2 + src.shape[1]); H = int(hem_y + 30)
    base = np.array(CUTS[cut][colorway if colorway == 'matching' else 'colors'][girl], float)
    trim = CUTS[cut]['trim']
    # polygon: waist-left -> hem-left -> hem curve -> hem-right -> waist-right
    pts = []
    top_y = waist_y + 6
    for t in np.linspace(0, 1, 14):
        y = top_y + (hem_y - top_y) * t
        half = half_top + (half_hem - half_top) * (t ** 1.25)
        pts.append((pad + cx - half, y))
    for t in np.linspace(0, 1, 17):
        x = cx - half_hem + 2 * half_hem * t
        y = hem_y + 14 * math.sin(math.pi * t) - (10 if kind == 'gown' else 0)
        pts.append((pad + x, y))
    for t in np.linspace(1, 0, 14):
        y = top_y + (hem_y - top_y) * t
        half = half_top + (half_hem - half_top) * (t ** 1.25)
        pts.append((pad + cx + half, y))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon(pts, fill=tuple(base.astype(int)) + (255,))
    arr = np.asarray(im).astype(float)
    fill = arr[..., 3] > 128
    # shading: side falloff + pleats + vertical falloff (cel-ish, smooth)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    u = np.clip((xx - (pad + cx)) / max(half_hem, 1), -1.3, 1.3)
    shade = 1.06 - 0.34 * np.abs(u) ** 1.6 - 0.10 * np.clip((yy - top_y) / max(hem_y - top_y, 1), 0, 1)
    if cfg['pleats']:
        shade *= 1 - 0.16 * (0.5 + 0.5 * np.sin((xx - pad - cx) / max(half_hem, 1) * cfg['pleats'] * math.pi))
    arr[..., :3][fill] = np.clip(base[None, :] * shade[fill][:, None], 0, 255)
    _pre_detail = arr.copy()
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    ink = (38, 20, 14, 255)
    d.line(pts + [pts[0]], fill=ink, width=5, joint='curve')
    if kind == 'trench':
        d.line([(pad + cx, top_y + 10), (pad + cx, hem_y - 6)], fill=trim + (255,), width=5)
        for yy2 in range(int(top_y + 40), int(hem_y - 20), 44):
            d.ellipse([pad + cx - 26, yy2, pad + cx - 14, yy2 + 12], fill=trim + (255,))
            d.ellipse([pad + cx + 14, yy2, pad + cx + 26, yy2 + 12], fill=trim + (255,))
    if kind == 'gown':
        d.line([(pad + cx + half_hem * 0.35, hem_y - 190), (pad + cx + half_hem * 0.55, hem_y + 4)],
               fill=ink, width=5)
    if kind in ('disco', 'cheer'):
        d.line([(pad + cx - half_top, top_y + 16), (pad + cx + half_top, top_y + 16)],
               fill=trim + (255,), width=10)
    arr = np.asarray(im).astype(float)
    # fill mask excludes ink outline/details (pattern behind linework)
    lum = arr[..., :3].mean(axis=2)
    fill = (arr[..., 3] > 128) & (lum > 35)  # ink outline lum ~24 excluded, dark gown fill kept
    changed = (np.abs(arr[..., :3] - _pre_detail[..., :3]).max(axis=2) > 12) & (arr[..., 3] > 128)
    if changed.any():
        fill &= ~ndimage.binary_dilation(changed, iterations=1)
    return arr, fill, pad

def upper_overlay_piece(mod, girl, cut, colorway='own'):
    """Jacket/catsuit/gown bodice panel in upper_torso local coords:
    covers midriff/straps so the cut reads as that garment, pegged to
    upper_torso transform, z 44 under forearms/hands."""
    kind = CUTS[cut]['kind']
    if kind not in ('catsuit', 'trench', 'gown'):
        return None
    src = np.asarray(Image.open(f'{RIGROOT}/{girl}/parts/upper_torso.png').convert('RGBA'))
    mask = outfit_pixels(mod, src.astype(float))
    ys, xs = np.where(mask)
    cx = float(np.median(xs)); x0, x1 = float(xs.min()), float(xs.max())
    y0, y1 = float(ys.min()), float(ys.max()); h = y1 - y0
    base = np.array(CUTS[cut][colorway if colorway == 'matching' else 'colors'][girl], float)
    trim = CUTS[cut]['trim']
    # STRAP LAW (owner Dec20 16:29 CST): trench/apron straps run all the
    # way up over the shoulders and around the neck like the other girls,
    # never dangling front strips. Sable root cause: panel width/top were
    # measured from her narrow bikini outfit mask, so panels hung as two
    # apron strips. Trench geometry is measured from shoulder/neck joints.
    _j = mod.SPEC['pieces']['upper_torso'].get('joints', {})
    _sh_y = float(np.mean([_j['shoulder_L'][1], _j['shoulder_R'][1]])) if 'shoulder_L' in _j else y0
    _half_sh = abs(_j['shoulder_R'][0] - _j['shoulder_L'][0]) / 2 if 'shoulder_L' in _j else 0
    top_y = (_sh_y - 16) if kind == 'trench' else y0 + h * (0.30 if kind == 'gown' else 0.10)
    bot_y = y1 + (78 if kind == 'catsuit' else 34)  # panel meets lower piece, no midriff gap
    rows = [np.where(mask[int(y0 + h * t)])[0] for t in (0.15, 0.25, 0.35, 0.5)]
    widths = [r.max() - r.min() for r in rows if len(r)]
    half_top = float(np.median(widths)) / 2 * 0.99
    if kind == 'trench':
        half_top = max(half_top, _half_sh * 0.98)
    elif kind in ('catsuit', 'gown'):
        # same root cause: narrow bikini mask made Sable a front strip
        half_top = max(half_top, _half_sh * (0.88 if kind == 'catsuit' else 0.82))
    half_bot = half_top * 0.84
    pad = 24
    W = int(src.shape[1] + pad * 2); H = int(bot_y + 24)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def panel(side):
        pts = []
        for t in np.linspace(0, 1, 10):
            y = top_y + (bot_y - top_y) * t
            half = half_top + (half_bot - half_top) * t
            pts.append((pad + cx + side * half, y))
        if kind == 'trench':  # strap over shoulder to neck, V to center waist
            pts = [(pad + cx + side * half_top * 1.02, _sh_y - 2),
                   (pad + cx + side * half_top * 0.97, _sh_y + h * 0.45),
                   (pad + cx + side * half_bot, bot_y),
                   (pad + cx + side * 8, bot_y),
                   (pad + cx + side * half_top * 0.30, top_y + h * 0.42),
                   (pad + cx + side * half_top * 0.32, _sh_y - 30),
                   (pad + cx + side * half_top * 0.66, _sh_y - 18)]
        else:
            pts += [(pad + cx - side * half_bot, bot_y),
                    (pad + cx - side * half_top, top_y)]
        return pts
    if kind == 'trench':
        d.polygon(panel(-1), fill=tuple(base.astype(int)) + (255,))
        d.polygon(panel(1), fill=tuple(base.astype(int)) + (255,))
    else:
        d.polygon(panel(-1), fill=tuple(base.astype(int)) + (255,))
    arr = np.asarray(im).astype(float)
    fill = arr[..., 3] > 128
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    u = np.clip((xx - (pad + cx)) / max(half_top, 1), -1.2, 1.2)
    shade = 1.05 - 0.30 * np.abs(u) ** 1.6 - 0.08 * np.clip((yy - top_y) / max(bot_y - top_y, 1), 0, 1)
    arr[..., :3][fill] = np.clip(base[None, :] * shade[fill][:, None], 0, 255)
    _pre_detail = arr.copy()
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    ink = (38, 20, 14, 255)
    if kind == 'trench':
        d.line(panel(-1) + [panel(-1)[0]], fill=ink, width=4, joint='curve')
        d.line(panel(1) + [panel(1)[0]], fill=ink, width=4, joint='curve')
        for yy2 in range(int(top_y + h * 0.4), int(bot_y - 14), 40):
            d.ellipse([pad + cx - 30, yy2, pad + cx - 18, yy2 + 12], fill=trim + (255,))
            d.ellipse([pad + cx + 18, yy2, pad + cx + 30, yy2 + 12], fill=trim + (255,))
        # neck choker connector: same outfit colour, joins both straps
        # around the neck so the cut reads connected (owner Dec20 16:29)
        _cw = half_top * 0.46; _cy = _sh_y - 38
        d.rounded_rectangle([pad + cx - _cw, _cy, pad + cx + _cw, _cy + 20],
                            radius=9, fill=tuple(base.astype(int)) + (255,),
                            outline=ink, width=4)
        d.ellipse([pad + cx - 7, _cy + 4, pad + cx + 7, _cy + 18], fill=trim + (255,))
    else:
        d.line(panel(-1) + [panel(-1)[0]], fill=ink, width=4, joint='curve')
    if kind == 'catsuit':
        d.line([(pad + cx, top_y + 4), (pad + cx, bot_y - 4)], fill=trim + (255,), width=5)
    if kind == 'gown':
        d.polygon([(pad + cx - half_top, top_y + h * 0.30), (pad + cx + half_top, top_y + h * 0.08),
                   (pad + cx + half_top, top_y + h * 0.24), (pad + cx - half_top, top_y + h * 0.46)],
                  fill=trim + (255,))
    arr = np.asarray(im).astype(float)
    lum = arr[..., :3].mean(axis=2)
    fill = (arr[..., 3] > 128) & (lum > 35)
    changed = (np.abs(arr[..., :3] - _pre_detail[..., :3]).max(axis=2) > 12) & (arr[..., 3] > 128)
    if changed.any():
        fill &= ~ndimage.binary_dilation(changed, iterations=1)
    return arr, fill, pad

_cache = {}
def outfit_pieces(girl, cut, colorway='own'):
    key = (girl, cut, colorway)
    if key in _cache: return _cache[key]
    mod = RIGS[girl]; pieces = {}
    if cut != 'cold-open':
        for p in ('upper_torso', 'lower_torso'):
            pieces[p] = torso_piece(mod, girl, p, cut, colorway)
        if CUTS[cut]['kind'] == 'catsuit':
            for p in ('thigh_L', 'thigh_R', 'calf_L', 'calf_R'):
                pieces[p] = leg_piece(mod, girl, p, cut, colorway)
        ov = overlay_piece(mod, girl, cut, colorway)
        if ov: pieces['_overlay'] = ov
        uov = upper_overlay_piece(mod, girl, cut, colorway)
        if uov: pieces['_overlay_upper'] = uov
    _cache[key] = pieces
    return pieces

def render_girl(girl, pose, cut='cold-open', colorway='own', canvas=(1280, 720),
                pattern=True, return_mask=False, return_owner=False):
    """Render approved rig in cut, directly in final-frame coords.
    Pattern sampled in final frame coords: fixed to screen."""
    mod = RIGS[girl]
    W, ang = mod.transforms(pose)
    zmap = {n: p['z'] for n, p in mod.SPEC['pieces'].items()}
    zmap.update(hand_L=46, hand_R=46, mouth=65)
    if 'eye_L' in W: zmap['eye_L'] = 63
    if 'eye_R' in W: zmap['eye_R'] = 63
    pieces = outfit_pieces(girl, cut, colorway)
    order = sorted(zmap, key=lambda n: zmap[n])
    base = np.zeros((canvas[1], canvas[0], 4))
    omask = np.zeros((canvas[1], canvas[0]), bool)  # union, diagnostics only
    owner = np.zeros((canvas[1], canvas[0]), np.int8)
    overlay_done = False
    for name in order:
        if not overlay_done and zmap[name] > 44:
            for key, slot in (('_overlay', 'lower_torso'), ('_overlay_upper', 'upper_torso')):
                if key not in pieces: continue
                art, fill, pad = pieces[key]
                M = W[slot] @ mod.mat(-pad, 0)
                _lay = mod.warp_layer(art, M, canvas)
                mimg = np.zeros((*fill.shape, 4)); mimg[..., 3] = fill * 255
                ml = mod.warp_layer(mimg, M, canvas)
                _sub = None
                if ml:
                    lay, (x0, y0, x1, y1) = ml; omask[y0:y1, x0:x1] |= lay[..., 3] > 110
                    _sub = lay[..., 3] > 110
                owner = _stamp_owner(owner, _lay, _sub)
                base = mod.composite(base, _lay)
            overlay_done = True
        if name in mod.JOINT_OF_PIECE:
            jn = mod.JOINT_OF_PIECE[name]; uimg, uc = mod.UNDER[jn]
            p = mod.SPEC['pieces'].get(name)
            if p and p['parent']:
                par = mod.SPEC['pieces'][p['parent']]
                jw = mod.apply(W[p['parent']], par['joints'][p['joint']])
                M = mod.mat(jw[0], jw[1]) @ mod.mat(-uc, -uc)
            elif p:
                jw = mod.apply(W[name], p['pivot']); M = mod.mat(jw[0], jw[1]) @ mod.mat(-uc, -uc)
            else:
                side = name[-1]; fo = mod.SPEC['pieces'][f'forearm_{side}']
                jw = mod.apply(W[f'forearm_{side}'], fo['joints']['wrist'])
                M = mod.mat(jw[0], jw[1]) @ mod.mat(-uc, -uc)
            _ul = mod.warp_layer(uimg, M, canvas)
            owner = _stamp_owner(owner, _ul)
            base = mod.composite(base, _ul)
        if name in pieces and not name.startswith('_'):
            art, fill = pieces[name]
            orig = mod.load(name)
            pad = (orig.shape[0] - art.shape[0]) // 2
            padded = np.pad(art, ((pad, pad), (pad, pad), (0, 0))) if pad else art.copy()
            a = padded[..., 3] / 255.0
            padded[..., 3] = np.clip((a - 0.45) / 0.55, 0, 1) * 255.0
            layer = mod.warp_layer(padded, W[name], canvas)
            fpad = np.pad(fill, ((pad, pad), (pad, pad))) if pad else fill
            mimg = np.zeros((*fpad.shape, 4)); mimg[..., 3] = fpad * 255
            ml = mod.warp_layer(mimg, W[name], canvas)
            _sub = None
            if ml:
                lay, (x0, y0, x1, y1) = ml; omask[y0:y1, x0:x1] |= lay[..., 3] > 110
                _sub = lay[..., 3] > 110
            owner = _stamp_owner(owner, layer, _sub)
            base = mod.composite(base, layer)
            continue
        img_name = name if name in mod.SPEC['pieces'] else (
            f"hand_{getattr(pose, name)}" if name.startswith('hand') else
            f"eye_{getattr(pose, name)}" if name.startswith('eye') else f"mouth_{pose.mouth}")
        layer = mod.warp_layer(mod.load(img_name), W[name], canvas)
        _sub = None
        if cut == 'cold-open' and name in ('upper_torso', 'lower_torso') and layer is not None:
            lay, (x0, y0, x1, y1) = layer
            a = lay[..., 3] / 255.0
            rgb = np.where(a[..., None] > 0.05, lay[..., :3] / np.maximum(a[..., None], 0.05), 0)
            _sub = outfit_pixels(mod, np.dstack([rgb, a * 255])) & (a > 0.6)
            omask[y0:y1, x0:x1] |= _sub
        owner = _stamp_owner(owner, layer, _sub)
        base = mod.composite(base, layer)
    if not overlay_done:
        for key, slot in (('_overlay', 'lower_torso'), ('_overlay_upper', 'upper_torso')):
            if key in pieces:
                art, fill, pad = pieces[key]
                M = W[slot] @ mod.mat(-pad, 0)
                _lay = mod.warp_layer(art, M, canvas)
                mimg = np.zeros((*fill.shape, 4)); mimg[..., 3] = fill * 255
                ml = mod.warp_layer(mimg, M, canvas)
                _sub = (ml[0][..., 3] > 110) if ml else None
                owner = _stamp_owner(owner, _lay, _sub)
                base = mod.composite(base, _lay)
    omask = _visible_outfit_mask(base, owner)
    spots = mod.chowder_pattern(canvas) if hasattr(mod, 'chowder_pattern') else mod.chowder_spots(canvas)
    if pattern and omask.any():
        # clean baked print, then identity print in screen coords, shaded
        rgb = base[..., :3]
        ys, xs = np.where(omask)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        sub = rgb[y0:y1, x0:x1]; msub = omask[y0:y1, x0:x1]
        small = np.asarray(Image.fromarray(np.clip(sub, 0, 255).astype(np.uint8)).resize(
            (max(8, (x1 - x0) // 3), max(8, (y1 - y0) // 3)), Image.BILINEAR)).astype(float)
        med_s = np.stack([ndimage.median_filter(small[..., c], size=9, mode='nearest')
                          for c in range(3)], axis=2)
        med = np.asarray(Image.fromarray(np.clip(med_s, 0, 255).astype(np.uint8)).resize(
            (x1 - x0, y1 - y0), Image.BILINEAR)).astype(float)
        baked = ndimage.binary_dilation(
            msub & (sub.mean(axis=2) < med.mean(axis=2) - 26), iterations=1) & msub
        clean = sub.copy(); clean[baked] = med[baked]
        rgb[y0:y1, x0:x1] = clean
        pat = spots & omask
        mark = np.array(MARK[mod.SPEC['chowder_outfit']['pattern']], float)
        lum = rgb.mean(axis=2)
        shade = np.clip(lum / max(np.median(lum[omask]), 1), 0.5, 1.05)
        alpha = 0.9
        rgb[pat] = rgb[pat] * (1 - alpha) + (mark[None, None, :] * shade[..., None])[pat] * alpha
    if return_mask:
        if return_owner:
            return base, omask, spots, owner
        return base, omask, spots
    return base

if __name__ == '__main__':
    import time
    t = time.time()
    img, omask, spots = render_girl('velvet', RIGS['velvet'].Pose(), 'detective-trench',
                                    return_mask=True)
    print('render', round(time.time() - t, 2), 's outfit px', int(omask.sum()),
          'pattern px', int((spots & omask).sum()))
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{ROOT}/proof/test-velvet-trench.png')
