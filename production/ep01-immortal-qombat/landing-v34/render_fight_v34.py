"""V34 fight: exact V31 fight frames (locked perfect models/moves,
not re-posed) composited over V34 real 3D arena replacing flat plate.
Plate keyed by exact plate pixel distance, HUD strip kept original.
Arena camera per frame = V31 segment camera, parallax correct.
Muse Fringe Jan 1 2027."""
import os, sys, subprocess, time
import numpy as np
from PIL import Image
V34 = os.path.expanduser('~/workspace/cape-ep1-v34-jan1'); sys.path.insert(0, V34)
from render_v34 import render_v34, shadow_disc
from temple_v34 import parts as arena_parts
ARENA = arena_parts()
plate = np.asarray(Image.open(V34 + '/temple-plate-v24-REFERENCE-ONLY.jpg').convert('RGB').resize((1280, 720))).astype(float)
# V31 timeline cameras (frames60, cam, dist, impact60)
SEG = [(60,[-1,0.16,0.10],3.35,999),(45,[-1,0.10,0.28],2.9,18),(40,[-0.92,0.28,-0.25],2.75,16),
(30,[-1,0.16,0.10],3.2,999),(55,[-1,0.08,0.35],2.8,22),(59,[-0.85,-0.05,0.45],2.7,28),
(50,[-1,0.35,-0.35],2.65,20),(65,[-0.9,0.12,0.55],2.6,30),(50,[-1,0.22,-0.45],2.7,24),
(54,[-0.95,0.05,0.2],2.75,26),(55,[-1,0.4,0.3],2.6,24),(61,[-1,0.16,0.10],3.1,34),
(40,[-1,0.25,0.15],3.0,999),(25,[-1,0.16,0.10],3.2,999),(40,[-1,0.16,0.10],3.2,999)]
GRAPPLE = [64,165,130,190,96,96]
cams = []  # (center, cam, dist) per output frame30
for n, cam, dist, impact in SEG:
    for f in range(0, n, 2):
        cams.append(([0,0.85,0], cam, dist))
        if f == impact:
            cams += [([0,0.85,0], cam, dist)]*2
for n in GRAPPLE:
    for f in range(0, n, 2):
        k = f/max(n-1, 1)
        cams.append(([0,0.85,0], [-1,0.20+0.18*k,0.14+0.35*k], 3.05-0.35*k))
for f in range(0, 60, 2):
    cams.append(([0,0.85,0], [-1,0.16,0.10], 3.35))
src = os.path.expanduser('~/workspace/cape-ep1-v31-dec28/frames')
n_src = len([x for x in os.listdir(src) if x.endswith('.jpg')])
print('cams', len(cams), 'src frames', n_src, flush=True)
os.makedirs(V34 + '/fight_frames', exist_ok=True)
t0 = time.time()
for i in range(min(len(cams), n_src)):
    if os.path.exists(f'{V34}/fight_frames/{i:04d}.jpg'): continue
    center, cam, dist = cams[i]
    arena = np.asarray(render_v34(ARENA + [shadow_disc(0,-0.78), shadow_disc(0,0.78)],
                                   center, cam, dist=dist)).astype(float)
    orig = np.asarray(Image.open(f'{src}/{i:04d}.jpg').convert('RGB')).astype(float)
    d = np.linalg.norm(orig - plate, axis=2)
    alpha = np.clip((d - 16) / 30.0, 0, 1)[..., None]  # 1 = fighter/HUD keep
    alpha[:72] = 1.0  # HUD strip exact original
    out = orig*alpha + arena*(1-alpha)
    Image.fromarray(np.clip(out, 0, 255).astype('uint8')).save(f'{V34}/fight_frames/{i:04d}.jpg', quality=90)
    if i % 60 == 0: print(i, round(time.time()-t0, 1), flush=True)
n = min(len(cams), n_src)
subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', V34+'/fight_frames/%04d.jpg', '-c:v', 'libx264',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', V34+'/fight-v34.mp4'], check=True, capture_output=True)
sheet = Image.new('RGB', (640*4, 360*2))
for i, fi in enumerate([int(n*q) for q in (0.03,0.14,0.26,0.38,0.50,0.64,0.80,0.97)]):
    sheet.paste(Image.open(f'{V34}/fight_frames/{fi:04d}.jpg').resize((640,360)), ((i%4)*640, (i//4)*360))
sheet.save(V34+'/proof-fight-v34.jpg', quality=92)
print('done fight', n)
