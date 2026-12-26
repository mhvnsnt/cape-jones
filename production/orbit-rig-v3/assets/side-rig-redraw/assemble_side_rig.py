#!/usr/bin/env python3
"""Side rig assembly from drawn separate clean-alpha pieces (golden law).
No partition/square/band pieces. Pivots measured in piece-local fractions,
documented in side-rig.json. Layering: cape < far limbs < torso/pelvis <
near leg < head < near arm. Mirror = exact flip, pivot x' = W - x.
"""
import json, math, os
from PIL import Image, ImageDraw

ROOT = os.path.expanduser('~/workspace/cape-jones-rig')
PIECES = f'{ROOT}/assets/side-rig-redraw/pieces'
W, H = 800, 1200

# name: (target_height, pivot_fraction_in_piece)
SPEC = {
 'cape':            (980, (0.72, 0.04)),
 'head':            (215, (0.42, 0.92)),
 'torso':           (360, (0.50, 0.08)),
 'pelvis':          (185, (0.50, 0.10)),
 'upper_arm_near':  (215, (0.50, 0.10)),
 'upper_arm_far':   (215, (0.50, 0.10)),
 'forearm_near':    (150, (0.55, 0.08)),
 'forearm_far':     (150, (0.55, 0.08)),
 'hand_near':       (88,  (0.50, 0.08)),
 'hand_far':        (88,  (0.50, 0.08)),
 'thigh_near':      (300, (0.50, 0.06)),
 'thigh_far':       (300, (0.50, 0.06)),
 'shin_boot_near':  (330, (0.72, 0.07)),
 'shin_boot_far':   (330, (0.72, 0.07)),
}
_cache = {}
def piece(name):
    if name not in _cache:
        im = Image.open(f'{PIECES}/{name}.png').convert('RGBA')
        th, pf = SPEC[name]
        tw = round(im.width * th / im.height)
        im = im.resize((tw, th), Image.LANCZOS)
        _cache[name] = (im, (pf[0]*tw, pf[1]*th))
    return _cache[name]

def place(canvas, name, pivot_xy, angle=0):
    """Paste piece so its pivot lands on pivot_xy, rotated angle deg (CCW+)."""
    im, pv = piece(name)
    if angle:
        # rotate about pivot: expand then track pivot
        rad = math.radians(angle)
        rot = im.rotate(angle, resample=Image.BICUBIC, expand=True)
        # pivot in rotated frame
        cx, cy = im.width/2, im.height/2
        dx, dy = pv[0]-cx, pv[1]-cy
        rx = dx*math.cos(rad) + dy*math.sin(rad)
        ry = -dx*math.sin(rad) + dy*math.cos(rad)
        rpv = (rot.width/2 + rx, rot.height/2 + ry)
        canvas.alpha_composite(rot, (round(pivot_xy[0]-rpv[0]), round(pivot_xy[1]-rpv[1])))
    else:
        canvas.alpha_composite(im, (round(pivot_xy[0]-pv[0]), round(pivot_xy[1]-pv[1])))
    return pivot_xy

def fk(pivot, length, angle_deg):
    """End joint of a limb hanging down, rotated angle from vertical (fwd+)."""
    a = math.radians(angle_deg)
    return (pivot[0] + length*math.sin(a), pivot[1] + length*math.cos(a))

# Measured skeleton (canvas px), side profile facing right
SKEL = {
 'neck': (415, 255), 'shoulder_near': (400, 300), 'shoulder_far': (365, 305),
 'waist': (405, 590), 'hip_near': (410, 640), 'hip_far': (375, 645),
 'cape_top': (350, 250),
}
LEN = {'upper_arm': 195, 'forearm': 140, 'thigh': 265, 'shin': 320}

def render(pose=None, mirror=False, bg=(38,34,52,255)):
    p = dict(arm_near=0, elbow_near=0, arm_far=6, elbow_far=4,
             leg_near=0, knee_near=0, leg_far=-5, knee_far=3,
             head=0, torso=0)
    if pose: p.update(pose)
    c = Image.new('RGBA', (W, H), bg)
    # cape behind everything
    place(c, 'cape', SKEL['cape_top'], p['torso']*0.4)
    # far limbs behind torso
    for side in ('far',):
        sh = SKEL[f'shoulder_{side}']
        el = fk(sh, LEN['upper_arm'], p[f'arm_{side}'])
        wr = fk(el, LEN['forearm'], p[f'arm_{side}']+p[f'elbow_{side}'])
        place(c, f'upper_arm_{side}', sh, p[f'arm_{side}'])
        place(c, f'forearm_{side}', el, (p[f'arm_{side}']+p[f'elbow_{side}']))
        place(c, f'hand_{side}', wr, (p[f'arm_{side}']+p[f'elbow_{side}']))
        hip = SKEL[f'hip_{side}']
        kn = fk(hip, LEN['thigh'], p[f'leg_{side}'])
        place(c, f'thigh_{side}', hip, p[f'leg_{side}'])
        place(c, f'shin_boot_{side}', kn, (p[f'leg_{side}']-p[f'knee_{side}']))
    # pelvis, torso, near leg
    place(c, 'pelvis', (405, 600), -p['torso']*0.3)
    hip = SKEL['hip_near']; kn = fk(hip, LEN['thigh'], p['leg_near'])
    place(c, 'thigh_near', hip, p['leg_near'])
    place(c, 'shin_boot_near', kn, (p['leg_near']-p['knee_near']))
    place(c, 'torso', (405, 265), -p['torso'])
    place(c, 'head', SKEL['neck'], p['head'])
    # near arm front
    sh = SKEL['shoulder_near']
    el = fk(sh, LEN['upper_arm'], p['arm_near'])
    wr = fk(el, LEN['forearm'], p['arm_near']+p['elbow_near'])
    place(c, 'upper_arm_near', sh, p['arm_near'])
    place(c, 'forearm_near', el, (p['arm_near']+p['elbow_near']))
    place(c, 'hand_near', wr, (p['arm_near']+p['elbow_near']))
    if mirror:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    return c

if __name__ == '__main__':
    out = f'{ROOT}/proof/side-rig-redraw'
    os.makedirs(out, exist_ok=True)
    base = render(); base.convert('RGB').save(f'{out}/assembled.jpg', quality=92)
    mir = render(mirror=True)
    sheet = Image.new('RGB', (W*3, H), (38,34,52))
    sheet.paste(base.convert('RGB'), (0,0)); sheet.paste(mir.convert('RGB'), (W,0))
    posed = render(dict(arm_near=-55, elbow_near=-35, leg_near=22, knee_near=18,
                        arm_far=30, head=8, torso=4))
    sheet.paste(posed.convert('RGB'), (2*W,0))
    sheet.save(f'{out}/assembled-mirror-posed.jpg', quality=90)
    # exploded: tight alpha shapes, no square windows
    names = list(SPEC)
    cols, cw, chh = 4, 330, 430
    ex = Image.new('RGB', (cols*cw, 4*chh), (38,34,52))
    d = ImageDraw.Draw(ex)
    for i, n in enumerate(names):
        im, pv = piece(n)
        s = min((cw-30)/im.width, (chh-50)/im.height, 1.0)
        t = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
        x, y = (i%cols)*cw, (i//cols)*chh
        ex.paste(t, (x+(cw-t.width)//2, y+35), t)
        d.text((x+12, y+10), n, fill=(255,255,160))
        d.ellipse([x+(cw-t.width)//2+pv[0]*s-5, y+35+pv[1]*s-5,
                   x+(cw-t.width)//2+pv[0]*s+5, y+35+pv[1]*s+5], fill=(255,80,80))
    ex.save(f'{out}/exploded.jpg', quality=90)
    print('done')
