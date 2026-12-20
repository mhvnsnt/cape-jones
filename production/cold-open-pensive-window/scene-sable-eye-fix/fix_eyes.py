#!/usr/bin/env python3
"""Sable eye auto-placement fix Dec20: measured native vs swap landmarks.
Old: joint (93,125)/(165,125), pivot (53,42) scale .50 -> open-eye white
centroid rendered y132.7 vs native 125.5 (7px low = four eyes), x offset.
Fix: joints = native eye-white centroids (96,126)/(159,126); per-swap pivot
= swap feature centroid; scale .54 (native white w27.5 / swap white w51);
feature-only pieces: swap brow masked out (native brow stays, no double brow),
feathered skin patch covers native eye. Gate: centroid error + coverage."""
import os, shutil, json
import numpy as np
from PIL import Image, ImageFilter
SRC=os.path.expanduser('~/workspace/cape-dancers-golden-dec19/sable')
DST=os.path.expanduser('~/workspace/cape-sable-eye-fix-dec20/sable')
if os.path.exists(DST): shutil.rmtree(DST)
shutil.copytree(SRC,DST)
# feature-only eye pieces: fade alpha out above y=34 (brow zone), keep skin patch
for name in ('eye_open','eye_closed','eye_wink','eye_side'):
    p=f'{DST}/parts/{name}.png'; im=np.asarray(Image.open(p).convert('RGBA')).astype(np.float64)
    h=im.shape[0]; ramp=np.clip((np.arange(h)-28)/10.0,0,1)[:,None]
    im[...,3]*=ramp
    # fill masked brow zone colour with skin so feather blends skin, not brow
    skin=np.array([199,127,89.]); m=np.arange(h)[:,None]<38
    im[...,:3]=np.where(m[...,None],skin,im[...,:3])
    Image.fromarray(im.astype(np.uint8)).save(p)
# patch rig spec in both copies
for path in (f'{DST}/rig.py',):
    s=open(path).read()
    s=s.replace("'eye_L': [93, 125], 'eye_R': [165, 125]","'eye_L': [96, 126], 'eye_R': [159, 126]")
    s=s.replace(""" eye_swaps={k: dict(pivot=[53, 42], scale=0.50)
            for k in ('open', 'closed', 'wink', 'side')},""",
""" eye_swaps={'open': dict(pivot=[54, 57], scale=0.54),
            'closed': dict(pivot=[61, 59], scale=0.54),
            'wink': dict(pivot=[63, 52], scale=0.54),
            'side': dict(pivot=[43, 55], scale=0.54)},""")
    open(path,'w').write(s)
print('patched',DST)
