#!/usr/bin/env python3
import os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/cape-pantera-round8/scene'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from jones_common import jones_fig_a, pose as base_pose
from retarget import clip_poses, get_clip, load_pack

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CANDS = [
    ('jin_stance', ('jin_stance.json', None), [0, 32, 64, 96]),
    ('asa_stance', ('asa_stance.json', None), [0, 60, 140, 260, 400]),
    ('jin_jab1', ('jin_moves.rin.pack.json', 'rotsm_302'), [0, 6, 10, 14, 24, 38]),
    ('ste_cross2', ('ste_moves.pack.json', 'rotsm_358'), [0, 8, 12, 18, 30, 41]),
    ('pau_body', ('pau_moves.tou.pack.json', 'rotsm_321'), [0, 10, 20, 26, 40, 57]),
    ('law_kick4', ('law_moves.pack.json', 'rotsm_335'), [0, 6, 11, 18, 32, 63]),
    ('law_kick3', ('law_moves.pack.json', 'rotsm_332'), [0, 6, 12, 20, 36, 56]),
    ('jin_kick4', ('jin_moves.rin.pack.json', 'rotsm_344'), [0, 7, 13, 20, 34, 51]),
]
hit = load_pack('hit_clips.01.json')['clips']
for name, frames in [('common_188', [0, 10, 20, 40, 59]),
                     ('common_312', [0, 5, 10, 20, 29]),
                     ('common_702', [0, 5, 10, 20, 29]),
                     ('common_310', [0, 4, 9, 18, 34]),
                     ('common_750', [0, 4, 9, 18, 29])]:
    CANDS.append((name, ('hit_clips.01.json', name), frames))

def get(spec):
    if spec[0] == 'hit_clips.01.json':
        return hit[spec[1]]
    return get_clip(spec)

rows = []
for name, spec, frames in CANDS:
    poses = clip_poses(get(spec))
    cells = []
    for f in frames:
        p = base_pose(); p.update({k: v for k, v in poses[f].items() if k != 'travel_m'})
        fig, ax, fy = jones_fig_a(p)
        cell = Image.new('RGB', (300, 430), (38, 24, 66))
        cell.paste(fig, (round(150 - ax), round(415 - fy)), fig)
        d = ImageDraw.Draw(cell); d.text((8, 8), f'{name} f{f}', font=ImageFont.truetype(FONT, 17), fill=(255, 240, 200))
        cells.append(cell)
    rows.append(cells)
    print(name, 'done', flush=True)
W = max(len(r) for r in rows) * 300; H = len(rows) * 430
sheet = Image.new('RGB', (W, H), (20, 14, 40))
for i, r in enumerate(rows):
    for j, c in enumerate(r):
        sheet.paste(c, (j * 300, i * 430))
out = os.path.expanduser('~/workspace/cape-fight-v2-dec19/tekken2d/candidate-strip.png')
sheet.save(out); print(out, sheet.size)
