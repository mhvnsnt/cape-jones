#!/usr/bin/env python3
"""Wardrobe proof: contact sheet (all cuts) + trope scene.
Scene architecture: girls rendered clean (no pattern) as key poses,
composited into final 1280x720 frame, THEN identity Chowder print applied
in final-frame coordinates masked to outfit fill. Pattern fixed to screen,
bodies dance/bob through it. Outfit changes only on cuts between beats."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1280, 720, 12
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(s): return ImageFont.truetype(FONT, s)

# ---------- trope state machine (written, never random) ----------
# beat: (seconds, {girl:(cut,colorway)}, subtitle, title, change_note)
BEATS = [
 (2.4, {'sable': ('spy-catsuit', 'matching'), 'velvet': ('spy-catsuit', 'matching'),
        'roxie': ('spy-catsuit', 'matching')},
  'VELVET: Matching catsuits. Nobody can tell us apart.', 'THE WARDROBE TROPE', 'all matching spy'),
 (2.4, {'sable': ('spy-catsuit', 'matching'), 'velvet': ('detective-trench', 'own'),
        'roxie': ('spy-catsuit', 'matching')},
  'ROXIE: ...when did you change?', None, 'one changed off camera: Velvet trench'),
 (2.4, {'sable': ('disco-dress', 'own'), 'velvet': ('detective-trench', 'own'),
        'roxie': ('disco-dress', 'own')},
  'SABLE: We changed during the commercial!', None, 'two changed off camera: Roxie+Sable disco'),
 (2.4, {'sable': ('evening-gown', 'matching'), 'velvet': ('evening-gown', 'matching'),
        'roxie': ('evening-gown', 'matching')},
  'VELVET: Similar colourway. Very classy. Very spy.', None, 'all matching gowns similar colourway'),
 (2.4, {'sable': ('varsity-cheer', 'own'), 'velvet': ('varsity-cheer', 'own'),
        'roxie': ('varsity-cheer', 'own')},
  'SABLE: Case closed! Dance break!', None, 'all cheer, own colours, dance'),
]
ORDER = ('sable', 'velvet', 'roxie')  # left, center, right
CX = {'sable': 250, 'velvet': 640, 'roxie': 1030}

def pose_kwargs(girl, beat, key):
    """Dance/talk key poses, deterministic."""
    ph = key * 1.05 + {'sable': 0.0, 'velvet': 2.1, 'roxie': 4.2}[girl]
    s = math.sin(ph); c = math.cos(ph)
    dance = beat == 4
    amp = 55 if dance else 26
    return dict(angles=dict(
        upper_arm_L=amp * s, upper_arm_R=-amp * s,
        forearm_L=30 * c - 10, forearm_R=-30 * c + 10,
        upper_torso=5 * s, lower_torso=-4 * s, head=4 * c,
        thigh_L=6 * s if dance else 2 * s, thigh_R=-6 * s if dance else -2 * s),
        hand_L='open' if dance else 'relaxed', hand_R='point' if beat in (0, 3) and girl == 'velvet' else 'relaxed',
        mouth='smile' if girl == 'roxie' else ('A' if key % 2 == 0 else 'rest'))

def render_job(job):
    girl, cut, colorway, beat, key, out = job
    sys.path.insert(0, ROOT)
    import wardrobe as wd
    mod = wd.RIGS[girl]; scale = mod.SPEC['scale']
    default = mod.Pose().pelvis
    pelvis = (default[0] + (380 - 540) / scale, default[1] + (1090 - 1207) / scale)
    kw = pose_kwargs(girl, beat, key) if beat is not None else {}
    pose = mod.Pose(pelvis=pelvis, **kw)
    img, omask, _ = wd.render_girl(girl, pose, cut, colorway, canvas=(760, 1220),
                                   pattern=False, return_mask=True)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out)
    Image.fromarray((omask * 255).astype(np.uint8)).save(out.replace('.png', '-mask.png'))
    return out

def build_keys():
    os.makedirs(f'{ROOT}/proof/keys', exist_ok=True)
    jobs = []
    for bi, (dur, state, sub, title, note) in enumerate(BEATS):
        for girl in ORDER:
            cut, cw = state[girl]
            for key in range(6):
                out = f'{ROOT}/proof/keys/b{bi}-{girl}-k{key}.png'
                if not os.path.exists(out):
                    jobs.append((girl, cut, cw, bi, key, out))
    # contact sheet neutral poses, all cuts + cold-open, own colourway
    for girl in ('velvet', 'roxie', 'sable'):
        for cut in ('cold-open', 'spy-catsuit', 'detective-trench', 'disco-dress',
                    'evening-gown', 'varsity-cheer'):
            out = f'{ROOT}/proof/keys/contact-{girl}-{cut}.png'
            if not os.path.exists(out):
                jobs.append((girl, cut, 'own', None, 0, out))
    print('render jobs', len(jobs), flush=True)
    if jobs:
        from multiprocessing import Pool
        with Pool(4) as p:
            for done in p.imap_unordered(render_job, jobs):
                print('done', os.path.basename(done), flush=True)

_SPR={}
def load_sprite(path, h=600):
    if (path,h) in _SPR: return _SPR[(path,h)]
    r=_load_sprite(path,h); _SPR[(path,h)]=r; return r
def _load_sprite(path, h=600):
    im = Image.open(path).convert('RGBA')
    mask = Image.open(path.replace('.png', '-mask.png')).convert('L')
    w = int(im.width * h / im.height)
    # premultiply before resize to avoid fringe
    arr = np.asarray(im).astype(float); arr[..., :3] *= arr[..., 3:4] / 255.0
    small = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    sarr = np.asarray(small).astype(float)
    a = np.maximum(sarr[..., 3:4] / 255.0, 0.001)
    sarr[..., :3] = np.clip(sarr[..., :3] / a, 0, 255)
    spr = Image.fromarray(sarr.astype(np.uint8))
    m = mask.resize((w, h), Image.LANCZOS)
    return spr, np.asarray(m) > 200  # shrink-only: mask never bleeds over body/ink

_SPOTS={}
def _spots_cache(mod, canvas):
    # identity print at final-frame scale: cheetah/leopard spot clusters,
    # thin wavy tiger stripes (cold-open look), seed 19, screen-fixed.
    k=(mod.SPEC['chowder_outfit']['pattern'], canvas)
    if k in _SPOTS: return _SPOTS[k]
    kind, (w, h) = k
    if kind == 'tiger':
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        phase = yy + 8 * np.sin(xx / 60.0) + 5 * np.sin((xx + yy) / 41.0)
        pat = np.mod(phase, 30.0) < 7.0
    else:
        im = Image.new('L', canvas, 0); dr = ImageDraw.Draw(im)
        rng = np.random.default_rng(19); step = 38
        for gy in range(-step, h + step, step):
            for gx in range(-step, w + step, step):
                cx = gx + rng.uniform(5, step - 5); cy = gy + rng.uniform(5, step - 5)
                rx, ry = rng.uniform(5, 9.5), rng.uniform(4, 7.5)
                dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
                if rng.uniform() < 0.55:
                    dr.ellipse([cx + rx, cy - ry * 0.4, cx + rx + rng.uniform(3, 6),
                                cy + rng.uniform(2, 5)], fill=255)
        pat = np.asarray(im) > 0
    _SPOTS[k] = pat
    return pat
def apply_pattern(frame_rgb, omask, girl):
    """Identity Chowder print in FINAL frame coords, outfit fill only,
    shaded by outfit luminance (shadows over print), ink never patterned."""
    sys.path.insert(0, ROOT)
    import wardrobe as wd
    mod = wd.RIGS[girl]
    spots = _spots_cache(mod, (W, H))
    if not omask.any():
        return frame_rgb, spots, np.zeros_like(omask)
    rgb = frame_rgb.astype(float)
    # VISIBLE-OUTFIT MASK LAW (owner Dec20 15:56 CST): pattern behind/
    # within clothing only. Sprite mask is visible-outfit only (owner map
    # in wardrobe.render_girl); erode 1px and exclude dilated ink so the
    # print never covers body parts or linework at the boundary.
    omask = ndimage.binary_erosion(omask, iterations=1)
    ink = (rgb.mean(axis=2) < 45) & ndimage.binary_dilation(omask, iterations=2)
    if ink.any():
        omask &= ~ndimage.binary_dilation(ink, iterations=1)
    if not omask.any():
        return frame_rgb, _spots_cache(mod, (W, H)), np.zeros_like(omask)
    ys, xs = np.where(omask)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = rgb[y0:y1, x0:x1]; msub = omask[y0:y1, x0:x1]
    small = np.asarray(Image.fromarray(np.clip(sub, 0, 255).astype(np.uint8)).resize(
        (max(8, (x1 - x0) // 3), max(8, (y1 - y0) // 3)), Image.BILINEAR)).astype(float)
    med_s = np.stack([ndimage.median_filter(small[..., c], size=9, mode='nearest')
                      for c in range(3)], axis=2)
    med = np.asarray(Image.fromarray(np.clip(med_s, 0, 255).astype(np.uint8)).resize(
        (x1 - x0, y1 - y0), Image.BILINEAR)).astype(float)
    baked = ndimage.binary_dilation(
        msub & (sub.mean(axis=2) < med.mean(axis=2) - 26), iterations=1) & msub
    clean = sub.copy(); clean[baked] = med[baked]
    rgb[y0:y1, x0:x1] = clean
    pat = spots & omask
    mark = np.array(wd.MARK[mod.SPEC['chowder_outfit']['pattern']], float)
    lum = rgb.mean(axis=2)
    shade = np.clip(lum / max(np.median(lum[omask]), 1), 0.5, 1.05)
    rgb[pat] = rgb[pat] * 0.1 + (mark[None, None, :] * shade[..., None])[pat] * 0.9
    return rgb, spots, pat

def bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(float); u = (yy / H)[..., None]
    img = np.array([64, 24, 84.]) * (1 - u) + np.array([30, 12, 48.]) * u
    img[int(H * 0.86):] *= 0.55
    for cx in (250, 640, 1030):
        cone = (np.abs(xx - cx) < (yy * 0.32)) & (yy < H * 0.86)
        img[cone] += np.array([26, 10, 30.])
    return img

def compose(bi, frame_in_beat):
    dur, state, sub, title, note = BEATS[bi]
    key = min(5, frame_in_beat * 6 // int(dur * FPS))
    frame = bg()
    masks = {}; pats = {}
    for girl in ORDER:
        spr, m = load_sprite(f'{ROOT}/proof/keys/b{bi}-{girl}-k{key}.png')
        ph = frame_in_beat / FPS * 2 * math.pi * 1.4 + {'sable': 0, 'velvet': 2.1, 'roxie': 4.2}[girl]
        bob = int(abs(math.sin(ph)) * (14 if bi == 4 else 7))
        sway = int(math.sin(ph) * (16 if bi == 4 else 9))
        x = CX[girl] - spr.width // 2 + sway; y = H - 64 - spr.height - bob
        canvas = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)).convert('RGBA')
        canvas.paste(spr, (x, y), spr)
        frame = np.asarray(canvas.convert('RGB')).astype(float)
        full = np.zeros((H, W), bool)
        x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + spr.width, W), min(y + spr.height, H)
        full[y0:y1, x0:x1] = m[y0 - y:y1 - y, x0 - x:x1 - x]
        masks[girl] = full
        # pattern NOW, before the next girl is pasted over her: a later
        # girl's body/hair covers this print, never gets stamped by it
        frame, spots, pat = apply_pattern(frame, full, girl)
        pats[girl] = pat
    im = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if title:
        d.text((W // 2, 52), title, font=font(44), fill=(255, 230, 150), anchor='mm',
               stroke_width=3, stroke_fill=(20, 8, 30))
        d.text((W // 2, 98), 'Velvet, Roxie and Sable side story', font=font(24),
               fill=(240, 220, 255), anchor='mm', stroke_width=2, stroke_fill=(20, 8, 30))
    d.rectangle([0, H - 64, W, H], fill=(8, 4, 16))
    d.text((W // 2, H - 32), sub, font=font(30), fill=(255, 255, 255), anchor='mm')
    return im, masks, pats

def contact_sheet():
    cuts = ('cold-open', 'spy-catsuit', 'detective-trench', 'disco-dress',
            'evening-gown', 'varsity-cheer')
    cell_w, cell_h = 300, 470
    sheet = Image.new('RGB', (cell_w * 6, cell_h * 3), (42, 18, 62))
    d = ImageDraw.Draw(sheet)
    for r, girl in enumerate(('velvet', 'roxie', 'sable')):
        for c, cut in enumerate(cuts):
            spr, m = load_sprite(f'{ROOT}/proof/keys/contact-{girl}-{cut}.png', h=420)
            x = c * cell_w + (cell_w - spr.width) // 2; y = r * cell_h + 8
            sheet.paste(spr, (x, y), spr)
            # pattern in sheet coords (screen-space), outfit only
            arr = np.asarray(sheet).astype(float)
            full = np.zeros((sheet.height, sheet.width), bool)
            full[y:y + spr.height, x:x + spr.width] = m
            # apply with sheet-sized pattern via temporary globals
            global W, H
            W0, H0 = W, H; W, H = sheet.width, sheet.height
            try:
                arr, _, _ = apply_pattern(arr, full, girl)
            finally:
                W, H = W0, H0
            sheet = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(sheet)
            d.text((c * cell_w + cell_w // 2, r * cell_h + cell_h - 22),
                   f'{girl} {cut}', font=font(19), fill=(255, 255, 255), anchor='mm')
    sheet.save(f'{ROOT}/proof/wardrobe-contact.jpg', quality=90)
    print('contact', sheet.size)

def gate():
    g = {}
    # silhouette differs per cut (mask area + bbox) vs cold-open
    for girl in ('velvet', 'roxie', 'sable'):
        entry = {}
        for cut in ('cold-open', 'spy-catsuit', 'detective-trench', 'disco-dress',
                    'evening-gown', 'varsity-cheer'):
            m = np.asarray(Image.open(
                f'{ROOT}/proof/keys/contact-{girl}-{cut}-mask.png')) > 110
            ys, xs = np.where(m)
            entry[cut] = dict(outfit_px=int(m.sum()),
                              bbox=[int(xs.max() - xs.min()), int(ys.max() - ys.min())])
        base = entry['cold-open']['outfit_px']
        entry['area_ratio_vs_cold_open'] = {
            k: round(v['outfit_px'] / base, 2) for k, v in entry.items()
            if isinstance(v, dict)}
        g[girl] = entry
        assert entry['spy-catsuit']['outfit_px'] > base * 1.5, (girl, 'catsuit pants')
        assert entry['evening-gown']['bbox'][1] > entry['cold-open']['bbox'][1] * 1.3
        assert entry['detective-trench']['bbox'][0] > entry['cold-open']['bbox'][0]
    # pattern fixed to screen while body moves: same beat/key, frames apart
    im1, masks1, pats1 = compose(4, 2)
    im2, masks2, pats2 = compose(4, 9)
    for girl in ORDER:
        p1, p2 = pats1[girl], pats2[girl]
        inter = int((p1 & p2).sum()); union = int((p1 | p2).sum())
        ys1, xs1 = np.where(masks1[girl]); ys2, xs2 = np.where(masks2[girl])
        body_shift = abs(xs2.mean() - xs1.mean()) + abs(ys2.mean() - ys1.mean())
        g.setdefault('pattern_screen_fixed', {})[girl] = dict(
            pattern_px=[int(p1.sum()), int(p2.sum())],
            overlap_ratio=round(inter / max(union, 1), 3),
            body_centroid_shift_px=round(float(body_shift), 1))
        assert p1.sum() > 300 and p2.sum() > 300
    # outfit consistent in beat, changes only on cuts: state log
    changes = []
    for bi in range(1, len(BEATS)):
        prev, cur = BEATS[bi - 1][1], BEATS[bi][1]
        who = [g2 for g2 in ORDER if prev[g2] != cur[g2]]
        changes.append(dict(beat=bi, changed=who, note=BEATS[bi][4]))
    g['trope_changes_on_cuts_only'] = changes
    assert [len(c['changed']) for c in changes] == [1, 2, 3, 3]
    json.dump(g, open(f'{ROOT}/proof/gate.json', 'w'), indent=1)
    print(json.dumps(g, indent=1)); print('GATE PASS')

def _scene_frame(job):
    bi, k = job
    idx = sum(int(BEATS[b][0] * FPS) for b in range(bi)) + k
    out = f'{ROOT}/proof/scene-frames/f{idx:03d}.png'
    if not os.path.exists(out):
        im, _, _ = compose(bi, k); im.save(out)
    return out
def scene():
    os.makedirs(f'{ROOT}/proof/scene-frames', exist_ok=True)
    jobs = [(bi, k) for bi, (dur, *_r) in enumerate(BEATS) for k in range(int(dur * FPS))]
    from multiprocessing import Pool
    with Pool(4) as p:
        paths = p.map(_scene_frame, jobs)
    frames = [Image.open(pth) for pth in paths]
    sheet = Image.new('RGB', (W // 2 * 3, H // 2 * 2))
    for i in range(5):
        sheet.paste(frames[i * 29 + 6].resize((W // 2, H // 2)), ((i % 3) * W // 2, (i // 3) * H // 2))
    sheet.save(f'{ROOT}/proof/scene-beats.jpg', quality=90)
    audio = os.path.expanduser('~/workspace/cape-voice-music-dec19/three-girls-dancing.mp3')
    out = f'{ROOT}/proof/velvet-roxie-sable-wardrobe-trope.mp4'
    cmd = ['ffmpeg', '-y', '-framerate', str(FPS), '-i', f'{ROOT}/proof/scene-frames/f%03d.png']
    if os.path.exists(audio):
        cmd += ['-i', audio, '-filter_complex', '[1:a]volume=0.35,atrim=0:12[a]',
                '-map', '0:v', '-map', '[a]']
    cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-r', '24', '-t', '12', out]
    subprocess.run(cmd, check=True, capture_output=True)
    print(out, os.path.getsize(out), 'frames', len(frames))

if __name__ == '__main__':
    build_keys()
    contact_sheet()
    gate()
    scene()
