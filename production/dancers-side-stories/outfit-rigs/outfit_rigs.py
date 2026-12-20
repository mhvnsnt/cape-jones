#!/usr/bin/env python3
"""Dancer outfit RIGS: textures/patterns INSIDE outfit outlines, Chowder way.
Owner Dec 20 15:56-15:58 CST: patterns/masking behind, within their clothing
like Chowder, not covering up rig/body parts; make rigs of them with all
these outfits, textures/patterns inside outfit outlines within linework
and shadows.

Layer order per outfit piece (the fix; previous wardrobe applied print
AFTER whole-frame composite, so it could paint over arms/body in front):
  1. fill plate   flat outfit colour, clipped to outfit outline
  2. Chowder print screen-space Unmoving Plaid, masked to fill only
  3. shadow+linework overlay  cel shadow multiply + ink + trim/straps
  4. body pieces in rig z-order (forearms/hands/head/hair) OVER the outfit
Pattern never covers body, linework or shadow; shadows sit over pattern.
Identity/scale defaults locked Dec 20 15:40: Velvet yellow cheetah step30
rx3.5-7, Roxie orange tiger period34 width9, Sable white snow-leopard pale
rosette step40 ring4.4-6.4 dot0.9-1.6, seed19, rig units x SPEC scale.
Never bigger/smaller/different/randomize/recolor unless owner orders.
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser('~/workspace/cape-dancers-wardrobe-dec20'))
import wardrobe as wd

GIRLS = ('velvet', 'roxie', 'sable')
CUTS = ('cold-open', 'spy-catsuit', 'detective-trench', 'disco-dress',
        'evening-gown', 'varsity-cheer')
MARK = {'cheetah': (np.array([62., 34, 12]), 0.92),
        'tiger': (np.array([38., 20, 10]), 0.90),
        'snow-leopard': (np.array([158., 144, 148]), 0.66)}
SCALE = {'cheetah': dict(step=30.0, rx=(3.5, 7.0), ry=(2.5, 5.0)),
         'snow-leopard': dict(step=40.0, ring=(4.4, 6.4), dot=(0.9, 1.6)),
         'tiger': dict(period=34.0, width=9.0)}

_pat_cache = {}
def chowder_pattern(canvas, kind, scale):
    key = (canvas, kind, round(scale, 4))
    if key in _pat_cache: return _pat_cache[key]
    if scale < 0.65:
        big = chowder_pattern((canvas[0]*2, canvas[1]*2), kind, scale*2)
        out = big.reshape(canvas[1], 2, canvas[0], 2).mean(axis=(1, 3)) > 0.5
        _pat_cache[key] = out; return out
    w, h = canvas; s = scale
    if kind == 'tiger':
        p = SCALE['tiger']; yy, xx = np.mgrid[0:h, 0:w].astype(float)
        phase = yy + 8*s*np.sin(xx/(48.0*s)) + 4.5*s*np.sin((xx+yy)/(31.0*s))
        out = np.mod(phase, p['period']*s) < p['width']*s
    else:
        p = SCALE[kind]; im = Image.new('L', canvas, 0); dr = ImageDraw.Draw(im)
        rng = np.random.default_rng(19); step = p['step']*s
        for gy in np.arange(-step, h+step, step):
            for gx in np.arange(-step, w+step, step):
                cx = gx + rng.uniform(0, step); cy = gy + rng.uniform(0, step)
                if kind == 'snow-leopard':
                    ring = rng.uniform(*p['ring'])*s; n = int(rng.integers(5, 8))
                    for k in range(n):
                        a = 2*math.pi*k/n + rng.uniform(-0.3, 0.3)
                        r = rng.uniform(*p['dot'])*s
                        x, y = cx+ring*math.cos(a), cy+ring*math.sin(a)
                        dr.ellipse([x-r, y-r*0.8, x+r, y+r*0.8], fill=255)
                else:
                    rx = rng.uniform(*p['rx'])*s; ry = rng.uniform(*p['ry'])*s
                    dr.ellipse([cx-rx, cy-ry, cx+rx, cy+ry], fill=255)
        out = np.asarray(im) > 0
    _pat_cache[key] = out; return out

def split_piece(art, fill):
    """art RGBA float + fill mask -> (fill_plate, shadow_linework_overlay).
    Fill plate: flat median outfit colour inside outline only.
    Overlay: ink/trim/skin/straps opaque as drawn; cel shadow as black
    alpha over fill, so shadow darkens pattern underneath."""
    a = art[..., 3] > 128
    lum = art[..., :3].mean(axis=2)
    ref = np.median(lum[fill]) if fill.any() else 128.0
    shade = ndimage.median_filter(np.clip(lum/max(ref, 1), 0.35, 1.25), size=15)
    base_col = np.median(art[..., :3][fill], axis=0) if fill.any() else np.zeros(3)
    plate = np.zeros_like(art)
    plate[..., :3][fill] = base_col; plate[..., 3][fill] = 255
    # non-fill opaque art (skin, straps, trim drawn outside fill) on plate
    rest = a & ~fill
    plate[rest] = art[rest]
    overlay = np.zeros_like(art)
    ink = a & (lum < 70)
    shadow_a = np.clip(1.0 - shade, 0, 0.75) * 255
    overlay[..., 3] = np.where(fill & ~ink, shadow_a, 0)
    overlay[ink] = art[ink]                     # linework opaque, on top
    trim = rest & (lum >= 70)
    # trim/detail already on plate; keep overlay transparent there
    return plate, overlay

_split_cache = {}
def outfit_layers(girl, cut, colorway='own'):
    """{piece: (plate, overlay, fill, pad)} pegged to rig slots."""
    key = (girl, cut, colorway)
    if key in _split_cache: return _split_cache[key]
    mod = wd.RIGS[girl]; out = {}
    if cut == 'cold-open':
        for p in ('upper_torso', 'lower_torso'):
            art = np.asarray(Image.open(
                f'{wd.RIGROOT}/{girl}/parts/{p}.png').convert('RGBA')).astype(float)
            fill = wd.outfit_pixels(mod, art)
            plate, overlay = split_piece(art, fill)
            out[p] = (plate, overlay, fill, 0)
    else:
        for name, val in wd.outfit_pieces(girl, cut, colorway).items():
            if name.startswith('_'):
                art, fill, pad = val
            else:
                art, fill = val; pad = 0
            plate, overlay = split_piece(art, fill)
            out[name] = (plate, overlay, fill, pad)
    _split_cache[key] = out; return out

def _warp_mask(mod, fill, M, canvas, pad=0):
    m = np.zeros((*fill.shape, 4)); m[..., 3] = fill*255
    layer = mod.warp_layer(m, M, canvas)
    full = np.zeros((canvas[1], canvas[0]), bool)
    if layer:
        lay, (x0, y0, x1, y1) = layer
        full[y0:y1, x0:x1] = lay[..., 3] > 110
    return full

def render_girl(girl, pose, cut='cold-open', colorway='own',
                canvas=(1280, 720), pattern=True, return_masks=False):
    """Direct final-frame render. Pattern in final-frame coords, inside
    outfit outline, under shadow/linework/body. No sprite paste."""
    mod = wd.RIGS[girl]
    W, ang = mod.transforms(pose)
    # ARMS-FRONT LAW owner Dec20 16:56: arm chain top layer over
    # torso unless Pose arms_behind on purpose (rig arm_zmap)
    zmap = mod.arm_zmap(pose)
    zmap.update(mouth=65)
    if 'eye_L' in W: zmap.update(eye_L=63, eye_R=63)
    layers = outfit_layers(girl, cut, colorway)
    kind = mod.SPEC['chowder_outfit']['pattern']
    spots = chowder_pattern(canvas, kind, mod.SPEC['scale'])
    mark, alpha = MARK[kind]
    base = np.zeros((canvas[1], canvas[0], 4))
    omask = np.zeros((canvas[1], canvas[0]), bool)
    patmask = np.zeros_like(omask)
    overlay_done = False
    def outfit_piece(name, slot):
        nonlocal base, omask, patmask
        plate, overlay, fill, pad = layers[name]
        if name.startswith('_'):
            M = W[slot] @ mod.mat(-pad, 0); art_pad = 0
        else:
            orig = mod.load(name); art_pad = (orig.shape[0]-plate.shape[0])//2
            M = W[name]
        def prep(img, threshold=True):
            p = np.pad(img, ((art_pad, art_pad), (art_pad, art_pad), (0, 0))) if art_pad else img.copy()
            if threshold:
                aa = p[..., 3]/255.0
                p[..., 3] = np.clip((aa-0.45)/0.55, 0, 1)*255.0
            return p
        fpad = np.pad(fill, ((art_pad, art_pad), (art_pad, art_pad))) if art_pad else fill
        fmask = _warp_mask(mod, fpad, M, canvas)
        base = mod.composite(base, mod.warp_layer(prep(plate), M, canvas))
        if pattern:
            pat = spots & fmask
            # pattern only where fill plate is the visible surface now;
            # later body pieces composite over it in z-order
            rgb = base[..., :3]
            rgb[pat] = rgb[pat]*(1-alpha) + mark[None, None, :][0, 0]*alpha
            patmask |= pat
        # overlay alpha unthresholded: ink linework fully covers pattern
        base = mod.composite(base, mod.warp_layer(prep(overlay, threshold=False), M, canvas))
        omask |= fmask
    for name in sorted(zmap, key=lambda n: zmap[n]):
        if not overlay_done and zmap[name] > 44:
            for key, slot in (('_overlay', 'lower_torso'), ('_overlay_upper', 'upper_torso')):
                if key in layers: outfit_piece(key, slot)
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
            base = mod.composite(base, mod.warp_layer(uimg, M, canvas))
        if name in layers and not name.startswith('_'):
            outfit_piece(name, name); continue
        img_name = name if name in mod.SPEC['pieces'] else (
            f"hand_{getattr(pose, name)}" if name.startswith('hand') else
            f"eye_{getattr(pose, name)}" if name.startswith('eye') else f"mouth_{pose.mouth}")
        base = mod.composite(base, mod.warp_layer(mod.load(img_name), W[name], canvas))
    if not overlay_done:
        for key, slot in (('_overlay', 'lower_torso'), ('_overlay_upper', 'upper_torso')):
            if key in layers: outfit_piece(key, slot)
    if return_masks:
        return base, omask, patmask, spots, W
    return base

def export_pieces(outroot, girls=GIRLS):
    """FLA rig pieces per girl/outfit: fill plate, mask, shadow+linework,
    registry with slot/pivot/parent/z/pegging from approved rig SPEC."""
    reg = {}
    for girl in girls:
        mod = wd.RIGS[girl]; reg[girl] = {}
        for cut in CUTS:
            layers = outfit_layers(girl, cut)
            d = os.path.join(outroot, girl, cut); os.makedirs(d, exist_ok=True)
            entry = {}
            for name, (plate, overlay, fill, pad) in layers.items():
                slot = {'_overlay': 'lower_torso', '_overlay_upper': 'upper_torso'}.get(name, name)
                spec = mod.SPEC['pieces'][slot]
                for suffix, img in (('fill', plate), ('shadow-linework', overlay)):
                    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(
                        f'{d}/{name}-{suffix}.png')
                Image.fromarray((fill*255).astype(np.uint8)).save(f'{d}/{name}-mask.png')
                entry[name] = dict(slot=slot, pivot=spec['pivot'], parent=spec['parent'],
                                   z=44 if name.startswith('_') else spec['z'], pad=pad,
                                   fill_px=int(fill.sum()),
                                   layers=['fill', 'chowder-pattern-screen-space',
                                           'shadow-linework', 'body-z-order'])
            reg[girl][cut] = entry
    rp = os.path.join(outroot, 'outfit-rig-registry.json')
    if os.path.exists(rp):
        old = json.load(open(rp)); old.update(reg); reg = old
    json.dump(reg, open(rp, 'w'), indent=1)
    return reg

if __name__ == '__main__':
    import time; t = time.time()
    mod = wd.RIGS['velvet']
    img, om, pm, sp, W = render_girl('velvet', mod.Pose(), 'detective-trench',
                                     return_masks=True)
    print('render', round(time.time()-t, 2), 'outfit', int(om.sum()), 'pattern', int(pm.sum()))
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{ROOT}/proof/test.png')
