#!/usr/bin/env python3
"""Dancers outfit/FLA swap system (owner Dec 20 13:10 CST).

Every outfit is a set of FLA pieces that swap INTO the approved rig's own
torso slots (upper_torso / lower_torso). Same pivot, same parent, same z,
same scale, same pegging by construction: the rig transforms are untouched,
only the piece art in the slot changes. Anatomy, body linework and shadows
are preserved: only outfit-colour pixels are recoloured, luminance-mapped
so cel shadow and ink stay exactly where the approved art put them.

Chowder texture: screen-space Unmoving Plaid masked to the outfit pixels
of whatever outfit is worn. Identity pattern (her cold-open pattern) is
the default on EVERY outfit, always attached, never re-attached per scene.
Alternate textures swap the pattern layer only; linework/shadow/anatomy
never change. Pattern/colour identity changes only on owner order.
"""
import importlib.util, json, math, os
import numpy as np
from PIL import Image, ImageDraw

_local = os.path.expanduser('~/workspace/cape-dancers-chowder-dec20')
_repo = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cold-open-pensive-window', 'rigs-golden')
RIGROOT = _local if os.path.isdir(_local) else os.path.normpath(_repo)
ROOT = os.path.dirname(os.path.abspath(__file__))

def load_rig(name):
    spec = importlib.util.spec_from_file_location(name + '_rig', f'{RIGROOT}/{name}/rig.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

RIGS = {n: load_rig(n) for n in ('velvet', 'roxie', 'sable')}

# outfit colourways per girl (identity colour family kept per outfit type)
OUTFITS = {
 'spy-catsuit': dict(kind='spy', colors={'velvet': (18, 140, 96), 'roxie': (196, 30, 58), 'sable': (110, 60, 190)},
                     trim=(240, 220, 120), detail='zipper+belt'),
 'detective-trench': dict(kind='detective', colors={'velvet': (176, 140, 92), 'roxie': (150, 118, 84), 'sable': (196, 164, 116)},
                          trim=(70, 48, 30), detail='buttons+belt'),
 'disco-dress': dict(kind='disco', colors={'velvet': (220, 40, 160), 'roxie': (20, 170, 190), 'sable': (240, 180, 30)},
                     trim=(255, 245, 220), detail='sash'),
}
TEXTURES = ('identity', 'stars', 'plaid', 'dots')  # identity = her cold-open pattern, default always

def outfit_pixels(mod, img):
    """Outfit-colour pixels of a torso piece, same predicate family as rig."""
    rgb = img[..., :3]; a = img[..., 3] > 128
    kind = mod.SPEC.get('outfit') or mod.SPEC['chowder_outfit']['pattern']
    kind = {'tiger': 'tiger', 'snow-leopard': 'leopard', 'cheetah': 'yellow'}.get(kind, kind)
    if kind == 'tiger':
        m = (rgb[..., 0] > 150) & (rgb[..., 1] > 70) & (rgb[..., 1] < 175) & (rgb[..., 2] < 125)
    elif kind == 'leopard':
        m = (rgb.min(axis=2) > 145) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 70)
    else:  # velvet yellow
        m = (rgb[..., 0] > 170) & (rgb[..., 1] > 110) & (rgb[..., 2] < 110)
    return m & a

def make_piece(mod, girl, piece, outfit):
    """New FLA outfit piece: same canvas size/pivot as the slot it swaps into."""
    src = np.asarray(Image.open(f'{RIGROOT}/{girl}/parts/{piece}.png').convert('RGBA')).astype(np.float64)
    mask = outfit_pixels(mod, src)
    out = src.copy()
    base = np.array(OUTFITS[outfit]['colors'][girl], float)
    lum = src[..., :3].mean(axis=2)
    ref = np.median(lum[mask]) if mask.any() else 128.0
    shade = np.clip(lum / max(ref, 1), 0.25, 1.45)  # cel shadow/highlight preserved
    ink = lum < 70  # linework untouched
    m = mask & ~ink
    out[..., :3][m] = np.clip(base[None, :] * shade[m][:, None], 0, 255)
    # details drawn in piece space, clipped to outfit mask
    im = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    ys, xs = np.where(mask)
    if len(xs):
        cx = int(np.median(xs)); y0, y1 = int(ys.min()), int(ys.max()); x0, x1 = int(xs.min()), int(xs.max())
        trim = OUTFITS[outfit]['trim'] + (255,)
        kind = OUTFITS[outfit]['kind']
        if piece == 'upper_torso' and kind == 'spy':
            d.line([(cx, y0 + 6), (cx, y1 - 4)], fill=trim, width=5)
            for yy in range(y0 + 14, y1 - 8, 16):
                d.ellipse([cx - 4, yy, cx + 4, yy + 8], fill=(30, 30, 40, 255))
        if piece == 'upper_torso' and kind == 'detective':
            for yy in range(y0 + 30, y1 - 10, 34):
                d.ellipse([cx - 22, yy, cx - 10, yy + 12], fill=trim)
                d.ellipse([cx + 10, yy, cx + 22, yy + 12], fill=trim)
            d.line([(cx, y0 + 8), (cx, y1 - 4)], fill=trim, width=4)
        if piece == 'lower_torso' and kind in ('spy', 'detective'):
            by = y0 + int((y1 - y0) * 0.18)
            d.rectangle([x0, by, x1, by + 16], fill=(35, 28, 24, 255))
            d.rectangle([cx - 16, by + 1, cx + 16, by + 15], outline=trim, width=4)
        if piece == 'lower_torso' and kind == 'disco':
            by = y0 + int((y1 - y0) * 0.15)
            d.rectangle([x0, by, x1, by + 13], fill=trim)
    out = np.asarray(im).astype(np.float64)
    out[..., 3] = src[..., 3]  # silhouette/alpha identical to approved piece
    # details never paint outside the outfit mask
    outside = ~mask
    out[..., :3][outside] = src[..., :3][outside]
    return out, mask

_cache = {}
def outfit_pieces(girl, outfit):
    if (girl, outfit) not in _cache:
        mod = RIGS[girl]
        _cache[(girl, outfit)] = {p: make_piece(mod, girl, p, outfit)
                                  for p in ('upper_torso', 'lower_torso')}
    return _cache[(girl, outfit)]

def texture_layer(mod, canvas, texture):
    """Screen-space pattern layer. identity = rig's own cold-open spots."""
    W, H = canvas
    if texture == 'identity':
        return mod.chowder_spots(canvas)
    yy, xx = np.mgrid[0:H, 0:W]
    if texture == 'plaid':
        return ((xx // 46) % 2 == 0) | ((yy // 46) % 2 == 0)
    if texture == 'dots':
        return ((xx % 52) - 26) ** 2 + ((yy % 52) - 26) ** 2 < 110
    if texture == 'stars':  # diamond sparkle grid
        return (np.abs((xx % 64) - 32) + np.abs((yy % 64) - 32)) < 13
    raise ValueError(texture)

def render_outfit(girl, pose, outfit=None, texture='identity', canvas=(512, 675)):
    """Render approved rig wearing outfit (None = her cold-open outfit).
    Texture always attached, masked to outfit pixels only."""
    mod = RIGS[girl]
    saved = {}
    masks = {}
    if outfit:
        for piece, (art, mask) in outfit_pieces(girl, outfit).items():
            mod.load(piece)  # ensure cache entry exists (padded form)
            saved[piece] = mod.IMG[piece]
            pad = (saved[piece].shape[0] - art.shape[0]) // 2  # rig's own pad (velvet 0, roxie/sable 3)
            padded = np.pad(art, ((pad, pad), (pad, pad), (0, 0))) if pad else art.copy()
            a = padded[..., 3] / 255.0
            padded[..., 3] = np.clip((a - 0.45) / 0.55, 0, 1) * 255.0  # same AA sharpen as load()
            mod.IMG[piece] = padded
            masks[piece] = np.pad(mask, ((pad, pad), (pad, pad))) if pad else mask
    try:
        base = mod.render_character(pose, canvas=canvas, chowder=False)
        W, _ = mod.transforms(pose)
    finally:
        for piece, img in saved.items():
            mod.IMG[piece] = img
    # outfit mask in canvas space, warped with the rig's own transforms
    omask = np.zeros((canvas[1], canvas[0]), bool)
    if outfit:
        for piece in ('upper_torso', 'lower_torso'):
            mimg = np.zeros((*masks[piece].shape, 4)); mimg[..., 3] = masks[piece] * 255
            layer = mod.warp_layer(mimg, W[piece], canvas)
            if layer:
                lay, (x0, y0, x1, y1) = layer
                omask[y0:y1, x0:x1] |= lay[..., 3] > 110
    else:
        _, omask, _, _, _ = mod.render_character(pose, canvas=canvas, return_mask=True, chowder=False)
    spots = texture_layer(mod, canvas, texture)
    strength = mod.SPEC.get('chowder_outfit', {}).get('strength', 0.93)
    m = spots & omask
    base[..., :3][m] *= strength
    return base, omask, spots

if __name__ == '__main__':
    # gate: pegging identical, texture outfit-only, linework preserved, swap roundtrip
    gate = {}
    for girl in RIGS:
        mod = RIGS[girl]; pose = mod.Pose()
        ref = mod.render_character(pose, canvas=(512, 675), chowder=False)
        entry = {}
        for outfit in OUTFITS:
            img, omask, spots = render_outfit(girl, pose, outfit)
            # texture changed pixels must be inside outfit mask
            notex_mod = mod
            saved = {}
            for piece, (art, mask) in outfit_pieces(girl, outfit).items():
                mod.load(piece); saved[piece] = mod.IMG[piece]
                pad = (saved[piece].shape[0] - art.shape[0]) // 2
                padded = np.pad(art, ((pad, pad), (pad, pad), (0, 0))) if pad else art.copy()
                a = padded[..., 3] / 255.0
                padded[..., 3] = np.clip((a - 0.45) / 0.55, 0, 1) * 255.0
                mod.IMG[piece] = padded
            notex = mod.render_character(pose, canvas=(512, 675), chowder=False)
            for piece, img0 in saved.items(): mod.IMG[piece] = img0
            diff = np.abs(img[..., :3] - notex[..., :3]).max(axis=2) > 1
            # silhouette identical to approved rig (same pegging/scale/placement)
            sil_same = bool((np.abs(img[..., 3] - ref[..., 3]) < 2).all())
            # skin/ink outside outfit mask unchanged vs no-texture outfit render
            outside_diff = int((diff & ~omask).sum())
            entry[outfit] = dict(outfit_px=int(omask.sum()), texture_px=int(diff.sum()),
                                 outside_outfit_px=outside_diff, silhouette_identical=sil_same)
            assert omask.sum() > 1000 and outside_diff == 0 and sil_same, (girl, outfit, entry[outfit])
        # roundtrip: original restored exactly
        again = mod.render_character(pose, canvas=(512, 675), chowder=False)
        entry['roundtrip_exact'] = bool(np.array_equal(ref, again))
        assert entry['roundtrip_exact']
        gate[girl] = entry; print(girl, json.dumps(entry))
    json.dump(gate, open(f'{ROOT}/proof/gate.json', 'w'), indent=1)
    print('GATE PASS')
