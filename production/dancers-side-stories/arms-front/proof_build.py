#!/usr/bin/env python3
"""ARMS-FRONT LAW proof+gate (owner Dec20 16:56 CST): arms crossing the
front of the torso stay top layer; behind only Pose(arms_behind=True).
Gate: at arm-torso overlap pixels, front render == arm art, behind
render == torso art; z-order asserted. Visual: crossed front row,
behind-on-purpose row, torso zoom, sweep video (pattern on)."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser('~/workspace/cape-dancers-outfit-rigs-dec20'))
import outfit_rigs as org
wd = org.wd
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(s): return ImageFont.truetype(FONT, s)
CUT = {'velvet': 'detective-trench', 'roxie': 'spy-catsuit', 'sable': 'disco-dress'}
CX = {'sable': 250, 'velvet': 640, 'roxie': 1030}

def pose_for(girl, cx=640, t=1.0, behind=False):
    """t 0 neutral -> 1 forearms crossed over torso."""
    mod = wd.RIGS[girl]; scale = mod.SPEC['scale']; d = mod.Pose().pelvis
    pelvis = (d[0] + (cx - 540)/scale, d[1] + (1090 - 1207)/scale)
    ang = dict(upper_arm_L=-52*t, upper_arm_R=52*t,
               forearm_L=-95*t, forearm_R=95*t)
    return mod.Pose(pelvis=pelvis, angles=ang, hand_L='open', hand_R='open',
                    mouth='smile' if girl == 'roxie' else 'A',
                    arms_behind=behind)

def layer_mask_rgb(mod, names, W, canvas):
    base = np.zeros((canvas[1], canvas[0], 4))
    for n in names:
        img = mod.load(n) if n in mod.SPEC['pieces'] else mod.load(f'hand_open')
        base = mod.composite(base, mod.warp_layer(img, W[n], canvas))
    return base

def gate():
    out = {}
    for girl in ('velvet', 'roxie', 'sable'):
        mod = wd.RIGS[girl]; canvas = tuple(mod.SPEC['canvas'])
        pose = pose_for(girl, 540, 1.0)
        # pelvis default for rig-space gate
        pose = mod.Pose(angles=dict(upper_arm_L=-52, upper_arm_R=52,
                                    forearm_L=-95, forearm_R=95),
                        hand_L='open', hand_R='open')
        behind = mod.Pose(angles=dict(pose.angles), hand_L='open', hand_R='open',
                          arms_behind=True)
        W, _ = mod.transforms(pose)
        arm = layer_mask_rgb(mod, ['forearm_L', 'forearm_R', 'upper_arm_L',
                                   'upper_arm_R', 'hand_L', 'hand_R'], W, canvas)
        torso = layer_mask_rgb(mod, ['lower_torso', 'upper_torso'], W, canvas)
        overlap = (arm[..., 3] > 200) & (torso[..., 3] > 200)
        front = mod.render_character(pose, chowder=False)
        back = mod.render_character(behind, chowder=False)
        def mad(a, b, m): return float(np.abs(a[..., :3][m] - b[..., :3][m]).mean())
        zf = mod.arm_zmap(pose); zb = mod.arm_zmap(behind)
        out[girl] = dict(
            overlap_px=int(overlap.sum()),
            front_vs_arm_mad=round(mad(front, arm, overlap), 2),
            front_vs_torso_mad=round(mad(front, torso, overlap), 2),
            behind_vs_torso_mad=round(mad(back, torso, overlap), 2),
            behind_vs_arm_mad=round(mad(back, arm, overlap), 2),
            z_front={k: zf[k] for k in ('forearm_L', 'upper_arm_L', 'hand_L')},
            z_behind={k: zb[k] for k in ('forearm_L', 'upper_arm_L', 'hand_L')},
            torso_z_max=max(zf['upper_torso'], zf['lower_torso']))
        g = out[girl]
        g['pass'] = bool(g['overlap_px'] > 500 and g['front_vs_arm_mad'] < 12
                         and g['front_vs_arm_mad'] < g['front_vs_torso_mad']
                         and g['behind_vs_torso_mad'] < 12
                         and min(g['z_front'].values()) > g['torso_z_max']
                         and max(g['z_behind'].values()) < 30)
        print(girl, g)
    out['pass'] = all(out[g]['pass'] for g in ('velvet', 'roxie', 'sable'))
    return out

def render_row(behind=False, canvas=(1280, 1220)):
    base = np.zeros((canvas[1], canvas[0], 4))
    for girl in ('sable', 'velvet', 'roxie'):
        img = org.render_girl(girl, pose_for(girl, CX[girl], 1.0, behind),
                              CUT[girl], canvas=canvas)
        a = img[..., 3:4] / 255.0
        base[..., :3] = img[..., :3] * a + base[..., :3] * (1 - a)
        base[..., 3] = np.maximum(base[..., 3], img[..., 3])
    return base

def bg(img):
    h, w = img.shape[:2]; yy = np.linspace(0, 1, h)[:, None]
    back = np.zeros((h, w, 3)); back[:] = (38, 14, 62)
    back += (yy * np.array([30, 10, 40]))[:, None, :]
    a = img[..., 3:4] / 255.0
    return np.clip(img[..., :3] * a + back * (1 - a), 0, 255).astype(np.uint8)

def main():
    os.makedirs(f'{ROOT}/proof/frames', exist_ok=True)
    g = gate()
    json.dump(g, open(f'{ROOT}/proof/gate-arms-front.json', 'w'), indent=1)
    assert g['pass'], 'GATE FAIL'
    front = bg(render_row(False)); back = bg(render_row(True))
    sheet = Image.new('RGB', (1280, 1220), (20, 8, 36))
    sheet.paste(Image.fromarray(front).resize((1280, 560)), (0, 40))
    sheet.paste(Image.fromarray(back).resize((1280, 560)), (0, 640))
    dr = ImageDraw.Draw(sheet)
    dr.text((20, 8), 'ARMS CROSSED FRONT - top layer over torso (Sable/Velvet/Roxie)', font=font(26), fill=(255, 255, 255))
    dr.text((20, 608), 'ARMS BEHIND ON PURPOSE ONLY - Pose(arms_behind=True)', font=font(26), fill=(255, 220, 160))
    sheet.save(f'{ROOT}/proof/arms-front-contact.jpg', quality=90)
    zoom = Image.fromarray(front).crop((430, 300, 850, 720)).resize((840, 840))
    zoom.save(f'{ROOT}/proof/zoom-torso-arms-front.jpg', quality=92)
    # sweep video: neutral -> crossed -> neutral, pattern on, on twos
    frames = []
    for k, t in enumerate([0.0, 0.3, 0.6, 0.85, 1.0, 0.85, 0.6, 0.3]):
        canvas = (1280, 1220); base = np.zeros((canvas[1], canvas[0], 4))
        for girl in ('sable', 'velvet', 'roxie'):
            img = org.render_girl(girl, pose_for(girl, CX[girl], t), CUT[girl], canvas=canvas)
            a = img[..., 3:4] / 255.0
            base[..., :3] = img[..., :3] * a + base[..., :3] * (1 - a)
            base[..., 3] = np.maximum(base[..., 3], img[..., 3])
        p = f'{ROOT}/proof/frames/s{k}.png'
        Image.fromarray(bg(base)).save(p); frames.append(p)
        print('frame', k, round(t, 2))
    subprocess.run(['ffmpeg', '-y', '-framerate', '6', '-i', f'{ROOT}/proof/frames/s%d.png',
                    '-vf', 'scale=960:916', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                    '-crf', '18', f'{ROOT}/proof/dancers-arms-front-sweep.mp4'],
                   check=True, capture_output=True)
    print('DONE gate pass', g['pass'])

if __name__ == '__main__':
    main()
