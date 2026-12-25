import importlib.util, os, sys, json, hashlib, math
import numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.expanduser('~/workspace/cape-dancers-chowder-dec20')
OUT = os.path.expanduser('~/workspace/cape-dancers-chowder-moving-dec20/proof')
sys.path.insert(0, os.path.expanduser('~/workspace/cape-dance-cutscene-dec19'))
import dances
def load(name):
    spec = importlib.util.spec_from_file_location(name + '_rig_moving', f'{ROOT}/{name}/rig.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
RIGS = {n: load(n) for n in ('velvet', 'roxie', 'sable')}
os.makedirs(OUT, exist_ok=True)

# ---- GATE: pattern fixed in screen coords while outfit/body moves ----
gate = {}
for n, mod in RIGS.items():
    frames = []
    for dx in (-110, 0, 110):
        pose = mod.Pose(); pose.pelvis = (pose.pelvis[0] + dx, pose.pelvis[1])
        base, mask, pat, W, ang = mod.render_character(pose, canvas=(820, 1080), return_mask=True)
        off = mod.render_character(pose, canvas=(820, 1080), chowder=False)
        diff = np.abs(base[..., :3] - off[..., :3]).max(axis=2) > 1
        ys, xs = np.where(mask)
        # dark print pixels inside outfit
        thr = 150 if n == 'sable' else 95
        dark = mask & (base[..., :3].mean(axis=2) < thr)
        dark_off = mask & (off[..., :3].mean(axis=2) < thr)
        remnant = int((dark & ~pat).sum()); remnant_off = int((dark_off & ~pat).sum())
        frames.append(dict(dx=dx, pat_hash=hashlib.sha256(pat.tobytes()).hexdigest(),
                           outfit_cx=float(xs.mean()), pat_on_outfit=int((pat & mask).sum()),
                           outside_outfit_px=int((diff & ~mask).sum()), dark=dark, remnant=remnant, remnant_off=remnant_off))
        print(n, dx, 'cx', round(float(xs.mean()), 1), 'pat_on_outfit', int((pat & mask).sum()),
              'outside', int((diff & ~mask).sum()), flush=True)
    # screen-fixed proof: dark print overlap frame(-110) vs frame(+110) in
    # SCREEN coords must beat overlap after shifting by body travel (220px)
    d0, d2 = frames[0]['dark'], frames[2]['dark']
    screen_overlap = int((d0 & d2).sum())
    shifted = np.zeros_like(d0); shifted[:, 220:] = d0[:, :-220]
    body_overlap = int((shifted & d2).sum())
    gate[n] = dict(pattern=mod.SPEC['chowder_outfit']['pattern'],
                   pattern_layer_identical_all_frames=len({f['pat_hash'] for f in frames}) == 1,
                   outfit_cx_travel_px=round(frames[2]['outfit_cx'] - frames[0]['outfit_cx'], 1),
                   pat_on_outfit_px=[f['pat_on_outfit'] for f in frames],
                   outside_outfit_px=[f['outside_outfit_px'] for f in frames],
                   dark_print_screen_overlap=screen_overlap,
                   dark_print_body_shifted_overlap=body_overlap,
                   baked_remnant_px=[f['remnant'] for f in frames],
                   baked_dark_px_before=[f['remnant_off'] for f in frames])
    print(n, gate[n], flush=True)
assert all(g['pattern_layer_identical_all_frames'] and g['outfit_cx_travel_px'] > 160
           and min(g['pat_on_outfit_px']) > 400 and max(g['outside_outfit_px']) == 0
           for g in gate.values()), gate
json.dump(gate, open(f'{OUT}/gate.json', 'w'), indent=1)
print('GATE PASS')

# ---- VIDEO: dance + big side-to-side travel through fixed pattern ----
W, H = 1280, 720
lib = dances.LIBRARY['original-party-dance']
NEUTRAL_H = {'velvet': (971, 0.82), 'roxie': (967, 0.78), 'sable': (940, 0.92)}
LAYOUT = [('sable', 300, 470), ('velvet', 640, 500), ('roxie', 980, 530)]
os.makedirs(f'{OUT}/frames', exist_ok=True)
for k in range(72):
    beat = k / 6.0
    yy, xx = np.mgrid[0:H, 0:W].astype(float); u = (yy / H)[..., None]
    img = np.array([70, 26, 86.]) * (1 - u) + np.array([38, 14, 58.]) * u
    travel = 95 * math.sin(2 * math.pi * k / 72.0)  # body travels, pattern does not
    for name, cx, height in LAYOUT:
        mod = RIGS[name]; nh, ns = NEUTRAL_H[name]; scale = height / nh * ns
        base_p = tuple(mod.SPEC.get('pelvis_default', (540 / 0.82, 1215 / 0.82 - 565)))
        py = 660 - (1207 - ns * base_p[1]) * (scale / ns)
        p = dances.dance_pose(beat, phase=lib['phases'][name], style=lib['styles'][name])
        pose = dances.retarget(mod, p, ((410 + travel) / scale, py / scale))
        saved = mod.SPEC['scale']; mod.SPEC['scale'] = scale
        # pattern fixed to FINAL frame: generate wide, slice this sub-canvas
        wide = mod.chowder_pattern((W + 440, H))
        dx = cx - 410
        spots = wide[:, 220 + dx:220 + dx + 820]
        c = mod.render_character(pose, canvas=(820, H), spots=spots)
        mod.SPEC['scale'] = saved
        full = np.zeros((H, W, 4)); sx = max(-dx, 0); ddx = max(dx, 0)
        w = min(820 - sx, W - ddx); full[:, ddx:ddx + w] = c[:, sx:sx + w]
        a = full[..., 3:4] / 255; img = full[..., :3] + img * (1 - a)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{OUT}/frames/f{k:02d}.png')
    if k % 12 == 0: print('frame', k, flush=True)
print('frames done')
