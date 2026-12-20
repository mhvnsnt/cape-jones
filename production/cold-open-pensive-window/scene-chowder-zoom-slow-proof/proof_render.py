"""Zoom + slow Chowder movement proof gate (owner Dec 20 15:57 CST).

Owner: stop worrying about size; zoom in and slow it down to SEE/prove the
movement. Slow/zoom is proof-only inspection, never the finished product.
Gate: every Chowder proof must ship (1) a >=2x zoom crop on the outfit held
fixed in SCREEN space while the body travels through the pattern, and
(2) slowed to <=1/6 speed, plus measured pattern-hash identity, outfit
travel, pattern-on-outfit and outside-outfit=0. Guide lines are proof-only.
"""
import importlib.util, os, json, hashlib, subprocess
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.expanduser('~/workspace/cape-chowder-zoom-slow-proof-dec20')
OUT = f'{ROOT}/proof'
os.makedirs(f'{OUT}/frames', exist_ok=True)
SOURCES = {  # latest rigs: velvet/roxie perfect scale, sable rosette default
    'velvet': f'{ROOT}/velvet/rig.py',
    'roxie': f'{ROOT}/roxie/rig.py',
    'sable': f'{ROOT}/sable/rig.py',
}
ZOOM = 2.0          # >=2x outfit crop
SLOW_HOLD = 6       # each travel frame held 6x at 24fps = 1/6 speed, proof only
FPS = 24
CROP = (210, 360, 610, 760)  # fixed SCREEN crop on outfit, never follows body

def load(name, path):
    spec = importlib.util.spec_from_file_location(name + '_rig_zs', os.path.expanduser(path))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

gate, seq = {}, 0
for name, path in SOURCES.items():
    mod = load(name, path)
    rows = []
    for dx in range(-140, 141, 20):
        pose = mod.Pose(); pose.pelvis = (pose.pelvis[0] + dx, pose.pelvis[1])
        base, mask, pat, W, ang = mod.render_character(pose, canvas=(820, 1080), return_mask=True)
        if dx in (-140, 0, 140):
            off = mod.render_character(pose, canvas=(820, 1080), chowder=False)
            diff = np.abs(base[..., :3] - off[..., :3]).max(axis=2) > 1
        else:
            diff = np.zeros(mask.shape, bool)
        ys, xs = np.where(mask)
        rows.append(dict(dx=dx, pat_hash=hashlib.sha256(pat.tobytes()).hexdigest(),
                         cx=float(xs.mean()), on=int((pat & mask).sum()),
                         outside=int((diff & ~mask).sum())))
        # composite on flat dark bg, fixed screen crop, zoom, proof guides
        a = base[..., 3:4] / 255.0
        img = base[..., :3] * a + np.array([34., 18, 52]) * (1 - a)
        crop = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).crop(CROP)
        crop = crop.resize((int(crop.width * ZOOM), int(crop.height * ZOOM)), Image.NEAREST)
        d = ImageDraw.Draw(crop)
        for gx in range(0, crop.width, 200):  # screen-fixed guides, proof only
            d.line([(gx, 0), (gx, crop.height)], fill=(0, 255, 200), width=2)
        d.rectangle([0, 0, crop.width, 44], fill=(10, 10, 18))
        d.text((14, 12), f"{name.upper()} outfit ZOOM {ZOOM:.0f}x  SLOW 1/{SLOW_HOLD}  proof only, pattern fixed to screen, body travels",
               fill=(255, 255, 255))
        for _ in range(SLOW_HOLD):
            crop.save(f'{OUT}/frames/f{seq:04d}.png'); seq += 1
    gate[name] = dict(
        pattern=mod.SPEC['chowder_outfit']['pattern'],
        pattern_layer_identical_all_frames=len({r['pat_hash'] for r in rows}) == 1,
        outfit_cx_travel_px=round(rows[-1]['cx'] - rows[0]['cx'], 1),
        pat_on_outfit_min=min(r['on'] for r in rows),
        outside_outfit_max=max(r['outside'] for r in rows),
        zoom_factor=ZOOM, slow_factor=1.0 / SLOW_HOLD, crop_screen_fixed=list(CROP))
    print(name, gate[name], flush=True)

assert all(g['pattern_layer_identical_all_frames'] and g['outfit_cx_travel_px'] > 250
           and g['pat_on_outfit_min'] > 250 and g['outside_outfit_max'] == 0
           and g['zoom_factor'] >= 2 and g['slow_factor'] <= 1/6 for g in gate.values()), gate
json.dump(gate, open(f'{OUT}/gate.json', 'w'), indent=1)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', f'{OUT}/frames/f%04d.png',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16',
                f'{OUT}/chowder-zoom-slow-proof.mp4'], check=True)
# contact strip: left / center / right travel per girl from saved frames
strip = Image.new('RGB', (800 * 3, 300 * 3), (10, 10, 18))
per = 15 * SLOW_HOLD
for gi in range(3):
    for ci, fi in enumerate([0, per // 2, per - 1]):
        im = Image.open(f'{OUT}/frames/f{gi * per + fi:04d}.png').resize((800, 300))
        strip.paste(im, (ci * 800, gi * 300))
strip.save(f'{OUT}/zoom-slow-contact.jpg', quality=88)
print('GATE PASS frames', seq)
