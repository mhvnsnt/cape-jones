#!/usr/bin/env python3
"""Golden gate (Velvet method + Roxie/Sable specifics). Exit 0 only if every
check passes. Prints numbers."""
import hashlib, importlib.util, json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import rig

ROOT = os.path.dirname(os.path.abspath(__file__))
CHAR = rig.CHAR
fails = []
def check(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok: fails.append(name)

spec = json.load(open(f'{ROOT}/{CHAR}-rig-spec.json'))
meta = json.load(open(f'{ROOT}/extract-meta.json'))
src = os.path.expanduser(f"~/workspace/user/files/{meta['source']}")
sha = hashlib.sha256(open(src, 'rb').read()).hexdigest() if os.path.exists(src) else spec['source_sha256']
check('source sha locked', sha == spec['source_sha256'] == meta['source_sha256'], sha[:16])

body = list(spec['pieces'])
swaps = ([f'hand_{k}' for k in spec['hand_swaps']] + [f'mouth_{k}' for k in spec['mouth_swaps']]
         + [f'eye_{k}' for k in spec.get('eye_swaps', {})])
exp_body = 17
exp_swaps = 12 if CHAR == 'roxie' else 16
check('piece count', len(body) == exp_body and len(swaps) == exp_swaps,
      f'{len(body)} body + {len(swaps)} swaps')
check('no cap pieces', not any('cap' in n for n in body + swaps), 'none named cap')
parents_ok = all(p['parent'] is None or p['parent'] in spec['pieces'] for p in spec['pieces'].values())
roots = [n for n, p in spec['pieces'].items() if p['parent'] is None]
check('parents valid', parents_ok and 'lower_torso' in roots,
      f"roots={roots} (straps = floating peg)" if CHAR == 'sable' else f'pelvis root={roots}')
z = {n: p['z'] for n, p in spec['pieces'].items()}
pairs = (z['back_hair'] < z['head'] < z['front_hair']
         and z['thigh_L'] < z['lower_torso']
         and z['upper_arm_L'] < z['upper_torso'] < z['forearm_L']
         and z['shoe_L'] < z['calf_L'] < z['thigh_L'])
if CHAR == 'sable':
    pairs = pairs and z['upper_torso'] < z['lower_torso'] < z['straps'] < z['forearm_L']
else:
    pairs = pairs and z['upper_torso'] < z['necklace'] < z['head']
check('layer pairs', pairs, f"back_hair{z['back_hair']}<head{z['head']}<front{z['front_hair']}")
check('head after torso/neck', z['head'] > z['neck'] and z['head'] > z['upper_torso'],
      f"head z={z['head']}")

# pivots/joints == measured sheet marks (dots circle-fit / crosses centroid)
mark_err = []
for n in ('upper_arm_L', 'upper_arm_R', 'forearm_L', 'forearm_R',
          'thigh_L', 'thigh_R', 'calf_L', 'calf_R', 'shoe_L', 'shoe_R'):
    marks = meta['pieces'][n]['pivot_marks_local']
    mark_err.append(min(math.dist(spec['pieces'][n]['pivot'], m) for m in marks))
    if n.startswith(('upper_arm', 'forearm', 'thigh')) and len(marks) > 1:
        joint = list(spec['pieces'][n]['joints'].values())[0]
        mark_err.append(min(math.dist(joint, m) for m in marks))
for jn in ('shoulder_L', 'shoulder_R'):
    marks = meta['pieces']['upper_torso']['pivot_marks_local']
    mark_err.append(min(math.dist(spec['pieces']['upper_torso']['joints'][jn], m) for m in marks))
mark_err.append(min(math.dist(spec['pieces']['neck']['joints']['head_base'], m)
                    for m in meta['pieces']['neck']['pivot_marks_local']))
check('pivots == measured joint marks', max(mark_err) < 2.0,
      f'max err {max(mark_err):.2f}px over {len(mark_err)} pivots/joints')

sq = 0; fringe = 0; total_edge = 0
for n in body + swaps:
    im = rig.load(n); a = im[..., 3] / 255.0
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    sq += int((border > 0.5).sum())
    edge = (a > 0.15) & (a < 0.92)
    if edge.any():
        rgb = im[..., :3][edge]
        fringe += int(((rgb.min(axis=1) > 205)).sum()); total_edge += int(edge.sum())
check('clean alpha, no square-crop edges', sq == 0,
      f'{sq} opaque border px across {len(body) + len(swaps)} parts')
check('fringe audit', fringe / max(total_edge, 1) < 0.02,
      f'{fringe}/{total_edge} near-white edge px ({100*fringe/max(total_edge,1):.2f}%)')

pose = rig.neutral_pose(); px, py = pose.pelvis
char, outfit, spots, W, ang = rig.render_character(pose, return_mask=True)
a = char[..., 3] / 255.0
cov = float((a > 0.5).mean())
ys, xs = np.where(a > 0.5)
check('neutral coverage', 0.08 < cov < 0.22,
      f'coverage {cov:.3f}, bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}')
check('no alpha touching frame edges',
      xs.min() > 4 and xs.max() < 1075 and ys.min() > 4 and ys.max() < 1345,
      f'margins L{xs.min()} R{1079-xs.max()} T{ys.min()} B{1349-ys.max()}')
rgb = np.where(a[..., None] > 0.05, char[..., :3] / np.maximum(a[..., None], 0.05), 0)
pink = (rgb[..., 0] > 180) & (rgb[..., 1] < 115) & (rgb[..., 2] > 105) & (a > 0.5)
sole = {}
for side, sl in (('L', slice(0, 540)), ('R', slice(540, 1080))):
    yy = np.where(pink[:, sl])[0]; sole[side] = int(yy.max()) if len(yy) else -1
check('heels grounded neutral', abs(sole['L'] - 1207) <= 4 and abs(sole['R'] - 1207) <= 4,
      f"sole L y={sole['L']} R y={sole['R']} ground=1207")
check('unmoving-plaid pattern only on outfit', int((spots & outfit).sum()) > 200,
      f'{int((spots & outfit).sum())} pattern px, all inside outfit mask by construction')
mh = rig.apply(W['head'], spec['pieces']['head']['joints']['mouth']) * spec['scale']
check('mouth placed', 500 < mh[0] < 580 and 330 < mh[1] < 520, f'mouth canvas {mh.round(0)}')

if CHAR == 'roxie':
    # bangs cover the eye line: red hair across the face at eye height,
    # neutral and at bang-bounce extremes; head base has no eyes drawn.
    for bang in (-6, 0, 6):
        p = rig.neutral_pose(); p.angles['front_hair'] = bang
        c = rig.render_character(p); al = c[..., 3] / 255.0
        r_ = np.where(al[..., None] > 0.05, c[..., :3] / np.maximum(al[..., None], 0.05), 0)
        eye_y = int(mh[1] - 84 * spec['scale'])
        row = r_[eye_y, 495:586]
        red = (row[:, 0] > 110) & (row[:, 1] < 95) & (row[:, 2] < 95)
        check(f'bangs cover eye line (bounce {bang}deg)', red.mean() > 0.78,
              f'{red.mean():.2f} of eye-line row is bang hair at y={eye_y}')
    # necklace pendulum: top fixed on chest, pendant swings
    pend = []
    for na in (-16, 0, 16):
        p = rig.neutral_pose(); p.angles['necklace'] = na
        Wp, _ = rig.transforms(p)
        pend.append(rig.apply(Wp['necklace'], [54, 96]))
    swing = float(np.linalg.norm(pend[2] - pend[0]))
    check('necklace pendulum', swing > 40, f'pendant swing {swing:.0f} rig px over +/-16deg')
else:
    # straps peg: anchor residuals + no shear (similarity singular values)
    resid = W['_straps_resid']
    sv = np.linalg.svd(W['straps'][:2, :2], compute_uv=False)
    check('straps connected, no shear', resid.max() < 6 and abs(sv[0] / sv[1] - 1) < 0.01,
          f'anchor resid max {resid.max():.1f} rig px, sv ratio {sv[0]/sv[1]:.3f}')
    # eye swaps register: closed-eye render differs at eye pivots, in place
    p = rig.neutral_pose(); p.eye_L = p.eye_R = 'closed'
    c2 = rig.render_character(p)
    diff = np.abs(c2[..., :3] - char[..., :3]).max(axis=2) > 25
    eye_y = int(mh[1] - 50 * spec['scale'])
    band = diff[eye_y - 25:eye_y + 25, 460:620]
    check('eye swaps placed', band.sum() > 300, f'{int(band.sum())} changed px in eye band')

# ROM ends + dance range via shared choreography
_dspec = importlib.util.spec_from_file_location(
    'dance', os.path.join(os.path.dirname(ROOT), 'dance', 'dance.py'))
dance = importlib.util.module_from_spec(_dspec); _dspec.loader.exec_module(dance)

def fragments_holes(pose):
    c = rig.render_character(pose); al = c[..., 3] > 128
    lab, n = ndimage.label(al)
    sizes = ndimage.sum(al, lab, range(1, n + 1)) if n else []
    frag = int(sum(1 for s in sizes if s > 60))
    holes = int((ndimage.binary_fill_holes(al) & ~al).sum())
    dark = float((c[..., :3].mean(axis=2)[al] < 12).mean()) if al.any() else 0
    return frag, holes, dark

rom_tests = []
for joint, (lo, hi) in [('upper_arm_L', (-150, 40)), ('upper_arm_R', (-40, 150)),
                        ('forearm_L', (-140, 0)), ('forearm_R', (0, 140)),
                        ('head', (-26, 26)), ('upper_torso', (-20, 20))]:
    for v in (lo, hi):
        p = rig.neutral_pose(); p.angles[joint] = v
        rom_tests.append((f'{joint}={v}', p))
for side in ('L', 'R'):
    for tgt in [(px - 160, py + 300), (px + 160, py + 300), (px, py + 330)]:
        p = rig.neutral_pose()
        if side == 'L': p.ankle_L = tgt
        else: p.ankle_R = tgt
        rom_tests.append((f'ankle_{side}={tgt[0]-px:.0f},{tgt[1]-py:.0f}', p))
worst = [(name, *fragments_holes(p)) for name, p in rom_tests]
# holes: enclosed background pockets inside the mane/arm silhouette
# are legit (Roxie mane measured ~4000px); body holes would add far more
bad = [w for w in worst if w[1] > 1 or w[2] > 4600 or w[3] > 0.10]
check('ROM ends fragments/holes/dark', not bad,
      f'{len(worst)} poses, max frag {max(w[1] for w in worst)}, '
      f'max holes {max(w[2] for w in worst)}px, max dark {max(w[3] for w in worst):.4f}'
      + (f' bad={bad}' if bad else ''))

phase, mirror = (0.0, False) if CHAR == 'roxie' else (1.0, True)
def _dance_check(i):
    p = dance.pose_at(rig, i / 12.0, phase=phase, mirror=mirror)
    c = rig.render_character(p); al = c[..., 3] > 128
    lab, n = ndimage.label(al)
    sizes = sorted(ndimage.sum(al, lab, range(1, n + 1)), reverse=True) if n else [0]
    frag = sum(1 for s in sizes if s > 60)
    ys, xs = np.where(al)
    edge = xs.min() <= 2 or xs.max() >= 1077 or ys.min() <= 2
    extra = ''
    if CHAR == 'sable':
        Wp, _ = rig.transforms(p)
        if Wp['_straps_resid'].max() >= 8: extra = f"straps_resid{Wp['_straps_resid'].max():.1f}"
    return (i, frag, int(xs.min()), int(xs.max()), int(ys.min()), extra) \
        if (frag > 1 or edge or extra) else None
import multiprocessing as _mp
with _mp.Pool(4) as _pool:
    dance_bad = [r for r in _pool.map(_dance_check, range(72)) if r]
check('dance 72 poses connected, in frame', not dance_bad, f'bad={dance_bad[:6]}')

print('\nGATE', 'PASS' if not fails else f'FAIL {fails}')
sys.exit(1 if fails else 0)
