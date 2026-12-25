#!/usr/bin/env python3
"""Owner Dec20 15:56 CST: Chowder pattern/masking behind/within clothing
only, never covering rig/body parts. Root cause: outfit mask was the union
of torso outfit pixels, pattern stamped AFTER full composite, so arms,
hands, hair, legs drawn over the outfit got spotted too. Fix everywhere:
visible-surface owner map in z-order; mask = pixels whose TOPMOST visible
surface is outfit fill, minus dilated ink linework. Pattern stays
screen-space, shaded by outfit luminance (shadows over print)."""
import os, re
ROOT = os.path.expanduser('~/workspace/cape-dancers-chowder-mask-dec20')

OWNER_HELPER = '''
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

'''

def patch(path, pairs):
    s = open(path).read()
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, (path, n, old[:90])
        s = s.replace(old, new)
    open(path, 'w').write(s)
    print('patched', path)

# ---------- canonical rigs ----------
for girl in ('velvet', 'roxie', 'sable'):
    p = f'{ROOT}/rigs/{girl}/rig.py'
    s = open(p).read()
    assert '_stamp_owner' not in s
    # helper before render_character
    s = s.replace('\ndef render_character(', OWNER_HELPER + '\ndef render_character(', 1)
    # signature + owner init
    s = s.replace('def render_character(pose, canvas=None, spots=None, return_mask=False, chowder=None):',
                  'def render_character(pose, canvas=None, spots=None, return_mask=False, chowder=None, return_owner=False):', 1)
    s = s.replace("    outfit_mask = np.zeros((canvas[1], canvas[0]), bool)\n",
                  "    outfit_mask = np.zeros((canvas[1], canvas[0]), bool)  # union, diagnostics only\n"
                  "    owner = np.zeros((canvas[1], canvas[0]), np.int8)\n", 1)
    # underlap stamps as body/other
    old = "            base = composite(base, warp_layer(uimg, M, canvas))\n"
    assert s.count(old) == 1, (girl, 'underlap', s.count(old))
    s = s.replace(old, "            _ul = warp_layer(uimg, M, canvas)\n"
                       "            owner = _stamp_owner(owner, _ul)\n"
                       "            base = composite(base, _ul)\n", 1)
    # torso outfit submask -> stamp; other pieces stamp other
    if girl == 'velvet':
        old = """            yellow = (rgb[..., 0] > 170) & (rgb[..., 1] > 110) & (rgb[..., 2] < 110) & (a > 0.6)
            outfit_mask[y0:y1, x0:x1] |= yellow
        base = composite(base, layer)"""
        new = """            yellow = (rgb[..., 0] > 170) & (rgb[..., 1] > 110) & (rgb[..., 2] < 110) & (a > 0.6)
            outfit_mask[y0:y1, x0:x1] |= yellow
            owner = _stamp_owner(owner, layer, yellow)
        else:
            owner = _stamp_owner(owner, layer)
        base = composite(base, layer)"""
    else:
        old = """            outfit_mask[y0:y1, x0:x1] |= outfit
        base = composite(base, layer)"""
        new = """            outfit_mask[y0:y1, x0:x1] |= outfit
            owner = _stamp_owner(owner, layer, outfit)
        else:
            owner = _stamp_owner(owner, layer)
        base = composite(base, layer)"""
    assert s.count(old) == 1, (girl, 'torso', s.count(old))
    s = s.replace(old, new, 1)
    # visible mask before applying pattern; return it
    old = """    if chowder is None: chowder = SPEC.get('chowder_outfit', {}).get('default', True)
    if chowder:
        base, spots = _apply_chowder(base, outfit_mask, canvas, spots)"""
    new = """    if chowder is None: chowder = SPEC.get('chowder_outfit', {}).get('default', True)
    outfit_mask = _visible_outfit_mask(base, owner)
    if chowder:
        base, spots = _apply_chowder(base, outfit_mask, canvas, spots)"""
    assert s.count(old) == 1, (girl, 'apply', s.count(old))
    s = s.replace(old, new, 1)
    old = """    if return_mask:
        return base, outfit_mask, spots, W, ang
    return base"""
    new = """    if return_mask:
        if return_owner:
            return base, outfit_mask, spots, W, ang, owner
        return base, outfit_mask, spots, W, ang
    return base"""
    assert s.count(old) == 1, (girl, 'return', s.count(old))
    s = s.replace(old, new, 1)
    open(p, 'w').write(s)
    print('rig patched', girl)

# ---------- wardrobe.py ----------
p = f'{ROOT}/wardrobe/wardrobe.py'
s = open(p).read()
s = s.replace("RIGROOT = os.path.expanduser('~/workspace/cape-dancers-chowder-dec20')",
"""ROOT = os.path.dirname(os.path.abspath(__file__))
# canonical rigs: repo layout first, then local mask lane, then old lane
for _cand in (os.path.join(ROOT, '..', '..', 'cold-open-pensive-window', 'rigs-golden'),
              os.path.join(ROOT, '..', 'rigs'),
              os.path.expanduser('~/workspace/cape-dancers-chowder-mask-dec20/rigs'),
              os.path.expanduser('~/workspace/cape-dancers-chowder-dec20')):
    if os.path.exists(os.path.join(_cand, 'velvet', 'rig.py')):
        RIGROOT = os.path.normpath(_cand); break""", 1)
s = s.replace("ROOT = os.path.dirname(os.path.abspath(__file__))\nGIRLS", "GIRLS", 1)
# helper after INK_LUM
s = s.replace("INK_LUM = 70\n", "INK_LUM = 70\n" + OWNER_HELPER, 1)

# detail exclusion: torso_piece details (zipper/buttons/lapels/sash/hem)
old = """    out = np.asarray(im).astype(float)
    out[..., 3] = src[..., 3]
    outside = ~mask
    out[..., :3][outside] = src[..., :3][outside]
    return out, fill & (src[..., 3] > 128)"""
new = """    out = np.asarray(im).astype(float)
    out[..., 3] = src[..., 3]
    outside = ~mask
    out[..., :3][outside] = src[..., :3][outside]
    # pattern behind linework/details too: zipper/buttons/lapels/sash/hem
    # pixels drawn over the fill are not pattern fill
    pre = recolor(src, mask, base)[0]
    changed = (np.abs(out[..., :3] - pre[..., :3]).max(axis=2) > 12) & mask
    if changed.any():
        fill = fill & ~ndimage.binary_dilation(changed, iterations=1)
    return out, fill & (src[..., 3] > 128)"""
assert s.count(old) == 1; s = s.replace(old, new, 1)

# overlay + upper overlay detail exclusion (both share tail pattern)
old = """    arr = np.asarray(im).astype(float)
    # fill mask excludes ink outline/details
    lum = arr[..., :3].mean(axis=2)
    fill = (arr[..., 3] > 128) & (lum > 35)  # ink outline lum ~24 excluded, dark gown fill kept
    return arr, fill, pad"""
new = """    arr = np.asarray(im).astype(float)
    # fill mask excludes ink outline/details (pattern behind linework)
    lum = arr[..., :3].mean(axis=2)
    fill = (arr[..., 3] > 128) & (lum > 35)  # ink outline lum ~24 excluded, dark gown fill kept
    changed = (np.abs(arr[..., :3] - _pre_detail[..., :3]).max(axis=2) > 12) & (arr[..., 3] > 128)
    if changed.any():
        fill &= ~ndimage.binary_dilation(changed, iterations=1)
    return arr, fill, pad"""
assert s.count(old) == 1; s = s.replace(old, new, 1)
old = """    arr = np.asarray(im).astype(float)
    lum = arr[..., :3].mean(axis=2)
    fill = (arr[..., 3] > 128) & (lum > 35)
    return arr, fill, pad"""
new = """    arr = np.asarray(im).astype(float)
    lum = arr[..., :3].mean(axis=2)
    fill = (arr[..., 3] > 128) & (lum > 35)
    changed = (np.abs(arr[..., :3] - _pre_detail[..., :3]).max(axis=2) > 12) & (arr[..., 3] > 128)
    if changed.any():
        fill &= ~ndimage.binary_dilation(changed, iterations=1)
    return arr, fill, pad"""
assert s.count(old) == 1; s = s.replace(old, new, 1)
# capture pre-detail in both overlay builders: right before ink drawing
old = """    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    ink = (38, 20, 14, 255)
    d.line(pts + [pts[0]], fill=ink, width=5, joint='curve')"""
new = """    _pre_detail = arr.copy()
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    ink = (38, 20, 14, 255)
    d.line(pts + [pts[0]], fill=ink, width=5, joint='curve')"""
assert s.count(old) == 1; s = s.replace(old, new, 1)
old = """    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    ink = (38, 20, 14, 255)
    if kind == 'trench':"""
new = """    _pre_detail = arr.copy()
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    ink = (38, 20, 14, 255)
    if kind == 'trench':"""
assert s.count(old) == 1; s = s.replace(old, new, 1)

# render_girl owner map
s = s.replace("def render_girl(girl, pose, cut='cold-open', colorway='own', canvas=(1280, 720),\n                pattern=True, return_mask=False):",
              "def render_girl(girl, pose, cut='cold-open', colorway='own', canvas=(1280, 720),\n                pattern=True, return_mask=False, return_owner=False):", 1)
s = s.replace("    omask = np.zeros((canvas[1], canvas[0]), bool)\n",
              "    omask = np.zeros((canvas[1], canvas[0]), bool)  # union, diagnostics only\n"
              "    owner = np.zeros((canvas[1], canvas[0]), np.int8)\n", 1)

# overlays stamp (two sites: in-loop and after-loop) - replace both blocks
old = """                art, fill, pad = pieces[key]
                M = W[slot] @ mod.mat(-pad, 0)
                base = mod.composite(base, mod.warp_layer(art, M, canvas))
                mimg = np.zeros((*fill.shape, 4)); mimg[..., 3] = fill * 255
                ml = mod.warp_layer(mimg, M, canvas)
                if ml:
                    lay, (x0, y0, x1, y1) = ml; omask[y0:y1, x0:x1] |= lay[..., 3] > 110"""
new = """                art, fill, pad = pieces[key]
                M = W[slot] @ mod.mat(-pad, 0)
                _lay = mod.warp_layer(art, M, canvas)
                mimg = np.zeros((*fill.shape, 4)); mimg[..., 3] = fill * 255
                ml = mod.warp_layer(mimg, M, canvas)
                _sub = None
                if ml:
                    lay, (x0, y0, x1, y1) = ml; omask[y0:y1, x0:x1] |= lay[..., 3] > 110
                    _sub = lay[..., 3] > 110
                owner = _stamp_owner(owner, _lay, _sub)
                base = mod.composite(base, _lay)"""
assert s.count(old) == 1, s.count(old); s = s.replace(old, new, 1)

old = """            if key in pieces:
                art, fill, pad = pieces[key]
                M = W[slot] @ mod.mat(-pad, 0)
                base = mod.composite(base, mod.warp_layer(art, M, canvas))"""
new = """            if key in pieces:
                art, fill, pad = pieces[key]
                M = W[slot] @ mod.mat(-pad, 0)
                _lay = mod.warp_layer(art, M, canvas)
                mimg = np.zeros((*fill.shape, 4)); mimg[..., 3] = fill * 255
                ml = mod.warp_layer(mimg, M, canvas)
                _sub = (ml[0][..., 3] > 110) if ml else None
                owner = _stamp_owner(owner, _lay, _sub)
                base = mod.composite(base, _lay)"""
assert s.count(old) == 1; s = s.replace(old, new, 1)

# underlap stamp
old = "            base = mod.composite(base, mod.warp_layer(uimg, M, canvas))\n"
assert s.count(old) == 1
s = s.replace(old, "            _ul = mod.warp_layer(uimg, M, canvas)\n"
                   "            owner = _stamp_owner(owner, _ul)\n"
                   "            base = mod.composite(base, _ul)\n", 1)

# outfit piece stamp
old = """            layer = mod.warp_layer(padded, W[name], canvas)
            base = mod.composite(base, layer)
            fpad = np.pad(fill, ((pad, pad), (pad, pad))) if pad else fill
            mimg = np.zeros((*fpad.shape, 4)); mimg[..., 3] = fpad * 255
            ml = mod.warp_layer(mimg, W[name], canvas)
            if ml:
                lay, (x0, y0, x1, y1) = ml; omask[y0:y1, x0:x1] |= lay[..., 3] > 110
            continue"""
new = """            layer = mod.warp_layer(padded, W[name], canvas)
            fpad = np.pad(fill, ((pad, pad), (pad, pad))) if pad else fill
            mimg = np.zeros((*fpad.shape, 4)); mimg[..., 3] = fpad * 255
            ml = mod.warp_layer(mimg, W[name], canvas)
            _sub = None
            if ml:
                lay, (x0, y0, x1, y1) = ml; omask[y0:y1, x0:x1] |= lay[..., 3] > 110
                _sub = lay[..., 3] > 110
            owner = _stamp_owner(owner, layer, _sub)
            base = mod.composite(base, layer)
            continue"""
assert s.count(old) == 1; s = s.replace(old, new, 1)

# regular / cold-open torso stamp
old = """        layer = mod.warp_layer(mod.load(img_name), W[name], canvas)
        if cut == 'cold-open' and name in ('upper_torso', 'lower_torso') and layer is not None:
            lay, (x0, y0, x1, y1) = layer
            a = lay[..., 3] / 255.0
            rgb = np.where(a[..., None] > 0.05, lay[..., :3] / np.maximum(a[..., None], 0.05), 0)
            omask[y0:y1, x0:x1] |= outfit_pixels(mod, np.dstack([rgb, a * 255])) & (a > 0.6)
        base = mod.composite(base, layer)"""
new = """        layer = mod.warp_layer(mod.load(img_name), W[name], canvas)
        _sub = None
        if cut == 'cold-open' and name in ('upper_torso', 'lower_torso') and layer is not None:
            lay, (x0, y0, x1, y1) = layer
            a = lay[..., 3] / 255.0
            rgb = np.where(a[..., None] > 0.05, lay[..., :3] / np.maximum(a[..., None], 0.05), 0)
            _sub = outfit_pixels(mod, np.dstack([rgb, a * 255])) & (a > 0.6)
            omask[y0:y1, x0:x1] |= _sub
        owner = _stamp_owner(owner, layer, _sub)
        base = mod.composite(base, layer)"""
assert s.count(old) == 1; s = s.replace(old, new, 1)

# visible mask before pattern + return owner
old = "    spots = mod.chowder_pattern(canvas) if hasattr(mod, 'chowder_pattern') else mod.chowder_spots(canvas)\n"
assert s.count(old) == 1
s = s.replace(old, "    omask = _visible_outfit_mask(base, owner)\n" + old, 1)
old = """    if return_mask:
        return base, omask, spots
    return base"""
new = """    if return_mask:
        if return_owner:
            return base, omask, spots, owner
        return base, omask, spots
    return base"""
assert s.count(old) == 1; s = s.replace(old, new, 1)
open(p, 'w').write(s)
print('wardrobe patched')

# ---------- proof_build.py ----------
p = f'{ROOT}/wardrobe/proof_build.py'
s = open(p).read()
# stricter mask resize
s = s.replace("    m = mask.resize((w, h), Image.NEAREST)\n    return spr, np.asarray(m) > 110",
              "    m = mask.resize((w, h), Image.LANCZOS)\n    return spr, np.asarray(m) > 200  # shrink-only: mask never bleeds over body/ink", 1)
# ink guard + erosion in apply_pattern
old = """    rgb = frame_rgb.astype(float)
    ys, xs = np.where(omask)"""
new = """    rgb = frame_rgb.astype(float)
    # VISIBLE-OUTFIT MASK LAW (owner Dec20 15:56 CST): pattern behind/
    # within clothing only. Sprite mask is visible-outfit only (owner map
    # in wardrobe.render_girl); erode 1px and exclude dilated ink so the
    # print never covers body parts or linework at the boundary.
    omask = ndimage.binary_erosion(omask, iterations=1)
    ink = (rgb.mean(axis=2) < 45) & ndimage.binary_dilation(omask, iterations=2)
    if ink.any():
        omask &= ~ndimage.binary_dilation(ink, iterations=1)
    if not omask.any():
        return frame_rgb, _spots_cache(mod, (W, H)), np.zeros_like(omask)
    ys, xs = np.where(omask)"""
assert s.count(old) == 1; s = s.replace(old, new, 1)
# compose: pattern per girl right after paste, before next girl covers her
old = """        canvas = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)).convert('RGBA')
        canvas.paste(spr, (x, y), spr)
        frame = np.asarray(canvas.convert('RGB')).astype(float)
        full = np.zeros((H, W), bool)
        x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + spr.width, W), min(y + spr.height, H)
        full[y0:y1, x0:x1] = m[y0 - y:y1 - y, x0 - x:x1 - x]
        masks[girl] = full
    pats = {}
    for girl in ORDER:
        frame, spots, pat = apply_pattern(frame, masks[girl], girl)
        pats[girl] = pat"""
new = """        canvas = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)).convert('RGBA')
        canvas.paste(spr, (x, y), spr)
        frame = np.asarray(canvas.convert('RGB')).astype(float)
        full = np.zeros((H, W), bool)
        x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + spr.width, W), min(y + spr.height, H)
        full[y0:y1, x0:x1] = m[y0 - y:y1 - y, x0 - x:x1 - x]
        masks[girl] = full
        # pattern NOW, before the next girl is pasted over her: a later
        # girl's body/hair covers this print, never gets stamped by it
        frame, spots, pat = apply_pattern(frame, full, girl)
        pats[girl] = pat"""
assert s.count(old) == 1; s = s.replace(old, new, 1)
s = s.replace("    masks = {}\n    for girl in ORDER:\n        spr, m = load_sprite",
              "    masks = {}; pats = {}\n    for girl in ORDER:\n        spr, m = load_sprite", 1)
open(p, 'w').write(s)
print('proof_build patched')
print('ALL PATCHED')
