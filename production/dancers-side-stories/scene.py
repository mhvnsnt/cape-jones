#!/usr/bin/env python3
"""Side-story scene: The Case of the Missing Tip Jar (not detectives).
12s, 1280x720, 12fps on twos, held keyframe poses from approved rigs in
spy/detective/disco outfits, identity Chowder pattern on every outfit.
Subtitles exact, lines respond to what was actually said (voice context law).
Audio: Three Girls Dancing bed, low under dialogue cards."""
import os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1280, 720, 12
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(s): return ImageFont.truetype(FONT, s)
def load(name, h=600):
    im = Image.open(f'{ROOT}/proof/renders/{name}.png').convert('RGBA')
    return im.resize((int(im.width*h/im.height), h), Image.LANCZOS)
G = {g: {k: load(f'{g}-{k}') for k in
         ('spy-catsuit','spy-point','spy-talk','detective-trench','detective-point','disco-dance1','disco-dance2')}
     for g in ('velvet','roxie','sable')}
# (seconds, outfit-pose per girl L/C/R, subtitle, title?)
BEATS = [
 (2.0, ('sable','spy-catsuit'), ('velvet','spy-point'), ('roxie','spy-catsuit'),
  'VELVET: Ladies... we have a case.', 'THE CASE OF THE MISSING TIP JAR'),
 (2.0, ('sable','spy-talk'), ('velvet','spy-catsuit'), ('roxie','spy-catsuit'),
  'SABLE: I packed sandwiches for the stakeout!', None),
 (2.0, ('sable','spy-catsuit'), ('velvet','spy-talk'), ('roxie','spy-catsuit'),
  'VELVET: Somebody took the tip jar. Nobody leaves.', None),
 (2.0, ('sable','detective-trench'), ('velvet','detective-point'), ('roxie','detective-trench'),
  'VELVET: Interrogate the parking lot.', None),
 (2.0, ('sable','detective-trench'), ('velvet','detective-trench'), ('roxie','detective-point'),
  'ROXIE: ...it is behind you.', None),
 (2.0, ('sable','disco-dance1'), ('velvet','disco-dance2'), ('roxie','disco-dance1'),
  'SABLE: Case closed! Dance break!', None),
]
def bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(float); u = (yy/H)[..., None]
    img = np.array([64, 24, 84.])*(1-u) + np.array([30, 12, 48.])*u
    img[int(H*0.86):] *= 0.55
    for cx in (200, 640, 1080):  # club spot cones
        cone = (np.abs(xx-cx) < (yy*0.32)) & (yy < H*0.86)
        img[cone] += np.array([26, 10, 30.])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
BASE = bg()
frames = []
for bi, (dur, left, center, right, sub, title) in enumerate(BEATS):
    n = int(dur*FPS)
    for k in range(n):
        im = BASE.copy(); d = ImageDraw.Draw(im)
        bounce = int(abs(np.sin((k + bi*3)/2.0))*10) if bi == 5 else int(np.sin(k/3.0)*3)
        for (girl, pose), cx in zip((left, center, right), (250, 640, 1030)):
            spr = G[girl][pose]
            im.paste(spr, (cx - spr.width//2, H - 70 - spr.height - bounce), spr)
        if title:
            d.text((W//2, 56), title, font=font(44), fill=(255, 230, 150), anchor='mm',
                   stroke_width=3, stroke_fill=(20, 8, 30))
            d.text((W//2, 104), 'a Velvet, Roxie and Sable side story', font=font(24),
                   fill=(240, 220, 255), anchor='mm', stroke_width=2, stroke_fill=(20, 8, 30))
        d.rectangle([0, H-64, W, H], fill=(8, 4, 16))
        d.text((W//2, H-32), sub, font=font(30), fill=(255, 255, 255), anchor='mm')
        frames.append(im)
os.makedirs(f'{ROOT}/proof/scene-frames', exist_ok=True)
for i, im in enumerate(frames):
    im.save(f'{ROOT}/proof/scene-frames/f{i:03d}.png')
frames[6].save(f'{ROOT}/proof/scene-contact.jpg', quality=90)
sheet = Image.new('RGB', (W//2*3, H//2*2))
for i in range(6):
    sheet.paste(frames[i*24].resize((W//2, H//2)), ((i % 3)*W//2, (i//3)*H//2))
sheet.save(f'{ROOT}/proof/scene-beats.jpg', quality=90)
audio = os.path.expanduser('~/workspace/cape-voice-music-dec19/three-girls-dancing.mp3')
out = f'{ROOT}/proof/velvet-roxie-sable-tip-jar-case.mp4'
cmd = ['ffmpeg', '-y', '-framerate', str(FPS), '-i', f'{ROOT}/proof/scene-frames/f%03d.png']
if os.path.exists(audio):
    cmd += ['-i', audio, '-filter_complex', '[1:a]volume=0.35,atrim=0:12[a]', '-map', '0:v', '-map', '[a]']
cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-r', '24', '-t','12', out]
subprocess.run(cmd, check=True, capture_output=True)
print(out, os.path.getsize(out), 'frames', len(frames))
