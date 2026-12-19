"""Wave 1 Cape Jones lighting proof (Dec 18/19 2026).

Real Tripo Jones GLB (round7, walk_clean) software-skinned/rasterised
(render3d.py, same KEY/rim shading as round 6/7 composites), toon grade,
composited on the real lot plate. Grade crossfades amber key (lounge)
-> purple rim (lot), slow yaw arc, 6 s / 24 fps / 1280x720.
Blender Eevee version of the same 3-point rig: wave1_cape_lighting.py.

v2 fixes vs first attempt (infra-killed, 48-byte mp4):
- plate_nojones.png ghost smudge (bad inpaint where Jones stood)
  clone-stamped out from clean lot/barrier areas of the same plate.
- tint multipliers capped <=1.0 + figure exposure 0.94 so the white
  suit highlights stop blowing out under the purple grade.
- frames rendered as PNGs by 4 workers, encoded after, so a kill
  mid-render loses nothing already rendered.
"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

BASE = os.path.expanduser('~/workspace/spawn-quality-dec18')
sys.path.insert(0, os.path.expanduser('~/workspace/cape-pantera-round7/scene'))
import render3d
from render3d import Model, decimate, toon, KEY, RASTER

W, H = 1280, 720
# capped tints (was amber 1.10/0.94/0.74, purple 0.90/0.78/1.20 -> blown whites)
AMBER = np.array([1.00, 0.87, 0.66])
PURPLE = np.array([0.80, 0.68, 1.00])


def clean_plate(plate):
    """Clone-stamp the ghost rectangle out of plate_nojones (1280x720)."""
    a = np.asarray(plate).astype(np.float32)
    x0, x1, y0, y1 = 360, 570, 195, 640
    patch = np.empty_like(a[y0:y1, x0:x1])
    # lower asphalt: clone from clean lot to the right; upper barrier/fence:
    # clone from the left. Vertical blend across the asphalt horizon.
    lower = a[y0:y1, x0 + 260:x1 + 260]
    upper = a[y0:y1, x0 - 218:x1 - 218]
    ys = np.arange(y0, y1, dtype=np.float32)
    w = np.clip((ys - 252) / 36.0, 0, 1)[:, None, None]
    patch[:] = upper * (1 - w) + lower * w
    # per-row colour match to the columns flanking the ghost
    surround = np.concatenate([a[y0:y1, x0 - 26:x0 - 6],
                               a[y0:y1, x1 + 6:x1 + 26]], axis=1).mean(axis=1)
    edge = np.concatenate([patch[:, :10], patch[:, -10:]], axis=1).mean(axis=1)
    corr = np.clip(surround - edge, -28, 28)
    k = 31
    corr = np.stack([np.convolve(np.pad(corr[:, c], k // 2, mode='edge'),
                                 np.ones(k) / k, 'valid') for c in range(3)], axis=1)
    patch = np.clip(patch + corr[:, None, :], 0, 255)
    # feathered mask, 44 px smoothstep ramp (rect covers baked contact shadow too)
    my = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]) / 44.0
    mx = np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]) / 44.0
    mask = np.clip(np.minimum(my[:, None], mx[None, :]), 0, 1)[..., None]
    mask = mask * mask * (3 - 2 * mask)  # smoothstep feather
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - mask) + patch * mask
    return Image.fromarray(a.astype(np.uint8))


def tinted(img, mix):
    a = np.asarray(img).astype(np.float32)
    return Image.fromarray(np.clip(a * (AMBER * (1 - mix) + PURPLE * mix), 0, 255).astype(np.uint8))


def render_figure_fast(model, clip, t, yaw_deg):
    """render3d.render_figure, identical shading; bincount normals
    instead of np.add.at (the slow path)."""
    CW, CH, SCALE = render3d.CW, render3d.CH, render3d.SCALE
    parts = model.skinned(clip, t)
    a = np.radians(yaw_deg)
    R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    rot, xs, ys = [], [], []
    for sp, idx, col in parts:
        rp = sp @ R.T
        rot.append((rp, idx, col)); xs.append(rp[:, 0]); ys.append(rp[:, 1])
    x = np.concatenate(xs); y = np.concatenate(ys)
    cx = (np.percentile(x, 1.5) + np.percentile(x, 98.5)) / 2
    ground = np.percentile(y, 0.3)
    tris = []
    for sp, idx, col in rot:
        v0 = sp[idx[:, 1]] - sp[idx[:, 0]]; v1 = sp[idx[:, 2]] - sp[idx[:, 0]]
        fn = np.cross(v0, v1)
        flat = idx.ravel()
        nrm = np.stack([np.bincount(flat, weights=np.repeat(fn[:, c], 3),
                                    minlength=len(sp)) for c in range(3)], axis=1)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
        sx = CW / 2 + (sp[:, 0] - cx) * SCALE
        sy = (CH - 100) - (sp[:, 1] - ground) * SCALE
        dep = sp[:, 2]
        dif = np.clip(nrm @ KEY, 0, 1)
        rim = np.power(1 - np.abs(nrm[:, 2]), 2.5)
        amb = np.array([0.40, 0.33, 0.60]); keyc = np.array([0.98, 0.95, 1.06])
        rimc = np.array([0.80, 0.34, 0.52])
        shade = amb + dif[:, None] * keyc * 0.88 + rim[:, None] * rimc * 0.5
        shade *= np.where(nrm[:, 2] < 0, 0.55, 1.0)[:, None]
        vc = np.clip(col * shade, 0, 1) * 255
        tv = np.stack([sx, sy, dep, vc[:, 0], vc[:, 1], vc[:, 2]], axis=1).astype(np.float32)
        tris.append(tv[idx].reshape(-1, 18))
    T = np.concatenate(tris).astype(np.float32)
    hdr = np.array([CW, CH, len(T)], dtype=np.int32)
    out = subprocess.run([RASTER], input=hdr.tobytes() + T.tobytes(),
                         capture_output=True).stdout
    return Image.fromarray(np.frombuffer(out, np.uint8).reshape(CH, CW, 4).copy(), 'RGBA')


_M = None
_PLATE = None
_SHADOW = None


def init_worker():
    global _M, _PLATE, _SHADOW
    _M = decimate(Model(os.path.expanduser(
        '~/workspace/cape-pantera-round7/cape/cape-jones-tripo-rigged-round7.glb')))
    plate = Image.open(os.path.expanduser(
        '~/workspace/cape-pantera-round6/composite/work/plate_nojones.png')
    ).convert('RGB').resize((W, H))
    _PLATE = clean_plate(plate)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([W // 2 - 190, H - 72, W // 2 + 190, H - 18],
                               fill=(0, 0, 0, 110))
    _SHADOW = sh.filter(ImageFilter.GaussianBlur(16))


def frame(t, yaw, mix):
    raw = toon(render_figure_fast(_M, 'walk_clean', t, yaw), 'cape')
    a = np.asarray(raw).astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] * 0.94 * (AMBER * (1 - mix) + PURPLE * mix), 0, 255)
    fig = Image.fromarray(a.astype(np.uint8), 'RGBA')
    canvas = tinted(_PLATE, mix).convert('RGBA')
    fh = int(H * 0.94)
    fig = fig.resize((fh, fh), Image.LANCZOS)
    canvas.alpha_composite(_SHADOW, (0, 0))
    canvas.alpha_composite(fig, ((W - fh) // 2, H - fh - 6))
    return canvas.convert('RGB')


def render_one(i):
    u = i / 143
    mix = 0.5 - 0.5 * math.cos(u * math.pi)
    path = f'{BASE}/frames_wave1/f{i:04d}.png'
    if not os.path.exists(path):
        frame(u * 2.0, -102 + 34 * u, mix).save(path)
    return i


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    if mode == 'still':
        init_worker()
        _PLATE.save(f'{BASE}/plate_cleaned.png')
        frame(0.4, -85, 0.0).save(f'{BASE}/wave1_still.png')
        frame(0.4, -85, 1.0).save(f'{BASE}/wave1_still_purple.png')
        print('STILLS DONE', flush=True)
    else:
        os.makedirs(f'{BASE}/frames_wave1', exist_ok=True)
        from multiprocessing import Pool
        with Pool(4, initializer=init_worker) as pool:
            for i in pool.imap_unordered(render_one, range(144)):
                if i % 12 == 0:
                    print('frame', i, flush=True)
        out = f'{BASE}/wave1-cape-jones-lighting-proof.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '24',
                        '-i', f'{BASE}/frames_wave1/f%04d.png',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                        '-movflags', '+faststart', out], check=True)
        print('VIDEO DONE', out, os.path.getsize(out), flush=True)
