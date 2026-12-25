#!/usr/bin/env python3
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
import proof_build as pb
import outfit_rigs as org
# fix contact title order Sable/Velvet/Roxie
sheet = Image.open(f'{ROOT}/proof/arms-front-contact.jpg')
dr = ImageDraw.Draw(sheet); dr.rectangle([0, 0, 1280, 38], fill=(20, 8, 36))
dr.text((20, 8), 'ARMS CROSSED FRONT - top layer over torso (Sable/Velvet/Roxie)',
        font=pb.font(26), fill=(255, 255, 255))
sheet.save(f'{ROOT}/proof/arms-front-contact.jpg', quality=90)
ts = [0.0, 0.3, 0.6, 0.85, 1.0, 0.85, 0.6, 0.3]
for k, t in enumerate(ts):
    p = f'{ROOT}/proof/frames/s{k}.png'
    if k == 0 and os.path.exists(f'{ROOT}/proof/frames/f00.png'):
        Image.open(f'{ROOT}/proof/frames/f00.png').save(p); print(k, t, 'reuse'); continue
    if os.path.exists(p): print(k, t, 'exists'); continue
    canvas = (1280, 1220); base = np.zeros((canvas[1], canvas[0], 4))
    for girl in ('sable', 'velvet', 'roxie'):
        img = org.render_girl(girl, pb.pose_for(girl, pb.CX[girl], t),
                              pb.CUT[girl], canvas=canvas)
        a = img[..., 3:4] / 255.0
        base[..., :3] = img[..., :3] * a + base[..., :3] * (1 - a)
        base[..., 3] = np.maximum(base[..., 3], img[..., 3])
    Image.fromarray(pb.bg(base)).save(p); print(k, t, flush=True)
subprocess.run(['ffmpeg', '-y', '-framerate', '6', '-i', f'{ROOT}/proof/frames/s%d.png',
                '-vf', 'scale=960:916', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                '-crf', '18', f'{ROOT}/proof/dancers-arms-front-sweep.mp4'],
               check=True, capture_output=True)
print('video done')
