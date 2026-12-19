"""Proof video + contact sheet: assembled character, sim cape, labelled."""
import os, sys, json, subprocess, ctypes, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cape_core import *
from PIL import Image, ImageDraw, ImageFont

lib = ctypes.CDLL(LANE + '/reports/raster.so')
lib.raster.argtypes = [ctypes.c_void_p] * 2 + [ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
LIGHT = np.array([0.45, 0.75, -0.55]); LIGHT /= np.linalg.norm(LIGHT)
m = prep(Fast(SRC))
worlds_all = pickle.load(open(LANE + '/reports/worlds.pkl', 'rb'))
sims = {k: np.load(f'{LANE}/reports/sim_{k}.npz')['after'] for k in worlds_all}

def render(key, fi, cam, tgt=(0, 0.95, 0), W=440, H=508, shipped=False):
    world, mw, t = worlds_all[key][fi]
    if shipped:
        clip = {'idle_default_fixed': 'idle_default_r7',
                'walk_default_fixed': 'walk_default_r7'}[key]
        world, mw = m.pose_at(clip, t)
    cam = np.array(cam, float); tgt = np.array(tgt, float)
    fwd = tgt - cam; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    focal = (H / 2) * 42 / 12.0
    JM = m.joint_matrices(world).astype(np.float32)
    tris_list, cols_list = [], []
    for node, mi in m.node_mesh.items():
        d = m.meshes[mi]
        if mi == 1 and not shipped:
            pos = sims[key][fi].astype(np.float32)
            nor = vertex_normals(pos.astype(float), d['idx']).astype(np.float32)
        else:
            pos, nor = skin_fast(m, mi, JM, mw.get(node) if mw else None)
        rel = pos - cam; cz = rel @ fwd; cx = rel @ right; cy = rel @ up; idx = d['idx']
        keep = cz[idx].min(1) > 0.05
        if mi == 0:
            p0, p1, p2 = pos[idx[:, 0]], pos[idx[:, 1]], pos[idx[:, 2]]
            fn = np.cross(p1 - p0, p2 - p0)
            keep &= np.einsum('ij,ij->i', fn, cam - (p0 + p1 + p2) / 3) > 0
        idx = idx[keep]
        sx = W / 2 + focal * cx / np.maximum(cz, 1e-6); sy = H / 2 - focal * cy / np.maximum(cz, 1e-6)
        shade = 0.38 + 0.72 * np.clip(nor @ LIGHT, 0, 1)
        vcol = np.clip(d['color32'] * shade[:, None].astype(np.float32), 0, 1)
        cols_list.append((vcol[idx].mean(1) * 255).astype(np.uint8))
        tri = np.empty((len(idx), 9), np.float32)
        for k in range(3):
            tri[:, 3*k] = sx[idx[:, k]]; tri[:, 3*k+1] = sy[idx[:, k]]; tri[:, 3*k+2] = cz[idx[:, k]]
        tris_list.append(tri)
    gx = np.linspace(-1.2, 1.2, 25); gz = np.linspace(-1.6, 1.6, 33)
    pts = np.array([[[x, 0.0, z] for x in gx] for z in gz])
    rel = pts - cam; cz = rel @ fwd; cx = rel @ right; cy = rel @ up
    sx = W / 2 + focal * cx / np.maximum(cz, 1e-6); sy = H / 2 - focal * cy / np.maximum(cz, 1e-6)
    gtris, gcols = [], []
    for i in range(len(gz) - 1):
        for j in range(len(gx) - 1):
            quad = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]
            if min(cz[q] for q in quad) <= 0.05: continue
            base = 92 if (i + j) % 2 == 0 else 78
            for tq in (quad[:3], [quad[0], quad[2], quad[3]]):
                gtris.append([v for q in tq for v in (sx[q], sy[q], cz[q])])
                gcols.append([base, base + 3, base + 8])
    tris_list.append(np.array(gtris, np.float32)); cols_list.append(np.array(gcols, np.uint8))
    tris = np.concatenate(tris_list); cols = np.concatenate(cols_list)
    img = np.empty((H, W, 3), np.uint8); img[:] = (38, 42, 52)
    lib.raster(tris.ctypes.data, cols.ctypes.data, len(tris), img.ctypes.data, W, H)
    return Image.fromarray(img)

def label(img, text):
    d = ImageDraw.Draw(img); d.rectangle([0, img.height - 26, img.width, img.height], fill=(10, 10, 14))
    d.text((8, img.height - 22), text, fill=(255, 255, 255), font=FONT); return img

BACK = (1.7, 1.35, 2.9); SIDE = (3.1, 1.2, 0.3); FRONT = (1.2, 1.3, -3.0); BACKCLOSE = (0.9, 1.55, 1.9)
os.makedirs(LANE + '/proof/frames', exist_ok=True)
frames, segments = [], []
def add(name, imgs):
    s = len(frames); frames.extend(imgs)
    segments.append({'label': name, 'start': s, 'end': len(frames) - 1}); print(name, len(imgs), flush=True)

add('idle_default_fixed FRONT', [label(render('idle_default_fixed', fi, FRONT), 'idle FIXED upright FRONT') for fi in range(0, 60, 2)])
add('idle_default_fixed BACK', [label(render('idle_default_fixed', fi, BACK), 'idle FIXED upright BACK cape sim') for fi in range(0, 60, 2)])
add('idle_default_fixed BACK CLOSE', [label(render('idle_default_fixed', fi, BACKCLOSE, (0, 1.25, 0)), 'idle FIXED BACK CLOSE collar') for fi in range(0, 60, 3)])
add('walk_default_fixed BACK', [label(render('walk_default_fixed', fi, BACK), 'walk FIXED BACK cape sim') for fi in range(33)])
add('walk_default_fixed SIDE', [label(render('walk_default_fixed', fi, SIDE), 'walk FIXED SIDE cape sim') for fi in range(33)])
add('talk BACK', [label(render('talk_gesture_r7', fi, BACK), 'talk BACK cape colliding') for fi in range(0, 60, 2)])
add('wave BACK', [label(render('wave_r7', fi, BACK), 'wave BACK cape colliding') for fi in range(0, 60, 2)])
add('run BACK', [label(render('run_r7', fi, BACK), 'run BACK cape sim') for fi in range(0, 46, 2)])
add('walk_campy_OPTION BACK', [label(render('walk_campy_OPTION', fi, BACK), 'campy bent arms OPTION only') for fi in range(0, 33, 2)])
for i, img in enumerate(frames): img.save(f'{LANE}/proof/frames/f_{i:04d}.png')
json.dump(segments, open(LANE + '/proof/segments.json', 'w'), indent=1)
subprocess.run(['ffmpeg', '-y', '-framerate', '10', '-i', LANE + '/proof/frames/f_%04d.png',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                LANE + '/proof/cape-collider-idlefix-proof.mp4'], check=True, capture_output=True)
print('video frames', len(frames), flush=True)

cells = [
    ('idle_default_fixed', 30, 'idle r7 SHIPPED back (cape flipped)', BACK, True),
    ('idle_default_fixed', 30, 'idle FIXED back', BACK, False),
    ('idle_default_fixed', 30, 'idle FIXED front arms down', FRONT, False),
    ('idle_default_fixed', 30, 'idle FIXED back close', BACKCLOSE, False),
    ('walk_default_fixed', 16, 'walk r7 SHIPPED back', BACK, True),
    ('walk_default_fixed', 16, 'walk FIXED back', BACK, False),
    ('walk_default_fixed', 16, 'walk FIXED side', SIDE, False),
    ('talk_gesture_r7', 40, 'talk back cape sim', BACK, False),
    ('wave_r7', 40, 'wave back cape sim', BACK, False),
    ('run_r7', 20, 'run back cape sim', BACK, False),
    ('walk_campy_OPTION', 16, 'campy bent arms OPTION', BACK, False),
    ('idle_default_fixed', 45, 'idle FIXED side', SIDE, False),
]
ims = []
for key, fi, lab, cam, shipped in cells:
    tgt = (0, 1.25, 0) if cam == BACKCLOSE else (0, 0.95, 0)
    ims.append(label(render(key, fi, cam, tgt), lab))
sheet = Image.new('RGB', (440 * 4, 508 * 3), (20, 20, 24))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % 4) * 440, (i // 4) * 508))
sheet.save(LANE + '/proof/contact_sheet.png')
print('sheet done')
