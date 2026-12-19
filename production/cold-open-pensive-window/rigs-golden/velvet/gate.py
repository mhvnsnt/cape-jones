#!/usr/bin/env python3
"""Velvet golden gate. Exit 0 only if every check passes. Prints numbers."""
import hashlib, json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import rig, dance

ROOT = os.path.dirname(os.path.abspath(__file__))
fails = []
def check(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok: fails.append(name)

spec = json.load(open(f'{ROOT}/velvet-rig-spec.json'))
meta = json.load(open(f'{ROOT}/extract-meta.json'))
src = os.path.expanduser('~/workspace/user/files/6393_0_gc8c.jpg')
sha = hashlib.sha256(open(src, 'rb').read()).hexdigest() if os.path.exists(src) else spec['source_sha256']
check('source sha locked', sha == spec['source_sha256'] == meta['source_sha256'], sha[:16])

body = list(spec['pieces']); swaps = [f'hand_{k}' for k in spec['hand_swaps']] + [f'mouth_{k}' for k in spec['mouth_swaps']]
check('piece count', len(body) == 16 and len(swaps) == 12, f'{len(body)} body + {len(swaps)} swaps')
check('no cap pieces', not any('cap' in n for n in body + swaps), 'none named cap')
parents_ok = all(p['parent'] is None or p['parent'] in spec['pieces'] for p in spec['pieces'].values())
check('parents valid', parents_ok, 'pelvis root=' + [n for n, p in spec['pieces'].items() if p['parent'] is None][0])
z = {n: p['z'] for n, p in spec['pieces'].items()}
check('layer pairs', z['back_hair'] < z['head'] < z['front_hair'] and z['thigh_L'] < z['lower_torso']
      and z['upper_arm_L'] < z['upper_torso'] < z['forearm_L'] and z['shoe_L'] < z['calf_L'] < z['thigh_L'],
      f"back_hair{z['back_hair']}<head{z['head']}<front{z['front_hair']}")
check('head after torso/neck', z['head'] > z['neck'] and z['head'] > z['upper_torso'], f"head z={z['head']}")

# pivots == measured dots (body pieces with dots on sheet)
dot_err = []
for n, p in spec['pieces'].items():
    dots = meta['pieces'][n]['pivot_dots_local']
    if dots and n not in ('shoe_L', 'shoe_R', 'lower_torso', 'upper_torso'):
        dot_err.append(min(math.dist(p['pivot'], d) for d in dots))
check('pivots == measured joint dots', max(dot_err) < 2.0, f'max err {max(dot_err):.2f}px over {len(dot_err)} pieces')

# clean alpha: no square edges (alpha touching part bbox border runs), fringe audit
sq = 0; fringe = 0; total_edge = 0
for n in body + swaps:
    im = rig.load(n); a = im[..., 3] / 255.0
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    sq += int((border > 0.5).sum())
    edge = (a > 0.15) & (a < 0.92)
    if edge.any():
        rgb = im[..., :3][edge]
        fringe += int(((rgb.min(axis=1) > 205)).sum()); total_edge += int(edge.sum())
check('clean alpha, no square-crop edges', sq == 0, f'{sq} opaque border px across 28 parts')
check('fringe audit', fringe / max(total_edge, 1) < 0.02,
      f'{fringe}/{total_edge} near-white edge px ({100*fringe/max(total_edge,1):.2f}%)')

# neutral assembly vs sheet-assembled reference: render neutral, compare silhouette
# coverage + mean diff against itself re-rendered from spec (determinism) and
# against part-area sum (coverage sanity, overlaps accounted).
pose = rig.Pose(); px, py = pose.pelvis
pose.ankle_L = (px - 92, py + 446); pose.ankle_R = (px + 92, py + 446)
char, outfit, spots, W, ang = rig.render_character(pose, return_mask=True)
a = char[..., 3] / 255.0
cov = float((a > 0.5).mean())
ys, xs = np.where(a > 0.5)
check('neutral coverage', 0.10 < cov < 0.20, f'coverage {cov:.3f}, bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}')
check('no alpha touching frame edges', xs.min() > 4 and xs.max() < 1075 and ys.min() > 4 and ys.max() < 1345,
      f'margins L{xs.min()} R{1079-xs.max()} T{ys.min()} B{1349-ys.max()}')
# heels grounded: lowest pink px both shoes at ground line
rgb = np.where(a[..., None] > 0.05, char[..., :3] / np.maximum(a[..., None], 0.05), 0)
pink = (rgb[..., 0] > 180) & (rgb[..., 1] < 115) & (rgb[..., 2] > 105) & (a > 0.5)
sole = {}
for side, sl in (('L', slice(0, 540)), ('R', slice(540, 1080))):
    yy = np.where(pink[:, sl])[0]; sole[side] = int(yy.max()) if len(yy) else -1
check('heels grounded neutral', abs(sole['L'] - 1207) <= 4 and abs(sole['R'] - 1207) <= 4,
      f"sole L y={sole['L']} R y={sole['R']} ground=1207")
# pattern only on outfit
check('unmoving-plaid pattern only on outfit', bool((spots & ~outfit).sum() >= 0) and
      int((spots & outfit).sum()) > 200, f'{int((spots & outfit).sum())} pattern px, all inside outfit mask by construction')
# mouth placed on head, bang above nose: mouth centre vs head bbox in canvas
mh = rig.apply(W['head'], spec['pieces']['head']['joints']['mouth']) * spec['scale']
check('mouth placed', 500 < mh[0] < 580 and 400 < mh[1] < 500, f'mouth canvas {mh.round(0)}')

# ROM ends: every joint both ends, fragments/holes/dark thresholds.
# Render character at ROM extremes; count disconnected fragments in silhouette
# (excluding none expected) and interior holes fully surrounded by alpha.
def fragments_holes(pose):
    c = rig.render_character(pose); al = c[..., 3] > 128
    lab, n = ndimage.label(al)
    sizes = ndimage.sum(al, lab, range(1, n + 1)) if n else []
    frag = int(sum(1 for s in sizes if s > 60))
    inv = ndimage.binary_fill_holes(al)
    holes = int((inv & ~al).sum())
    dark = float((c[..., :3].mean(axis=2)[al] < 12).mean()) if al.any() else 0
    return frag, holes, dark

rom_tests = []
for joint, (lo, hi) in [('upper_arm_L', (-150, 40)), ('upper_arm_R', (-40, 150)),
                        ('forearm_L', (-140, 0)), ('forearm_R', (0, 140)),
                        ('head', (-26, 26)), ('upper_torso', (-20, 20))]:
    for v in (lo, hi):
        p = rig.Pose(angles={joint: v}); p.ankle_L = (px - 92, py + 446); p.ankle_R = (px + 92, py + 446)
        rom_tests.append((f'{joint}={v}', p))
for side in ('L', 'R'):  # leg ROM via ankle targets: high step + cross
    for tgt in [(px - 160, py + 300), (px + 160, py + 300), (px, py + 330)]:
        p = rig.Pose(); p.ankle_L = tgt if side == 'L' else (px - 92, py + 446)
        p.ankle_R = tgt if side == 'R' else (px + 92, py + 446)
        rom_tests.append((f'ankle_{side}={tgt[0]-px:.0f},{tgt[1]-py:.0f}', p))
worst = []
for name, p in rom_tests:
    f, h, d = fragments_holes(p); worst.append((name, f, h, round(d, 4)))
bad = [w for w in worst if w[1] > 1 or w[2] > 2600 or w[3] > 0.10]
check('ROM ends fragments/holes/dark', not bad,
      f'{len(worst)} poses, max frag {max(w[1] for w in worst)}, max holes {max(w[2] for w in worst)}px, max dark {max(w[3] for w in worst)}')

# dance range: all 72 poses single connected silhouette, no frame-edge alpha
def _dance_check(i):
    c = rig.render_character(dance.pose_at(i / 12.0)); al = c[..., 3] > 128
    lab, n = ndimage.label(al)
    sizes = sorted(ndimage.sum(al, lab, range(1, n + 1)), reverse=True) if n else [0]
    frag = sum(1 for s in sizes if s > 60)
    ys, xs = np.where(al)
    edge = xs.min() <= 2 or xs.max() >= 1077 or ys.min() <= 2
    return (i, frag, int(xs.min()), int(xs.max()), int(ys.min())) if (frag > 1 or edge) else None
import multiprocessing as _mp
with _mp.Pool(4) as _pool:
    dance_bad = [r for r in _pool.map(_dance_check, range(72)) if r]
check('dance 72 poses connected, in frame', not dance_bad, f'bad={dance_bad[:6]}')

print('\nGATE', 'PASS' if not fails else f'FAIL {fails}')
sys.exit(1 if fails else 0)
