#!/usr/bin/env python3
"""Jerome mouth-placement fix only. Everything else = rig v3 exact.
Computed landmarks: face symmetry center + native mouth dark components
on front-figure pixels; teeth anchor = bright-teeth bbox center in the
grill piece. Swap is anchored by the TEETH, not the image box (v3 bug:
image-box centering + pivot 9px left of face center left teeth floating
left/low inside native lips, patch too small to cover them)."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

OLD = os.path.expanduser('~/workspace/cape-jerome-rig-v3-dec20')
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OLD)
import rig2, render_nocrop

# ---------- compute landmarks from pixels ----------
front = np.asarray(Image.open(f'{OLD}/grease-pencil/front-figure.png').convert('RGB')).astype(float)
best = None
for cx in np.arange(280, 301, 0.5):
    ds = np.arange(5, 58)
    a = np.array([front[165:282, int(round(cx-d))] for d in ds])
    b = np.array([front[165:282, int(round(cx+d))] for d in ds])
    err = float(np.mean(np.abs(a-b)))
    if best is None or err < best[1]: best = (float(cx), err)
FACE_CX, sym_err = best
# native mouth dark components (upper/lower lip lines)
m = front.max(2) < 115
lab, n = ndimage.label(m[232:270, 250:340])
comps = []
for i in range(1, n+1):
    ys, xs = np.where(lab == i)
    if len(xs) > 20:
        comps.append({'n': int(len(xs)), 'x': [int(250+xs.min()), int(250+xs.max())],
                      'y': [int(232+ys.min()), int(232+ys.max())],
                      'centroid': [float(250+xs.mean()), float(232+ys.mean())]})
mouth_comps = [c for c in comps if 270 < c['centroid'][0] < 320 and c['y'][0] >= 240]
NATIVE = {'x': [min(c['x'][0] for c in mouth_comps), max(c['x'][1] for c in mouth_comps)],
          'y': [min(c['y'][0] for c in mouth_comps), max(c['y'][1] for c in mouth_comps)]}
NATIVE_C = [(NATIVE['x'][0]+NATIVE['x'][1])/2, (NATIVE['y'][0]+NATIVE['y'][1])/2]
# nose bottom dark component
nose = [c for c in comps if c['y'][1] <= 240 and 270 < c['centroid'][0] < 320]
NOSE_BOTTOM = max(c['y'][1] for c in nose)
# chin: lowest skin row near center column band
skin = (front[:,:,0] > 120) & (front[:,:,0] > front[:,:,1]+25)
col = skin[240:300, int(FACE_CX)-6:int(FACE_CX)+7].any(1)
CHIN_Y = 240 + int(np.where(col)[0].max())
MOUTH_TARGET = [FACE_CX, NATIVE_C[1]]  # face center x, native mouth center y

# ---------- tighter clean-alpha grill piece from same existing art ----------
src = Image.open(f'{OLD}/pieces/mouth_grill.png').convert('RGBA')
# crop to lips/teeth region of the existing piece, shaped feathered alpha
box = (38, 28, 248, 168)
crop = src.crop(box)
w, h = crop.size
yy, xx = np.mgrid[0:h, 0:w]
ell = ((xx-w*0.50)/(w*0.50))**2 + ((yy-h*0.50)/(h*0.50))**2
feather = np.clip((1-ell)*2.6, 0, 1)**0.65
arr = np.asarray(crop).astype(float)
arr[:,:,3] = np.minimum(arr[:,:,3], feather*255)
piece = Image.fromarray(arr.astype(np.uint8), 'RGBA')
pad = 16
canvas = Image.new('RGBA', (piece.width+2*pad, piece.height+2*pad), (0,0,0,0))
canvas.alpha_composite(piece, (pad, pad))
os.makedirs(f'{ROOT}/pieces', exist_ok=True)
canvas.save(f'{ROOT}/pieces/mouth_grill_centered.png')
# teeth anchor in new piece coords (bright teeth, main components only)
mp = np.asarray(canvas).astype(int)
bright = (mp[:,:,0] > 175) & (mp[:,:,1] > 175) & (mp[:,:,2] > 165) & (mp[:,:,3] > 128)
lab, n = ndimage.label(bright)
pts = []
for i in range(1, n+1):
    ys, xs = np.where(lab == i)
    if len(xs) > 30: pts.append((xs, ys))
xs = np.concatenate([p[0] for p in pts]); ys = np.concatenate([p[1] for p in pts])
TEETH_BBOX = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
TEETH_ANCHOR = [(TEETH_BBOX[0]+TEETH_BBOX[2])/2, (TEETH_BBOX[1]+TEETH_BBOX[3])/2]
TEETH_CENTROID = [float(xs.mean()), float(ys.mean())]
border = int(max(mp[:2,:,3].max(), mp[-2:,:,3].max(), mp[:,:2,3].max(), mp[:,-2:,3].max()))

# scale: teeth span -> 54px front space (native lip outer ~68, dark mouth 36);
# laugh 1.15x width, 1.18x height. Patch then covers native mouth fully.
TEETH_SPAN = TEETH_BBOX[2]-TEETH_BBOX[0]+1
REGISTRY = {
 'status': 'NOT APPROVED pending owner verdict',
 'owner_verdict_dec21_2306': 'Jerome rig v3 DISAPPROVED for mouth placement only; everything else good. Mouth floating too much to side/off face, center better, computing + zoom, teeth showing, show fixed version.',
 'face_center_x_front_px': FACE_CX, 'symmetry_error': sym_err,
 'native_mouth_bbox_front_px': NATIVE, 'native_mouth_center': NATIVE_C,
 'nose_bottom_y': NOSE_BOTTOM, 'chin_y': CHIN_Y,
 'mouth_target_front_px': MOUTH_TARGET,
 'old_pivot_front_px': list(rig2.PIVOT['mouth']),
 'old_pivot_error_px': [rig2.PIVOT['mouth'][0]-MOUTH_TARGET[0], rig2.PIVOT['mouth'][1]-MOUTH_TARGET[1]],
 'teeth_bbox_piece_px': TEETH_BBOX, 'teeth_anchor_piece_px': TEETH_ANCHOR,
 'teeth_centroid_piece_px': TEETH_CENTROID, 'piece_size': list(canvas.size),
 'piece_border_alpha': border,
 'swaps': {
   'grill': {'teeth_span_front_px': 44, 'height_mult': 1.0},
   'laugh': {'teeth_span_front_px': 50, 'height_mult': 1.18}},
 'rule': 'anchor teeth bbox center on mouth_target, rotate about head pivot with head_tilt, cover native mouth, nose visible, canonical scale per swap, no image-box centering',
}
json.dump(REGISTRY, open(f'{ROOT}/mouth-registry.json', 'w'), indent=1)

# ---------- renderer: v3 layer exact, mouth placement only changed ----------
CW, CH, S, OFF = render_nocrop.CW, render_nocrop.CH, render_nocrop.S, render_nocrop.OFF
def layer_fixed(pose):
    p = dict(head_tilt=0, arm_r=0, arm_l=0, fore_r=0, fore_l=0, hand_r=0, hand_l=0,
             mouth='rest', bob=0, leg_r=0, leg_l=0, shin_r=0, shin_l=0, lean=0)
    p.update(pose or {})
    saved = p['mouth']; p['mouth'] = 'rest'
    c = render_nocrop.layer(p)  # identical v3 art/pivots/poses, no mouth
    p['mouth'] = saved
    if saved == 'rest': return c, None
    spec = REGISTRY['swaps'][saved]
    scale = spec['teeth_span_front_px'] / TEETH_SPAN * S
    im = canvas.resize((round(canvas.width*scale),
                        round(canvas.height*scale*spec['height_mult'])), Image.LANCZOS)
    ax, ay = TEETH_ANCHOR[0]*scale, TEETH_ANCHOR[1]*scale*spec['height_mult']
    tilt = p['head_tilt']
    if tilt:
        # rotate about the teeth anchor itself
        D = int(math.hypot(im.width, im.height)) + 8
        big = Image.new('RGBA', (D, D), (0,0,0,0))
        big.alpha_composite(im, (round(D/2-ax), round(D/2-ay)))
        im = big.rotate(tilt, resample=Image.BICUBIC, expand=False)
        ax = ay = D/2
    off = (OFF[0] + p['lean']*4, OFF[1] + p['bob'])
    mx, my = rig2.rot_pt(tuple(MOUTH_TARGET), rig2.PIVOT['head'], tilt)
    x, y = round(off[0] + mx*S - ax), round(off[1] + my*S - ay)
    c.alpha_composite(im, (x, y))
    # measured teeth center on canvas vs target on canvas
    meas = [(x+ax - off[0])/S, (y+ay - off[1])/S]
    err = [meas[0]-mx, meas[1]-my]
    return c, {'mouth': saved, 'head_tilt': tilt, 'target_front_px': [mx, my],
               'measured_anchor_front_px': meas, 'center_error_px': err}

def frame_fixed(pose, label, W=1280, H=720):
    c, info = layer_fixed(pose)
    chk = render_nocrop.check(c, label)
    bg = Image.new('RGB', (W, H), (24, 18, 52)); d = ImageDraw.Draw(bg)
    d.ellipse([W/2-300, H-92, W/2+300, H-30], fill=(64, 32, 120))
    bb = c.getchannel('A').getbbox(); ch = c.crop(bb)
    k = min((H-70)/ch.height, (W-120)/ch.width)
    ch = ch.resize((round(ch.width*k), round(ch.height*k)), Image.LANCZOS)
    bg.paste(ch, ((W-ch.width)//2, H-45-ch.height), ch)
    d.text((40, 36), 'JEROME rig v4 MOUTH FIX - NOT APPROVED', fill=(255, 215, 120))
    d.text((40, H-34), label.upper(), fill=(255, 255, 255))
    return bg, chk, info

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/frames', exist_ok=True)
    os.makedirs(f'{ROOT}/proof', exist_ok=True)
    os.makedirs(f'{ROOT}/renders', exist_ok=True)
    checks, mouth_checks = [], []
    # before/after face zoom, same scale: v3 layer vs fixed layer, same crop
    for name in ['talk', 'laugh', 'raise']:
        pose = rig2.POSES[name]
        before = render_nocrop.layer(pose)
        after, info = layer_fixed(pose); mouth_checks.append(info)
        # head region in layer canvas coords
        cx = OFF[0] + FACE_CX*S; cy = OFF[1] + 230*S
        boxc = (int(cx-260), int(cy-300), int(cx+260), int(cy+300))
        pair = Image.new('RGB', (1040, 640), (24, 18, 52))
        for i, (img, lab) in enumerate([(before, 'BEFORE v3'), (after, 'AFTER v4 mouth fix')]):
            crop = img.crop(boxc)
            bgc = Image.new('RGB', crop.size, (24, 18, 52)); bgc.paste(crop, (0, 0), crop)
            bgc = bgc.resize((520, 600), Image.LANCZOS)
            pair.paste(bgc, (i*520, 40))
            ImageDraw.Draw(pair).text((i*520+16, 12), f'{name.upper()} {lab}', fill=(255, 215, 120))
        pair.save(f'{ROOT}/proof/before-after-{name}-face.jpg', quality=95)
    seq = [('idle', 6), ('talk', 14), ('laugh', 14), ('raise', 12),
           ('arms_up', 8), ('talk', 12), ('walk_r', 4), ('walk_l', 4), ('idle', 6)]
    poses = dict(rig2.POSES)
    poses['arms_up'] = {'mouth': 'grill', 'arm_r': 140, 'arm_l': 140, 'fore_r': 20, 'fore_l': 20, 'hand_r': 15, 'hand_l': 15}
    BASE = dict(head_tilt=0, arm_r=0, arm_l=0, fore_r=0, fore_l=0, hand_r=0, hand_l=0,
                mouth='rest', bob=0, leg_r=0, leg_l=0, shin_r=0, shin_l=0, lean=0)
    prev = {**BASE, **poses['idle']}; idx = 0
    for name, hold in seq:
        target = {**BASE, **poses[name]}
        for f in range(hold):
            t = (f+1)/hold; t = t*t*(3-2*t); p = {}
            for k in set(prev) | set(target):
                va, vb = prev.get(k, 0), target.get(k, 0)
                p[k] = va+(vb-va)*t if isinstance(va, (int, float)) and isinstance(vb, (int, float)) else (vb if t > 0.4 else va)
            p['bob'] = p.get('bob', 0) - abs(math.sin(f/hold*math.pi))*5
            img, chk, info = frame_fixed(p, name); checks.append(chk)
            if info: mouth_checks.append(info)
            img.save(f'{ROOT}/frames/{idx:03d}.png'); idx += 1
        prev = target
    sheet = Image.new('RGB', (1920, 1080), (24, 18, 52))
    for i, n in enumerate(['idle', 'talk', 'laugh', 'raise', 'arms_up', 'walk_r']):
        img, _, _ = frame_fixed(poses[n], n, 640, 540)
        sheet.paste(img, ((i % 3)*640, (i//3)*540))
    sheet.save(f'{ROOT}/proof/poses-v4-mouth-fix.jpg', quality=92)
    subprocess.run(['ffmpeg', '-y', '-framerate', '8', '-i', f'{ROOT}/frames/%03d.png',
                    '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-c:v', 'libx264',
                    '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest',
                    f'{ROOT}/renders/jerome-rig-v4-mouth-fix-proof.mp4'],
                   check=True, capture_output=True)
    errs = [max(abs(e[0]), abs(e[1])) for e in (m['center_error_px'] for m in mouth_checks)]
    gate = {'status': 'NOT APPROVED pending owner verdict',
            'v3_verdict': 'DISAPPROVED mouth placement only, everything else good (owner Dec21 23:06 CST)',
            'registry': REGISTRY,
            'mouth_frames_checked': len(mouth_checks),
            'max_center_error_front_px': max(errs),
            'no_crop_window': {'frames_checked': len(checks),
                               'border_alpha_max': max(c['border_alpha'] for c in checks),
                               'min_margin_px': min(c['margin_px'] for c in checks)},
            'piece_border_alpha': border, 'pass': border == 0 and max(errs) <= 1.0}
    json.dump(gate, open(f'{ROOT}/proof/gate-v4-mouth-fix.json', 'w'), indent=1)
    print(json.dumps({k: gate[k] for k in ('mouth_frames_checked', 'max_center_error_front_px', 'no_crop_window', 'pass')}, indent=1))
    print('face_cx', FACE_CX, 'native', NATIVE, NATIVE_C, 'target', MOUTH_TARGET,
          'teeth_anchor', TEETH_ANCHOR, 'frames', idx)
