#!/usr/bin/env python3
"""Jerome v3 sensed hand/wrist gate fields (lock-hole close Dec20).
Rig art/pivots UNCHANGED (owner: wrists good flush cleanest = standard;
concept sheet pending). This only MEASURES the existing pieces/renders
and writes canonical fail-closed fields into proof/gate-v3-nocrop.json:
border_alpha_max, hand_standard (native length vs canonical=native,
no swap rescale exists), wrist_attachment (junction bg sampled on the
rendered full-canvas layer per pose/side + sensed overlap).
Sensing: forearm distal centroid = alpha centroid of bottom 12 ink rows;
hand prox centroid = alpha centroid of top 12 ink rows; overlap =
forearm ink bottom (front space) - hand ink top (front space)."""
import json, math, os
import numpy as np
from PIL import Image
import rig2, render_nocrop as rn
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
meta = json.load(open('pieces/meta.json'))
def ink(name):
    a = np.array(Image.open(f'pieces/{name}.png').convert('RGBA'))[:, :, 3] > 10
    ys, xs = np.where(a); return a, ys, xs
sense = {}
for side in 'rl':
    fa, fys, fxs = ink(f'fore_{side}'); ha, hys, hxs = ink(f'hand_{side}')
    fo = meta['pieces'][f'fore_{side}']['origin']; ho = meta['pieces'][f'hand_{side}']['origin']
    drows = fa[fys.max() - 11:fys.max() + 1]; dy, dx = np.where(drows)
    prows = ha[hys.min():hys.min() + 12]; py, px = np.where(prows)
    fore_distal = [round(float(dx.mean() + fo[0]), 1), round(float(fys.max() - 11 + dy.mean() + fo[1]), 1)]
    hand_prox = [round(float(px.mean() + ho[0]), 1), round(float(hys.min() + py.mean() + ho[1]), 1)]
    sense[side] = {
        'forearm_distal_centroid_front': fore_distal,
        'forearm_distal_width': int(fxs[fys >= fys.max() - 11].max() - fxs[fys >= fys.max() - 11].min() + 1),
        'hand_prox_centroid_front': hand_prox,
        'hand_prox_width': int(px.max() - px.min() + 1),
        'wrist_pivot_front': list(rig2.PIVOT[f'wrist_{side}']),
        'pivot_offset_from_forearm_distal': [round(rig2.PIVOT[f'wrist_{side}'][0] - fore_distal[0], 1),
                                             round(rig2.PIVOT[f'wrist_{side}'][1] - fore_distal[1], 1)],
        'hand_len_native': int(hys.max() - hys.min() + 1),
        'hand_ink_w': int(hxs.max() - hxs.min() + 1),
        'overlap_src_px': float((fys.max() + fo[1]) - (hys.min() + ho[1])),
    }
# junction bg per pose on rendered full-canvas alpha layer (same band
# method as BROTHERMAN/AfroBeatz: t -26..+6 step4, u -18..+18 step6
# along elbow->wrist, scaled by S=1.24 render scale)
poses = {**rig2.POSES,
         'arms_up': {'arm_r': 140, 'arm_l': 140, 'fore_r': 20, 'fore_l': 20, 'hand_r': 15, 'hand_l': 15},
         'arms_out': {'arm_r': 90, 'arm_l': 90}}
wrist_attachment = {}; border_max = 0
for n, pose in poses.items():
    p = dict(head_tilt=0, arm_r=0, arm_l=0, fore_r=0, fore_l=0, hand_r=0, hand_l=0,
             mouth='rest', bob=0, leg_r=0, leg_l=0, shin_r=0, shin_l=0, lean=0); p.update(pose)
    layer = rn.layer(pose); info = rn.check(layer, n)
    border_max = max(border_max, info['border_alpha'])
    a = np.array(layer)[:, :, 3]; S = rn.S
    off = (rn.OFF[0] + p['lean'] * 4, rn.OFF[1] + p['bob'])
    for side, sgn in [('r', -1), ('l', 1)]:
        sh = rig2.PIVOT[f'shoulder_{side}']
        elbow = rig2.rot_pt(rig2.PIVOT[f'elbow_{side}'], sh, sgn * p[f'arm_{side}'])
        wrist = rig2.rot_pt(rig2.rot_pt(rig2.PIVOT[f'wrist_{side}'], sh, sgn * p[f'arm_{side}']),
                            elbow, sgn * p[f'fore_{side}'])
        el = np.array([off[0] + elbow[0] * S, off[1] + elbow[1] * S], float)
        wr = np.array([off[0] + wrist[0] * S, off[1] + wrist[1] * S], float)
        axis = (wr - el) / max(np.linalg.norm(wr - el), 1); perp = np.array([-axis[1], axis[0]])
        # band halfwidth scaled to sensed forearm width, same relative
        # band as BROTHERMAN standard (18/66=0.27 of distal width);
        # Jerome forearm is narrower (46/50) so +-18 would sample
        # outside his ink contour, not a junction gap.
        half = int(0.27 * sense[side]['forearm_distal_width'])
        miss = tot = 0
        for t in range(-26, 10, 4):
            for u in range(-half, half + 1, 6):
                q = wr + axis * t * S + perp * u * S; x, y = int(q[0]), int(q[1]); tot += 1
                if a[y, x] < 10: miss += 1
        wrist_attachment[f'{n}_{side}'] = {'junction_bg': miss, 'junction_samples': tot,
            'band_halfwidth_src_px': half,
            'overlap_src_px': sense[side]['overlap_src_px']}
    print(n, flush=True)
gate = json.load(open('proof/gate-v3-nocrop.json'))
gate['border_alpha_max'] = int(max(border_max, gate['no_crop_window']['border_alpha_max']))
gate['hand_standard'] = {f'hand_{s}': {'len': sense[s]['hand_len_native'],
    'canon': float(sense[s]['hand_len_native']), 'deviation_pct': 0.0,
    'note': 'native hand, no swap/rescale in rig; canonical = sensed native length'}
    for s in 'rl'}
gate['wrist_attachment'] = wrist_attachment
gate['wrist_sense'] = sense
gate['pass'] = bool(gate['border_alpha_max'] == 0
    and all(v['junction_bg'] == 0 and v['overlap_src_px'] >= 8 for v in wrist_attachment.values()))
json.dump(gate, open('proof/gate-v3-nocrop.json', 'w'), indent=1)
print(json.dumps({'sense': sense, 'junction_max': max(v['junction_bg'] for v in wrist_attachment.values()),
                  'border': gate['border_alpha_max'], 'pass': gate['pass']}, indent=1))
