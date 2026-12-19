#!/usr/bin/env python3
"""Velvet dance proof: 6s, 24fps on twos (72 unique poses), purple club.
Planted heels stay world-fixed via ankle IK; hands aim() wrist targets."""
import math, os
import numpy as np
from PIL import Image
import rig

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = rig.Pose().pelvis  # rig units
# keyframes: t, pelvis(dx,dy,rot), torso, head, ankleL(dx,dy), ankleR, wristL, wristR (rel BASE),
# shoeL/R extra, handL/R, mouth. Angles mat-convention degrees.
K = [
 dict(t=0.0, pel=(0,0,0), tor=0, head=0, aL=(-92,446), aR=(92,446), wL=(-220,25), wR=(220,25), sL=0,sR=0, hL='relaxed',hR='relaxed', m='rest'),
 dict(t=0.5, pel=(-24,4,4), tor=-5, head=5, aL=(-92,446), aR=(92,446), wL=(-245,-60), wR=(205,40), sL=0,sR=0, hL='open',hR='relaxed', m='E'),
 dict(t=1.0, pel=(24,4,-4), tor=5, head=-5, aL=(-92,446), aR=(92,446), wL=(-205,40), wR=(245,-60), sL=0,sR=0, hL='relaxed',hR='open', m='E'),
 dict(t=1.5, pel=(-26,6,5), tor=-6, head=6, aL=(-98,446), aR=(-30,430), wL=(-255,-170), wR=(235,-120), sL=0,sR=-24, hL='gesture',hR='open', m='A'),
 dict(t=2.0, pel=(26,6,-5), tor=6, head=-6, aL=(30,430), aR=(98,446), wL=(-235,-120), wR=(255,-170), sL=24,sR=0, hL='open',hR='gesture', m='A'),
 dict(t=2.5, pel=(0,-4,0), tor=0, head=0, aL=(-105,446), aR=(105,446), wL=(-275,-460), wR=(275,-460), sL=0,sR=0, hL='open',hR='open', m='O'),
 dict(t=3.0, pel=(-22,4,5), tor=-7, head=8, aL=(-105,446), aR=(62,446), wL=(-270,-300), wR=(135,-530), sL=0,sR=0, hL='gesture',hR='point', m='E'),
 dict(t=3.5, pel=(22,4,-5), tor=7, head=-8, aL=(-62,446), aR=(105,446), wL=(-135,-530), wR=(270,-300), sL=0,sR=0, hL='point',hR='gesture', m='E'),
 dict(t=4.0, pel=(0,8,0), tor=0, head=0, aL=(-95,446), aR=(95,446), wL=(-240,-305), wR=(240,-305), sL=0,sR=0, hL='fist',hR='fist', m='U'),
 dict(t=4.5, pel=(-26,4,6), tor=-8, head=7, aL=(-100,446), aR=(-24,434), wL=(-250,-490), wR=(230,-60), sL=0,sR=-22, hL='open',hR='grip', m='A'),
 dict(t=5.0, pel=(16,2,-4), tor=5, head=-6, aL=(-100,446), aR=(88,446), wL=(-110,-540), wR=(188,-18), sL=0,sR=0, hL='point',hR='gesture', m='E'),
 dict(t=5.5, pel=(16,6,-4), tor=5, head=-6, aL=(-100,446), aR=(88,446), wL=(-110,-540), wR=(188,-18), sL=0,sR=0, hL='point',hR='gesture', m='rest'),
 dict(t=6.0, pel=(16,2,-4), tor=5, head=-6, aL=(-100,446), aR=(88,446), wL=(-110,-540), wR=(188,-18), sL=0,sR=0, hL='point',hR='gesture', m='E'),
]
def smooth(u): return u * u * (3 - 2 * u)
def lerp(a, b, u):
    if isinstance(a, tuple): return tuple(lerp(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u

def pose_at(t):
    if t >= K[-1]['t']: k0 = k1 = K[-1]; u = 0
    else:
        i = max(0, next(j for j in range(len(K) - 1) if K[j]['t'] <= t < K[j + 1]['t']))
        k0, k1 = K[i], K[i + 1]; u = smooth((t - k0['t']) / (k1['t'] - k0['t']))
    g = lambda key: lerp(k0[key], k1[key], u)
    pel = g('pel')
    bounce = 4 * abs(math.sin(t * math.pi * 2)) if t < 5.0 else 3 * abs(math.sin(t * math.pi * 2))
    pose = rig.Pose(
        pelvis=(BASE[0] + pel[0], BASE[1] + pel[1] + bounce),
        angles=dict(lower_torso=pel[2], upper_torso=g('tor'), neck=g('head') * 0.4,
                    head=g('head'), back_hair=-g('head') * 0.55 - 4 * math.sin(t * 4.2 - 0.7),
                    front_hair=-g('head') * 0.3, shoe_L=g('sL'), shoe_R=g('sR')),
        hand_L=k0['hL'] if u < 0.5 else k1['hL'], hand_R=k0['hR'] if u < 0.5 else k1['hR'],
        hand_ang_L=-20, hand_ang_R=20,
        mouth=k0['m'] if u < 0.5 else k1['m'])
    pose.ankle_L = (BASE[0] + g('aL')[0], BASE[1] + g('aL')[1])
    pose.ankle_R = (BASE[0] + g('aR')[0], BASE[1] + g('aR')[1])
    pose.wrist_L = (BASE[0] + pel[0] + g('wL')[0], BASE[1] + g('wL')[1])
    pose.wrist_R = (BASE[0] + pel[0] + g('wR')[0], BASE[1] + g('wR')[1])
    return pose

def render_one(i):
    t = i / 12.0
    img = rig.render_scene(pose_at(t))
    Image.fromarray(img).save(f'{ROOT}/frames/f{i:03d}.png')
    return i

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/frames', exist_ok=True)
    import multiprocessing as mp
    with mp.Pool(4) as pool:
        print(pool.map(render_one, range(72)))
    # contact sheet: every 6th pose
    idx = list(range(0, 72, 6))
    sheet = Image.new('RGB', (4 * 360, 3 * 450), (20, 8, 34))
    for j, i in enumerate(idx):
        im = Image.open(f'{ROOT}/frames/f{i:03d}.png'); im.thumbnail((360, 450))
        sheet.paste(im, ((j % 4) * 360, (j // 4) * 450))
    sheet.save(f'{ROOT}/dance-contact-sheet.png')
    print('contact sheet saved')
