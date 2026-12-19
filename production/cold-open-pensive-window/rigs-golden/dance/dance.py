#!/usr/bin/env python3
"""All-three dance proof: Velvet + Roxie + Sable, assembled characters only,
purple club post grade, 24fps on twos (72 unique poses, 6s).
Choreography = Velvet golden keyframes, phase-offset + mirrored per dancer,
wrist/ankle targets scaled by each rig's limb lengths. Planted heels via
ankle aim, hands via pole-IK wrist targets. Roxie necklace pendulums with
lag, bangs bounce (eye line never uncovered); Sable blinks + final wink,
straps peg follows torso/pelvis. Unmoving Plaid spots are screen-space on
the final 1920x1080 canvas, masked to each outfit."""
import importlib.util, math, os, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(ROOT)
CANVAS = (1920, 1080); GROUND = 955

def load_mod(name, *paths):
    for p in paths:
        if os.path.exists(p):
            spec = importlib.util.spec_from_file_location(name, p)
            mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
            return mod
    raise FileNotFoundError(paths)

def load_rigs():
    roxie = load_mod('roxie_rig', f'{PARENT}/roxie/rig.py')
    sable = load_mod('sable_rig', f'{PARENT}/sable/rig.py')
    velvet = load_mod('velvet_rig', f'{PARENT}/velvet/rig.py',
                      os.path.expanduser('~/workspace/cape-velvet-golden-dec19/rig.py'))
    return velvet, roxie, sable

# Velvet golden keyframes: t, pelvis(dx,dy,rot), torso, head, ankleL/R, wristL/R
# (rig units rel pelvis), shoe extra, hands, mouth.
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

def limb_scales(mod):
    """wrist/ankle target scale vs Velvet keyframe rig units."""
    sp = mod.SPEC['pieces']
    arm = (math.dist(sp['upper_arm_L']['pivot'], sp['upper_arm_L']['joints']['elbow']) +
           math.dist(sp['forearm_L']['pivot'], sp['forearm_L']['joints']['wrist']))
    leg = (math.dist(sp['thigh_L']['pivot'], sp['thigh_L']['joints']['knee']) +
           math.dist(sp['calf_L']['pivot'], sp['calf_L']['joints']['ankle']))
    return arm / 330.0, leg / 450.0

def pose_at(mod, t, phase=0.0, mirror=False, pelvis=None):
    """Dance pose in mod rig units. pelvis defaults to mod neutral pelvis."""
    tt = (t + phase) % 6.0
    if tt >= K[-1]['t']: k0 = k1 = K[-1]; u = 0
    else:
        i = max(0, next(j for j in range(len(K) - 1) if K[j]['t'] <= tt < K[j + 1]['t']))
        k0, k1 = K[i], K[i + 1]; u = smooth((tt - k0['t']) / (k1['t'] - k0['t']))
    g = lambda key: lerp(k0[key], k1[key], u)
    pel = g('pel'); mx = -1 if mirror else 1
    if mirror:
        pel = (-pel[0], pel[1], -pel[2])
    bounce = 4 * abs(math.sin(tt * math.pi * 2)) if tt < 5.0 else 3 * abs(math.sin(tt * math.pi * 2))
    base = pelvis if pelvis is not None else tuple(mod.SPEC.get(
        'pelvis_default', (540 / 0.82, 1215 / 0.82 - 565)))
    arm_s, leg_s = limb_scales(mod)
    mouth = k0['m'] if u < 0.5 else k1['m']
    if mouth not in mod.SPEC['mouth_swaps']:
        mouth = {'U': 'O', 'E': 'smile'}.get(mouth, 'rest')
    angles = dict(lower_torso=pel[2], upper_torso=mx * g('tor'), neck=mx * g('head') * 0.4,
                  head=mx * g('head'),
                  back_hair=-mx * g('head') * 0.55 - 4 * math.sin(tt * 4.2 - 0.7),
                  front_hair=-mx * g('head') * 0.3 + 3.0 * math.sin(tt * math.pi * 4 - 0.6),
                  necklace=14 * math.sin(tt * math.pi * 2 - 1.1) + mx * g('tor') * 1.2,
                  shoe_L=g('sL') if not mirror else g('sR'),
                  shoe_R=g('sR') if not mirror else g('sL'))
    kw = dict(pelvis=(base[0] + pel[0] * leg_s, base[1] + pel[1] * leg_s + bounce),
              angles=angles,
              hand_L=(k0['hL'] if u < 0.5 else k1['hL']) if not mirror else (k0['hR'] if u < 0.5 else k1['hR']),
              hand_R=(k0['hR'] if u < 0.5 else k1['hR']) if not mirror else (k0['hL'] if u < 0.5 else k1['hL']),
              hand_ang_L=-20, hand_ang_R=20, mouth=mouth)
    if mod.SPEC.get('eye_swaps'):
        blink = any(abs(tt - bt) < 0.09 for bt in (1.25, 3.25, 4.75))
        if blink:
            kw['eye_L'] = kw['eye_R'] = 'closed'
        elif tt >= 5.0:
            kw['eye_R'] = 'wink'
        elif 2.4 < tt < 2.7:
            kw['eye_L'] = kw['eye_R'] = 'side'
    pose = mod.Pose(**kw)
    def pt(key, s):
        v = g(key)
        return (base[0] + mx * v[0] * s, base[1] + v[1] * s)
    pose.ankle_L = pt('aL' if not mirror else 'aR', leg_s)
    pose.ankle_R = pt('aR' if not mirror else 'aL', leg_s)
    # wrists follow pelvis sway (not bounce), as Velvet
    for side, key in (('L', 'wL' if not mirror else 'wR'), ('R', 'wR' if not mirror else 'wL')):
        v = g(key)
        setattr(pose, f'wrist_{side}',
                (base[0] + pel[0] * leg_s + mx * v[0] * arm_s, base[1] + v[1] * arm_s))
    return pose

# trio layout: (char, centre_x, trio_scale, phase, mirror)
LAYOUT = [('velvet', 465, 0.71, 0.5, False),
          ('sable', 1455, 0.77, 1.0, True),
          ('roxie', 960, 0.67, 0.0, False)]  # roxie centre, drawn last/front

def trio_pelvis(mod, centre_x, trio_scale):
    neutral_scale = mod.SPEC['scale']
    base = tuple(mod.SPEC.get('pelvis_default', (540 / 0.82, 1215 / 0.82 - 565)))
    pelvis_canvas_y = GROUND - (1207 - neutral_scale * base[1]) * (trio_scale / neutral_scale)
    return (centre_x / trio_scale, pelvis_canvas_y / trio_scale)

_RIGS = None; _BG = None; _SPOTS = None
def _init():
    global _RIGS, _BG, _SPOTS
    if _RIGS is None:
        velvet, roxie, sable = load_rigs()
        _RIGS = {'velvet': velvet, 'roxie': roxie, 'sable': sable}
        _BG = roxie.club_bg(CANVAS, ground_y=GROUND)
        _SPOTS = roxie._spots(CANVAS)
    return _RIGS

def render_trio(t):
    rigs = _init()
    chars = []
    for name, cx, scale, phase, mirror in LAYOUT:
        mod = rigs[name]
        saved = mod.SPEC['scale']; mod.SPEC['scale'] = scale
        if name == 'velvet':
            mod.SPOTS = _SPOTS
        pose = pose_at(mod, t, phase=phase, mirror=mirror,
                       pelvis=trio_pelvis(mod, cx, scale))
        chars.append(mod.render_character(pose, canvas=CANVAS) if name == 'velvet'
                     else mod.render_character(pose, canvas=CANVAS, spots=_SPOTS))
        mod.SPEC['scale'] = saved
    # contact shadow + rim from combined silhouette, then composite in order
    sil = np.max([c[..., 3] for c in chars], axis=0)
    sh = np.asarray(Image.fromarray(sil.astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(14))).astype(np.float64) / 255.0
    sh = np.roll(sh, 14, axis=0)
    out = _BG * (1 - 0.45 * sh[..., None])
    rim = np.roll(sh, -7, axis=1)
    out += rim[..., None] * np.array([52, 8, 44.])
    base = np.zeros((CANVAS[1], CANVAS[0], 4)); base[..., :3] = out; base[..., 3] = 255
    for c in chars:
        a = c[..., 3:4] / 255.0
        base[..., :3] = c[..., :3] + base[..., :3] * (1 - a)
    return rigs['roxie'].grade(base[..., :3], CANVAS)

def render_one(i):
    img = render_trio(i / 12.0)
    Image.fromarray(img).save(f'{ROOT}/frames/f{i:03d}.png')
    return i

if __name__ == '__main__':
    os.makedirs(f'{ROOT}/frames', exist_ok=True)
    import multiprocessing as mp
    with mp.Pool(4) as pool:
        print(pool.map(render_one, range(72)))
    idx = list(range(0, 72, 6))
    sheet = Image.new('RGB', (3 * 640, 4 * 360), (20, 8, 34))
    for j, i in enumerate(idx):
        im = Image.open(f'{ROOT}/frames/f{i:03d}.png'); im.thumbnail((640, 360))
        sheet.paste(im, ((j % 3) * 640, (j // 3) * 360))
    sheet.save(f'{ROOT}/dance-contact-sheet.png')
    print('contact sheet saved')
