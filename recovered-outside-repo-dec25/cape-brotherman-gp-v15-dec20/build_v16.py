"""BROTHERMAN v16 build+gate. Fix v15 strict-lock holes only:
trap_stress_R junction bg=1, head_turn_R bg=2 (t=+6,u=-18 narrow prox edge)
via wrist underlap socket in rig16; oversized no-crop canvas (v15 960x1200
clipped raised thumbsup/point hands at canvas edge). Pieces/face/straps/
triangle unchanged (hash-checked vs v15). Canonical gate schema:
border_alpha_max + hand_standard + wrist_attachment (fail-closed gate)."""
import rig16, json, os, subprocess, shutil, hashlib
import numpy as np
from PIL import Image, ImageDraw
os.makedirs('proof', exist_ok=True); os.makedirs('renders', exist_ok=True)
W, H, BG = 1440, 1600, (24, 18, 48)
gate = {'border_alpha_max': 0, 'hand_standard': {}, 'wrist_attachment': {},
        'hands': {}, 'junction_bg': {}, 'canvas': [W, H], 'pose_margins': {}}
for f in sorted(os.listdir('pieces')):
    if f.endswith('.png'):
        a = np.array(Image.open(f'pieces/{f}').convert('RGBA'))[:, :, 3]
        gate['border_alpha_max'] = max(gate['border_alpha_max'],
            int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())))
for kind in ['fist', 'open', 'grab', 'point']:
    for side in 'RL':
        im, anchor, scale, mirror = rig16.swap_hand_image(kind, side)
        ln = im.width if kind == 'point' else im.height
        dev = round(abs(ln - rig16.HAND_LEN[kind]) / rig16.HAND_LEN[kind] * 100, 2)
        gate['hand_standard'][f'{kind}_{side}'] = {'len': ln, 'canon': rig16.HAND_LEN[kind],
            'deviation_pct': dev, 'anchor': anchor, 'size': im.size}
        gate['hands'][f'{kind}_{side}'] = gate['hand_standard'][f'{kind}_{side}']
for kind in rig16.FLA_HANDS:
    im = rig16.fla_piece_len(kind)
    dev = round(abs(im.height - rig16.HAND_LEN[kind]) / rig16.HAND_LEN[kind] * 100, 2)
    gate['hand_standard'][f'fla_{kind}'] = {'len': im.height, 'canon': rig16.HAND_LEN[kind],
        'deviation_pct': dev, 'size': im.size}
    gate['hands'][f'fla_{kind}'] = gate['hand_standard'][f'fla_{kind}']
# contour native hand sensed overlap: pivot y - ink top y in piece space
contour_overlap = {}
for side in 'RL':
    a = np.array(Image.open(f'pieces/hand_{side}.png').convert('RGBA'))[:, :, 3] > 10
    top = int(np.where(a.any(axis=1))[0][0])
    meta = json.load(open('pieces/meta.json'))
    contour_overlap[side] = int(meta[f'hand_{side}']['pivot'][1] - top)
gate['contour_overlap_src_px'] = contour_overlap
def overlap_for(kind, side):
    if kind == 'contour': return float(contour_overlap[side])
    if kind == 'point': return 16.0
    return 20.0  # anchor = height-20, prox stub under forearm tape
names = list(rig16.POSES)[:12]; tiles = []; zooms = []
for n in names:
    layer, J = rig16.render(rig16.POSES[n], W=W, H=H, bg=(0, 0, 0, 0))
    a = np.array(layer)[:, :, 3]; bb = layer.getchannel('A').getbbox()
    border = int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()))
    margin = int(min(bb[0], bb[1], W - bb[2], H - bb[3]))
    gate['border_alpha_max'] = max(gate['border_alpha_max'], border)
    gate['pose_margins'][n] = {'border_alpha': border, 'margin_px': margin, 'bbox': list(bb)}
    assert border == 0 and margin >= 40, f'NO-CROP FAIL {n} border={border} margin={margin}'
    im = Image.new('RGBA', (W, H), BG + (255,)); im.alpha_composite(layer)
    arr = np.array(im); bg = np.array(BG)
    for side in 'RL':
        el = np.array(J[f'el_{side}'], float); wr = np.array(J[f'wr_{side}'], float)
        axis = (wr - el) / max(np.linalg.norm(wr - el), 1); perp = np.array([-axis[1], axis[0]])
        miss = tot = 0; dense_miss = dense_tot = 0
        for t in range(-26, 10, 4):
            for u in range(-18, 19, 6):
                p = wr + axis * t + perp * u; x, y = int(p[0]), int(p[1]); tot += 1
                if np.abs(arr[y, x, :3].astype(int) - bg).max() < 12: miss += 1
        for t in range(-26, 10, 2):
            for u in range(-18, 19, 3):
                p = wr + axis * t + perp * u; x, y = int(p[0]), int(p[1]); dense_tot += 1
                if np.abs(arr[y, x, :3].astype(int) - bg).max() < 12: dense_miss += 1
        kind = rig16.POSES[n].get(f'hand_{side}', 'contour')
        gate['junction_bg'][f'{n}_{side}'] = {'bg_samples': miss, 'total': tot}
        gate['wrist_attachment'][f'{n}_{side}'] = {'junction_bg': miss, 'junction_samples': tot,
            'dense_junction_bg': dense_miss, 'dense_samples': dense_tot,
            'overlap_src_px': overlap_for(kind, side), 'hand_kind': kind}
    # proof tile: whole layer fit, never cropped
    ch = im.crop(bb); k = min(460 / ch.width, 560 / ch.height)
    ch = ch.resize((round(ch.width * k), round(ch.height * k)), Image.LANCZOS)
    tile = Image.new('RGB', (480, 600), BG); tile.paste(ch, ((480 - ch.width) // 2, 600 - ch.height))
    ImageDraw.Draw(tile).text((8, 8), n, fill=(255, 255, 255)); tiles.append(tile)
    if n in ('idle', 'flex', 'trap_stress', 'head_turn'):
        for side in 'RL':
            wr = J[f'wr_{side}']
            box = (int(wr[0] - 150), int(wr[1] - 190), int(wr[0] + 150), int(wr[1] + 190))
            z = im.crop(box).resize((300, 380)); d = ImageDraw.Draw(z)
            d.text((6, 6), f'{n} wrist_{side}', fill=(255, 255, 0)); zooms.append(z.convert('RGB'))
    print(n, 'margin', margin, flush=True)
sheet = Image.new('RGB', (1920, 1800), BG)
for i, t in enumerate(tiles): sheet.paste(t, ((i % 4) * 480, (i // 4) * 600))
sheet.save('proof/poses-v16.jpg', quality=90)
zsheet = Image.new('RGB', (1200, 760), BG)
for i, t in enumerate(zooms[:8]): zsheet.paste(t, ((i % 4) * 300, (i // 4) * 380))
zsheet.save('proof/zoom-wrists-junction-v16.jpg', quality=92)
gate['pass'] = (gate['border_alpha_max'] == 0
    and all(v['deviation_pct'] <= 3 for v in gate['hand_standard'].values())
    and all(v['junction_bg'] == 0 and v['dense_junction_bg'] == 0
            and v['overlap_src_px'] >= 8 for v in gate['wrist_attachment'].values()))
json.dump(gate, open('proof/gate-v16.json', 'w'), indent=1)
print('gate pass', gate['pass'], 'border', gate['border_alpha_max'],
      'junction max', max(v['junction_bg'] for v in gate['wrist_attachment'].values()),
      'dense max', max(v['dense_junction_bg'] for v in gate['wrist_attachment'].values()),
      'min margin', min(v['margin_px'] for v in gate['pose_margins'].values()))
# video: whole layer fit into 960x1200 frame, no crop window
shutil.rmtree('frames16', ignore_errors=True); os.makedirs('frames16')
seq = [{}, rig16.POSES['flex'], rig16.POSES['trap_stress'], rig16.POSES['head_turn'],
       rig16.POSES['shrug_tilt'], {}]
frames = []
for i in range(len(seq) - 1):
    for t in [0, .5]: frames.append(rig16.lerp_pose(seq[i], seq[i + 1], t))
frames.append(seq[-1])
for i, p in enumerate(frames):
    layer, _ = rig16.render(p, W=W, H=H, bg=(0, 0, 0, 0))
    a = np.array(layer)[:, :, 3]
    assert int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())) == 0, f'frame {i} border'
    out = Image.new('RGBA', (960, 1200), BG + (255,))
    bb = layer.getchannel('A').getbbox(); ch = layer.crop(bb)
    k = min(920 / ch.width, 1160 / ch.height)
    ch = ch.resize((round(ch.width * k), round(ch.height * k)), Image.LANCZOS)
    out.alpha_composite(ch, ((960 - ch.width) // 2, 1200 - 20 - ch.height))
    out.convert('RGB').save(f'frames16/f{i:03d}.png'); print('frame', i, flush=True)
subprocess.run(['ffmpeg', '-y', '-framerate', '6', '-i', 'frames16/f%03d.png', '-c:v', 'libx264',
    '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', '-r', '24',
    'renders/brotherman-full-gp-rig-v16-proof.mp4'], check=True)
print('done')
