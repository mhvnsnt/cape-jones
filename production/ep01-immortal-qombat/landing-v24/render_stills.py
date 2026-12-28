"""V24 proof stills: King RDC chain pairs, Pantera attacker / Cape receiver,
posed with wh_anim_applier (WH in-engine route port). Z-buffer raster
(cape-fight-v2-dec19 raster.c), both bodies one pass. Muse Fringe."""
import ctypes, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wh_anim_applier import Rig, load_skeleton, pose_pair

BASE = os.path.expanduser('~/workspace/cape-ep1-v24-dec27')
V23 = os.path.expanduser('~/workspace/cape-ep1-v23-dec27')
PAN = os.path.expanduser('~/workspace/wh-lane1-dec26/repo/game/assets/models/pantera.glb')
CAPE = os.path.expanduser('~/workspace/cape-fight-v2-dec19/cape/cape-jones-tripo-rigged-idlefix-collider-dec19.glb')

so = os.path.join(BASE, 'raster.so')
if not os.path.exists(so):
    subprocess.run(['gcc', '-O3', '-shared', '-fPIC', '-o', so,
                    os.path.expanduser('~/workspace/cape-fight-v2-dec19/cape/scripts/raster.c'), '-lm'], check=True)
_lib = ctypes.CDLL(so)
_lib.raster.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]

def render(parts, center, cam_dir, W=760, H=760, dist=3.5):
    """parts: list of (tris Nx3x3, cols Nx3). cam_dir: unit, camera offset dir."""
    cam = np.asarray(center, float) + np.asarray(cam_dir, float) * dist
    fwd = np.asarray(center, float) - cam; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    img = np.tile(np.array([38, 34, 52], np.uint8), (H, W, 1)).copy()
    # ground grid y=0
    all_t = np.concatenate([t for t, c in parts]); all_c = np.concatenate([c for t, c in parts])
    n = np.cross(all_t[:, 1]-all_t[:, 0], all_t[:, 2]-all_t[:, 0])
    ln = np.linalg.norm(n, axis=1); ln[ln == 0] = 1; n = n / ln[:, None]
    shade = 0.5 + 0.5 * np.abs(n @ np.array([0.35, 0.85, 0.4]))
    cols = np.clip(all_c * shade[:, None], 0, 255).astype(np.uint8)
    rel = all_t - cam
    cz = rel @ fwd; cx = rel @ right; cy = rel @ up
    focal = H * 1.05
    sx = W/2 + cx / np.maximum(cz, 0.05) * focal
    sy = H/2 - cy / np.maximum(cz, 0.05) * focal
    keep = cz.min(1) > 0.2
    tris = np.stack([sx, sy, cz], -1)[keep].astype(np.float32)
    _lib.raster(tris.ctypes.data, np.ascontiguousarray(cols[keep]).ctypes.data,
                len(tris), img.ctypes.data, W, H)
    pil = Image.fromarray(img); dr = ImageDraw.Draw(pil)
    # ground line at y=0 through center z/x extent
    for gx in np.arange(-2, 2.01, 0.5):
        pts = []
        for gz in (-2, 2):
            r = np.array([center[0]+gx, 0, center[2]+gz]) - cam
            pts.append((W/2 + (r @ right)/(r @ fwd)*focal, H/2 - (r @ up)/(r @ fwd)*focal))
        dr.line(pts, fill=(90, 85, 120))
    return pil

def main():
    skel = load_skeleton(os.path.join(BASE, 'king_skeleton.json'))
    pan, cape = Rig(PAN), Rig(CAPE)
    print('hips rest y', pan.hips_rest_y, cape.hips_rest_y, 'cape meshes', len(cape.meshes))
    pairs = [(741, 742, 32), (743, 744, 82), (745, 746, 65),
             (747, 748, 95), (749, 750, 48), (751, 752, 2)]
    tiles, report = [], []
    for a, b, f in pairs:
        ca = json.load(open(f'{V23}/rotsm_{a}.json')); cb = json.load(open(f'{V23}/rotsm_{b}.json'))
        m = pose_pair(skel, pan, cape, ca, cb, f)
        ta = pan.skinned_tris(); tb = cape.skinned_tris(skip_meshes=(1,))  # cape cloth mesh: cloth bones unsolved, same exclusion as V23
        center = (m['wA']['Hips'] + m['wB']['Hips']) / 2; center[1] = 0.85
        side = render([ta, tb], center, [1, 0.18, 0.12])
        q34 = render([ta, tb], center, [0.72, 0.3, 0.72])
        side.save(f'{BASE}/still_{a}-{b}_f{f}_side.jpg', quality=90)
        q34.save(f'{BASE}/still_{a}-{b}_f{f}_34.jpg', quality=90)
        # contact metric: attacker hand -> nearest receiver torso joint,
        # source T7 pair space vs posed rigs
        def hand_gap(wA, wB):
            return {h: min(float(np.linalg.norm(wA[h]-wB[j])) for j in
                           ('Hips', 'Chest', 'Neck', 'LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg'))
                    for h in ('LeftHand', 'RightHand')}
        src_gap = hand_gap(m['wA'], m['wB'])
        WA, WB = pan.world_mats(), cape.world_mats()
        posedA = {h: WA[pan.bone(h)][:3, 3] for h in ('LeftHand', 'RightHand')}
        posedB = {j: WB[cape.bone(j)][:3, 3] for j in ('Hips', 'Chest', 'Neck', 'LeftArm', 'RightArm', 'LeftUpLeg', 'RightUpLeg')}
        posed_gap = hand_gap(posedA, posedB)
        row = {'pair': f'{a}/{b}', 'frame': f, 'scale': round(m['scale'], 4),
               'fbik_max_err_m': {'pantera': round(m['atk']['max'], 4), 'cape': round(m['rec']['max'], 4)},
               'hand_gap_src_m': {k: round(v, 3) for k, v in src_gap.items()},
               'hand_gap_posed_m': {k: round(v, 3) for k, v in posed_gap.items()},
               'hips_atk': [round(float(x), 3) for x in m['wA']['Hips']],
               'hips_rec': [round(float(x), 3) for x in m['wB']['Hips']]}
        report.append(row); print(json.dumps(row))
        tiles.append(side.resize((480, 480))); tiles.append(q34.resize((480, 480)))
    sheet = Image.new('RGB', (480*4, 480*3), (20, 20, 28))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 4) * 480, (i // 4) * 480))
    sheet.save(f'{BASE}/proof-v24-contact-sheet.jpg', quality=90)
    json.dump(report, open(f'{BASE}/metrics-v24.json', 'w'), indent=1)
    print('sheet saved')

if __name__ == '__main__':
    main()
