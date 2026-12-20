#!/usr/bin/env python3
"""Golden rig engine (Velvet method) + Roxie/Sable rig-as-data specs.
FK local rotations + aim() 2-bone IK (planted heels, hand targets),
full-canvas premultiplied bicubic affine layers, alpha composite in written
z-order, Unmoving Plaid screen-space pattern masked to outfit only.
Angles degrees, positive = clockwise on screen (y down), 0 = as drawn.
Roxie: bangs cover the eye line always (head base has no eyes drawn);
necklace is a pendulum piece on the chest. Sable: midriff straps are a
floating peg fitted by least-squares similarity (uniform scale + rotation,
no shear) to the torso underbust ring + pelvis waistband rings, i.e. the
peg averages the torso and pelvis frames; eye swaps register on eye pivots.
"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.basename(ROOT)
if CHAR not in ('roxie', 'sable'):
    CHAR = os.environ.get('CHAR', 'roxie')
    ROOT = os.path.join(ROOT, CHAR)
META = json.load(open(f'{ROOT}/extract-meta.json'))

SPECS = {
'roxie': dict(
 name='roxie-golden', source_sha256=META['source_sha256'] if CHAR == 'roxie' else None,
 canvas=[1080, 1350], chowder_outfit=dict(default=True, pattern='tiger', seed=19, mode='unmoving-plaid-print', pattern_scale='cold-open rig-units x SPEC scale (owner Dec20 15:13 CST)', source='owner Dec20 14:46 CST moving Chowder pattern on clothes, screen-space identity print seed19, baked print removed, shadow/linework kept', identity_locked=True), scale=0.78, ground_y=1207, fps=24, on_twos=True,
 pelvis_default=[692, 990], ankle_dx=92, ankle_dy=446, hand_inset=30,
 skin=[243, 205, 182], skin_d=[214, 160, 132], outfit='tiger',
 pieces={
  'lower_torso': dict(parent=None, pivot=[166, 202], z=30,
      joints={'waist': [166, 42], 'hip_L': [83, 202], 'hip_R': [250, 202]}),
  'upper_torso': dict(parent='lower_torso', joint='waist', pivot=[152, 302], z=40,
      joints={'neck_base': [152, 138], 'shoulder_L': [28.5, 118.8],
              'shoulder_R': [273.7, 118.7], 'necklace_top': [152, 78]}),
  'neck': dict(parent='upper_torso', joint='neck_base', pivot=[85, 152], z=35,
      joints={'head_base': [85.2, 27.7]}),
  'head': dict(parent='neck', joint='head_base', pivot=[92, 217], z=60,
      joints={'mouth': [92, 182], 'hair_back': [92, 55], 'hair_front': [92, 8]}),
  'back_hair': dict(parent='head', joint='hair_back', pivot=[175, 70], z=5, joints={}),
  'front_hair': dict(parent='head', joint='hair_front', pivot=[97, 18], z=70, joints={}),
  'necklace': dict(parent='upper_torso', joint='necklace_top', pivot=[54, 6], z=42, joints={}),
  'upper_arm_L': dict(parent='upper_torso', joint='shoulder_L', pivot=[44.0, 34.6], z=48,
      joints={'elbow': [24.1, 202.5]}),
  'upper_arm_R': dict(parent='upper_torso', joint='shoulder_R', pivot=[36.8, 34.6], z=48,
      joints={'elbow': [57.1, 202.5]}),
  'forearm_L': dict(parent='upper_arm_L', joint='elbow', pivot=[35.0, 23.6], z=47,
      joints={'wrist': [27.0, 203.7]}),
  'forearm_R': dict(parent='upper_arm_R', joint='elbow', pivot=[28.5, 23.4], z=47,
      joints={'wrist': [35.9, 203.8]}),
  'thigh_L': dict(parent='lower_torso', joint='hip_L', pivot=[73.9, 42.0], z=25,
      joints={'knee': [62.8, 279.6]}),
  'thigh_R': dict(parent='lower_torso', joint='hip_R', pivot=[49.4, 42.1], z=23,
      joints={'knee': [60.4, 279.5]}),
  'calf_L': dict(parent='thigh_L', joint='knee', pivot=[36.9, 29.0], z=24,
      joints={'ankle': [37, 246]}),
  'calf_R': dict(parent='thigh_R', joint='knee', pivot=[43.7, 28.6], z=22,
      joints={'ankle': [43, 246]}),
  'shoe_L': dict(parent='calf_L', joint='ankle', pivot=[78, 22], z=21, joints={}),
  'shoe_R': dict(parent='calf_R', joint='ankle', pivot=[32, 22], z=21, joints={}),
 },
 neutral_angles=dict(upper_arm_L=11, upper_arm_R=-11, forearm_L=-4, forearm_R=4,
                     thigh_L=2, thigh_R=-2, calf_L=1, calf_R=-1),
 hand_swaps={
  'relaxed': dict(pivot=[112, 18], dir=[-85, 55], scale=0.72),
  'fist':    dict(pivot=[14, 40],  dir=[55, -8],  scale=0.76),
  'point':   dict(pivot=[16, 38],  dir=[115, -6], scale=0.68),
  'grip':    dict(pivot=[16, 42],  dir=[70, 6],   scale=0.74),
  'open':    dict(pivot=[20, 55],  dir=[95, -18], scale=0.70),
  'gesture': dict(pivot=[22, 62],  dir=[85, -38], scale=0.70)},
 mouth_swaps={k: dict(pivot=[65, 44], scale=0.58)
              for k in ('rest', 'smile', 'A', 'O', 'E', 'FV')},
 eye_swaps={},
 underlaps={
  'waist': dict(piece='upper_torso', r=10, color=[243, 205, 182]),
  'shoulder_L': dict(piece='upper_arm_L', r=24, color=[243, 205, 182]),
  'shoulder_R': dict(piece='upper_arm_R', r=24, color=[243, 205, 182]),
  'elbow_L': dict(piece='forearm_L', r=19, color=[243, 205, 182]),
  'elbow_R': dict(piece='forearm_R', r=19, color=[243, 205, 182]),
  'wrist_L': dict(piece='hand_L', r=14, color=[243, 205, 182]),
  'wrist_R': dict(piece='hand_R', r=14, color=[243, 205, 182]),
  'hip_L': dict(piece='thigh_L', r=46, color=[214, 160, 132]),
  'hip_R': dict(piece='thigh_R', r=46, color=[214, 160, 132]),
  'knee_L': dict(piece='calf_L', r=15, color=[214, 160, 132]),
  'knee_R': dict(piece='calf_R', r=15, color=[214, 160, 132]),
  'ankle_L': dict(piece='shoe_L', r=15, color=[243, 205, 182]),
  'ankle_R': dict(piece='shoe_R', r=15, color=[243, 205, 182]),
  'neck_base': dict(piece='neck', r=42, color=[243, 205, 182]),
  'head_base': dict(piece='head', r=36, color=[243, 205, 182]),
  'pelvis': dict(piece='lower_torso', r=14, color=[214, 160, 132])},
 rom_deg={'upper_arm': [-170, 60], 'forearm': [-150, 10], 'thigh': [-70, 45],
          'calf': [0, 120], 'head': [-28, 28], 'upper_torso': [-24, 24]},
),
'sable': dict(
 name='sable-golden', source_sha256=META['source_sha256'] if CHAR == 'sable' else None,
 canvas=[1080, 1350], chowder_outfit=dict(default=True, pattern='snow-leopard', seed=19, mode='unmoving-plaid-print', pattern_scale='DEFAULT pixel sizing (owner Dec20 15:40 CST): cold-open rig-units x SPEC scale, snow-leopard blotch clusters step46 at baked-print scale rgb130,126,134, baked blotches removed to clean plate, screen-fixed visible slide (owner Dec20 15:56 CST); Velvet cheetah/Roxie tiger perfect as-is; never bigger/smaller/different unless owner orders', source='owner Dec20 14:46 CST moving Chowder pattern on clothes, screen-space identity print seed19, baked print removed, shadow/linework kept', identity_locked=True), scale=0.92, ground_y=1207, fps=24, on_twos=True,
 pelvis_default=[587, 843], ankle_dx=78, ankle_dy=368, hand_inset=26,
 skin=[196, 128, 84], skin_d=[160, 98, 62], outfit='leopard',
 pieces={
  'lower_torso': dict(parent=None, pivot=[120, 82], z=41,
      joints={'waist': [120, 18], 'hip_L': [58, 82], 'hip_R': [182, 82],
              'ring_L': [58, 35], 'ring_R': [182, 35]}),
  'upper_torso': dict(parent='lower_torso', joint='waist', pivot=[114, 278], z=40,
      joints={'neck_base': [114, 107], 'shoulder_L': [18.4, 90.3],  # seated 45px: neck_base 15.4px below shoulder line = Roxie standard
              'shoulder_R': [209.4, 90.6], 'ring': [114, 193]}),
  'neck': dict(parent='upper_torso', joint='neck_base', pivot=[56, 96], z=35,
      joints={'head_base': [56.6, 14.7]}),
  'head': dict(parent='neck', joint='head_base', pivot=[129, 215], z=60,
      joints={'mouth': [129, 175], 'eye_L': [96, 126], 'eye_R': [159, 126],
              'hair_back': [129, 45], 'hair_front': [129, 12]}),
  'back_hair': dict(parent='head', joint='hair_back', pivot=[126, 60], z=5, joints={}),
  'front_hair': dict(parent='head', joint='hair_front', pivot=[113, 30], z=70, joints={}),
  'straps': dict(parent=None, pivot=[99, 16], z=44, joints={},
      anchors={'top': [99, 16], 'ring_L': [20, 138], 'ring_R': [177, 138]}),
  'upper_arm_L': dict(parent='upper_torso', joint='shoulder_L', pivot=[102.2, 35.4], z=48,
      joints={'elbow': [27.5, 159.1]}),  # sensed distal centroid (was 37.0, 9.5px off centerline)
  'upper_arm_R': dict(parent='upper_torso', joint='shoulder_R', pivot=[18.6, 35.7], z=48,
      joints={'elbow': [92.1, 159.7]}),  # sensed distal centroid (was 82.0, 10.1px off centerline)
  'forearm_L': dict(parent='upper_arm_L', joint='elbow', pivot=[75.5, 26.2], z=47,  # sensed prox centroid x; behind bicep, arm chain front of torso (owner Dec20 16:56)
      joints={'wrist': [16, 138]}),
  'forearm_R': dict(parent='upper_arm_R', joint='elbow', pivot=[25.2, 25.7], z=47,  # sensed prox centroid x; behind bicep, arm chain front of torso (owner Dec20 16:56)
      joints={'wrist': [85, 138]}),
  'thigh_L': dict(parent='lower_torso', joint='hip_L', pivot=[78.8, 41.7], z=25,
      joints={'knee': [57.2, 250.8]}),
  'thigh_R': dict(parent='lower_torso', joint='hip_R', pivot=[32.5, 41.7], z=23,
      joints={'knee': [55.7, 250.5]}),
  'calf_L': dict(parent='thigh_L', joint='knee', pivot=[36.7, 20.1], z=24,
      joints={'ankle': [38, 189]}),
  'calf_R': dict(parent='thigh_R', joint='knee', pivot=[39.5, 19.5], z=22,
      joints={'ankle': [38, 189]}),
  'shoe_L': dict(parent='calf_L', joint='ankle', pivot=[58.8, 18.9], z=21, joints={}),
  'shoe_R': dict(parent='calf_R', joint='ankle', pivot=[31.3, 18.3], z=21, joints={}),
 },
 neutral_angles=dict(upper_arm_L=-10, upper_arm_R=8, forearm_L=-5, forearm_R=7,
                     thigh_L=0, thigh_R=0, calf_L=0, calf_R=0),
 hand_swaps={
  'relaxed': dict(pivot=[88, 16], dir=[-70, 58], scale=0.75),
  'fist':    dict(pivot=[30, 72], dir=[6, -55],  scale=0.80),
  'point':   dict(pivot=[96, 22], dir=[-82, 34], scale=0.72),
  'grip':    dict(pivot=[74, 20], dir=[-52, 30], scale=0.76),
  'open':    dict(pivot=[46, 88], dir=[4, -70],  scale=0.78),
  'gesture': dict(pivot=[20, 66], dir=[58, -42], scale=0.76)},
 mouth_swaps={k: dict(pivot=[49, 40], scale=0.54)
              for k in ('rest', 'A', 'O', 'E', 'U', 'FV')},
 eye_swaps={'open': dict(pivot=[54, 57], scale=0.54),
            'closed': dict(pivot=[61, 59], scale=0.54),
            'wink': dict(pivot=[63, 52], scale=0.54),
            'side': dict(pivot=[43, 55], scale=0.54)},
 underlaps={
  'waist': dict(piece='upper_torso', r=52, color=[196, 128, 84]),
  'shoulder_L': dict(piece='upper_arm_L', r=22, color=[196, 128, 84]),
  'shoulder_R': dict(piece='upper_arm_R', r=22, color=[196, 128, 84]),
  'elbow_L': dict(piece='forearm_L', r=17, color=[196, 128, 84]),
  'elbow_R': dict(piece='forearm_R', r=17, color=[196, 128, 84]),
  'wrist_L': dict(piece='hand_L', r=12, color=[196, 128, 84]),
  'wrist_R': dict(piece='hand_R', r=12, color=[196, 128, 84]),
  'hip_L': dict(piece='thigh_L', r=42, color=[160, 98, 62]),
  'hip_R': dict(piece='thigh_R', r=42, color=[160, 98, 62]),
  'knee_L': dict(piece='calf_L', r=13, color=[160, 98, 62]),
  'knee_R': dict(piece='calf_R', r=13, color=[160, 98, 62]),
  'ankle_L': dict(piece='shoe_L', r=13, color=[196, 128, 84]),
  'ankle_R': dict(piece='shoe_R', r=13, color=[196, 128, 84]),
  'neck_base': dict(piece='neck', r=38, color=[196, 128, 84]),
  'head_base': dict(piece='head', r=32, color=[196, 128, 84]),
  'pelvis': dict(piece='lower_torso', r=36, color=[160, 98, 62])},
 rom_deg={'upper_arm': [-170, 60], 'forearm': [-150, 10], 'thigh': [-70, 45],
          'calf': [0, 120], 'head': [-28, 28], 'upper_torso': [-24, 24]},
)}
SPEC = SPECS[CHAR]
SEG = {}
for nm, p in SPEC['pieces'].items():
    for jn, jl in p['joints'].items():
        SEG[f'{nm}->{jn}'] = round(math.dist(p['pivot'], jl), 1)
SPEC['segment_lengths_pivot_to_pivot'] = SEG

IMG = {}
def load(name):
    if name not in IMG:
        im = np.asarray(Image.open(f'{ROOT}/parts/{name}.png').convert('RGBA')).astype(np.float64)
        a = im[..., 3] / 255.0
        interior = a > 0.92
        if interior.any() and (~interior & (a > 0.02)).any():
            _, idx = ndimage.distance_transform_edt(~interior, return_indices=True)
            edge = (~interior) & (a > 0.02)
            im[..., :3][edge] = im[..., :3][idx[0][edge], idx[1][edge]]
        # feathered swap patches keep their ramp; other pieces sharpen AA
        if not name.startswith(('mouth_', 'eye_')):
            im[..., 3] = np.clip((a - 0.45) / 0.55, 0, 1) * 255.0
        # 3px transparent pad: tight stored bbox can touch art at the border;
        # transforms() shifts by -PAD so spec pivots stay sheet-measured.
        IMG[name] = np.pad(im, ((3, 3), (3, 3), (0, 0)))
    return IMG[name]

def mat(tx=0, ty=0, deg=0, sx=1, sy=1):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    return np.array([[c * sx, -s * sy, tx], [s * sx, c * sy, ty], [0, 0, 1.0]])

def apply(M, pt):
    v = M @ np.array([pt[0], pt[1], 1.0]); return v[:2]

class Pose:
    def __init__(self, **kw):
        self.pelvis = kw.get('pelvis', tuple(SPEC['pelvis_default']))
        self.angles = dict(lower_torso=0, upper_torso=0, neck=0, head=0,
                           back_hair=0, front_hair=0, necklace=0, straps=0,
                           upper_arm_L=0, upper_arm_R=0, forearm_L=0, forearm_R=0,
                           thigh_L=0, thigh_R=0, calf_L=0, calf_R=0, shoe_L=0, shoe_R=0)
        self.angles.update(SPEC['neutral_angles'])
        self.angles.update(kw.get('angles', {}))
        self.hand_L = kw.get('hand_L', 'relaxed'); self.hand_R = kw.get('hand_R', 'relaxed')
        self.hand_ang_L = kw.get('hand_ang_L', -25); self.hand_ang_R = kw.get('hand_ang_R', 25)
        self.mouth = kw.get('mouth', 'rest')
        self.eye_L = kw.get('eye_L'); self.eye_R = kw.get('eye_R')  # None = head's own eyes
        self.ankle_L = kw.get('ankle_L'); self.ankle_R = kw.get('ankle_R')
        self.wrist_L = kw.get('wrist_L'); self.wrist_R = kw.get('wrist_R')
        # arms front of torso top layer default; behind only on purpose
        self.arms_behind = kw.get('arms_behind', False)
        self.arms_behind_L = kw.get('arms_behind_L')
        self.arms_behind_R = kw.get('arms_behind_R')

def _similarity(src, dst):
    """Least-squares similarity src->dst (uniform scale+rotation+translation,
    no shear). Returns 3x3, residuals px."""
    src = np.array(src, float); dst = np.array(dst, float)
    cs, cd = src.mean(0), dst.mean(0)
    X, Y = src - cs, dst - cd
    Hm = X.T @ Y
    U, S, Vt = np.linalg.svd(Hm)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1, d]) @ U.T
    scale = (S[0] + d * S[1]) / (X ** 2).sum()
    t = cd - scale * (R @ cs)
    M = np.eye(3); M[:2, :2] = scale * R; M[:2, 2] = t
    resid = np.linalg.norm((M[:2, :2] @ src.T).T + t - dst, axis=1)
    return M, resid

def transforms(pose):
    ang = dict(pose.angles)
    W = {}; leg_scale = {}
    def compute(name):
        if name in W: return W[name]
        p = SPEC['pieces'][name]
        sy = leg_scale.get(name, 1.0)
        if p['parent'] is None:
            M = mat(pose.pelvis[0], pose.pelvis[1], ang.get(name, 0)) @ mat(-p['pivot'][0], -p['pivot'][1])
        else:
            par = SPEC['pieces'][p['parent']]
            M = (compute(p['parent']) @ mat(*par['joints'][p['joint']])
                 @ mat(deg=ang.get(name, 0), sy=sy) @ mat(-p['pivot'][0], -p['pivot'][1]))
        W[name] = M; return M
    for n in SPEC['pieces']: compute(n)
    for side in ('L', 'R'):  # leg aim: planted heels
        tgt = getattr(pose, f'ankle_{side}')
        if tgt is not None:
            hip = apply(W['lower_torso'], SPEC['pieces']['lower_torso']['joints'][f'hip_{side}'])
            tp = SPEC['pieces'][f'thigh_{side}']; cp = SPEC['pieces'][f'calf_{side}']
            l1 = math.dist(tp['pivot'], tp['joints']['knee']); l2 = math.dist(cp['pivot'], cp['joints']['ankle'])
            d = np.array(tgt, float) - hip; dist = np.linalg.norm(d)
            a1 = math.degrees(math.atan2(d[0], d[1]))
            d1 = np.array(tp['joints']['knee']) - np.array(tp['pivot'])
            drawn1 = math.degrees(math.atan2(d1[0], d1[1]))
            d2 = np.array(cp['joints']['ankle']) - np.array(cp['pivot'])
            drawn2 = math.degrees(math.atan2(d2[0], d2[1]))
            pelvis_ang = ang['lower_torso']
            ang[f'thigh_{side}'] = drawn1 - a1 - pelvis_ang
            ang[f'calf_{side}'] = drawn2 - a1 - pelvis_ang - ang[f'thigh_{side}']
            leg_scale[f'thigh_{side}'] = leg_scale[f'calf_{side}'] = min(1.0, dist / (l1 + l2))
            ang[f'shoe_{side}'] = pose.angles.get(f'shoe_{side}', 0) - pelvis_ang - ang[f'thigh_{side}'] - ang[f'calf_{side}']
    for side in ('L', 'R'):  # arm aim: pole IK, elbows out/down
        tgt = getattr(pose, f'wrist_{side}')
        if tgt is not None:
            sh = apply(W['upper_torso'], SPEC['pieces']['upper_torso']['joints'][f'shoulder_{side}'])
            up = SPEC['pieces'][f'upper_arm_{side}']; fo = SPEC['pieces'][f'forearm_{side}']
            l1 = math.dist(up['pivot'], up['joints']['elbow']); l2 = math.dist(fo['pivot'], fo['joints']['wrist'])
            d = np.array(tgt, float) - sh; dist = min(np.linalg.norm(d), (l1 + l2) * 0.999)
            unit = d / np.linalg.norm(d)
            a = (l1**2 - l2**2 + dist**2) / (2 * dist); h = math.sqrt(max(l1**2 - a**2, 0))
            perp = np.array([-unit[1], unit[0]])
            pole = np.array([-1.0, 0.35]) if side == 'L' else np.array([1.0, 0.35])
            if np.dot(perp, pole) < 0: perp = -perp
            elbow = sh + a * unit + h * perp
            a1 = math.degrees(math.atan2((elbow - sh)[0], (elbow - sh)[1]))
            a2 = math.degrees(math.atan2((np.array(tgt) - elbow)[0], (np.array(tgt) - elbow)[1]))
            d1 = np.array(up['joints']['elbow']) - np.array(up['pivot'])
            drawn1 = math.degrees(math.atan2(d1[0], d1[1]))
            d2 = np.array(fo['joints']['wrist']) - np.array(fo['pivot'])
            drawn2 = math.degrees(math.atan2(d2[0], d2[1]))
            parent_ang = ang['lower_torso'] + ang['upper_torso']
            ang[f'upper_arm_{side}'] = drawn1 - a1 - parent_ang
            ang[f'forearm_{side}'] = drawn2 - a2 - parent_ang - ang[f'upper_arm_{side}']
    W = {}
    for n in SPEC['pieces']: compute(n)
    if 'straps' in SPEC['pieces']:  # floating peg: average torso/pelvis frames
        anch = SPEC['pieces']['straps']['anchors']
        src = [anch['top'], anch['ring_L'], anch['ring_R']]
        dst = [apply(W['upper_torso'], SPEC['pieces']['upper_torso']['joints']['ring']),
               apply(W['lower_torso'], SPEC['pieces']['lower_torso']['joints']['ring_L']),
               apply(W['lower_torso'], SPEC['pieces']['lower_torso']['joints']['ring_R'])]
        W['straps'], resid = _similarity(src, dst)
        W['_straps_resid'] = resid
    for side in ('L', 'R'):
        hs = SPEC['hand_swaps'][getattr(pose, f'hand_{side}')]
        fo = SPEC['pieces'][f'forearm_{side}']
        flip = -1 if side == 'R' else 1
        dvec = np.array(hs['dir'], float); dvec[0] *= flip
        drawn = math.degrees(math.atan2(dvec[0], dvec[1]))
        fore_world = ang['lower_torso'] + ang['upper_torso'] + ang[f'upper_arm_{side}'] + ang[f'forearm_{side}']
        d2 = np.array(fo['joints']['wrist']) - np.array(fo['pivot'])
        fore_dir = math.degrees(math.atan2(d2[0], d2[1])) - fore_world
        rot = drawn - fore_dir - getattr(pose, f'hand_ang_{side}') - fore_world
        dn = dvec / np.linalg.norm(dvec)
        inset = dn * SPEC['hand_inset']
        W[f'hand_{side}'] = (W[f'forearm_{side}'] @ mat(*fo['joints']['wrist'])
                             @ mat(deg=rot, sx=hs['scale'] * flip, sy=hs['scale'])
                             @ mat(-hs['pivot'][0] - inset[0] * flip, -hs['pivot'][1] - inset[1]))
    ms = SPEC['mouth_swaps'][pose.mouth]
    W['mouth'] = (W['head'] @ mat(*SPEC['pieces']['head']['joints']['mouth'])
                  @ mat(sx=ms['scale'], sy=ms['scale']) @ mat(-ms['pivot'][0], -ms['pivot'][1]))
    for side in ('L', 'R'):
        eye = getattr(pose, f'eye_{side}')
        if eye and SPEC['eye_swaps']:
            es = SPEC['eye_swaps'][eye]
            flip = -1 if side == 'R' else 1
            W[f'eye_{side}'] = (W['head'] @ mat(*SPEC['pieces']['head']['joints'][f'eye_{side}'])
                                @ mat(sx=es['scale'] * flip, sy=es['scale'])
                                @ mat(-es['pivot'][0], -es['pivot'][1]))
    for k in list(W):
        if not k.startswith('_'):
            W[k] = W[k] @ mat(-3, -3)
    return W, ang

def warp_layer(img_rgba, M_rig, canvas):
    S = SPEC['scale']
    M = np.diag([S, S, 1.0]) @ M_rig
    h, w = img_rgba.shape[:2]
    corners = [apply(M, p) for p in [(0, 0), (w, 0), (0, h), (w, h)]]
    xs = [c[0] for c in corners]; ys = [c[1] for c in corners]
    x0, x1 = max(0, int(math.floor(min(xs))) - 2), min(canvas[0], int(math.ceil(max(xs))) + 2)
    y0, y1 = max(0, int(math.floor(min(ys))) - 2), min(canvas[1], int(math.ceil(max(ys))) + 2)
    if x1 <= x0 or y1 <= y0: return None
    m = np.linalg.inv(M)
    A = np.array([[m[1, 1], m[1, 0]], [m[0, 1], m[0, 0]]])
    off = np.array([m[1, 0] * x0 + m[1, 1] * y0 + m[1, 2],
                    m[0, 0] * x0 + m[0, 1] * y0 + m[0, 2]])
    premul = img_rgba.copy(); premul[..., :3] *= (img_rgba[..., 3:4] / 255.0)
    out = np.zeros((y1 - y0, x1 - x0, 4))
    for ch in range(4):
        out[..., ch] = ndimage.affine_transform(premul[..., ch], A, offset=off,
                                                 output_shape=(y1 - y0, x1 - x0), order=3, mode='constant')
    out[..., 3] = np.clip(out[..., 3], 0, 255)
    return out, (x0, y0, x1, y1)

def composite(base_rgba_f, layer):
    if layer is None: return base_rgba_f
    lay, (x0, y0, x1, y1) = layer
    a = (lay[..., 3:4] / 255.0)
    base_rgba_f[y0:y1, x0:x1, :3] = lay[..., :3] + base_rgba_f[y0:y1, x0:x1, :3] * (1 - a)
    base_rgba_f[y0:y1, x0:x1, 3:4] = lay[..., 3:4] + base_rgba_f[y0:y1, x0:x1, 3:4] * (1 - a)
    return base_rgba_f

def underlap_img(r, color):
    d = int(r * 2 + 8)
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.ellipse([4, 4, d - 4, d - 4], fill=tuple(color) + (255,), outline=(96, 52, 34, 255), width=2)
    im = im.filter(ImageFilter.GaussianBlur(2.0))
    return np.asarray(im).astype(np.float64), d / 2

UNDER = {k: underlap_img(v['r'], v['color']) for k, v in SPEC['underlaps'].items()}
JOINT_OF_PIECE = {}
for jn, u in SPEC['underlaps'].items(): JOINT_OF_PIECE[u['piece']] = jn

# CHOWDER IDENTITY LOCK (owner Dec20 13:07 CST): exact cold-open pattern
# layer only (seed19, 300, rx7-16, ry5-11, x0.93) over her own outfit
# print/color. Never randomize/densify/recolor unless owner orders it.
def _spots(canvas, seed=19):
    im = Image.new('L', canvas, 0); dr = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for _ in range(int(300 * canvas[0] * canvas[1] / (1080 * 1350)) + 60):
        cx, cy = rng.uniform(0, canvas[0]), rng.uniform(0, canvas[1])
        rx, ry = rng.uniform(7, 16), rng.uniform(5, 11)
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    return np.asarray(im) > 0
SPOTS = _spots(tuple(SPEC['canvas']))
_SPOTS_CACHE = {tuple(SPEC['canvas']): SPOTS}
def chowder_spots(canvas):
    # compat: identity Unmoving Plaid print pattern, screen-space.
    return chowder_pattern(canvas)


# CHOWDER UNMOVING PLAID PRINT (owner Dec 20 14:46 CST): the pattern ON
# her clothes is screen-space. Baked print is removed to a clean plate
# (base colour + cel shadow + linework kept), then her identity print
# (Velvet yellow cheetah / Roxie orange tiger / Sable white snow-leopard,
# seed 19) is laid in SCREEN coordinates masked to the outfit, shaded by
# the clean plate so shadows/linework stay over it. Body moves, pattern
# does not: clothes move through the pattern. Never randomize/recolor
# identity unless owner orders it. Scenes compositing a sub-canvas must
# pass spots=chowder_pattern(final_canvas)[y0:y1, x0:x1] so the pattern
# stays fixed to the final frame, not to the character.
_CHOWDER_MARK = {'cheetah': (np.array([62., 34, 12]), 0.92),
                 'tiger': (np.array([38., 20, 10]), 0.90),
                 'snow-leopard': (np.array([130., 126, 134]), 0.94)}  # measured baked rgb, full strength: 0.66 alpha washed it invisible in motion (owner Dec20 15:56 CST)
# PATTERN SCALE LAW (owner Dec 20 15:13 CST): pattern feature size is
# measured from the cold-open outfit art itself (baked print in torso
# pieces: Velvet spot median ~12px wide, Roxie stripe ~10px, Sable spot
# ~8-9px, in piece/rig units) and expressed in RIG UNITS multiplied by
# SPEC['scale'], so the print is the same size relative to her outfit
# at any render/shot scale, for any texture/pattern/colour/outfit.
# Never absolute canvas pixels: that made spots 16-34px wide (2.5x too
# big) and bigger still relative to the outfit in small-in-frame shots.
_CHOWDER_SCALE = {'cheetah': dict(step=30.0, rx=(3.5, 7.0), ry=(2.5, 5.0)),
                  'snow-leopard': dict(step=46.0, ring=(5.0, 7.0), dot=(1.2, 2.0)),
                  'tiger': dict(period=34.0, width=9.0)}
def chowder_pattern(canvas, kind=None, scale=None):
    canvas = tuple(canvas); kind = kind or SPEC['chowder_outfit']['pattern']
    s = float(SPEC['scale'] if scale is None else scale)
    if s < 0.65:  # supersample so small-shot coverage does not inflate
        big = _chowder_pattern_raw((canvas[0] * 2, canvas[1] * 2), kind, s * 2)
        return big.reshape(canvas[1], 2, canvas[0], 2).mean(axis=(1, 3)) > 0.5
    return _chowder_pattern_raw(canvas, kind, s)
def _chowder_pattern_raw(canvas, kind, s):
    h, w = canvas[1], canvas[0]
    if kind == 'tiger':
        p = _CHOWDER_SCALE['tiger']; period, width = p['period'] * s, p['width'] * s
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        phase = yy + 8 * s * np.sin(xx / (48.0 * s)) + 4.5 * s * np.sin((xx + yy) / (31.0 * s))
        return np.mod(phase, period) < width
    p = _CHOWDER_SCALE.get(kind, _CHOWDER_SCALE['cheetah'])
    im = Image.new('L', canvas, 0); dr = ImageDraw.Draw(im)
    rng = np.random.default_rng(19); step = p['step'] * s
    if kind == 'snow-leopard':
        # SABLE (owner Dec20 15:56 CST 'pattern not moving'): her baked
        # outfit print is LARGE grey snow-leopard blotches (~18-28 rig
        # units), not tiny dots. Tiny rosettes on top of un-removed baked
        # blotches read as print glued to the body. Print = irregular
        # blotch clusters at baked scale, seed 19, coverage ~0.10.
        for gy in np.arange(-step, h + step, step):
            for gx in np.arange(-step, w + step, step):
                cx = gx + rng.uniform(6 * s, step - 6 * s)
                cy = gy + rng.uniform(6 * s, step - 6 * s)
                for _ in range(int(rng.integers(3, 7))):
                    dx = cx + rng.uniform(-8, 8) * s
                    dy = cy + rng.uniform(-6, 6) * s
                    rx, ry = rng.uniform(3.5, 8.5) * s, rng.uniform(2.5, 6.0) * s
                    dr.ellipse([dx - rx, dy - ry, dx + rx, dy + ry], fill=255)
                if rng.uniform() < 0.6:  # satellite blotch
                    dx, dy = cx + rng.uniform(-16, 16) * s, cy + rng.uniform(-13, 13) * s
                    rx, ry = rng.uniform(2.0, 4.5) * s, rng.uniform(1.6, 3.5) * s
                    dr.ellipse([dx - rx, dy - ry, dx + rx, dy + ry], fill=255)
        return np.asarray(im) > 0
    for gy in np.arange(-step, h + step, step):
        for gx in np.arange(-step, w + step, step):
            cx = gx + rng.uniform(3 * s, step - 3 * s); cy = gy + rng.uniform(3 * s, step - 3 * s)
            rx, ry = rng.uniform(*p['rx']) * s, rng.uniform(*p['ry']) * s
            dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
            if rng.uniform() < 0.55:  # satellite spot, cheetah/leopard cluster
                dr.ellipse([cx + rx, cy - ry * 0.4, cx + rx + rng.uniform(2, 4) * s,
                            cy + rng.uniform(1.5, 3.5) * s], fill=255)
    return np.asarray(im) > 0
def _apply_chowder(base, outfit_mask, canvas, spots):
    kind = SPEC['chowder_outfit']['pattern']
    if not outfit_mask.any(): return base, spots
    rgb = base[..., :3]
    ys, xs = np.where(outfit_mask)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = rgb[y0:y1, x0:x1]; msub = outfit_mask[y0:y1, x0:x1]
    div, msz = (6, 15) if kind == 'snow-leopard' else (3, 9)  # sable baked blotches are large; small median left them as cow-print remnants
    small = np.asarray(Image.fromarray(np.clip(sub, 0, 255).astype(np.uint8)).resize(
        (max(8, (x1 - x0) // div), max(8, (y1 - y0) // div)), Image.BILINEAR)).astype(float)
    med_s = np.stack([ndimage.median_filter(small[..., c], size=msz, mode='nearest')
                      for c in range(3)], axis=2)
    med = np.asarray(Image.fromarray(np.clip(med_s, 0, 255).astype(np.uint8)).resize(
        (x1 - x0, y1 - y0), Image.BILINEAR)).astype(float)
    if kind == 'snow-leopard':
        # large baked blotches survive a median; estimate local background
        # (white top -> grey shadow bottom) by block 92nd percentile
        grey = sub.mean(axis=2); sat = sub.max(axis=2) - sub.min(axis=2)
        bh, bw = max(4, sub.shape[0] // 24), max(4, sub.shape[1] // 24)
        blocks = np.zeros((bh, bw))
        for by in range(bh):
            for bx in range(bw):
                cell = grey[by * 24:(by + 1) * 24, bx * 24:(bx + 1) * 24]
                cm = msub[by * 24:(by + 1) * 24, bx * 24:(bx + 1) * 24]
                blocks[by, bx] = np.percentile(cell[cm], 92) if cm.sum() > 20 else 235
        bg_est = np.asarray(Image.fromarray(blocks.astype(np.uint8)).resize(
            (sub.shape[1], sub.shape[0]), Image.BILINEAR)).astype(float)
        bg_est = ndimage.gaussian_filter(bg_est, 10)
        baked = ndimage.binary_dilation(
            msub & (grey < bg_est - 20) & (sat < 70), iterations=1) & msub
        clean = sub.copy()
        clean[baked] = (bg_est[..., None] * np.array([1.0, 0.99, 1.02]))[baked]
        med = clean
    else:
        baked = ndimage.binary_dilation(
            msub & (sub.mean(axis=2) < med.mean(axis=2) - 26), iterations=1) & msub
        clean = sub.copy(); clean[baked] = med[baked]  # clean plate: base+shadow
    rgb[y0:y1, x0:x1] = clean
    if spots is None: spots = chowder_pattern(canvas, kind)
    pat = spots & outfit_mask
    color, alpha = _CHOWDER_MARK[kind]
    shade = np.clip(clean.mean(axis=2) / max(np.median(clean[msub].mean(axis=1)), 1), 0.55, 1.05)
    full = np.ones(canvas[::-1]); full[y0:y1, x0:x1] = shade
    rgb[pat] = rgb[pat] * (1 - alpha) + (color[None, None, :] * full[..., None])[pat] * alpha
    return base, spots

# VISIBLE-OUTFIT MASK LAW (owner Dec20 15:56 CST): pattern/masking lives
# BEHIND/WITHIN clothing only, never covering rig/body parts. Owner map
# stamped in z-order as pieces composite: 1 = outfit fill is topmost
# visible surface, 2 = body/hair/hand/ink/other is topmost. Mask is
# owner==1 minus dilated ink, so an arm/hand/hair over the outfit is
# never spotted. Union-of-torso mask + post-composite stamp is banned.
def _stamp_owner(owner, layer, outfit_sub=None):
    if layer is None: return owner
    lay, (x0, y0, x1, y1) = layer
    vis = lay[..., 3] > 128
    sub = owner[y0:y1, x0:x1]
    sub[vis] = 2
    if outfit_sub is not None:
        sub[vis & outfit_sub] = 1
    owner[y0:y1, x0:x1] = sub
    return owner

def _visible_outfit_mask(base, owner):
    mask = owner == 1
    a = base[..., 3] / 255.0
    rgb = np.where(a[..., None] > 0.05, base[..., :3] / np.maximum(a[..., None], 0.05), 0)
    ink = (rgb.mean(axis=2) < 70) & (a > 0.5)
    if ink.any():
        mask &= ~ndimage.binary_dilation(ink, iterations=1)
    return mask


# ARMS-FRONT LAW (owner Dec20 16:56 CST, Cape Jones rule): upper arms/
# biceps, forearms and hands in front of the torso stay TOP layer, never
# phase beneath the torso. Forearm behind bicep at elbow (Sable standard)
# but whole arm chain in front of torso stack (max z44): forearm 47,
# upper_arm 48, hand 50. Only Pose(arms_behind=True / arms_behind_L/R)
# puts an arm behind her on purpose: hand 16, forearm 17, upper_arm 18.
ARM_Z_FRONT = dict(forearm=47, upper_arm=48, hand=50)
ARM_Z_BEHIND = dict(hand=16, forearm=17, upper_arm=18)
def arm_zmap(pose, zmap=None):
    zmap = dict(zmap) if zmap else {n: p['z'] for n, p in SPEC['pieces'].items()}
    for side in ('L', 'R'):
        behind = getattr(pose, f'arms_behind_{side}', None)
        if behind is None: behind = getattr(pose, 'arms_behind', False)
        z = ARM_Z_BEHIND if behind else ARM_Z_FRONT
        zmap[f'upper_arm_{side}'] = z['upper_arm']
        zmap[f'forearm_{side}'] = z['forearm']
        zmap[f'hand_{side}'] = z['hand']
    return zmap

def render_character(pose, canvas=None, spots=None, return_mask=False, chowder=None, return_owner=False):
    canvas = canvas or tuple(SPEC['canvas'])
    W, ang = transforms(pose)
    zmap = arm_zmap(pose)
    zmap.update(mouth=65)
    if 'eye_L' in W: zmap['eye_L'] = 63
    if 'eye_R' in W: zmap['eye_R'] = 63
    order = sorted(zmap, key=lambda n: zmap[n])
    base = np.zeros((canvas[1], canvas[0], 4))
    outfit_mask = np.zeros((canvas[1], canvas[0]), bool)  # union, diagnostics only
    owner = np.zeros((canvas[1], canvas[0]), np.int8)
    for name in order:
        if name in JOINT_OF_PIECE:
            jn = JOINT_OF_PIECE[name]; uimg, uc = UNDER[jn]
            p = SPEC['pieces'].get(name)
            if p and p['parent']:
                par = SPEC['pieces'][p['parent']]
                jw = apply(W[p['parent']], par['joints'][p['joint']])
                M = mat(jw[0], jw[1]) @ mat(-uc, -uc)
            elif p:
                jw = apply(W[name], p['pivot']); M = mat(jw[0], jw[1]) @ mat(-uc, -uc)
            else:
                side = name[-1]; fo = SPEC['pieces'][f'forearm_{side}']
                jw = apply(W[f'forearm_{side}'], fo['joints']['wrist'])
                M = mat(jw[0], jw[1]) @ mat(-uc, -uc)
            _ul = warp_layer(uimg, M, canvas)
            owner = _stamp_owner(owner, _ul)
            base = composite(base, _ul)
        if name in SPEC['pieces']:
            img_name = name
        elif name.startswith('hand'):
            img_name = f"hand_{getattr(pose, name)}"
        elif name.startswith('eye'):
            img_name = f"eye_{getattr(pose, name)}"
        else:
            img_name = f"mouth_{pose.mouth}"
        layer = warp_layer(load(img_name), W[name], canvas)
        if name in ('upper_torso', 'lower_torso') and layer is not None:
            lay, (x0, y0, x1, y1) = layer
            a = lay[..., 3] / 255.0
            rgb = np.where(a[..., None] > 0.05, lay[..., :3] / np.maximum(a[..., None], 0.05), 0)
            if SPEC['outfit'] == 'tiger':
                outfit = (rgb[..., 0] > 150) & (rgb[..., 1] > 70) & (rgb[..., 1] < 175) \
                    & (rgb[..., 2] < 125) & (a > 0.6)
            else:
                outfit = (rgb.min(axis=2) > 145) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 70) & (a > 0.6)
            outfit_mask[y0:y1, x0:x1] |= outfit
            owner = _stamp_owner(owner, layer, outfit)
        else:
            owner = _stamp_owner(owner, layer)
        base = composite(base, layer)
    # Chowder texture attached to model by default (owner Dec20): caller
    # never attaches it; chowder=False is the only opt-out (owner order).
    if chowder is None: chowder = SPEC.get('chowder_outfit', {}).get('default', True)
    outfit_mask = _visible_outfit_mask(base, owner)
    if chowder:
        base, spots = _apply_chowder(base, outfit_mask, canvas, spots)
    elif spots is None:
        spots = chowder_pattern(canvas)
    if return_mask:
        if return_owner:
            return base, outfit_mask, spots, W, ang, owner
        return base, outfit_mask, spots, W, ang
    return base

def club_bg(canvas, ground_y=None):
    w, h = canvas
    ground_y = SPEC['ground_y'] if ground_y is None else ground_y
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    t = yy / h
    top = np.array([38, 14, 62.]); mid = np.array([86, 30, 116.]); bot = np.array([24, 8, 40.])
    bg = np.where(t[..., None] < 0.72, top + (mid - top) * (t[..., None] / 0.72),
                  mid + (bot - mid) * ((t[..., None] - 0.72) / 0.28))
    cone = np.exp(-((xx - w / 2) / (w * 0.34)) ** 2) * np.clip(1 - t * 0.55, 0, 1)
    bg += cone[..., None] * np.array([70, 34, 88.])
    floor = yy > ground_y + 6
    bg[floor] = bg[floor] * 0.55 + np.array([30, 10, 48.]) * 0.45
    bok = Image.new('L', (w, h), 0); bd = ImageDraw.Draw(bok)
    rng = np.random.default_rng(7)
    for _ in range(46):
        cx, cy, r = rng.uniform(0, w), rng.uniform(0, h * 0.62), rng.uniform(4, 22)
        bd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=int(rng.uniform(40, 130)))
    bok = np.asarray(bok.filter(ImageFilter.GaussianBlur(9))).astype(np.float64) / 255.0
    bg += bok[..., None] * np.array([46, 16, 58.])
    return np.clip(bg, 0, 255)

BG = club_bg(tuple(SPEC['canvas']))

def grade(out, canvas):
    out = np.clip(out, 0, 255) / 255.0
    out = out * out * (3 - 2 * out) * 0.22 + out * 0.78
    h, w = out.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    vig = 1 - 0.34 * np.clip(((xx - w / 2) / (w * 0.72)) ** 2 + ((yy - h / 2) / (h * 0.72)) ** 2, 0, 1)
    return (np.clip(out * vig[..., None], 0, 1) * 255).astype(np.uint8)

def render_scene(pose):
    char = render_character(pose)
    a = char[..., 3:4] / 255.0
    sil = Image.fromarray((char[..., 3]).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    sh = np.asarray(sil).astype(np.float64) / 255.0
    sh = np.roll(sh, 16, axis=0)
    out = BG * (1 - 0.45 * sh[..., None])
    rim = np.roll(sh, -7, axis=1)
    out += rim[..., None] * np.array([52, 8, 44.]) * (1 - a)
    out = char[..., :3] + out * (1 - a)
    return grade(out, tuple(SPEC['canvas']))

def neutral_pose():
    pose = Pose(); px, py = pose.pelvis
    pose.ankle_L = (px - SPEC['ankle_dx'], py + SPEC['ankle_dy'])
    pose.ankle_R = (px + SPEC['ankle_dx'], py + SPEC['ankle_dy'])
    return pose

if __name__ == '__main__':
    json.dump(SPEC, open(f'{ROOT}/{CHAR}-rig-spec.json', 'w'), indent=1)
    print(CHAR, 'segments', SEG)
    pose = neutral_pose()
    Image.fromarray(render_scene(pose)).save(f'{ROOT}/neutral-assembly.png')
    char = render_character(pose)
    a = char[..., 3:4] / 255.0
    white = char[..., :3] + 255 * (1 - a)
    Image.fromarray(np.clip(white, 0, 255).astype(np.uint8)).save(f'{ROOT}/neutral-on-white.png')
    print('neutral saved')
