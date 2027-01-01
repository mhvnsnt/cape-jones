"""Temple 3D arena orbit proof with fighters at marks - Muse Fringe."""
import os, sys, subprocess
import numpy as np
from PIL import Image
V33 = os.path.expanduser('~/workspace/cape-ep1-v33-jan1'); sys.path.insert(0, V33)
from wh_anim_applier import Rig
from glb_anim import GlbAnims, place
from render_smooth import render_smooth, skinned_parts, cape_cloth_parts
from temple3d import parts as arena_parts
PAN = os.path.expanduser('~/workspace/chimera-eyecheck-dec26/cape-jones-repo/characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb')
CAPE = os.path.expanduser('~/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-capecloth-frontfix.glb')
pan, cape = Rig(PAN), Rig(CAPE); pa, ca = GlbAnims(PAN), GlbAnims(CAPE)
ARENA = arena_parts()
os.makedirs(V33 + '/arena_frames', exist_ok=True)
N = 90
for f in range(N):
    t = f / 30; k = f / (N - 1)
    ang = -0.85 + 1.7 * (k * k * (3 - 2 * k))  # orbit -49deg..+49deg around arena
    cam = [-np.cos(ang), 0.28 - 0.12 * np.sin(k * np.pi), np.sin(ang)]
    ca.apply(cape, 'idle_default_masc', t); place(cape, (0, -0.78), 180)
    pa.apply(pan, 'Idle', 0.5); place(pan, (0, 0.78), 180)
    # ground both by foot joints (calibrated offsets)
    for rig, off in ((cape, 0.02), (pan, 0.04)):
        W = rig.world_mats()
        fy = min(W[rig.name2i[n]][1, 3] for n in ('LeftFoot','RightFoot','LeftToeBase','RightToeBase'))
        ri = [i for i in range(len(rig.nodes)) if i not in rig.parent][0]
        rig.lt[ri][1] -= fy - off
        hp = W[rig.name2i['Hips']][:3, 3]
        rig.lt[ri][0] -= hp[0]; rig.lt[ri][2] -= hp[2] - (-0.78 if rig is cape else 0.78)
    img = render_smooth(ARENA + [skinned_parts(cape, skip_meshes=(1,)), cape_cloth_parts(cape, 1),
                                 skinned_parts(pan)], [0.7, 0.95, 0], cam, W=1280, H=720, dist=4.6)
    img.save(f'{V33}/arena_frames/{f:04d}.jpg', quality=90)
    if f % 30 == 0: print(f, flush=True)
subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', V33 + '/arena_frames/%04d.jpg',
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                V33 + '/temple-arena-3d-orbit-proof.mp4'], check=True, capture_output=True)
sheet = Image.new('RGB', (1280, 720))
for i, fi in enumerate((0, 30, 60, 89)):
    sheet.paste(Image.open(f'{V33}/arena_frames/{fi:04d}.jpg').resize((640, 360)),
                ((i % 2) * 640, (i // 2) * 360))
sheet.save(V33 + '/proof-temple3d-orbit.jpg', quality=92)
print('done')
