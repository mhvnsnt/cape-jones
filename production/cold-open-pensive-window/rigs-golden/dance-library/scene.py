#!/usr/bin/env python3
"""Dance cut scene: Cape Jones seated watching Velvet/Roxie/Sable perform
the APPROVED original V1/V2 party dance on golden rigs, upgraded club room.

Jones = approved clean 2D rig (Duet sliced pieces, jones_common), seated in
a foreground booth, rig unchanged (upgrade later per owner). Girls = golden
rigs, design heights Velvet 1.00 / Roxie 1.07 / Sable 0.94. Room: Chowder
unmoving-plaid curtains (screen-space pattern, fold shading + ink on top),
neon, wall panels, reflective stage, spot cones, booth + table. Post: bloom,
vignette, grain, purple club grade. 1920x1080, 24fps on twos, 8s = V2 length
(16 beats at 2 beats/sec, record-scratch freeze beat 14-15).
"""
import importlib.util, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
CANVAS = (1920, 1080); GROUND = 945
sys.path.insert(0, ROOT)
import dances

def load_mod(name, *paths):
    for p in paths:
        if os.path.exists(p):
            spec = importlib.util.spec_from_file_location(name, p)
            mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
            return mod
    raise FileNotFoundError(paths)

GOLD = os.path.expanduser('~/workspace/cape-dancers-golden-dec19')
VELV = os.path.expanduser('~/workspace/cape-velvet-golden-dec19')
RIGS = {}
def rigs():
    if not RIGS:
        RIGS['velvet'] = load_mod('velvet_rig', f'{VELV}/rig.py')
        RIGS['roxie'] = load_mod('roxie_rig', f'{GOLD}/roxie/rig.py')
        RIGS['sable'] = load_mod('sable_rig', f'{GOLD}/sable/rig.py')
    return RIGS

# design heights: Velvet 1.00, Roxie 1.07 tallest, Sable 0.94
# neutral bbox heights at spec scale: velvet 971, roxie 967, sable 940 (neck seated)
LAYOUT = [('velvet', 800, 745), ('roxie', 1210, 797), ('sable', 1615, 700)]
NEUTRAL_H = {'velvet': (971, 0.82), 'roxie': (967, 0.78), 'sable': (940, 0.92)}

def trio_pelvis(mod, name, cx, height):
    nh, ns = NEUTRAL_H[name]
    scale = height / nh * ns
    base = tuple(mod.SPEC.get('pelvis_default', (540 / 0.82, 1215 / 0.82 - 565)))
    pelvis_canvas_y = GROUND - (1207 - ns * base[1]) * (scale / ns)
    return scale, (cx / scale, pelvis_canvas_y / scale)

# ---------- upgraded club room ----------
def room(t):
    W, H = CANVAS
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    # back wall: deep purple vertical gradient + panel glow
    top = np.array([26, 8, 44.]); mid = np.array([58, 18, 86.]); bot = np.array([30, 10, 50.])
    u = (yy / H)[..., None]
    img = np.where(u < 0.62, top + (mid - top) * (u / 0.62), mid + (bot - mid) * ((u - 0.62) / 0.38))
    # wall panels with neon trim
    for i in range(6):
        x0 = 330 + i * 235
        panel = (xx > x0) & (xx < x0 + 195) & (yy > 90) & (yy < 700)
        img[panel] *= 1.18
        trim = (((np.abs(xx - x0) < 2) | (np.abs(xx - x0 - 195) < 2)) & (yy > 90) & (yy < 700)
                | ((np.abs(yy - 90) < 2) | (np.abs(yy - 700) < 2)) & (xx > x0) & (xx < x0 + 195))
        img[trim] += np.array([120, 30, 110.])
    # neon sign glow centre-back (ring + bar, no text)
    d = np.sqrt((xx - 1210) ** 2 + ((yy - 138) * 1.6) ** 2)
    ring = np.exp(-((d - 150) ** 2) / (2 * 7 ** 2))
    img += ring[..., None] * np.array([255, 60, 170.]) * (0.75 + 0.25 * math.sin(t * 6.28))
    bar = np.exp(-((yy - 138) ** 2) / (2 * 5 ** 2)) * (np.abs(xx - 1210) < 105)
    img += bar[..., None] * np.array([80, 200, 255.]) * 0.8
    # stage floor: reflective dark gloss below GROUND-40
    floor = yy > GROUND - 40
    img[floor] = img[floor] * 0.55 + np.array([38, 12, 58.]) * 0.45
    streak = np.exp(-((yy - (GROUND - 38)) ** 2) / (2 * 3 ** 2))
    img += streak[..., None] * np.array([255, 90, 190.]) * 0.9
    # floor reflection streaks under spots
    for cx in (800, 1210, 1615):
        refl = np.exp(-((xx - cx) ** 2) / (2 * 130 ** 2)) * np.clip((yy - GROUND + 40) / 160, 0, 1)
        img += refl[..., None] * np.array([70, 26, 80.])
    # spot cones (additive, sweeping gently)
    for i, (cx, col) in enumerate([(800, [255, 120, 200]), (1210, [150, 110, 255]),
                                    (1615, [255, 180, 90])]):
        sway = 40 * math.sin(t * 3.14 + i * 2.1)
        half = 60 + (yy / H) * 300
        cone = np.clip(1 - np.abs(xx - cx - sway * (yy / H)) / np.maximum(half, 1), 0, 1) ** 2
        cone *= np.clip(1 - yy / (GROUND + 60), 0, 1)
        img += cone[..., None] * np.array(col, float) * 0.16
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    # Chowder curtains: screen-space plaid pattern fixed to frame, curtain
    # silhouette + fold shading + ink edge on top (unmoving plaid stack)
    pat = np.zeros((H, W, 3))
    plaid = (((xx // 46) % 2) * 0.5 + ((yy // 46) % 2) * 0.5)
    pat[:] = np.array([96, 18, 78.]) + plaid[..., None] * np.array([70, 14, 46.])
    pat += ((np.sin(xx / 9.0) > 0.86)[..., None] * np.array([90, 40, 20.]))
    curtain = np.zeros((H, W), bool)
    for side in (0, 1):
        edge = 300 - 130 * np.sin(np.clip(yy / H, 0, 1) * math.pi) ** 1.5
        curtain |= (xx < edge) if side == 0 else (xx > W - edge + 60)
    fold = 0.72 + 0.28 * np.sin(xx / 26.0)
    img2 = np.asarray(im).astype(np.float64)
    img2[curtain] = pat[curtain] * fold[curtain][:, None]
    im = Image.fromarray(np.clip(img2, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    for side in (0, 1):  # curtain ink edge + valance + tieback glow
        pts = []
        for y in range(0, H, 24):
            e = 300 - 130 * math.sin(y / H * math.pi) ** 1.5
            pts.append((e if side == 0 else W - e + 60, y))
        d.line(pts, fill=(16, 4, 24, 255), width=7)
    d.rectangle([0, 0, W, 54], fill=(52, 10, 58, 255))
    for x in range(0, W, 64):
        d.ellipse([x - 26, 18, x + 38, 92], fill=(74, 16, 76, 255))
    d.line([(0, 88), (W, 88)], fill=(255, 90, 190, 160), width=3)
    # booth (foreground left) + table: Jones sits in it
    d.rounded_rectangle([-60, 640, 560, 1120], 70, fill=(64, 14, 52, 255))
    d.rounded_rectangle([-30, 665, 530, 1120], 60, fill=(92, 22, 72, 255))
    for x in range(60, 520, 92):  # booth tufting seams
        d.line([(x, 690), (x, 1080)], fill=(58, 12, 48, 255), width=6)
    d.ellipse([430, 905, 760, 985], fill=(28, 10, 40, 255))          # table top
    d.ellipse([430, 895, 760, 975], fill=(48, 20, 64, 255))
    d.line([(430, 935), (760, 935)], fill=(255, 120, 200, 140), width=3)
    d.rectangle([578, 960, 612, 1080], fill=(22, 8, 34, 255))        # table stem
    return im

_ROOM = None
def room_cached(t):
    global _ROOM
    if _ROOM is None:
        _ROOM = room(0.25)
    im = _ROOM.copy()
    d = ImageDraw.Draw(im, 'RGBA')  # sweeping spot cones, cheap overlay
    for i, cx in enumerate((800, 1210, 1615)):
        sway = 90 * math.sin(t * 3.14 + i * 2.1)
        d.polygon([(cx - 40, 60), (cx + 40, 60), (cx + sway + 300, GROUND),
                   (cx + sway - 300, GROUND)], fill=(255, 150, 220, 18))
    return im

# ---------- Jones seated (approved 2D rig, unchanged) ----------
_JONES = None
def jones_layer(t):
    global _JONES
    if _JONES is None:
        sys.path.insert(0, os.path.expanduser('~/workspace/cape-pantera-round8/scene'))
        import jones_common as jc
        _JONES = jc
    jc = _JONES
    bob = 3 * math.sin(t * 6.28)
    tap = 6 * abs(math.sin(t * 12.56))          # foot tap on the beat
    p = jc.pose(upper_R=12, fore_R=34, upper_L=-14, fore_L=38,   # relaxed, drink-side arm up
                thigh_L=64, shin_L=-58, thigh_R=58, shin_R=-52 + tap,  # seated
                head_x=16, nod=2 + 2 * math.sin(t * 6.28 + 0.8),
                mouth='halfsmile', cape_sweep=-0.06, cape_flare=0.05, breath=bob * 0.2)
    fig, ax, fy = jc.jones_fig_a(p)
    # scale seated Jones to foreground height ~640
    s = 640 / 400.0
    fig = fig.resize((round(fig.width * s), round(fig.height * s)), Image.LANCZOS)
    return fig, ax * s, fy * s

_JONES_CACHE = {}
def jones_cached(t):
    k = round(t * 12) % 12
    if k not in _JONES_CACHE:
        _JONES_CACHE[k] = jones_layer(k / 12.0)
    return _JONES_CACHE[k]
_SPOTS = None
def spots(canvas=CANVAS):
    global _SPOTS
    if _SPOTS is None or _SPOTS.shape != (canvas[1], canvas[0]):
        _SPOTS = rigs()['roxie']._spots(canvas)
    return _SPOTS
def render_frame(i):
    t = i / 12.0                      # on twos: 12 drawings/sec, 8s
    beat = t * 2.0                    # 2 beats/sec, as V1/V2
    im = room_cached(t)
    chars = []
    for name, cx, height in LAYOUT:
        mod = rigs()[name]
        scale, pelvis = trio_pelvis(mod, name, 410, height)  # crop canvas centre
        saved = mod.SPEC['scale']; mod.SPEC['scale'] = scale
        lib = dances.LIBRARY['original-party-dance']
        style, phase = lib['styles'][name], lib['phases'][name]
        if 14.0 <= beat < 15.0:       # record-scratch freeze, as V2
            p = dances.dance_pose(beat, phase=phase, style=style,
                                  freeze=dances.dance_pose(14.0, phase=phase, style=style))
        else:
            p = dances.dance_pose(beat, phase=phase, style=style)
        pose = dances.retarget(mod, p, pelvis)
        if name == 'sable':
            pose.eye_L = pose.eye_R = 'closed' if any(abs(beat - b) < 0.18 for b in (2.5, 6.5, 10.5)) else None
        crop = (820, CANVAS[1])
        if name == 'velvet':
            mod.SPOTS = spots(crop)
            c = mod.render_character(pose, canvas=crop)
        else:
            c = mod.render_character(pose, canvas=crop, spots=spots(crop))
        mod.SPEC['scale'] = saved
        full = np.zeros((CANVAS[1], CANVAS[0], 4))
        x0 = cx - 410
        w = min(820, CANVAS[0] - x0)
        full[:, x0:x0 + w] = c[:, :w]
        chars.append(full)
    base = np.asarray(im).astype(np.float64)
    # contact shadows
    sil = np.max([c[..., 3] for c in chars], axis=0)
    sh = np.asarray(Image.fromarray(sil.astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(12))).astype(np.float64) / 255.0
    base *= (1 - 0.4 * np.roll(sh, 12, axis=0)[..., None])
    for c in chars:
        a = c[..., 3:4] / 255.0
        base = c[..., :3] + base * (1 - a)
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    # Jones seated foreground left, booth front lip over his lap
    fig, ax, fy = _JONES_CACHE.setdefault(round(t * 12) % 12, jones_layer(t)) if False else jones_cached(t)
    im = im.convert('RGBA')
    im.alpha_composite(fig.convert('RGBA'), (round(300 - ax), round(1010 - fy)))
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([-60, 905, 560, 1120], 60, fill=(84, 20, 66, 255))
    for x in range(60, 520, 92):
        d.line([(x, 930), (x, 1080)], fill=(54, 12, 46, 255), width=6)
    d.line([(-60, 912), (560, 912)], fill=(255, 110, 195, 150), width=3)
    d.ellipse([420, 918, 720, 998], fill=(28, 10, 40, 255))
    d.ellipse([420, 908, 720, 988], fill=(52, 22, 68, 255))
    d.line([(420, 948), (720, 948)], fill=(255, 120, 200, 140), width=3)
    d.rectangle([553, 975, 587, 1080], fill=(22, 8, 34, 255))
    d.polygon([(590, 852), (630, 852), (617, 906), (603, 906)], fill=(255, 170, 60, 230))
    d.line([(610, 906), (610, 932)], fill=(220, 220, 255, 210), width=3)
    d.line([(593, 932), (627, 932)], fill=(220, 220, 255, 210), width=3)
    # post: bloom + vignette + grain + grade
    arr = np.asarray(im.convert('RGB')).astype(np.float64)
    small = Image.fromarray(arr.astype(np.uint8)).resize((960, 540))
    bloom = np.asarray(small.filter(ImageFilter.GaussianBlur(9)).resize(CANVAS)).astype(np.float64)
    arr = 255 - (255 - arr) * (255 - bloom * 0.35) / 255.0
    yy, xx = np.mgrid[0:CANVAS[1], 0:CANVAS[0]].astype(np.float64)
    vig = 1 - 0.42 * np.clip(((xx - 960) / 1150) ** 2 + ((yy - 540) / 720) ** 2, 0, 1)
    arr *= vig[..., None]
    rng = np.random.default_rng(i)
    arr += rng.normal(0, 3.2, arr.shape[:2])[..., None]
    arr = np.clip((arr - 128) * 1.06 + 128, 0, 255)
    arr[..., 0] *= 1.04; arr[..., 2] *= 1.07
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def render_one(i):
    render_frame(i).save(f'{ROOT}/frames/f{i:03d}.png')
    return i

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        render_frame(6).save(f'{ROOT}/test-frame.png'); print('test saved')
    else:
        os.makedirs(f'{ROOT}/frames', exist_ok=True)
        import multiprocessing as mp
        with mp.Pool(4) as pool:
            print(pool.map(render_one, range(96)))
        idx = list(range(0, 96, 8))
        sheet = Image.new('RGB', (3 * 640, 4 * 360), (20, 8, 34))
        for j, i in enumerate(idx):
            im = Image.open(f'{ROOT}/frames/f{i:03d}.png'); im.thumbnail((640, 360))
            sheet.paste(im, ((j % 3) * 640, (j // 3) * 360))
        sheet.save(f'{ROOT}/cutscene-contact-sheet.png')
        print('contact sheet saved')
