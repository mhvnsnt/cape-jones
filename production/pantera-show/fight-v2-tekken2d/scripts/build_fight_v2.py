#!/usr/bin/env python3
"""Fight v2: Jones 2D (real Tekken 7 clips retargeted to clean 2D rig) vs
Pantera 3D (round8 cached renders, classic V6 warpfix, yaw -65 facing gate).
Purple lot plate. Contacts measured from alpha edges. No GitHub landing."""
import os, sys, json, math, hashlib, subprocess, glob
sys.path.insert(0, os.path.expanduser('~/workspace/cape-pantera-round8/scene'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from jones_common import jones_fig_a, pose as base_pose, track, smooth01
from retarget import clip_poses, load_pack

LANE = os.path.expanduser('~/workspace/cape-fight-v2-dec19/tekken2d')
W, H, FPS, FEET = 1280, 720, 24, 574
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

# ---------- source clips (exact ids; see registry) ----------
def pack_clip(pack, key):
    d = load_pack(pack); return d['clips'][key]
hit = load_pack('hit_clips.01.json')['clips']
CLIPS = {
    'stance_jin': load_pack('jin_stance.json'),
    'stance_asa': load_pack('asa_stance.json'),
    'taunt_jin393': pack_clip('jin_moves.rin.pack.json', 'rotsm_393'),
    'jab_jin302': pack_clip('jin_moves.rin.pack.json', 'rotsm_302'),
    'cross_ste358': pack_clip('ste_moves.pack.json', 'rotsm_358'),
    'body_pau321': pack_clip('pau_moves.tou.pack.json', 'rotsm_321'),
    'kick_law335': pack_clip('law_moves.pack.json', 'rotsm_335'),
    'block_common312': hit['common_312'],
    'recoil_common310': hit['common_310'],
    'recoil_common750': hit['common_750'],
}
POSES = {}
for name, clip in CLIPS.items():
    mouth = 'halfsmile' if name in ('taunt_jin393', 'stance_asa') else 'closed'
    if name.startswith('recoil'): mouth = 'O'
    POSES[name] = clip_poses(clip, mouth=mouth)
    print(name, len(POSES[name]), 'src frames', flush=True)

def sample(name, src_f):
    poses = POSES[name]
    f = min(max(src_f, 0.0), len(poses) - 1.001)
    i = int(f); t = f - i
    a, b = poses[i], poses[min(i + 1, len(poses) - 1)]
    out = {}
    for k in a:
        if isinstance(a[k], (int, float)):
            d = b[k] - a[k]
            if k not in ('travel_m', 'root_x', 'breath', 'head_x', 'nod', 'cape_sweep'):
                d = (d + 180) % 360 - 180
            out[k] = a[k] + d * t
        else:
            out[k] = a[k]
    return out

def blend(a, b, t):
    t = smooth01(t); out = dict(a)
    for k, v in b.items():
        if isinstance(v, (int, float)) and isinstance(a.get(k), (int, float)):
            d = v - a[k]
            if k not in ('travel_m', 'root_x', 'breath', 'head_x', 'nod', 'cape_sweep', 'wrist_R', 'wrist_L'):
                d = (d + 180) % 360 - 180
            out[k] = a[k] + d * t
        elif t > 0.5:
            out[k] = v
    return out

# ---------- choreography ----------
# (start_out, clip, src_start, src_per_out, mouth_override)
# Jones timeline; blends of 5 out-frames at each join handled in jones_pose()
JSEG = [
    (0,   'stance_jin',      0,  1.0),
    (16,  'taunt_jin393',    24, 0.25),   # arm-out hold segment f24-44, slow
    (60,  'stance_jin',      40, 1.0),
    (66,  'block_common312', 0,  1.25),
    (92,  'jab_jin302',      0,  1.25),
    (126, 'stance_jin',      0,  1.0),
    (149, 'recoil_common310', 0, 1.25),
    (180, 'stance_jin',      20, 1.0),
    (188, 'body_pau321',     0,  1.25),
    (216, 'kick_law335',     0,  1.25),
    (252, 'stance_jin',      60, 1.0),
    (258, 'recoil_common750', 0, 1.25),
    (276, 'cross_ste358',    0,  1.25),
    (310, 'stance_asa',      30, 0.8),
]
N = 360
CONTACTS = {71: 'Pantera medium kick -> Jones block (common_312)',
            100: 'Jones jab (jin rotsm_302 active src10) -> Pantera block',
            149: 'Pantera heavy kick -> Jones recoil (common_310)',
            204: 'Jones body punch (pau rotsm_321 active src20) -> Pantera block',
            225: 'Jones kick (law rotsm_335 active src11) -> Pantera block',
            258: 'Pantera light jab -> Jones recoil (common_750)',
            286: 'Jones cross (ste rotsm_358 active src12) -> Pantera block'}

def jones_pose(f):
    seg = JSEG[0]
    for s in JSEG:
        if f >= s[0]: seg = s
    start, name, src0, rate = seg
    p = sample(name, src0 + (f - start) * rate)
    # blend from previous segment's pose over first 5 frames
    idx = JSEG.index(seg)
    if idx > 0 and f - start < 5:
        ps, pn, psrc, prate = JSEG[idx - 1]
        prev = sample(pn, psrc + (f - ps) * prate)
        p = blend(prev, p, (f - start + 1) / 5)
    if name == 'taunt_jin393' and f >= 24:
        # beckon: wrist show-layer (23-bone source has no hand-direction
        # channel; arm/stance are the real clip, wrist curl is rig layer,
        # same class as finger curl on Pantera). Silent: mouth halfsmile.
        p['wrist_R'] = -38 + 30 * math.sin((f - 24) * 0.55)
        p['mouth'] = 'halfsmile'
    return p, name

def jones_cx(f, p):
    base = track([(0, 430), (60, 445), (71, 452), (84, 438), (92, 445),
                  (126, 470), (149, 465), (162, 398), (180, 415), (188, 425),
                  (216, 545), (225, 555), (252, 500), (258, 495), (270, 452), (276, 485), (286, 525), (300, 500),
                  (310, 470), (359, 455)], f)
    return base

def pantera_state(f):
    """(clip, t, pcx) from round8 cached classic renders."""
    if f < 62:
        return 'neutral', 0.2 + 0.8 * (f % 48) / 47, track([(0, 815), (61, 795)], f)
    if f < 92:  # medium kick, contact f71 t~0.39
        t = 1.04 * (f - 62) / 24
        return 't3_medium', min(t, 1.04), track([(62, 795), (71, 705), (78, 725), (91, 770)], f)
    if f < 126:  # block vs jab
        if f < 96: return 'neutral', 0.3, track([(92, 770), (95, 760)], f)
        t = 0.85 * (f - 96) / 20
        return 't3_block', min(t, 0.85), track([(96, 760), (100, 752), (110, 790), (125, 780)], f)
    if f < 180:  # heavy, contact f149
        if f < 140: return 'neutral', 0.35 + 0.4 * (f - 126) / 13, track([(126, 780), (139, 765)], f)
        t = 0.79 * (f - 140) / 18
        if f < 162: return 't3_heavy', min(t, 0.79), track([(140, 765), (149, 685), (158, 720), (161, 745)], f)
        return 'neutral', 0.3 + 0.5 * (f - 162) / 17, track([(162, 745), (179, 780)], f)
    if f < 252:  # block vs body punch + kick
        if f < 196: return 'neutral', 0.4, track([(180, 780), (195, 775)], f)
        t = 0.85 * ((f - 196) % 28) / 20
        return 't3_block', min(t, 0.85), track([(196, 775), (204, 770), (214, 815),
                                                (225, 808), (240, 835), (251, 820)], f)
    if f < 310:  # light jab contact f258, then block vs cross
        if f < 252: return 'neutral', 0.3, 820
        if f < 276:
            t = 1.0 * (f - 252) / 23
            return 't3_light', min(t, 1.0), track([(252, 820), (258, 675), (266, 730), (275, 775)], f)
        t = 0.85 * (f - 276) / 20
        return 't3_block', min(t, 0.85), track([(276, 775), (286, 750), (300, 805), (309, 815)], f)
    return 'win_a', 0.6 + 1.45 * (f - 310) / 49, 815

# ---------- rendering ----------
# Original plate_nojones.png was swept off disk; plate_reconstructed.png is
# the median of 86 round8 fight/swap frames (already purple-lot graded)
# with character ghosts clone-stamped out. See REPORT.md.
PLATE = Image.open(os.path.join(LANE, 'plate_reconstructed.png')).convert('RGB')

PAN_CACHE = os.path.expanduser('~/workspace/cape-pantera-round8/scene/cache/pantera')
_pan_files = {}
for path in glob.glob(PAN_CACHE + '/classic_*.png'):
    base = os.path.basename(path)[:-4]
    clip, t = base.rsplit('_', 2)[0][len('classic_'):], float(base.rsplit('_', 2)[1])
    _pan_files.setdefault(clip, []).append((t, path))
for clip in _pan_files: _pan_files[clip].sort()

def pantera_fig(clip, t):
    cand = _pan_files[clip]
    path = min(cand, key=lambda c: abs(c[0] - t))[1]
    return Image.open(path).convert('RGBA')

JCACHE = os.path.join(LANE, 'cache_jones'); os.makedirs(JCACHE, exist_ok=True)
def jones_layer(p):
    q = {k: (round(v, 1) if isinstance(v, float) else v)
         for k, v in sorted(p.items()) if k != 'travel_m'}
    key = hashlib.md5(json.dumps(q, sort_keys=True).encode()).hexdigest()[:16]
    path = os.path.join(JCACHE, key + '.png'); meta = path + '.json'
    if os.path.exists(path) and os.path.exists(meta):
        m = json.load(open(meta)); return Image.open(path).convert('RGBA'), m
    fig, ax, fy = jones_fig_a(p)
    a = np.asarray(fig)[..., 3] > 40
    # measured edges by band (relative to anchor x, feet y)
    def edge(y0, y1, side):
        band = a[y0:y1]
        xs = np.nonzero(band.any(axis=0))[0]
        if len(xs) == 0: return None
        return float((xs.max() if side == 'r' else xs.min()) - ax)
    h = fig.height
    m = {'ax': ax, 'fy': fy,
         'right_head': edge(0, int(h * 0.22), 'r'),
         'right_chest': edge(int(h * 0.22), int(h * 0.5), 'r'),
         'right_leg': edge(int(h * 0.5), h, 'r'),
         'right_all': edge(0, h, 'r')}
    fig.save(path); json.dump(m, open(meta, 'w'))
    return fig, m

def foot_ground_offset(p):
    """Screen-px shift so the lower Jones foot plants on FEET.
    Rig FK: hip (470/615,740)+0.3*root_x, thigh vec ~(15,248), shin vec
    ~(0,318) in figure canvas; Jones scale 400/1090. Clamped, so jump/kick
    frames keep the standing foot planted and the kicking foot free."""
    def foot_y(side):
        th = math.radians(p['thigh_' + side]); sh = math.radians(p['thigh_' + side] + p['shin_' + side])
        # segment direction: angle from straight down toward +x (screen)
        y = 740 + 248 * math.cos(th) + 318 * math.cos(sh)
        return y
    lowest = max(foot_y('L'), foot_y('R'))
    off = (1338 - lowest) * (400.0 / 1090.0)
    return float(np.clip(off, -18, 72))

def shadow(img, cx, w=320):
    sh = Image.new('RGBA', (w, 70), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([20, 12, w - 20, 58], fill=(22, 12, 44, 125))
    img.paste(sh.filter(ImageFilter.GaussianBlur(11)), (int(cx) - w // 2, FEET - 30), sh)

def composite(f):
    p, seg = jones_pose(f)
    pose = base_pose(); pose.update({k: v for k, v in p.items() if k != 'travel_m'})
    jcx = jones_cx(f, p)
    clip, t, pcx = pantera_state(f)
    img = PLATE.copy()
    jf, m = jones_layer(pose)
    flash = 0.28 if f in (149, 258) else (0.12 if f - 1 in (149, 258) else 0.0)
    if flash:
        sil = Image.new('RGBA', jf.size, (255, 250, 240, 255)); sil.putalpha(jf.split()[3])
        jf = Image.blend(jf, sil, flash)
    goff = foot_ground_offset(pose)
    shadow(img, jcx, 300)
    img.paste(jf, (round(jcx - m['ax']), round(FEET - m['fy'] + goff)), jf)
    pf = pantera_fig(clip, t)
    shadow(img, pcx, 360)
    img.paste(pf, (round(pcx - pf.width / 2), round(FEET - pf.height + 62)), pf)
    info = {'seg': seg, 'jcx': round(jcx, 1), 'pcx': round(pcx, 1),
            'pan_clip': clip, 'pan_t': round(t, 3), 'ground_off': round(goff, 1),
            'jones_right': {k: (round(v, 1) if v is not None else None)
                            for k, v in m.items() if k.startswith('right')}}
    if f in CONTACTS:
        a = np.asarray(pf)[..., 3] > 40
        xs = np.nonzero(a.any(axis=0))[0]
        info['contact'] = {'what': CONTACTS[f],
                           'pantera_left_x': round(pcx + float(xs.min() - 275), 1),
                           'jones_right_x': round(jcx + (m['right_all'] or 0), 1)}
        info['contact']['gap_px'] = round(info['contact']['pantera_left_x'] -
                                          info['contact']['jones_right_x'], 1)
    return img, info

def main():
    proof = '--proof' in sys.argv
    frames_dir = os.path.join(LANE, 'frames'); os.makedirs(frames_dir, exist_ok=True)
    picks = {}
    keyframes = [8, 30, 44, 56, 68, 71, 76, 88, 96, 100, 108, 120, 140, 149,
                 154, 168, 196, 204, 212, 222, 225, 236, 254, 258, 264, 282,
                 286, 296, 320, 348]
    checks = {'contacts': {}, 'segments': {}}
    todo = keyframes if proof else range(N)
    for f in todo:
        img, info = composite(f)
        checks['segments'][str(f)] = info
        if 'contact' in info: checks['contacts'][str(f)] = info['contact']
        if f in keyframes: picks[f] = (img.copy(), CONTACTS.get(f, info['seg']))
        if not proof:
            img.save(os.path.join(frames_dir, f'f{f:04d}.jpg'), quality=92)
        print(f, info['seg'], info['pan_clip'], info['pan_t'],
              info.get('contact', ''), flush=True)
    # contact sheet
    keys = sorted(picks); cols = 5; rows = (len(keys) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 320, rows * 216), (12, 8, 24))
    d = ImageDraw.Draw(sheet); font = ImageFont.truetype(FONT, 15)
    for j, pf in enumerate(keys):
        x, y = (j % cols) * 320, (j // cols) * 216
        im, lab = picks[pf]
        sheet.paste(im.resize((320, 180)), (x, y))
        d.text((x + 6, y + 186), f'f{pf} {lab}'[:44], font=font, fill=(235, 225, 255))
    sheet.save(os.path.join(LANE, 'fight-v2-contact-sheet.png'))
    # facing gate: same classic V6 GLB + yaw -65 + clips as round8, whose
    # facing_gate.py run is recorded in round8 checks.json (glbkit module
    # itself was swept off disk; values reused, not recomputed)
    r8 = json.load(open(os.path.expanduser(
        '~/workspace/cape-pantera-round8/scene/checks.json')))
    checks['facing'] = {k: v for k, v in r8['facing'].items() if k.startswith('fight')}
    checks['facing_source'] = 'round8 checks.json facing_gate run, same GLB/yaw/clips'
    json.dump(checks, open(os.path.join(LANE, 'checks.json'), 'w'), indent=1)
    print(json.dumps(checks['contacts'], indent=1))
    print(json.dumps(checks['facing'], indent=1))
    if not proof:
        mix = os.path.join(LANE, 'src/round8_mix.wav')  # existing Ep1 SFX mix, extracted from round8 mp4
        out = os.path.join(LANE, 'cape-jones-vs-pantera-fight-v2-tekken2d.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
                        '-i', os.path.join(frames_dir, 'f%04d.jpg'),
                        '-stream_loop', '-1', '-i', mix, '-t', str(N / FPS),
                        '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
        print('DONE', out)

if __name__ == '__main__':
    main()
