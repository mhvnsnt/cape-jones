#!/usr/bin/env python3
"""Cape Jones NEW scene Dec20: Jerome meets AfroBeatz, BROTHERMAN introduces.
Jerome v3 no-crop (wrists standard), BROTHERMAN v15 (no v16 landed), AfroBeatz v7.
BROTHERMAN v15 wrist-centered rig + AfroBeatz rig v7 wrist-flush (Jerome standard) (rig4.render, chain ON
whole scene). Purple lot plate. Title card name only. No em dash, ... pauses.
Subtitles = exact lines. BROTHERMAN locked approved funny voice lines reused
exact. AfroBeatz voice = owner vocal, draft owner vocal mix v3 snippet
(Took All My Hoes v3, Pop Smoke/RZA zones rejected never used), not an AI voice. 1280x720, 24fps on twos.
Status NOT APPROVED pending owner verdict."""
import os, sys, math, json, wave, contextlib, types
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.expanduser('~/workspace/cape-brotherman-gp-v15-dec20'))
import rig15 as rig14
# AfroBeatz v4 latest code, rendered on transparent bg for compositing:
# exec rig4 source with only bg/shadow alpha changed, pieces/landmarks exact.
_rig4_path = os.path.expanduser('~/workspace/cape-afrobeatz-rig-v7-dec20/rig7.py')
_src = open(_rig4_path).read()
_src = _src.replace("c=Image.new('RGBA',(CW,CH),(22,18,42,255))",
                    "c=Image.new('RGBA',(CW,CH),(0,0,0,0))")
_src = _src.replace("fill=(12,10,26,255)", "fill=(0,0,0,0)")
# NO CROP WINDOW (owner Dec20 00:47/00:48, banned from start): AfroBeatz
# rendered on oversized full-canvas alpha, expansion dx=1080 dy=570, so no
# movement ever touches a character box edge. Only the scene frame bounds.
_src = _src.replace("S=1.5; CW,CH=1240,1660; OX,OY=380,10",
                    "S=1.5; CW,CH=2600,2000; OX,OY=1060,460")
rig4 = types.ModuleType('rig4_alpha'); rig4.__file__ = _rig4_path
exec(compile(_src.split("if __name__")[0], _rig4_path, 'exec'), rig4.__dict__)

LANE = os.path.expanduser('~/workspace/cape-scene-jerome-meets-afrobeatz-dec20')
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

# NO CROP WINDOW GATE: every character layer border alpha must be 0.
# A nonzero border = movement clipped by a box = FAIL, never shown.
GATE = []
def border_alpha(img):
    a = np.array(img.getchannel('A'))
    return int(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()))
def gate_layer(name, img):
    b = border_alpha(img)
    GATE.append({'layer': name, 'size': list(img.size), 'border_alpha': b,
                 'bbox': list(img.getchannel('A').getbbox() or ())})
    assert b == 0, f'NO-CROP GATE FAIL {name} border_alpha={b}'
    return img
_bro = {}
BRO_SCALE = 0.48; BRO_CX = 1200 * BRO_SCALE; BRO_FEET = 1176 * BRO_SCALE
def bro_layer(pose):
    key = json.dumps(pose, sort_keys=True, default=str)
    if key not in _bro:
        # Oversized full-canvas alpha (was 768x960 crop window clipping
        # hands/boots, owner Dec20 00:47). Character bbox y54..1176.
        img, J = rig14.render(pose, W=2400, H=1600, bg=(0, 0, 0, 0))
        arr = np.array(img); arr[1260:, :, 3] = 0  # ground-shadow artifact below boots only
        img = gate_layer('brotherman', Image.fromarray(arr))
        bb=img.getchannel('A').getbbox(); img=img.crop(bb)
        _bro[key] = (img.resize((round(img.width*BRO_SCALE), round(img.height*BRO_SCALE)), Image.LANCZOS), bb[0]*BRO_SCALE, bb[1]*BRO_SCALE)
    return _bro[key]
_afro = {}
AFRO_SCALE = 493/1240*0.92
def afro_layer(kw):
    key = json.dumps(kw, sort_keys=True, default=str)
    if key not in _afro:
        img = gate_layer('afrobeatz', rig4.render(**kw))  # full-canvas transparent
        a=np.array(img).astype(int); gold=int((((a[:,:,0]>150)&(a[:,:,1]>100)&(a[:,:,2]<110)&(a[:,:,3]>200)).sum()))
        GATE[-1]['chain_gold_px']=gold; assert gold>800, f'CHAIN GATE FAIL gold={gold} kw={kw}'
        bb=img.getchannel('A').getbbox(); img=img.crop(bb)
        _afro[key] = (img.resize((round(img.width*AFRO_SCALE), round(img.height*AFRO_SCALE)), Image.LANCZOS), bb[0]*AFRO_SCALE, bb[1]*AFRO_SCALE)
    return _afro[key]
sys.path.insert(0, os.path.expanduser('~/workspace/cape-jerome-rig-v3-dec20'))
import render_nocrop as jerome_rig
_jer={}
JER_SCALE=0.464; JER_CX=1217*JER_SCALE; JER_FEET=1585*JER_SCALE
def jer_layer(pose):
    key=json.dumps(pose,sort_keys=True,default=str)
    if key not in _jer:
        img=gate_layer('jerome', jerome_rig.layer(pose))  # 2400x2000 full-canvas alpha
        bb=img.getchannel('A').getbbox(); img=img.crop(bb)
        _jer[key]=(img.resize((round(img.width*JER_SCALE),round(img.height*JER_SCALE)),Image.LANCZOS),bb[0]*JER_SCALE,bb[1]*JER_SCALE)
    return _jer[key]
def composite_full(scene, layer, x, y):
    """Alpha-over onto scene; intersection only with the SCENE frame.
    No character crop/clip window anywhere (owner law)."""
    x, y = round(x), round(y)
    sx0, sy0 = max(0, x), max(0, y)
    sx1, sy1 = min(scene.width, x+layer.width), min(scene.height, y+layer.height)
    if sx1 <= sx0 or sy1 <= sy0: return scene
    sub = layer.crop((sx0-x, sy0-y, sx1-x, sy1-y))
    scene.alpha_composite(sub, (sx0, sy0))
    return scene

FEET = 652
def subtitle(c, t):
    txt = None
    if T_L1 <= t < T_L1E: txt = LINES['line1']
    elif T_L2 <= t < T_L2E: txt = LINES['line2']
    elif T_L3 <= t < T_L3E: txt = LINES['line3']
    if not txt:
        # Jerome reaction text only (owner voice pending, none invented)
        if T_L2E <= t < T_SONG: txt='Jerome: ...'
        elif T_L3E <= t < T_END: txt='Jerome: ha ha!'
        else: return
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
    tp = math.floor(t * 2) / 2  # on fours holds, pose cache
    beat = math.sin(tp * 2 * math.pi * 2.0)
    # AfroBeatz v4: enters from right during line2, chain ON always
    enter = round(smooth(T_L2 - 0.2, T_SONG, t)*10)/10
    afro_cx = 1480 - (1480 - 1010) * enter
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
        im,ox,oy = afro_layer(kw)
        composite_full(c, im, afro_cx - 226 - 680*AFRO_SCALE + ox, 60 - 450*AFRO_SCALE + oy)
    # Jerome v3 center: silent cool pose, react/laugh only, NO invented voice
    if t < T_L2:
        jp={'head_tilt':3,'arm_r':14,'fore_r':18,'hand_r':6,'arm_l':10,'fore_l':14,'bob':-4 if beat>0 else 0}
    elif t < T_SONG:
        jp={'mouth':'grill','head_tilt':3,'arm_r':50,'fore_r':26,'hand_r':10,'arm_l':14,'fore_l':18,'bob':-5 if beat>0 else -2}
    elif t < T_SONGE:
        jp={'mouth':'laugh','head_tilt':-7,'arm_r':30,'fore_r':20,'arm_l':30,'fore_l':20,'bob':-12 if beat>0 else -5}
    else:
        jp={'mouth':'laugh','head_tilt':-7,'arm_r':34,'fore_r':22,'arm_l':34,'fore_l':22,'bob':-12 if beat>0 else -6}
    im,ox,oy = jer_layer(jp)
    composite_full(c, im, 640 - JER_CX + ox, FEET - JER_FEET + oy)
    # BROTHERMAN v15 left, facing Jerome/AfroBeatz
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
    im,ox,oy = bro_layer(pose_b)
    composite_full(c, im, 245 - BRO_CX + ox, FEET - BRO_FEET + oy)
    subtitle(c, t)
    return c.convert('RGB')

if __name__ == '__main__':
    os.makedirs(f'{LANE}/frames', exist_ok=True)
    n = int(T_END * FPS // 2)
    for f in range(n):
        p=f'{LANE}/frames/f{f:04d}.png'
        if not os.path.exists(p): frame((f * 2) / FPS).save(p)
        if f % 24 == 0: print(f, '/', n, 'bro', len(_bro), 'afro', len(_afro), flush=True)
    beats = [0.5, T_L1 + 1.0, T_L2 + 1.6, T_SONG + 1.2, T_SONG + 3.4, T_L3 + 0.8]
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
               'rigs': 'Jerome v3 no-crop wrist standard + BROTHERMAN v15 (no v16 landed) + AfroBeatz v7 face v5 exact chain+blade every frame',
               'no_crop_window': 'full-canvas alpha layers, border alpha 0 gate, scene frame only bounds',
               'voices': 'BROTHERMAN locked funny voice Kokoro am_onyx 0.92 exact approved lines reused; AfroBeatz draft owner vocal mix v3 snippet, Pop Smoke/RZA zones rejected; Jerome NO invented voice, react/laugh text + silent cool pose, owner voice pending'},
              open(f'{LANE}/timeline.json', 'w'), indent=1)
    json.dump({'gate':'no crop/clip window, full-canvas alpha, border alpha 0','layers':GATE,'pass':all(g['border_alpha']==0 for g in GATE)}, open(f'{LANE}/gate-nocrop.json','w'), indent=1)
    print('frames', n, 'end', round(T_END, 2), 'gate layers', len(GATE), 'border max', max(g['border_alpha'] for g in GATE))
