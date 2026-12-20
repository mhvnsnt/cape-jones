#!/usr/bin/env python3
import os, sys
import numpy as np
from PIL import Image
import outfit_system as o
ROOT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{ROOT}/proof/renders', exist_ok=True)

def save_crop(img, path, h=560):
    a = img[..., 3] > 10
    ys, xs = np.where(a)
    crop = img[max(ys.min()-8,0):ys.max()+9, max(xs.min()-8,0):xs.max()+9]
    im = Image.fromarray(np.clip(crop, 0, 255).astype(np.uint8))
    im = im.resize((int(im.width*h/im.height), h), Image.LANCZOS)
    im.save(path); print(path, im.size, flush=True)

girl = sys.argv[1]
mod = o.RIGS[girl]
jobs = []
for outfit in (None, 'spy-catsuit', 'detective-trench', 'disco-dress'):
    jobs.append((f'{girl}-{outfit or "cold-open"}', outfit, 'identity', {}))
if girl == 'velvet':
    for tex in ('stars', 'plaid', 'dots'):
        jobs.append((f'{girl}-spy-{tex}', 'spy-catsuit', tex, {}))
# scene poses
jobs += [
 (f'{girl}-spy-point', 'spy-catsuit', 'identity', dict(angles=dict(upper_arm_R=-70, forearm_R=-10), hand_R='point', mouth='A' if 'A' in str(mod.SPEC.get('mouth_swaps',{})) else 'rest')),
 (f'{girl}-spy-talk', 'spy-catsuit', 'identity', dict(mouth='smile' if girl=='roxie' else 'A')),
 (f'{girl}-detective-point', 'detective-trench', 'identity', dict(angles=dict(upper_arm_L=65, forearm_L=15), hand_L='point')),
 (f'{girl}-disco-dance1', 'disco-dress', 'identity', dict(angles=dict(upper_arm_L=120, upper_arm_R=-120, forearm_L=25, forearm_R=-25, lower_torso=6, upper_torso=-6))),
 (f'{girl}-disco-dance2', 'disco-dress', 'identity', dict(angles=dict(upper_arm_L=45, upper_arm_R=-45, forearm_L=70, forearm_R=-70, lower_torso=-6, upper_torso=6))),
]
for name, outfit, tex, kw in jobs:
    path = f'{ROOT}/proof/renders/{name}.png'
    if os.path.exists(path): print('skip', name); continue
    try:
        pose = mod.Pose(**kw)
    except Exception as e:
        print('pose fallback', name, e); pose = mod.Pose()
    img, omask, spots = o.render_outfit(girl, pose, outfit, texture=tex, canvas=tuple(mod.SPEC['canvas']))
    save_crop(img, path)
print('done', girl)
