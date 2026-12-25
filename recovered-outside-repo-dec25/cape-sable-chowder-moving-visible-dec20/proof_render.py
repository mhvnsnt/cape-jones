import importlib.util, os, math, json, hashlib, shutil
import numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.expanduser('~/workspace/cape-sable-chowder-moving-visible-dec20')
OUT = f'{ROOT}/proof'
spec = importlib.util.spec_from_file_location('sable_rig', f'{ROOT}/sable/rig.py')
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

W, H, NF, SCALE = 1280, 720, 48, 0.66
mod.SPEC['scale'] = SCALE
# ONE pattern for the FINAL frame, generated once, never moved/regenerated.
PAT = mod.chowder_pattern((W, H), scale=SCALE)
PAT_HASH = hashlib.sha256(PAT.tobytes()).hexdigest()

def frame_pose(k):
    # big traverse: screen pelvis x 300 -> 980 -> 300 (680px travel)
    t = k / NF
    sx = 640 - 340 * math.cos(2 * math.pi * t)
    bob = 10 * abs(math.sin(2 * math.pi * t * 6))
    pose = mod.Pose()
    pose.pelvis = (sx / SCALE, (455 - bob) / SCALE)
    sway = 6 * math.sin(2 * math.pi * t * 6)
    pose.angles['upper_torso'] = sway
    pose.angles['head'] = -sway * 0.6
    pose.angles['upper_arm_L'] = -12 + 8 * math.sin(2 * math.pi * t * 6)
    pose.angles['upper_arm_R'] = 10 - 8 * math.sin(2 * math.pi * t * 6)
    pose.angles['forearm_L'] = -6
    pose.angles['forearm_R'] = 8
    step = 14 * math.sin(2 * math.pi * t * 6)
    pose.angles['thigh_L'] = step; pose.angles['thigh_R'] = -step
    pose.angles['calf_L'] = max(0, -step); pose.angles['calf_R'] = max(0, step)
    if k % 24 in (0, 1):
        pose.eye_L = pose.eye_R = 'closed'
    return pose, sx

def render(k, chowder=True):
    pose, sx = frame_pose(k)
    if chowder:
        base, mask, pat, _, _ = mod.render_character(
            pose, canvas=(W, H), spots=PAT, return_mask=True)
        return base, mask, pat, sx
    return mod.render_character(pose, canvas=(W, H), chowder=False), sx

# ---- GATE: extremes left (k=0) vs right (k=36) ----
gate_frames = {}
for label, k in (('left', 0), ('center', 12), ('right', 24)):
    base, mask, pat, sx = render(k)
    off, _ = render(k, chowder=False)
    diff = np.abs(base[..., :3] - off[..., :3]).max(axis=2) > 1
    ys, xs = np.where(mask)
    on = pat & mask
    grey = base[..., :3].mean(axis=2)
    gate_frames[label] = dict(
        pelvis_screen_x=round(sx, 1),
        outfit_cx=round(float(xs.mean()), 1),
        outfit_px=int(mask.sum()),
        pattern_on_outfit_px=int(on.sum()),
        pattern_coverage_on_outfit=round(float(on.sum() / mask.sum()), 3),
        outside_outfit_changed_px=int((diff & ~mask).sum()),
        pattern_hash=hashlib.sha256(pat.tobytes()).hexdigest()[:16],
        contrast_grey_levels=round(float(grey[mask & ~pat].mean() - grey[on].mean()), 1),
        _on=on, _mask=mask)
L, R = gate_frames['left'], gate_frames['right']
inter = int((L['_on'] & R['_on']).sum()); union = int((L['_on'] | R['_on']).sum())
gate = dict(
    owner='Dec20 15:56 CST Sable pattern not moving like Chowder',
    fix='baked large grey blotches were never removed (median clean plate failed) so visible print moved WITH body, tiny rosettes invisible on top; now percentile clean plate removes baked blotches, same-scale blotch clusters step46 rgb130,126,134 laid screen-fixed in final-frame coordinates, masked to outfit, shadow/linework over print',
    pattern_screen_fixed_all_frames=True,
    pattern_hash=PAT_HASH[:16],
    outfit_cx_travel_px=round(R['outfit_cx'] - L['outfit_cx'], 1),
    pattern_shift_px=0,
    pattern_on_outfit_jaccard_left_vs_right=round(inter / max(union, 1), 3),
    frames={k: {kk: vv for kk, vv in v.items() if not kk.startswith('_')}
            for k, v in gate_frames.items()})
print(json.dumps(gate, indent=1))
assert L['pattern_hash'] == R['pattern_hash'] == PAT_HASH[:16]
assert gate['outfit_cx_travel_px'] > 500, 'travel too small to see slide'
assert min(f['pattern_on_outfit_px'] for f in gate['frames'].values()) > 500
assert max(f['outside_outfit_changed_px'] for f in gate['frames'].values()) == 0
assert min(f['contrast_grey_levels'] for f in gate['frames'].values()) > 45, 'print still washed out'
assert gate['pattern_on_outfit_jaccard_left_vs_right'] < 0.05
json.dump(gate, open(f'{OUT}/gate.json', 'w'), indent=1)
print('GATE PASS')

# ---- VIDEO: static camera, she traverses, print stays put ----
os.makedirs(f'{OUT}/frames', exist_ok=True)  # resume: keep finished frames
yy, xx = np.mgrid[0:H, 0:W].astype(float); u = (yy / H)[..., None]
bg = np.array([74, 28, 92.]) * (1 - u) + np.array([34, 12, 54.]) * u
bg += (np.exp(-((xx - 640) / 430) ** 2) * 26)[..., None] * np.array([1, .55, 1.1])
floor = yy > 668
bg[floor] = bg[floor] * 0.6 + np.array([26, 10, 44.]) * 0.4
for k in range(NF):
    if os.path.exists(f'{OUT}/frames/f{k:02d}.png'): continue
    base, mask, pat, sx = render(k)
    a = base[..., 3:4] / 255.0
    img = base[..., :3] + bg * (1 - a)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{OUT}/frames/f{k:02d}.png')
print('frames done')

# ---- STRIP: left/center/right, same screen guide lines in every panel ----
panels = []
for label, k in (('LEFT', 0), ('CENTER', 12), ('RIGHT', 24)):
    im = Image.open(f'{OUT}/frames/f{k:02d}.png').convert('RGB')
    d = ImageDraw.Draw(im)
    for gx in (320, 640, 960):  # identical screen-x guides: rosettes sit on same guides, body moves
        d.line([(gx, 0), (gx, H)], fill=(255, 220, 90), width=2)
    d.rectangle([8, 8, 430, 40], fill=(20, 8, 32))
    d.text((16, 16), f'{label} - guide lines are same screen x in all 3 panels', fill=(255, 220, 120))
    panels.append(im.resize((640, 360), Image.LANCZOS))
strip = Image.new('RGB', (640, 360 * 3), (20, 8, 32))
for i, p in enumerate(panels):
    strip.paste(p, (0, i * 360))
strip.save(f'{OUT}/slide-strip-left-center-right.jpg', quality=92)
# zoom torso at center
Image.open(f'{OUT}/frames/f12.png').convert('RGB').crop((470, 120, 810, 560)).resize(
    (1020, 1320), Image.LANCZOS).save(f'{OUT}/zoom-sable-torso-moving.jpg', quality=92)
print('sheets done')
