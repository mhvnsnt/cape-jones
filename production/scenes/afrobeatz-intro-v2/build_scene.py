#!/usr/bin/env python3
"""Cape Jones scene remake Dec20: BROTHERMAN introduces AfroBeatz.
BROTHERMAN v14 rig (rig14.render) + AfroBeatz rig v4 (rig4.render, chain ON
whole scene). Purple lot plate. Title card name only. No em dash, ... pauses.
Subtitles = exact lines. BROTHERMAN locked approved funny voice lines reused
exact. AfroBeatz voice = owner vocal, deep official candidate mix snippet
(Took All My Hoes v4), not an AI voice. 1280x720, 24fps on twos.
Status NOT APPROVED pending owner verdict."""
import os, sys, math, json, wave, contextlib, types
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.expanduser('~/workspace/cape-brotherman-gp-v14-dec19'))
import rig14
# AfroBeatz v4 latest code, rendered on transparent bg for compositing:
# exec rig4 source with only bg/shadow alpha changed, pieces/landmarks exact.
_rig4_path = os.path.expanduser('~/workspace/cape-afrobeatz-rig-v4-dec20/rig4.py')
_src = open(_rig4_path).read()
_src = _src.replace("c=Image.new('RGBA',(CW,CH),(22,18,42,255))",
                    "c=Image.new('RGBA',(CW,CH),(0,0,0,0))")
_src = _src.replace("fill=(12,10,26,255)", "fill=(0,0,0,0)")
rig4 = types.ModuleType('rig4_alpha'); rig4.__file__ = _rig4_path
exec(compile(_src.split("if __name__")[0], _rig4_path, 'exec'), rig4.__dict__)

LANE = os.path.expanduser('~/workspace/cape-scene-afrobeatz-intro-v2-dec20')
W, H, FPS = 1280, 720, 24
PLATE = Image.open(os.path.expanduser(
    '~/workspace/cape-fight-v2-dec19/tekken2d/plate_reconstructed.png')).convert('RGB').resize((W, H))
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
LINES = {
 'line1': "Brother... I brought somebody with me tonight.",
 'line2': "Straight outta the beats... AfroBeatz!",
 'line3': "Ha ha ha... brother... he really took 'em all!",
}
def dur(name):
    with contextlib.closing(wave.open(f'{LANE}/voice/{name}_brotherman.wav')) as w:
        return w.getnframes() / w.getframerate()
D1, D2, D3 = dur('line1'), dur('line2'), dur('line3')
T_TITLE = 0.9
T_L1 = T_TITLE + 0.25; T_L1E = T_L1 + D1
T_L2 = T_L1E + 0.35;   T_L2E = T_L2 + D2
T_SONG = T_L2E + 0.25; SONG_LEN = 4.2; T_SONGE = T_SONG + SONG_LEN
T_L3 = T_SONGE + 0.3;  T_L3E = T_L3 + D3
T_END = T_L3E + 0.7
print(f'durs {D1:.2f} {D2:.2f} {D3:.2f} song {T_SONG:.2f}-{T_SONGE:.2f} end {T_END:.2f}', flush=True)

def envelope(name):
    with contextlib.closing(wave.open(f'{LANE}/voice/{name}_brotherman.wav')) as w:
        n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
        raw = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float) / 32768
        if ch > 1: raw = raw[::ch]
    hop = sr // FPS
    return [float(np.sqrt(np.mean(raw[i*hop:(i+1)*hop]**2))) if len(raw[i*hop:(i+1)*hop]) else 0
            for i in range(int(np.ceil(len(raw)/hop)))]
ENV = {n: envelope(n) for n in LINES}
def amp_at(t):
    for name, t0 in [('line1', T_L1), ('line2', T_L2), ('line3', T_L3)]:
        e = ENV[name]; i = int((t - t0) * FPS)
        if 0 <= i < len(e): return e[i]
    return 0.0
def viseme(t):
    a = amp_at(t)
    if a < 0.015: return 'rest'
    return 'A' if a > 0.03 else 'rest'
def smooth(a, b, t):
    x = min(max((t - a) / max(b - a, 1e-6), 0), 1); return x * x * (3 - 2 * x)

_bro = {}
def bro_layer(pose):
    key = json.dumps(pose, sort_keys=True, default=str)
    if key not in _bro:
        img, J = rig14.render(pose, W=768, H=960, bg=(0, 0, 0, 0))
        _bro[key] = img.resize((512, 640), Image.LANCZOS)
    return _bro[key]
_afro = {}
def afro_layer(kw):
    key = json.dumps(kw, sort_keys=True, default=str)
    if key not in _afro:
        img = rig4.render(**kw)  # 1240x1660 transparent
        _afro[key] = img.resize((493, 660), Image.LANCZOS)
    return _afro[key]

FEET = 676
def subtitle(c, t):
    txt = None
    if T_L1 <= t < T_L1E: txt = LINES['line1']
    elif T_L2 <= t < T_L2E: txt = LINES['line2']
    elif T_L3 <= t < T_L3E: txt = LINES['line3']
    if not txt: return
    f = ImageFont.truetype(FONT, 34); d = ImageDraw.Draw(c)
    bb = d.textbbox((0, 0), txt, font=f); tw, th = bb[2]-bb[0], bb[3]-bb[1]
    x, y = (W-tw)//2, H-58
    d.rounded_rectangle([x-16, y-8, x+tw+16, y+th+14], 10, fill=(10, 6, 24, 205))
    d.text((x, y), txt, font=f, fill=(255, 255, 255, 255))

def frame(t):
    if t < T_TITLE:
        c = Image.new('RGBA', (W, H), (38, 18, 74, 255))
        d = ImageDraw.Draw(c)
        f = ImageFont.truetype(FONT, 110)
        txt = 'Cape Jones'; bb = d.textbbox((0, 0), txt, font=f)
        d.text(((W-(bb[2]-bb[0]))//2, (H-(bb[3]-bb[1]))//2 - 10), txt, font=f, fill=(255, 214, 64, 255))
        return c.convert('RGB')
    c = PLATE.copy().convert('RGBA')
    tp = math.floor(t * 4) / 4
    beat = math.sin(tp * 2 * math.pi * 2.0)
    # AfroBeatz v4: enters from right during line2, chain ON always
    enter = smooth(T_L2 - 0.2, T_SONG, t)
    afro_cx = 1450 - (1450 - 905) * enter
    if t < T_SONG:
        s = 1 if int(tp*4) % 2 else -1
        kw = dict(rig4.POSES['walk'])
        kw.update(chain=True, sh_r=12*s, el_r=8*s, sh_l=-12*s, el_l=-8*s,
                  mouth='mouth_grin', eyes='eyes_wide', head_tilt=-3,
                  bob=-8 if beat>0 else -4)
    elif t < T_SONGE:
        cyc = int((t - T_SONG) * 2) % 3
        kw = dict(rig4.POSES[['rap_point', 'rap_open', 'grab_mic'][cyc]])
        kw.update(chain=True, head_tilt=kw.get('head_tilt', 0) - 3 + (2 if beat>0 else -2),
                  bob=-14 if beat>0 else -8, chain_swing=4 if beat>0 else -4, tail_sway=3 if beat>0 else -3,
                  mouth=['mouth_shout', 'mouth_o', 'mouth_grin'][cyc])
    else:
        kw = dict(rig4.POSES['laugh'])
        kw.update(chain=True, head_tilt=-4, bob=-11 if beat>0 else -6)
    if enter > 0.02:
        kw = {k: (round(v, 1) if isinstance(v, float) else v) for k, v in kw.items()}
        im = afro_layer(kw)
        c.alpha_composite(im, (round(afro_cx - im.width//2), FEET - im.height + 44))
    # BROTHERMAN v14 left, facing AfroBeatz
    talking = (T_L1 <= t < T_L1E) or (T_L2 <= t < T_L2E) or (T_L3 <= t < T_L3E)
    g = [0,1,0,-1][int(tp*2)%4] if talking else 0
    if T_L2 <= t < T_SONG + 0.4:
        pose_b = {'lean': 4, 'head_tilt': 8, 'upper_R': 55, 'fore_R': 115,
                  'hand_R': 'fist', 'upper_L': -52, 'fore_L': -18, 'hand_L': 'point',
                  'viseme': viseme(t), 'blink': 0.0,
                  'shrug_R': 10, 'shrug_L': 6}
    elif T_SONG + 0.4 <= t < T_SONGE:
        pose_b = {'lean': 3 + 2*(1 if beat>0 else -1), 'head': 'laugh', 'head_tilt': 7,
                  'upper_R': 20 + 10*(1 if beat>0 else -1), 'fore_R': 62, 'hand_R': 'open',
                  'upper_L': -20 - 10*(1 if beat>0 else -1), 'fore_L': -62, 'hand_L': 'open',
                  'root': (0, -6 if beat>0 else 0)}
    elif t >= T_SONGE:
        pose_b = {'lean': 4, 'head_tilt': 8, 'upper_R': 18 + 8*g, 'fore_R': 48,
                  'hand_R': 'open', 'upper_L': -18 - 8*g, 'fore_L': -48, 'hand_L': 'open',
                  'viseme': viseme(t), 'blink': 0.0,
                  'shrug_R': 8, 'shrug_L': 8}
    else:
        pose_b = {'lean': 3 + g, 'head_tilt': 7 + g,
                  'upper_R': 20 + 10*g, 'fore_R': 36 + 14*g, 'hand_R': 'open',
                  'upper_L': -16 - 8*g, 'fore_L': -22, 'hand_L': 'open',
                  'viseme': viseme(t), 'blink': 0.0,
                  'shrug_R': 8 + 6*g, 'shrug_L': 6}
    pose_b = {k: (round(v) if isinstance(v, float) else v) for k, v in pose_b.items()}
    im = bro_layer(pose_b)
    c.alpha_composite(im, (380 - im.width//2, FEET - im.height))
    subtitle(c, t)
    return c.convert('RGB')

if __name__ == '__main__':
    os.makedirs(f'{LANE}/frames', exist_ok=True)
    n = int(T_END * FPS // 2)
    for f in range(n):
        frame((f * 2) / FPS).save(f'{LANE}/frames/f{f:04d}.png')
        if f % 24 == 0: print(f, '/', n, 'bro', len(_bro), 'afro', len(_afro), flush=True)
    beats = [0.5, T_L1 + 1.0, T_L2 + 1.2, T_SONG + 1.2, T_SONG + 3.4, T_L3 + 0.8]
    sheet = Image.new('RGB', (1280, 720), (10, 10, 20))
    for i, bt in enumerate(beats):
        im = frame(bt).resize((426, 240), Image.LANCZOS)
        sheet.paste(im, ((i % 3) * 426, (i // 3) * 360))
        ImageDraw.Draw(sheet).text(((i % 3) * 426 + 10, (i // 3) * 360 + 248),
                                   f'{bt:.1f}s', fill=(255, 255, 120))
    sheet.save(f'{LANE}/proof-contact-sheet.jpg', quality=92)
    json.dump({'durs': [D1, D2, D3], 't_title': T_TITLE, 't_line1': T_L1, 't_line2': T_L2,
               't_song': [T_SONG, T_SONGE], 't_line3': T_L3, 't_end': T_END, 'lines': LINES,
               'chain': 'ON whole scene', 'title_card': 'Cape Jones (name only)',
               'rigs': 'BROTHERMAN v14 + AfroBeatz v4',
               'voices': 'BROTHERMAN locked approved funny voice; AfroBeatz owner vocal deep official candidate mix v4 snippet'},
              open(f'{LANE}/timeline.json', 'w'), indent=1)
    print('frames', n, 'end', round(T_END, 2))
