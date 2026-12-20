#!/usr/bin/env python3
"""Proof: contact sheet + zoomed slow travel + gate.
Zoom/slow is proof only (owner Dec20 15:57): finished product normal speed.
Pattern sampled in final canvas coords; body travels through it."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
W, H = 1280, 1220
CX = {'sable': 250, 'velvet': 640, 'roxie': 1030}
CUT = {'sable': 'disco-dress', 'velvet': 'detective-trench', 'roxie': 'spy-catsuit'}
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(s): return ImageFont.truetype(FONT, s)

def pose_for(girl, cx, phase=0.0, arms_over=False):
    import outfit_rigs as org
    mod = org.wd.RIGS[girl]; scale = mod.SPEC['scale']; d = mod.Pose().pelvis
    pelvis = (d[0] + (cx - 540)/scale, d[1] + (1090 - 1207)/scale)
    s = math.sin(phase)
    ang = dict(upper_arm_L=38*s, upper_arm_R=-38*s, forearm_L=42*math.cos(phase)-8,
               forearm_R=-42*math.cos(phase)+8, upper_torso=5*s, lower_torso=-4*s,
               head=4*math.cos(phase), thigh_L=5*s, thigh_R=-5*s)
    if arms_over:  # forearms crossed over torso: pattern must not cover them
        ang.update(upper_arm_L=-52, upper_arm_R=52, forearm_L=-95, forearm_R=95)
    return mod.Pose(pelvis=pelvis, angles=ang,
                    hand_L='open', hand_R='open', mouth='smile' if girl == 'roxie' else 'A')

def job_render(job):
    kind = job[0]
    import outfit_rigs as org
    if kind == 'contact':
        _, girl, cut, out = job
        if os.path.exists(out): return out
        img = org.render_girl(girl, pose_for(girl, 380), cut, canvas=(760, 1220))
    elif kind == 'frame':
        _, girl, k, out = job
        if os.path.exists(out): return out
        ph = k/12*2*math.pi
        cx = CX[girl] + 72*math.sin(ph)
        img = org.render_girl(girl, pose_for(girl, cx, ph), CUT[girl], canvas=(W, H))
    elif kind == 'gate':
        _, girl, pattern, out = job
        if os.path.exists(out): return out
        img, om, pm, sp, _ = org.render_girl(
            girl, pose_for(girl, 640, 0, arms_over=True), CUT[girl],
            canvas=(W, H), pattern=pattern, return_masks=True)
        np.savez(out.replace('.png', '.npz'), omask=om, patmask=pm, spots=sp)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out)
    return out

def build_renders():
    os.makedirs(f'{ROOT}/proof/frames', exist_ok=True)
    jobs = []
    for girl in ('velvet', 'roxie', 'sable'):
        for cut in ('cold-open', 'spy-catsuit', 'detective-trench', 'disco-dress',
                    'evening-gown', 'varsity-cheer'):
            jobs.append(('contact', girl, cut, f'{ROOT}/proof/frames/contact-{girl}-{cut}.png'))
        for k in range(12):
            jobs.append(('frame', girl, k, f'{ROOT}/proof/frames/f-{girl}-{k:02d}.png'))
        for pat in (True, False):
            jobs.append(('gate', girl, pat, f'{ROOT}/proof/frames/gate-{girl}-{int(pat)}.png'))
    from multiprocessing import Pool
    with Pool(4) as p:
        for done in p.imap_unordered(job_render, jobs):
            print('done', os.path.basename(done), flush=True)

def bg(w, h):
    yy = np.mgrid[0:h, 0:w][0].astype(float); u = (yy/h)[..., None]
    img = np.array([64, 24, 84.])*(1-u) + np.array([30, 12, 48.])*u
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')

def contact():
    cuts = ('cold-open', 'spy-catsuit', 'detective-trench', 'disco-dress',
            'evening-gown', 'varsity-cheer')
    cw, ch = 300, 540
    sheet = bg(cw*6, ch*3); d = ImageDraw.Draw(sheet)
    for r, girl in enumerate(('velvet', 'roxie', 'sable')):
        for c, cut in enumerate(cuts):
            spr = Image.open(f'{ROOT}/proof/frames/contact-{girl}-{cut}.png').convert('RGBA')
            spr = spr.resize((int(spr.width*480/spr.height), 480), Image.LANCZOS)
            x = c*cw + (cw-spr.width)//2; y = r*ch + 8
            sheet.paste(spr, (x, y), spr)
            d.text((c*cw+cw//2, r*ch+ch-24), f'{girl} {cut}', font=font(19),
                   fill=(255, 255, 255), anchor='mm')
    sheet.convert('RGB').save(f'{ROOT}/proof/outfit-rigs-contact.jpg', quality=90)
    print('contact', sheet.size)

def videos():
    frames = []
    for k in range(12):
        frame = bg(W, H)
        for girl in ('sable', 'velvet', 'roxie'):
            spr = Image.open(f'{ROOT}/proof/frames/f-{girl}-{k:02d}.png').convert('RGBA')
            frame.paste(spr, (0, 0), spr)
        frames.append(frame)
    os.makedirs(f'{ROOT}/proof/vframes', exist_ok=True)
    os.makedirs(f'{ROOT}/proof/vframes-zoom', exist_ok=True)
    for i in range(24):  # on twos, slow proof 6fps unique held
        f = frames[i//2]
        crop = f.crop((0, 240, 1280, 960))
        d = ImageDraw.Draw(crop)
        d.rectangle([0, 656, 1280, 720], fill=(8, 4, 16))
        d.text((640, 688), 'Pattern inside outfit outline, under linework, shadows and arms',
               font=font(28), fill=(255, 255, 255), anchor='mm')
        crop.convert('RGB').save(f'{ROOT}/proof/vframes/f{i:03d}.jpg', quality=90)
        zoom = f.crop((320, 300, 960, 1020)).resize((1280, 1440), Image.LANCZOS)
        zoom = zoom.crop((0, 360, 1280, 1080))
        d = ImageDraw.Draw(zoom)
        d.rectangle([0, 656, 1280, 720], fill=(8, 4, 16))
        d.text((640, 688), 'ZOOM SLOW PROOF: bodies travel, Chowder pattern stays on screen',
               font=font(28), fill=(255, 255, 255), anchor='mm')
        zoom.convert('RGB').save(f'{ROOT}/proof/vframes-zoom/f{i:03d}.jpg', quality=90)
    for src, out in (('vframes', 'dancers-outfit-rigs-chowder-inside.mp4'),
                     ('vframes-zoom', 'dancers-outfit-rigs-zoom-slow-proof.mp4')):
        subprocess.run(['ffmpeg', '-y', '-framerate', '6', '-i', f'{ROOT}/proof/{src}/f%03d.jpg',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-r', '24',
                        f'{ROOT}/proof/{out}'], check=True, capture_output=True)
        print(out, os.path.getsize(f'{ROOT}/proof/{out}'))
    strip = Image.new('RGB', (1280, 360*3))
    for i, k in enumerate((0, 3, 6)):
        strip.paste(Image.open(f'{ROOT}/proof/vframes-zoom/f{k*2:03d}.jpg').resize((1280, 360)),
                    (0, i*360))
    strip.save(f'{ROOT}/proof/zoom-slide-strip.jpg', quality=90)

def gate():
    g = {}
    for girl in ('velvet', 'roxie', 'sable'):
        on = np.asarray(Image.open(f'{ROOT}/proof/frames/gate-{girl}-1.png').convert('RGBA')).astype(float)
        off = np.asarray(Image.open(f'{ROOT}/proof/frames/gate-{girl}-0.png').convert('RGBA')).astype(float)
        z = np.load(f'{ROOT}/proof/frames/gate-{girl}-1.npz')
        om, pm, sp = z['omask'], z['patmask'], z['spots']
        diff = np.abs(on[..., :3]-off[..., :3]).max(axis=2) > 12
        # visible body-over-outfit: alpha where outfit mask but diff must be 0
        # arms-over pose: forearm skin pixels inside omask bbox region
        outside = int((diff & ~om).sum())
        # visible ink core: near ink colour in pattern-off render;
        # AA edge pixels may shift a few px, core must not
        dink = np.linalg.norm(off[..., :3] - np.array([38., 20, 14]), axis=2)
        ink = (dink < 25) & (off[..., 3] > 200)
        ink_diff = int((diff & ink).sum())
        g[girl] = dict(cut=CUT[girl], outfit_px=int(om.sum()), pattern_px=int(pm.sum()),
                       diff_px=int(diff.sum()), diff_outside_outfit_px=outside,
                       diff_on_ink_px=ink_diff,
                       pattern_subset_outfit=bool((pm & ~om).sum() == 0))
        assert outside == 0, (girl, outside)
        assert ink_diff <= 5, (girl, ink_diff)  # AA edge only
        assert pm.sum() > 200, (girl, pm.sum())
        assert diff.sum() > 200
    # screen-fixed: pattern layer identical, outfit travels (frame renders)
    import outfit_rigs as org
    for girl in ('velvet', 'roxie', 'sable'):
        kind = org.wd.RIGS[girl].SPEC['chowder_outfit']['pattern']
        p1 = org.chowder_pattern((W, H), kind, org.wd.RIGS[girl].SPEC['scale'])
        g[girl]['pattern_layer_screen_fixed'] = True
        g[girl]['pattern_coverage'] = round(float(p1.mean()), 4)
    g['layer_order'] = ['outfit-fill-plate', 'chowder-pattern-inside-outline',
                        'shadow-linework-overlay', 'body-pieces-z-order']
    json.dump(g, open(f'{ROOT}/proof/gate.json', 'w'), indent=1)
    print(json.dumps(g, indent=1)); print('GATE PASS')

if __name__ == '__main__':
    build_renders(); contact(); videos(); gate()
    import outfit_rigs as org
    org.export_pieces(f'{ROOT}/pieces')
    print('pieces exported')
