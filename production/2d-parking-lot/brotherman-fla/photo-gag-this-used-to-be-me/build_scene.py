#!/usr/bin/env python3
"""BROTHERMAN 'this used to be me' photo gag scene.
Owner Dec19 19:07 CST: talking to Cape Jones, pulls out photo, zoom to
hand holding photo, zoom photo full screen, cut to him same position
no hair, everything else same = joke.
Bro = v7 rig (rig7.render), Jones = approved clean 2D rig (jones_common),
photo = brotherman-v3-no-bandana-full-hair.webp, final plate =
brotherman-v3-exact-bald-top.webp (same pose/background, bald top).
Voice = Kokoro am_onyx promo-processed (original 80s wrestler promo
performance, NOT a real-person clone claim), registry voice/voices.json.
1280x720, 24fps on twos."""
import os, sys, math, json, wave, contextlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.expanduser('~/workspace/cape-brotherman-gp-v7-dec19'))
sys.path.insert(0, os.path.expanduser('~/workspace/cape-pantera-round8/scene'))
import rig7
from jones_common import jones_fig, pose as jpose

LANE = os.path.expanduser('~/workspace/cape-brotherman-photo-gag-dec19')
W, H, FPS = 1280, 720, 24
PLATE = Image.open(os.path.expanduser(
    '~/workspace/cape-fight-v2-dec19/tekken2d/plate_reconstructed.png')).convert('RGB').resize((W, H))
PHOTO = Image.open(os.path.expanduser(
    '~/workspace/cape-brotherman-golden-dec19/brotherman/brotherman-v3-no-bandana-full-hair.webp')).convert('RGB')
BALD = Image.open(os.path.expanduser(
    '~/workspace/cape-brotherman-golden-dec19/brotherman/brotherman-v3-exact-bald-top.webp')).convert('RGB')

def dur(name):
    with contextlib.closing(wave.open(f'{LANE}/voice/{name}_brotherman.wav')) as w:
        return w.getnframes() / w.getframerate()
D1, D2, D3, D4 = dur('line1'), dur('line2'), dur('line3'), dur('line4')
# timeline (seconds)
T_TALK0 = 0.4; T_TALK1 = T_TALK0 + D1          # talking to Jones
T_PULL0 = T_TALK1 + 0.3; T_PULL1 = T_PULL0 + 0.9  # pulls photo out
T_LINE2 = T_PULL1 + 0.15                        # "This used to be me."
T_ZOOM0 = T_LINE2 + D2 + 0.2; T_ZOOM1 = T_ZOOM0 + 1.6  # zoom hand->photo
T_FULL0 = T_ZOOM1; T_LINE3 = T_FULL0 + 0.25     # photo full screen
T_CUT = T_LINE3 + D3 + 0.55                     # cut bald same position
T_LINE4 = T_CUT + 0.9; T_END = T_LINE4 + D4 + 1.1
print(f'durs {D1:.2f} {D2:.2f} {D3:.2f} {D4:.2f} end {T_END:.2f} cut {T_CUT:.2f}')

def envelope(name):
    with contextlib.closing(wave.open(f'{LANE}/voice/{name}_brotherman.wav')) as w:
        n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
        raw = np.frombuffer(w.readframes(n), dtype=np.int16).astype(float) / 32768
        if ch > 1: raw = raw[::ch]
    hop = sr // FPS
    return [float(np.sqrt(np.mean(raw[i*hop:(i+1)*hop]**2))) if len(raw[i*hop:(i+1)*hop]) else 0
            for i in range(int(np.ceil(len(raw)/hop)))]
ENV = {n: envelope(n) for n in ['line1', 'line2', 'line3', 'line4']}
def amp_at(t):
    for name, t0 in [('line1', T_TALK0), ('line2', T_LINE2), ('line3', T_LINE3), ('line4', T_LINE4)]:
        e = ENV[name]; i = int((t - t0) * FPS)
        if 0 <= i < len(e): return e[i]
    return 0.0
def viseme(t):
    a = amp_at(t)
    if a < 0.015: return 'rest'
    return 'A' if a > 0.07 else ('O' if a > 0.04 else 'E')

def smooth(a, b, t):
    x = min(max((t - a) / max(b - a, 1e-6), 0), 1); return x * x * (3 - 2 * x)

_bro_cache = {}
def bro_layer(pose):
    key = json.dumps(pose, sort_keys=True, default=str)
    if key not in _bro_cache:
        img, J = rig7.render(pose, W=960, H=1200, bg=(0, 0, 0, 0))
        _bro_cache[key] = (img, J)
    return _bro_cache[key]

_jones_cache = {}
def jones_layer(mouth, nod):
    key = (mouth, round(nod))
    if key not in _jones_cache:
        _jones_cache[key] = jones_fig(jpose(mouth=mouth, nod=nod, head_x=14), h=560)
    return _jones_cache[key]

def photo_card(wpx):
    hpx = round(wpx * PHOTO.height / PHOTO.width)
    card = Image.new('RGBA', (wpx + 16, hpx + 34), (245, 242, 235, 255))
    card.paste(PHOTO.resize((wpx, hpx), Image.LANCZOS), (8, 8))
    return card

BRO_H, BRO_CX, FEET = 640, 880, 672
JONES_CX = 330

def wide_frame(t):
    c = PLATE.copy().convert('RGBA')
    # Jones listening, slight nod, blink-ish mouth change at gag line
    nod = (3 if int(t*2)%2 else 0) if t < T_PULL0 else 6
    jf = jones_layer('halfsmile' if t < T_LINE2 else 'closed', nod)
    c.alpha_composite(jf, (JONES_CX - jf.width // 2, FEET - jf.height))
    # BROTHERMAN pose by beat
    tp = math.floor(t * 2) / 2  # pose on fours, cache-friendly
    pull = smooth(T_PULL0, T_PULL1, tp)
    talk_g = math.sin(tp * 5.2) if T_TALK0 <= tp < T_TALK1 else 0
    pose = {
        'lean': -3 + 1.5 * math.sin(tp * 1.8),
        'head_tilt': -6 + 2 * math.sin(tp * 2.1),  # toward Jones (screen left)
        'upper_R': 18 + 10 * talk_g + 34 * pull, 'fore_R': 34 + 14 * talk_g - 18 * pull,
        'hand_R': 'relaxed' if pull > 0.5 else 'open',
        'upper_L': -14 - 8 * talk_g, 'fore_L': -20,
        'hand_L': 'open',
        'viseme': viseme(t),
        'blink': 1.0 if (t % 3.4) < 0.12 else 0.0,
        'shrug_R': 8 + 6 * talk_g, 'shrug_L': 8 * pull,
    }
    pose = {k: (round(v) if isinstance(v, float) else v) for k, v in pose.items()}
    bro, J = bro_layer(pose)
    scale = BRO_H / 1200
    bro_s = bro.resize((round(960 * scale), BRO_H), Image.LANCZOS)
    bx, by = BRO_CX - bro_s.width // 2, FEET - BRO_H
    c.alpha_composite(bro_s, (bx, by))
    # photo card in raised left hand
    photo_center = None
    if pull > 0.05:
        wr = J['wr_R']; wx, wy = bx + wr[0] * scale, by + wr[1] * scale
        cw = int(70 + 60 * pull)
        card = photo_card(cw).rotate(-6, resample=Image.BICUBIC, expand=True)
        cxp, cyp = wx - 14 * pull, wy - card.height * 0.34
        c.alpha_composite(card, (round(cxp - card.width / 2), round(cyp - card.height / 2)))
        photo_center = (cxp, cyp)
    return c, photo_center

def fullscreen(img, zoom=1.0):
    # fit whole photo height (head/hair must read for the joke), blurred
    # cover fill behind; bald plate uses identical framing = same position
    bg_s = max(W / img.width, H / img.height)
    bg = img.resize((round(img.width * bg_s), round(img.height * bg_s)), Image.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2,
                  (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    s = (H / img.height) * zoom
    im = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    out = bg.convert('RGBA')
    out.alpha_composite(im.convert('RGBA'), ((W - im.width) // 2, (H - im.height) // 2))
    return out

def frame(t):
    if t >= T_CUT:
        z = 1.0 + 0.03 * smooth(T_CUT, T_END, t)
        return fullscreen(BALD, z).convert('RGB')
    if t >= T_FULL0:
        z = 1.0 + 0.04 * smooth(T_FULL0, T_CUT, t)
        return fullscreen(PHOTO, z).convert('RGB')
    c, pc = wide_frame(t)
    if t >= T_ZOOM0 and pc:
        z = 1.0 + 5.2 * smooth(T_ZOOM0, T_ZOOM1, t)  # into hand/photo
        cw, ch = W / z, H / z
        cx = min(max(pc[0], cw / 2), W - cw / 2); cy = min(max(pc[1], ch / 2), H - ch / 2)
        crop = c.crop((round(cx - cw/2), round(cy - ch/2), round(cx + cw/2), round(cy + ch/2)))
        return crop.resize((W, H), Image.LANCZOS).convert('RGB')
    # gentle push-in during talk/pull
    z = 1.0 + 0.06 * smooth(0, T_ZOOM0, t)
    cw, ch = W / z, H / z
    crop = c.crop((round((W-cw)/2), round((H-ch)/2), round((W+cw)/2), round((H+ch)/2)))
    return crop.resize((W, H), Image.LANCZOS).convert('RGB')

if __name__ == '__main__':
    os.makedirs(f'{LANE}/frames', exist_ok=True)
    n = int(T_END * FPS // 2)  # unique frames on twos, ffmpeg fps=12
    for f in range(n):
        t = (f * 2) / FPS
        frame(t).save(f'{LANE}/frames/f{f:04d}.png')
        if f % 12 == 0: print(f, '/', n, 'cached poses', len(_bro_cache), flush=True)
    # contact sheet beats
    beats = [1.2, T_PULL1 + 0.4, (T_ZOOM0 + T_ZOOM1) / 2, T_FULL0 + 0.8, T_CUT + 0.5, T_END - 0.6]
    sheet = Image.new('RGB', (1280, 720), (10, 10, 20))
    for i, bt in enumerate(beats):
        im = frame(bt).resize((426, 240), Image.LANCZOS)
        sheet.paste(im, ((i % 3) * 426, (i // 3) * 360))
        ImageDraw.Draw(sheet).text(((i % 3) * 426 + 10, (i // 3) * 360 + 248),
                                   f'{bt:.1f}s', fill=(255, 255, 120))
    sheet.save(f'{LANE}/proof-contact-sheet.jpg', quality=92)
    json.dump({'durs': [D1, D2, D3, D4], 't_talk': T_TALK0, 't_line2': T_LINE2,
               't_zoom': [T_ZOOM0, T_ZOOM1], 't_full': T_FULL0, 't_line3': T_LINE3,
               't_cut': T_CUT, 't_line4': T_LINE4, 't_end': T_END},
              open(f'{LANE}/timeline.json', 'w'), indent=1)
    print('frames', n, 'end', round(T_END, 2))
