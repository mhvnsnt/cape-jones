#!/usr/bin/env python3
"""BROTHERMAN pose rigs from Rig Jones 3 cut parts (existing material, measured
pivots in source/rig_v3.json). Poses: rest, double-bicep flex, open-arms crowd,
point+laugh (HandL_point swap). Drawn flex-arm/open-hand swap source art still
owed (paid FLUX waiting on Marq) - these poses rotate the accepted cut parts at
their socket pivots, labelled exactly that."""
import os, math, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
RIG = json.load(open(f'{ROOT}/source/rig_v3.json'))
PIECES = RIG['pieces']
PARTS = {}
for name, p in PIECES.items():
    PARTS[name] = Image.open(f"{ROOT}/source/brotherman-v3-parts/{name}.png").convert('RGBA')
POINT = Image.open(f'{ROOT}/source/brotherman-v3-swaps/HandL_point.png').convert('RGBA')
POINT_OFF = RIG['swaps']['HandL_point']['offset']

# rotation convention: degrees, PIL CCW positive, relative to parent, around own pivot
POSES = {
    'rest': {},
    # forearm totals ~+/-150deg put fists up beside head = double-bicep read
    'flex': {'UpperArmR': -55, 'ForearmR': -148, 'HandR': -30,
             'UpperArmL': 55, 'ForearmL': 148, 'HandL': 30, 'Head': -3},
    'open_arms': {'UpperArmR': -30, 'ForearmR': -18, 'HandR': 8,
                  'UpperArmL': 30, 'ForearmL': 18, 'HandL': -8, 'Head': 2},
    'point_laugh': {'UpperArmL': 36, 'ForearmL': 58, 'HandL': 0,
                    'UpperArmR': -16, 'ForearmR': -26, 'Head': -10, 'Torso': -2},
}

def rot_point(pt, pivot, deg):
    a = math.radians(deg)
    x, y = pt[0] - pivot[0], pt[1] - pivot[1]
    return (pivot[0] + x * math.cos(a) + y * math.sin(a),
            pivot[1] - x * math.sin(a) + y * math.cos(a))

_CACHE = {}
def scaled_parts(S):
    if S in _CACHE: return _CACHE[S]
    parts = {n: im.resize((max(1, round(im.width * S)), max(1, round(im.height * S))), Image.LANCZOS)
             for n, im in PARTS.items()}
    point = POINT.resize((max(1, round(POINT.width * S)), max(1, round(POINT.height * S))), Image.LANCZOS)
    _CACHE[S] = (parts, point)
    return parts, point

def render(pose, dy=0, scale=0.42, bg=(24, 16, 44), swaps=()):
    """FK composite: each cut part on its own full-canvas layer, rotated around
    its measured pivot (parent rotation inherited), composited in z order."""
    S = scale
    CW, CH = round(1700 * S), round(2240 * S)
    canvas = Image.new('RGBA', (CW, CH), bg + (255,))
    dr = ImageDraw.Draw(canvas)
    dr.ellipse([290*S, 1960*S, 1410*S, 2200*S], fill=(52, 30, 84, 255))
    dr.ellipse([450*S, 2010*S, 1250*S, 2160*S], fill=(78, 44, 112, 255))
    OX = (1700 - 1120) // 2
    parts, point = scaled_parts(S)
    world = {}
    def solve(name):
        if name in world: return world[name]
        p = PIECES[name]; parent = p['parent']; own = pose.get(name, 0)
        rest_piv = ((p['pivot'][0] + OX) * S, (p['pivot'][1] + dy) * S)
        if parent is None:
            total, piv = own, rest_piv
        else:
            ptotal, ppiv, _ = solve(parent)
            rest_ppiv = ((PIECES[parent]['pivot'][0] + OX) * S, (PIECES[parent]['pivot'][1] + dy) * S)
            piv = rot_point(rest_piv, rest_ppiv, ptotal)
            piv = (piv[0] + ppiv[0] - rest_ppiv[0], piv[1] + ppiv[1] - rest_ppiv[1])
            total = ptotal + own
        world[name] = (total, piv, rest_piv)
        return world[name]
    for name in sorted(PIECES, key=lambda n: PIECES[n]['z']):
        p = PIECES[name]
        total, piv, rest_piv = solve(name)
        if name == 'HandL' and 'point' in swaps:
            img, off = point, POINT_OFF
        else:
            img, off = parts[name], p['offset']
        layer = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
        layer.alpha_composite(img, (round((off[0] + OX) * S), round((off[1] + dy) * S)))
        if total:
            # rotate layer around rest pivot, then shift so pivot lands at world pivot
            layer = layer.rotate(total, resample=Image.BICUBIC, center=rest_piv)
            dx, dyy = round(piv[0] - rest_piv[0]), round(piv[1] - rest_piv[1])
            if dx or dyy:
                shifted = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
                shifted.alpha_composite(layer, (dx, dyy))
                layer = shifted
        canvas.alpha_composite(layer)
    return canvas.convert('RGB')

def pose_sheet():
    names = [('REST (Rig Jones 3)', 'rest', ()), ('DOUBLE-BICEP FLEX', 'flex', ()),
             ('OPEN ARMS / CROWD', 'open_arms', ()), ('POINT + LAUGH', 'point_laugh', ('point',))]
    imgs = [render(POSES[k], swaps=sw) for _, k, sw in names]
    w, h = imgs[0].size
    sheet = Image.new('RGB', (w * 4 + 50, h + 170), (237, 232, 240))
    for i, ((label, _, _), im) in enumerate(zip(names, imgs)):
        sheet.paste(im, (10 + i * (w + 10), 120))
        d = ImageDraw.Draw(sheet)
        d.text((20 + i * (w + 10), h + 132), label, font=ImageFont.truetype(FB, 30), fill=(20, 12, 28))
    d = ImageDraw.Draw(sheet)
    d.text((20, 22), 'BROTHERMAN - POSE RIGS V1 (Rig Jones 3 cut parts, measured pivots)',
           font=ImageFont.truetype(FB, 40), fill=(20, 12, 28))
    d.text((20, 74), 'bald top + long blond sides, horseshoe mustache, seafoam/pink - likeness per docs/BROTHERMAN.md',
           font=ImageFont.truetype(FB, 27), fill=(70, 55, 85))
    sheet.save(f'{ROOT}/concept/brotherman-pose-sheet-v1.png')
    print('pose sheet', sheet.size)
    # rig pose file
    os.makedirs(f'{ROOT}/rigs/brotherman', exist_ok=True)
    json.dump(dict(character='BROTHERMAN', source='cape-jones production/2d-parking-lot/brotherman-v3 (Rig Jones 3, accepted)',
                   joints=RIG['joints'], pieces={k: dict(offset=v['offset'], pivot=v['pivot'],
                   parent=v['parent'], z=v['z']) for k, v in PIECES.items()},
                   swaps={'HandL_point': POINT_OFF},
                   poses=POSES,
                   convention='degrees CCW positive (PIL), relative to parent, around own pivot; '
                              'point_laugh uses HandL_point swap',
                   owed='drawn flex-arm + open/grab hand swap source art (paid FLUX Kontext, waiting Marq money word); '
                        'v1 poses rotate accepted cut parts at socket pivots'),
              open(f'{ROOT}/rigs/brotherman/pose_rig.json', 'w'), indent=1)
    for name, img in PARTS.items():
        img.save(f'{ROOT}/rigs/brotherman/{name}.png')
    POINT.save(f'{ROOT}/rigs/brotherman/HandL_point.png')
    print('rigs/brotherman parts + pose_rig.json')

def lerp_pose(a, b, u):
    u = u * u * (3 - 2 * u)
    keys = set(a) | set(b)
    return {k: a.get(k, 0) + (b.get(k, 0) - a.get(k, 0)) * u for k in keys}

def video():
    FPS, SEC = 12, 8  # drawings on twos, encoded 24fps
    os.makedirs(f'{ROOT}/frames/brotherman', exist_ok=True)
    # timeline beats (sec): rest 0-1, flex pump 1-3.5, point/laugh 3.5-6, flex hold 6-8
    for f in range(FPS * SEC):
        t = f / FPS
        swaps = ()
        if t < 1:
            pose, dy = POSES['rest'], int(math.sin(t * math.pi) * -6)
        elif t < 3.5:
            u = min(1, (t - 1) / 0.6)
            pump = 1 + math.sin((t - 1.6) * math.pi * 2.2) * 0.06 if t > 1.6 else 1
            base = lerp_pose(POSES['rest'], POSES['flex'], u)
            pose = {k: v * pump for k, v in base.items()}
            dy = int(abs(math.sin((t - 1) * math.pi * 2.2)) * -14) if t > 1.6 else 0
        elif t < 6:
            swaps = ('point',)
            u = min(1, (t - 3.5) / 0.5)
            pose = lerp_pose(POSES['flex'], POSES['point_laugh'], u)
            laugh = math.sin((t - 4) * math.pi * 5) * 2.2 if t > 4 else 0
            pose = dict(pose); pose['Head'] = pose.get('Head', 0) + laugh
            pose['Torso'] = pose.get('Torso', 0) + laugh * 0.4
            dy = int(abs(math.sin((t - 4) * math.pi * 2.5)) * -18) if t > 4 else 0
        else:
            u = min(1, (t - 6) / 0.6)
            pose = lerp_pose(POSES['point_laugh'], POSES['flex'], u)
            if t > 6.6:
                swaps = ()
            dy = int(math.sin((t - 6.6) * math.pi) * -10) if t > 6.6 else 0
        img = render(pose, dy=dy, scale=720/2240, swaps=swaps)  # 450x720
        # pad to 1280x720 stage with title
        stage = Image.new('RGB', (1280, 720), (24, 16, 44))
        stage.paste(img, ((1280 - img.width) // 2, 0))
        d = ImageDraw.Draw(stage)
        d.text((640, 18), 'BROTHERMAN - flex / point / laugh loop v1',
               font=ImageFont.truetype(FB, 34), fill=(255, 220, 245), anchor='ma')
        stage.save(f'{ROOT}/frames/brotherman/f{f:04d}.png')
    print('brotherman frames', FPS * SEC)

if __name__ == '__main__':
    import sys
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('sheet', 'all'): pose_sheet()
    if what in ('video', 'all'): video()
