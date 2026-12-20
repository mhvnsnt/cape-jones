#!/usr/bin/env python3
"""Masking gate + proof (owner Dec20 15:56 CST): Chowder pattern behind/
within clothing only, never covering rig/body parts.
Pose: forearms crossed over the outfit (the occlusion case that failed).
Checks per girl, wardrobe trench + rig cold-open, pattern on vs off:
- changed pixels outside visible-outfit mask == 0
- changed pixels on body/hair/hand/ink (owner==2) == 0
- pattern pixels inside clothing > 0
- OLD wardrobe code same pose/cut: changed-on-body > 0 (the defect),
  measured against the new owner map (same geometry).
Proof: before/after sheet + torso zoom + sway clip (pattern screen-fixed,
bodies move through it, crossed arms stay clean)."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__))
PROOF = f'{ROOT}/proof'
CROSS = dict(upper_arm_L=18, upper_arm_R=-18, forearm_L=-105, forearm_R=105,
             upper_torso=4, head=-3)

def job(spec):
    kind, girl, pattern = spec
    sys.path.insert(0, ROOT)
    import wardrobe as wd
    mod = wd.RIGS[girl]; scale = mod.SPEC['scale']; d = mod.Pose().pelvis
    pelvis = (d[0] + (380 - 540) / scale, d[1] + (1090 - 1207) / scale)
    pose = mod.Pose(pelvis=pelvis, angles=dict(CROSS))
    if kind == 'wardrobe':
        img, om, spots, owner = wd.render_girl(
            girl, pose, 'detective-trench', canvas=(760, 1220),
            pattern=pattern, return_mask=True, return_owner=True)
    elif kind == 'rig':
        img, om, spots, W, ang, owner = mod.render_character(
            pose, canvas=(760, 1220), return_mask=True,
            chowder=pattern, return_owner=True)
    elif kind == 'old':
        sys.path.insert(0, os.path.expanduser('~/workspace/cape-dancers-wardrobe-dec20'))
        import importlib
        old = importlib.import_module('wardrobe_old') if False else None
        # load old wardrobe.py under a distinct name, old rigs inside it
        import importlib.util
        sp = importlib.util.spec_from_file_location(
            'wardrobe_old',
            os.path.expanduser('~/workspace/cape-dancers-wardrobe-dec20/wardrobe.py'))
        old = importlib.util.module_from_spec(sp); sp.loader.exec_module(old)
        omod = old.RIGS[girl]; oscale = omod.SPEC['scale']; od = omod.Pose().pelvis
        opelvis = (od[0] + (380 - 540) / oscale, od[1] + (1090 - 1207) / oscale)
        opose = omod.Pose(pelvis=opelvis, angles=dict(CROSS))
        img, om, spots = old.render_girl(
            girl, opose, 'detective-trench', canvas=(760, 1220),
            pattern=pattern, return_mask=True)
        owner = np.zeros(om.shape, np.int8)
    tag = f'{kind}-{girl}-{"on" if pattern else "off"}'
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{PROOF}/mask-{tag}.png')
    Image.fromarray((om * 255).astype(np.uint8)).save(f'{PROOF}/mask-{tag}-omask.png')
    np.save(f'{PROOF}/mask-{tag}-owner.npy', owner)
    return tag

def load(tag):
    img = np.asarray(Image.open(f'{PROOF}/mask-{tag}.png').convert('RGBA')).astype(float)
    om = np.asarray(Image.open(f'{PROOF}/mask-{tag}-omask.png')) > 110
    owner = np.load(f'{PROOF}/mask-{tag}-owner.npy')
    return img, om, owner

def main():
    os.makedirs(PROOF, exist_ok=True)
    jobs = [(k, g, p) for k in ('wardrobe', 'rig', 'old')
            for g in ('velvet', 'roxie', 'sable') for p in (True, False)
            if not os.path.exists(f"{PROOF}/mask-{k}-{g}-{'on' if p else 'off'}.png")]
    from multiprocessing import Pool
    with Pool(4) as pool:
        for tag in pool.imap_unordered(job, jobs):
            print('done', tag, flush=True)
    gate = {'pose': 'forearms crossed over outfit', 'girls': {}}
    for girl in ('velvet', 'roxie', 'sable'):
        entry = {}
        _, _, wardrobe_owner = load(f'wardrobe-{girl}-on')
        for kind in ('wardrobe', 'rig', 'old'):
            on, om, own_owner = load(f'{kind}-{girl}-on')
            # old code has no owner map: judge it against new wardrobe
            # owner (same pose/cut/geometry). New code judged by its own.
            owner = wardrobe_owner if kind == 'old' else own_owner
            off, _, _ = load(f'{kind}-{girl}-off')
            changed = np.abs(on[..., :3] - off[..., :3]).max(axis=2) > 3
            entry[kind] = dict(
                visible_outfit_px=int(om.sum()),
                pattern_changed_px=int(changed.sum()),
                changed_outside_visible_outfit=int((changed & ~om).sum()),
                changed_on_body_hair_hand_ink=int((changed & (owner == 2)).sum()))
        gate['girls'][girl] = entry
        for kind in ('wardrobe', 'rig'):
            e = entry[kind]
            assert e['changed_outside_visible_outfit'] == 0, (girl, kind, e)
            assert e['changed_on_body_hair_hand_ink'] == 0, (girl, kind, e)
            assert e['pattern_changed_px'] > 300, (girl, kind, e)
        assert entry['old']['changed_on_body_hair_hand_ink'] > 0, (girl, 'old defect not reproduced', entry['old'])
    gate['result'] = 'PASS pattern within clothing only, 0 px on body/hair/hand/ink; old code stamped body'
    json.dump(gate, open(f'{PROOF}/gate-mask.json', 'w'), indent=1)
    print(json.dumps(gate, indent=1))

    # before/after sheet: old top, new bottom, torso zoom crops
    cell_w, cell_h = 380, 460
    sheet = Image.new('RGB', (cell_w * 3, cell_h * 2 + 34), (42, 18, 62))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    for r, (kind, label) in enumerate((('old', 'BEFORE pattern over arms/body'),
                                       ('wardrobe', 'AFTER pattern within clothing only'))):
        for c, girl in enumerate(('velvet', 'roxie', 'sable')):
            im = Image.open(f'{PROOF}/mask-{kind}-{girl}-on.png').convert('RGBA')
            crop = im.crop((150, 260, 610, 820)).resize((cell_w, cell_h))
            sheet.paste(crop, (c * cell_w, r * cell_h + 34), crop)
        d.text((10, r * cell_h + 6), label, font=font, fill=(255, 230, 150))
    sheet.save(f'{PROOF}/mask-before-after.jpg', quality=92)

    # sway clip: clean sprites + visible masks, pattern in final frame coords
    sys.path.insert(0, ROOT)
    import proof_build as pb
    sprites = {}
    for girl in ('sable', 'velvet', 'roxie'):
        spr = Image.open(f'{PROOF}/mask-wardrobe-{girl}-off.png').convert('RGBA')
        m = Image.open(f'{PROOF}/mask-wardrobe-{girl}-off-omask.png').convert('L')
        h = 600; w = int(spr.width * h / spr.height)
        arr = np.asarray(spr).astype(float); arr[..., :3] *= arr[..., 3:4] / 255.0
        small = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
        sarr = np.asarray(small).astype(float)
        a = np.maximum(sarr[..., 3:4] / 255.0, 0.001)
        sarr[..., :3] = np.clip(sarr[..., :3] / a, 0, 255)
        sprites[girl] = (Image.fromarray(sarr.astype(np.uint8)),
                         np.asarray(m.resize((w, h), Image.LANCZOS)) > 200)
    os.makedirs(f'{PROOF}/mask-frames', exist_ok=True)
    for f in range(48):
        frame = pb.bg(); pats = {}
        for girl in ('sable', 'velvet', 'roxie'):
            spr, m = sprites[girl]
            ph = f / 12 * 2 * math.pi * 1.4 + {'sable': 0, 'velvet': 2.1, 'roxie': 4.2}[girl]
            bob = int(abs(math.sin(ph)) * 14); sway = int(math.sin(ph) * 22)
            x = pb.CX[girl] - spr.width // 2 + sway; y = pb.H - 64 - spr.height - bob
            canvas = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8)).convert('RGBA')
            canvas.paste(spr, (x, y), spr)
            frame = np.asarray(canvas.convert('RGB')).astype(float)
            full = np.zeros((pb.H, pb.W), bool)
            x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + spr.width, pb.W), min(y + spr.height, pb.H)
            full[y0:y1, x0:x1] = m[y0 - y:y1 - y, x0 - x:x1 - x]
            frame, spots, pat = pb.apply_pattern(frame, full, girl)
            pats[girl] = pat
        im = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        d.rectangle([0, pb.H - 64, pb.W, pb.H], fill=(8, 4, 16))
        d.text((pb.W // 2, pb.H - 32), 'Pattern within clothing only. Arms and body stay clean.',
               font=pb.font(28), fill=(255, 255, 255), anchor='mm')
        im.save(f'{PROOF}/mask-frames/f{f:03d}.png')
    out = f'{PROOF}/dancers-chowder-mask-fixed.mp4'
    subprocess.run(['ffmpeg', '-y', '-framerate', '12', '-i', f'{PROOF}/mask-frames/f%03d.png',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-r', '24', out],
                   check=True, capture_output=True)
    print(out, os.path.getsize(out))

if __name__ == '__main__':
    main()
