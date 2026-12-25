#!/usr/bin/env python3
"""Cape Jones NO PUPILS rebuild (owner Dec 20 23:10 CST).

Finding: of the 40 spherical cells, only the 5 p0-level front-facing cells
(yaw000/045/090/270/315) carry pupils; the other 35 already have solid
white mask eyes (or no eyes, back cells) and are copied pixel-identical.

Fix for the 5: place clean solid-white eye pieces extracted from a fresh
identity-locked generated head sheet (generated/, media.image_gen referencing
the p0 front/3q/side cells, explicit solid white Batman/Robin eyes, no
pupils/irises). Each generated eye piece (white slit + its black outline,
eye-shaped alpha, feathered 1px) is scaled to the existing eye-outline box
measured from the source cell and composited only there. No pupil-fill
paint, no band slices, no square crops. Everything outside the eye boxes
(outfit, cape, alpha) is pixel-identical to source.

Gate: per cell, eye whites are detected (white components ringed by purple
cowl), fragments grouped per eye, interior = convex hull of the white
pixels eroded 2px; pupil_dark = pixels with max(RGB)<80 inside that
interior. Must be 0 in every cell after the fix. Border alpha must be 0.
"""
import hashlib, json, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
from scipy.spatial import ConvexHull

ROOT = os.path.expanduser('~/workspace/cape-default-attire-fix-dec20/cape-jones')
SRC = os.path.expanduser('~/workspace/cape-spherical-all-dec20/leads/cells/cape-jones')
GEN = os.path.join(ROOT, 'generated',
    'media-generation-identity-locked-character-head-0-cce0ff4a-b9d3-421e-ac31-cd69ee2ac3a8.webp')
PITCHES = ['p60-topdown', 'p30-high', 'p0-level', 'm30-low', 'm60-bottomup']
YAWS = ['yaw000-front', 'yaw045-3q-front-right', 'yaw090-side-right',
        'yaw135-3q-back-right', 'yaw180-back', 'yaw225-3q-back-left',
        'yaw270-side-left', 'yaw315-3q-front-left']
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

# ---- eye detection + pupil-dark measurement -------------------------------
def detect_eyes(a):
    """a: HxWx4 int array. Returns list of eye dicts with white mask + counts."""
    R, G, B, A = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    purple = (A > 200) & (B > R + 4) & (B > G + 12) & (R > 25) & (R < 175) & (B > 45)
    white = (A > 200) & (np.minimum(np.minimum(R, G), B) > 185) & \
            ((np.maximum(np.maximum(R, G), B) - np.minimum(np.minimum(R, G), B)) < 35)
    if not purple.any():
        return []
    ys, xs = np.where(purple)
    ymin = ys.min(); sel = ys < ymin + 300
    hx0, hx1, hy1 = xs[sel].min(), xs[sel].max(), ys[sel].max()
    lab, n = ndimage.label(white)
    comps = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if w < 4 or h < 3 or w > 170 or h > 90:
            continue
        cx = (sl[1].start + sl[1].stop) // 2; cy = (sl[0].start + sl[0].stop) // 2
        if not (hx0 - 15 <= cx <= hx1 + 15 and ymin - 5 <= cy <= hy1 + 5):
            continue
        m = (lab[sl] == i); s = int(m.sum())
        if s < 6 or s > 4000:
            continue
        pad = 8
        y0, y1 = max(0, sl[0].start - pad), min(a.shape[0], sl[0].stop + pad)
        x0, x1 = max(0, sl[1].start - pad), min(a.shape[1], sl[1].stop + pad)
        mm = np.zeros((y1 - y0, x1 - x0), bool)
        mm[sl[0].start - y0:sl[0].stop - y0, sl[1].start - x0:sl[1].stop - x0] = m
        ring = ndimage.binary_dilation(mm, iterations=7) & ~ndimage.binary_dilation(mm, iterations=2)
        pf = float((purple[y0:y1, x0:x1] & ring).sum()) / max(int(ring.sum()), 1)
        if pf <= 0.15:
            continue
        full = np.zeros(a.shape[:2], bool)
        full[sl] = m
        comps.append({'mask': full, 'cx': cx, 'cy': cy,
                      'bbox': [int(sl[1].start), int(sl[0].start),
                               int(sl[1].stop - 1), int(sl[0].stop - 1)],
                      'white_px': s, 'purple_ring_frac': round(pf, 2)})
    # group fragments of the same eye (centroids within 28px)
    groups = []
    for c in comps:
        for g in groups:
            if abs(c['cx'] - g['cx']) < 28 and abs(c['cy'] - g['cy']) < 20:
                g['mask'] |= c['mask']; g['white_px'] += c['white_px']
                g['bbox'] = [min(g['bbox'][0], c['bbox'][0]), min(g['bbox'][1], c['bbox'][1]),
                             max(g['bbox'][2], c['bbox'][2]), max(g['bbox'][3], c['bbox'][3])]
                break
        else:
            groups.append(dict(c))
    dark = (A > 200) & (np.maximum(np.maximum(R, G), B) < 80)
    eyes = []
    for g in groups:
        ys, xs = np.where(g['mask'])
        interior = np.zeros(a.shape[:2], bool)
        if len(xs) >= 3:
            pts = np.column_stack([xs, ys])
            try:
                hull = ConvexHull(pts)
                poly = [(int(pts[v][0]), int(pts[v][1])) for v in hull.vertices]
                img = Image.new('L', (a.shape[1], a.shape[0]), 0)
                ImageDraw.Draw(img).polygon(poly, fill=255)
                interior = np.array(img) > 0
            except Exception:
                interior = g['mask'].copy()
        interior = ndimage.binary_erosion(interior, iterations=2)
        eyes.append({'bbox': g['bbox'], 'white_px': g['white_px'],
                     'purple_ring_frac': g['purple_ring_frac'],
                     'interior_px': int(interior.sum()),
                     'pupil_dark_px': int((dark & interior).sum())})
    return sorted(eyes, key=lambda e: e['bbox'][0])

def measure(path):
    im = Image.open(path).convert('RGBA')
    a = np.array(im).astype(int)
    border = max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max())
    eyes = detect_eyes(a)
    return {'size': list(im.size), 'border_alpha_max': int(border),
            'eyes_detected': len(eyes), 'eyes': eyes,
            'pupil_dark_total': sum(e['pupil_dark_px'] for e in eyes)}

# ---- generated clean white-eye pieces --------------------------------------
def gen_piece(gen_im, gen_a, white_bbox):
    """Extract eye piece (white slit + outline) with eye-shaped alpha."""
    x0, y0, x1, y1 = white_bbox
    pad = 14
    crop_a = gen_a[y0 - pad:y1 + pad + 1, x0 - pad:x1 + pad + 1]
    R, G, B = crop_a[:, :, 0], crop_a[:, :, 1], crop_a[:, :, 2]
    white = (np.minimum(np.minimum(R, G), B) > 185) & \
            ((np.maximum(np.maximum(R, G), B) - np.minimum(np.minimum(R, G), B)) < 35)
    lab, n = ndimage.label(white)
    # component overlapping the centre of the white bbox
    cy, cx = pad + (y1 - y0) // 2, pad + (x1 - x0) // 2
    # nearest labelled pixel to centre
    ys, xs = np.where(lab > 0)
    k = int(np.argmin((ys - cy) ** 2 + (xs - cx) ** 2))
    m = lab == lab[ys[k], xs[k]]
    mask = ndimage.binary_fill_holes(ndimage.binary_dilation(m, iterations=5))
    ys, xs = np.where(mask)
    by0, by1, bx0, bx1 = ys.min(), ys.max(), xs.min(), xs.max()
    piece = gen_im.crop((x0 - pad + bx0, y0 - pad + by0, x0 - pad + bx1 + 1, y0 - pad + by1 + 1)).convert('RGBA')
    alpha = Image.fromarray((mask[by0:by1 + 1, bx0:bx1 + 1] * 255).astype(np.uint8))
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.2))
    piece.putalpha(alpha)
    # tone-match: generated white is pure 255, source eye white ~245
    arr = np.array(piece).astype(float)
    arr[:, :, :3] *= 0.965
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')

# measured source eye-outline boxes (dark outline component bbox, p0 cells)
# generated white-slit boxes from the head sheet (front L/R, 3q near/far, side)
GEN_BOX = {'frontL': [303, 376, 368, 402], 'frontR': [421, 376, 485, 402],
           'qNear': [1222, 368, 1284, 395], 'qFar': [1336, 386, 1376, 406],
           'side': [2009, 363, 2057, 394]}
# yaw -> [(gen_key, target_outline_box, mirror_piece)]
PLACEMENTS = {
    'yaw000-front': [('frontL', [372, 113, 404, 128], False),
                     ('frontR', [418, 113, 448, 128], False)],
    'yaw045-3q-front-right': [('qNear', [426, 114, 459, 127], False),
                              ('qFar', [471, 115, 494, 129], False)],
    'yaw090-side-right': [('side', [474, 112, 500, 130], False)],
}
def mirror_box(b, w=800):
    return [w - 1 - b[2], b[1], w - 1 - b[0], b[3]]
PLACEMENTS['yaw315-3q-front-left'] = [(k, mirror_box(b), True)
                                      for k, b, _ in PLACEMENTS['yaw045-3q-front-right']]
PLACEMENTS['yaw270-side-left'] = [(k, mirror_box(b), True)
                                  for k, b, _ in PLACEMENTS['yaw090-side-right']]

def main():
    os.makedirs(os.path.join(ROOT, 'cells'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'proof'), exist_ok=True)
    gen_im = Image.open(GEN).convert('RGBA')
    gen_a = np.array(gen_im).astype(int)
    pieces = {k: gen_piece(gen_im, gen_a, v) for k, v in GEN_BOX.items()}
    for k, p in pieces.items():
        p.save(os.path.join(ROOT, 'generated', f'eye-piece-{k}.png'))

    gate = {'status': 'NOT APPROVED pending owner verdict',
            'owner_rule': 'Dec 20 23:10 CST: no pupils by default; solid white '
                          'Batman/Robin mask eyes; pupils only when owner says / scene beat',
            'method': '35/40 cells already solid-white (or back, no eyes): copied '
                      'pixel-identical. 5 p0-level front-facing cells: generated '
                      'clean solid-white eye pieces (identity-locked head sheet in '
                      'generated/) scaled to measured eye-outline boxes, eye-shaped '
                      'alpha. No pupil-fill paint, no band slices, no square crops.',
            'gate_definition': 'eye whites detected as white components ringed by '
                      'purple cowl, fragments grouped per eye; interior = convex '
                      'hull of white px eroded 2px; pupil_dark_px = px with '
                      'max(RGB)<80 inside interior. Border alpha max must be 0.',
            'cells': {}, 'per_pitch': {}, 'per_yaw': {}}
    for pitch in PITCHES:
        gate['per_pitch'][pitch] = {'cells': 0, 'pupil_dark_before': 0, 'pupil_dark_after': 0}
        for yaw in YAWS:
            name = f'{pitch}__{yaw}.png'
            src = os.path.join(SRC, name)
            dst = os.path.join(ROOT, 'cells', name)
            before = measure(src)
            edited = pitch == 'p0-level' and yaw in PLACEMENTS
            if edited:
                im = Image.open(src).convert('RGBA')
                for key, box, mir in PLACEMENTS[yaw]:
                    piece = pieces[key]
                    if mir:
                        piece = piece.transpose(Image.FLIP_LEFT_RIGHT)
                    tw, th = box[2] - box[0] + 3, box[3] - box[1] + 3
                    piece_r = piece.resize((tw, th), Image.LANCZOS)
                    im.alpha_composite(piece_r, (box[0] - 1, box[1] - 1))
                im.save(dst)
            else:
                shutil.copyfile(src, dst)
            after = measure(dst)
            # changed-pixel audit vs source
            sa = np.array(Image.open(src).convert('RGBA')).astype(int)
            da = np.array(Image.open(dst).convert('RGBA')).astype(int)
            diff = np.abs(sa - da).max(axis=2) > 8
            dys, dxs = np.where(diff)
            changed = {'changed_px': int(diff.sum()),
                       'changed_bbox': ([int(dxs.min()), int(dys.min()),
                                         int(dxs.max()), int(dys.max())] if len(dxs) else None),
                       'pixel_identical': bool(diff.sum() == 0)}
            gate['cells'][name] = {'pitch': pitch, 'yaw': yaw, 'edited': edited,
                                   'before': before, 'after': after, **changed,
                                   'sha256': hashlib.sha256(open(dst, 'rb').read()).hexdigest()}
            pp = gate['per_pitch'][pitch]
            pp['cells'] += 1
            pp['pupil_dark_before'] += before['pupil_dark_total']
            pp['pupil_dark_after'] += after['pupil_dark_total']
            py = gate['per_yaw'].setdefault(yaw, {'cells': 0, 'pupil_dark_before': 0,
                                                  'pupil_dark_after': 0})
            py['cells'] += 1
            py['pupil_dark_before'] += before['pupil_dark_total']
            py['pupil_dark_after'] += after['pupil_dark_total']
            print(name, 'edited' if edited else 'copy',
                  'pupil_dark', before['pupil_dark_total'], '->', after['pupil_dark_total'],
                  'eyes', after['eyes_detected'], 'border', after['border_alpha_max'],
                  'changed', changed['changed_px'], flush=True)
    gate['totals'] = {
        'cells': len(gate['cells']),
        'edited_cells': sum(1 for c in gate['cells'].values() if c['edited']),
        'pixel_identical_cells': sum(1 for c in gate['cells'].values() if c['pixel_identical']),
        'pupil_dark_before': sum(c['before']['pupil_dark_total'] for c in gate['cells'].values()),
        'pupil_dark_after': sum(c['after']['pupil_dark_total'] for c in gate['cells'].values()),
        'border_alpha_max_overall': max(c['after']['border_alpha_max'] for c in gate['cells'].values()),
        'eyes_detected_after': sum(c['after']['eyes_detected'] for c in gate['cells'].values()),
    }
    with open(os.path.join(ROOT, 'proof', 'gate.json'), 'w') as f:
        json.dump(gate, f, indent=1)
    print(json.dumps(gate['totals'], indent=1))
    make_proofs(gate)

def make_proofs(gate):
    # 40-cell chart: rows pitch, cols yaw, labeled
    tw, th, lab_h = 190, 285, 30
    chart = Image.new('RGB', (8 * tw, 5 * (th + lab_h)), (217, 217, 217))
    d = ImageDraw.Draw(chart)
    font = ImageFont.truetype(FONT, 16)
    for r, pitch in enumerate(PITCHES):
        for c, yaw in enumerate(YAWS):
            im = Image.open(os.path.join(ROOT, 'cells', f'{pitch}__{yaw}.png')).convert('RGBA')
            im.thumbnail((tw - 8, th - 8), Image.LANCZOS)
            x = c * tw + (tw - im.width) // 2
            y = r * (th + lab_h) + (th - im.height) // 2
            chart.paste(im, (x, y), mask=im.split()[3])
            label = f'{pitch} {yaw[3:6]}'
            d.rectangle([c * tw, r * (th + lab_h) + th, (c + 1) * tw - 1,
                         (r + 1) * (th + lab_h) - 1], fill=(30, 30, 30))
            d.text((c * tw + 8, r * (th + lab_h) + th + 6), label, fill='white', font=font)
    chart.save(os.path.join(ROOT, 'proof', 'cape-jones-white-eyes-40cell-chart.jpg'), quality=84)

    # eye zoom: 5 pitches x front/3q/side, head crop centred on purple cowl
    cols = ['yaw000-front', 'yaw045-3q-front-right', 'yaw090-side-right']
    cw, ch, lab_h = 440, 360, 34
    zoom = Image.new('RGB', (3 * cw, 5 * (ch + lab_h)), 'white')
    d = ImageDraw.Draw(zoom)
    font = ImageFont.truetype(FONT, 22)
    for r, pitch in enumerate(PITCHES):
        for c, yaw in enumerate(cols):
            im = Image.open(os.path.join(ROOT, 'cells', f'{pitch}__{yaw}.png')).convert('RGBA')
            a = np.array(im).astype(int)
            R, G, B, A = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
            purple = (A > 200) & (B > R + 4) & (B > G + 12) & (R > 25) & (R < 175) & (B > 45)
            ys, xs = np.where(purple)
            ymin = ys.min(); sel = ys < ymin + 300
            hx0, hx1 = xs[sel].min(), xs[sel].max()
            cx = (hx0 + hx1) // 2
            half = max(85, (hx1 - hx0) // 2 + 25)
            # centre vertically on detected eyes when present, else cowl top
            eyes = gate['cells'][f'{pitch}__{yaw}.png']['after']['eyes']
            if eyes:
                ey = sum((e['bbox'][1] + e['bbox'][3]) // 2 for e in eyes) // len(eyes)
                ex = sum((e['bbox'][0] + e['bbox'][2]) // 2 for e in eyes) // len(eyes)
                cx, cy = ex, ey
            else:
                cy = ymin + half
            box = (max(0, cx - half), max(0, cy - half * ch // cw),
                   min(800, cx + half), min(1200, cy + half * ch // cw))
            crop = im.crop(box).resize((cw, ch), Image.LANCZOS)
            bg = Image.new('RGB', (cw, ch), 'white')
            bg.paste(crop, mask=crop.split()[3])
            zoom.paste(bg, (c * cw, r * (ch + lab_h)))
            pd = gate['cells'][f'{pitch}__{yaw}.png']['after']['pupil_dark_total']
            d.rectangle([c * cw, r * (ch + lab_h) + ch, (c + 1) * cw - 1,
                         (r + 1) * (ch + lab_h) - 1], fill=(30, 30, 30))
            d.text((c * cw + 8, r * (ch + lab_h) + ch + 6),
                   f'{pitch} {yaw[3:6]}  pupil_dark={pd}', fill='white', font=font)
    zoom.save(os.path.join(ROOT, 'proof', 'zoom-eyes-white.jpg'), quality=88)
    print('proofs saved')

if __name__ == '__main__':
    main()
