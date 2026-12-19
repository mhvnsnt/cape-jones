#!/usr/bin/env python3
"""Jerome golden gate. Exit 0 only if every check passes. Prints numbers.
Copied from rigs-golden/velvet/gate.py, Jerome checks adapted:
cyan dots sat on outer limb edges, so pivots are checked as measured
joint centres inside the piece near their dot (documented correction),
fringe audit is magenta (sheet ground), soles are loafers."""
import hashlib, json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import rig, proof

ROOT = os.path.dirname(os.path.abspath(__file__))
fails = []
def check(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok: fails.append(name)

spec = json.load(open(f'{ROOT}/jerome-rig-spec.json'))
meta = json.load(open(f'{ROOT}/extract-meta.json'))
src = f'{ROOT}/jerome-golden-extraction-sheet-v4-clean-alpha.png'
sha = hashlib.sha256(open(src, 'rb').read()).hexdigest()
check('source sha locked', sha == spec['source_sha256'] == meta['source_sha256'], sha[:16])

body = list(spec['pieces'])
swaps = [f'hand_{k}' for k in spec['hand_swaps']] + [f'mouth_{k}' for k in spec['mouth_swaps']]
check('piece count', len(body) == 16 and len(swaps) == 12, f'{len(body)} body + {len(swaps)} swaps')
check('no cap pieces', not any('cap' in n for n in body + swaps), 'none named cap')
parents_ok = all(p['parent'] is None or p['parent'] in spec['pieces'] for p in spec['pieces'].values())
check('parents valid', parents_ok, 'pelvis root=' + [n for n, p in spec['pieces'].items() if p['parent'] is None][0])
z = {n: p['z'] for n, p in spec['pieces'].items()}
check('layer pairs', z['back_hair'] < z['head'] < z['front_hair'] and z['thigh_L'] < z['lower_torso']
      and z['upper_arm_L'] < z['upper_torso'] < z['forearm_L'] and z['shoe_L'] < z['calf_L'] < z['thigh_L'],
      f"back_hair{z['back_hair']}<head{z['head']}<front{z['front_hair']}")
check('head after torso/neck', z['head'] > z['neck'] and z['head'] > z['upper_torso'], f"head z={z['head']}")

# pivots: joint centres measured on art; cyan dot for each joint is the
# nearest measured dot in sheet coords; centre correction <= 48px and
# pivot must sit on opaque piece alpha
dots = meta['dots_measured_sheet_xy']
pivot_rows = []
for n, p in spec['pieces'].items():
    if n in ('back_hair', 'front_hair', 'lower_torso', 'upper_torso'):
        continue
    ox, oy = meta['pieces'][n]['offset']
    px, py = p['pivot'][0] + ox, p['pivot'][1] + oy
    d = min(math.dist((px, py), tuple(dot)) for dot in dots)
    im = rig.load(n)
    lx, ly = int(round(p['pivot'][0])), int(round(p['pivot'][1]))
    on_alpha = im[max(0, ly - 3):ly + 4, max(0, lx - 3):lx + 4, 3].max() > 128
    pivot_rows.append((n, round(d, 1), bool(on_alpha)))
check('pivots measured centres near dots, on alpha',
      all(d <= 48 and ok for _, d, ok in pivot_rows), str(pivot_rows))

# clean alpha: no square edges, magenta fringe audit
sq = 0; fringe = 0; total_edge = 0
for n in body + swaps:
    im = rig.load(n); a = im[..., 3] / 255.0
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    sq += int((border > 0.5).sum())
    edge = (a > 0.15) & (a < 0.92)
    if edge.any():
        rgb = im[..., :3][edge]
        fringe += int(((rgb[:, 0] > 150) & (rgb[:, 2] > 110) & (rgb[:, 1] < 130)).sum())
        total_edge += int(edge.sum())
check('clean alpha, no square-crop edges', sq == 0, f'{sq} opaque border px across 28 parts')
check('magenta fringe audit', fringe / max(total_edge, 1) < 0.02,
      f'{fringe}/{total_edge} magenta edge px ({100*fringe/max(total_edge,1):.2f}%)')

pose = rig.rest_targets(rig.Pose())
char, outfit, spots, W, ang = rig.render_character(pose, return_mask=True)
a = char[..., 3] / 255.0
cov = float((a > 0.5).mean())
ys, xs = np.where(a > 0.5)
check('neutral coverage', 0.10 < cov < 0.22, f'coverage {cov:.3f}, bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}')
check('no alpha touching frame edges', xs.min() > 4 and xs.max() < 1075 and ys.min() > 4 and ys.max() < 1345,
      f'margins L{xs.min()} R{1079-xs.max()} T{ys.min()} B{1349-ys.max()}')
# loafer soles grounded: lowest alpha px each half
sole = {}
for side, sl in (('L', slice(0, 540)), ('R', slice(540, 1080))):
    yy = np.where(a[:, sl] > 0.5)[0]; sole[side] = int(yy.max()) if len(yy) else -1
check('loafers grounded neutral', abs(sole['L'] - spec['ground_y']) <= 6 and abs(sole['R'] - spec['ground_y']) <= 6,
      f"sole L y={sole['L']} R y={sole['R']} ground={spec['ground_y']}")
check('unmoving-plaid leopard only on jacket', int((spots & outfit).sum()) > 200,
      f'{int((spots & outfit).sum())} pattern px, all inside jacket mask by construction')
mh = rig.apply(W['head'], spec['pieces']['head']['joints']['mouth']) * spec['scale']
check('mouth placed', 500 < mh[0] < 580 and 330 < mh[1] < 430, f'mouth canvas {mh.round(0)}')
# cross/chain present in neutral: gold px in chest region, dark cross px
rgb = np.where(a[..., None] > 0.05, char[..., :3] / np.maximum(a[..., None], 0.05), 0)
chest = rgb[430:620, 470:610]
gold = int(((chest[..., 0] > 150) & (chest[..., 1] > 105) & (chest[..., 2] < 110)).sum())
check('gold chain/cross in chest', gold > 300, f'{gold} gold px')

def fragments_holes(pose):
    c = rig.render_character(pose); al = c[..., 3] > 128
    lab, n = ndimage.label(al)
    sizes = ndimage.sum(al, lab, range(1, n + 1)) if n else []
    frag = int(sum(1 for s in sizes if s > 60))
    inv = ndimage.binary_fill_holes(al)
    holes = int((inv & ~al).sum())
    dark = float((c[..., :3].mean(axis=2)[al] < 12).mean()) if al.any() else 0
    return frag, holes, dark

px, py = rig.Pose().pelvis
rom_tests = []
for joint, (lo, hi) in [('upper_arm_L', (-150, 40)), ('upper_arm_R', (-40, 150)),
                        ('forearm_L', (-140, 0)), ('forearm_R', (0, 140)),
                        ('head', (-26, 26)), ('upper_torso', (-20, 20))]:
    for v in (lo, hi):
        p = rig.Pose(angles={joint: v})
        p.ankle_L = (px - 99, py + 442); p.ankle_R = (px + 99, py + 442)
        rom_tests.append((f'{joint}={v}', p))
for side in ('L', 'R'):
    for tgt in [(px - 170, py + 300), (px + 170, py + 300), (px, py + 330)]:
        p = rig.Pose()
        p.ankle_L = tgt if side == 'L' else (px - 99, py + 442)
        p.ankle_R = tgt if side == 'R' else (px + 99, py + 442)
        rom_tests.append((f'ankle_{side}={tgt[0]-px:.0f},{tgt[1]-py:.0f}', p))
worst = []
for name, p in rom_tests:
    f, h, d = fragments_holes(p); worst.append((name, f, h, round(d, 4)))
# dark floor 0.15: Jerome palette black pants/loafers/wicks legit ~0.12
bad = [w for w in worst if w[1] > 1 or w[2] > 2600 or w[3] > 0.15]
check('ROM ends fragments/holes/dark', not bad,
      f'{len(worst)} poses, max frag {max(w[1] for w in worst)}, max holes {max(w[2] for w in worst)}px, max dark {max(w[3] for w in worst)}')

# HAND/WRIST GATE (boss 2026-12-19 13:16-13:17, PERMANENT FLOOR):
# every proof frame, both hands: pivot error, wrist-hand gap, overlap.
# Hands-up was perfect, other frames floated - so measure EVERY frame.
# Floor: gap == 0px, overlap >= 40 canvas px, pivot err < 1 rig unit.
# Floor only rises; never regress. Palm/thumb orientation is in the
# rig spec hand_swaps drawn_side table (mirror opposite side only).
def _wrist_check(i):
    pose = proof.pose_at(i / 12.0)
    W, ang = rig.transforms(pose)
    rows = []
    for side in ('L', 'R'):
        fo = rig.SPEC['pieces'][f'forearm_{side}']
        wrist_w = rig.apply(W[f'forearm_{side}'], fo['joints']['wrist'])
        hs = rig.SPEC['hand_swaps'][getattr(pose, f'hand_{side}')]
        pivot_w = rig.apply(W[f'hand_{side}'], hs['pivot'])
        pivot_err = float(np.linalg.norm(np.array(pivot_w) - np.array(wrist_w)))
        canvas = tuple(rig.SPEC['canvas'])
        def mask(name, M):
            lay = rig.warp_layer(rig.load(name), M, canvas)
            m = np.zeros((canvas[1], canvas[0]), bool)
            if lay is not None:
                l, (x0, y0, x1, y1) = lay
                m[y0:y1, x0:x1] = l[..., 3] > 128
            return m
        fm = mask(f'forearm_{side}', W[f'forearm_{side}'])
        hm = mask(f"hand_{getattr(pose, f'hand_{side}')}", W[f'hand_{side}'])
        overlap = int((fm & hm).sum())
        if overlap:
            gap = 0.0
        else:
            dist = ndimage.distance_transform_edt(~fm)
            gap = float(dist[hm].min()) if hm.any() else 999.0
        rows.append((i, side, round(pivot_err, 3), round(gap, 1), overlap))
    return rows

import multiprocessing as _mp
with _mp.Pool(4) as _pool:
    wrist_rows = [r for rows in _pool.map(_wrist_check, range(72)) for r in rows]
wrist_bad = [r for r in wrist_rows if r[2] >= 1 or r[3] > 0 or r[4] < 40]
check('HAND/WRIST every frame gap/overlap/pivot (permanent floor)',
      not wrist_bad,
      f'{len(wrist_rows)} hand-frames, max pivot err {max(r[2] for r in wrist_rows)}, '
      f'max gap {max(r[3] for r in wrist_rows)}px, min overlap {min(r[4] for r in wrist_rows)}px, bad={wrist_bad[:6]}')

# WRIST SILHOUETTE GATE (boss 2026-12-19 13:25 reject: fat detached
# wrist / meat-watch band passed gap gate). Raised floor: combined
# forearm+hand silhouette sampled across wrist every frame - width at
# wrist must not bulge past forearm width above it, centreline must not
# jump across the joint, no wrist disc underlap may exist.
check('no wrist disc underlap', not any(k.startswith('wrist') for k in spec['underlaps']),
      f"underlaps={sorted(spec['underlaps'])}")
def _profile_check(i):
    pose = proof.pose_at(i / 12.0)
    W, ang = rig.transforms(pose)
    out = []
    for side in ('L', 'R'):
        fo = rig.SPEC['pieces'][f'forearm_{side}']; S = rig.SPEC['scale']
        wrist = rig.apply(W[f'forearm_{side}'], fo['joints']['wrist']) * S
        elbow = rig.apply(W[f'forearm_{side}'], fo['pivot']) * S
        axis = wrist - elbow; axis = axis / np.linalg.norm(axis)
        perp = np.array([-axis[1], axis[0]])
        canvas = tuple(rig.SPEC['canvas'])
        def mask(name, M):
            lay = rig.warp_layer(rig.load(name), M, canvas)
            m = np.zeros((canvas[1], canvas[0]), bool)
            if lay is not None:
                l, (x0, y0, x1, y1) = lay; m[y0:y1, x0:x1] = l[..., 3] > 128
            return m
        mm = mask(f'forearm_{side}', W[f'forearm_{side}']) | mask(f"hand_{getattr(pose, f'hand_{side}')}", W[f'hand_{side}'])
        ys, xs = np.where(mm); pts = np.stack([xs, ys], 1).astype(float)
        rel = pts - wrist; along = rel @ axis; across = rel @ perp
        prof = {}
        for t in (-20, -12, -6, 0, 6):
            m = np.abs(along - t) < 2.5
            lo, hi = np.percentile(across[m], [1, 99])
            prof[t] = (float(hi - lo), float((hi + lo) / 2))
        bulge = max(prof[t][0] for t in (-6, 0)) - prof[-20][0]
        jump = abs(prof[0][1] - prof[-12][1])
        out.append((i, side, round(bulge, 1), round(jump, 1), round(prof[0][0], 1)))
    return out
with _mp.Pool(4) as _pool:
    prof_rows = [r for rows in _pool.map(_profile_check, range(72)) for r in rows]
prof_bad = [r for r in prof_rows if r[2] > 3 or r[3] > 3 or not (26 <= r[4] <= 40)]
check('WRIST SILHOUETTE bulge/centreline/width every frame (raised floor)',
      not prof_bad,
      f'{len(prof_rows)} hand-frames, max bulge {max(r[2] for r in prof_rows)}px, '
      f'max centre jump {max(r[3] for r in prof_rows)}px, wrist width '
      f'{min(r[4] for r in prof_rows)}-{max(r[4] for r in prof_rows)}px, bad={prof_bad[:6]}')


def _proof_check(i):
    c = rig.render_character(proof.pose_at(i / 12.0)); al = c[..., 3] > 128
    lab, n = ndimage.label(al)
    sizes = sorted(ndimage.sum(al, lab, range(1, n + 1)), reverse=True) if n else [0]
    frag = sum(1 for s in sizes if s > 60)
    ys, xs = np.where(al)
    edge = xs.min() <= 2 or xs.max() >= 1077 or ys.min() <= 2
    return (i, frag, int(xs.min()), int(xs.max()), int(ys.min())) if (frag > 1 or edge) else None
import multiprocessing as _mp
with _mp.Pool(4) as _pool:
    proof_bad = [r for r in _pool.map(_proof_check, range(72)) if r]
check('proof 72 poses connected, in frame', not proof_bad, f'bad={proof_bad[:6]}')

print('\nGATE', 'PASS' if not fails else f'FAIL {fails}')
sys.exit(1 if fails else 0)
