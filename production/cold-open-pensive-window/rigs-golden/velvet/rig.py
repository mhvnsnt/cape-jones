#!/usr/bin/env python3
"""Velvet golden rig: rig-as-data spec + FK/aim renderer.
Full-canvas premultiplied bicubic affine layers, alpha composite in written z-order.
Angles in degrees, positive = clockwise on screen (y down), 0 = as drawn."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(f'{ROOT}/extract-meta.json'))
SKIN = (166, 96, 62); SKIN_D = (128, 70, 44); INK = (38, 20, 14); HAIR = (62, 34, 24)

# pivot_local: measured grey-dot on art (extract-meta) unless noted measured-geometry.
# joint_local: where child attaches, in this piece's local coords.
SPEC = {
 'name': 'velvet-golden', 'source_sha256': META['source_sha256'],
 'canvas': [1080, 1350],
 'chowder_outfit': dict(default=True, pattern='cheetah', seed=19, mode='unmoving-plaid-print', pattern_scale='cold-open rig-units x SPEC scale (owner Dec20 15:13 CST)', source='owner Dec20 14:46 CST moving Chowder pattern on clothes, screen-space identity print seed19, baked print removed, shadow/linework kept', identity_locked=True),  # owner Dec20: attached to model, always on
 'scale': 0.82, 'ground_y': 1207, 'fps': 24, 'on_twos': True,
 'pieces': {
  'lower_torso': dict(parent=None, pivot=[110.5, 205], z=30,
      joints={'waist': [110.5, 28], 'hip_L': [44.4, 205], 'hip_R': [177, 205]}),
  'upper_torso': dict(parent='lower_torso', joint='waist', pivot=[100.5, 222], z=40,
      joints={'neck_base': [100.5, 150], 'shoulder_L': [20, 112], 'shoulder_R': [181, 112]}),
  'neck': dict(parent='upper_torso', joint='neck_base', pivot=[72.5, 128], z=35,
      joints={'head_base': [72.5, 50]}),
  'head': dict(parent='neck', joint='head_base', pivot=[90, 214], z=60,
      joints={'mouth': [94, 180], 'hair_back': [94, 70], 'hair_front': [94, 24]}),
  'back_hair': dict(parent='head', joint='hair_back', pivot=[201, 150], z=5, joints={}),
  'front_hair': dict(parent='head', joint='hair_front', pivot=[95, 108], z=70, joints={}),
  'upper_arm_L': dict(parent='upper_torso', joint='shoulder_L', pivot=[60.8, 35.1], z=48,
      joints={'elbow': [23.9, 189.3]}),
  'upper_arm_R': dict(parent='upper_torso', joint='shoulder_R', pivot=[37.5, 35.4], z=48,
      joints={'elbow': [73.8, 189.2]}),
  'forearm_L': dict(parent='upper_arm_L', joint='elbow', pivot=[49.5, 24.5], z=47,
      joints={'wrist': [18.3, 189.6]}),
  'forearm_R': dict(parent='upper_arm_R', joint='elbow', pivot=[26.1, 24.5], z=47,
      joints={'wrist': [57.5, 189.5]}),
  'thigh_L': dict(parent='lower_torso', joint='hip_L', pivot=[76.3, 43.5], z=25,
      joints={'knee': [70.7, 294.7]}),
  'thigh_R': dict(parent='lower_torso', joint='hip_R', pivot=[60.9, 44.8], z=23,
      joints={'knee': [66.9, 295.7]}),
  'calf_L': dict(parent='thigh_L', joint='knee', pivot=[40.4, 30.7], z=24,
      joints={'ankle': [37.2, 229.7]}),
  'calf_R': dict(parent='thigh_R', joint='knee', pivot=[38.6, 30.4], z=22,
      joints={'ankle': [42.1, 230]}),
  'shoe_L': dict(parent='calf_L', joint='ankle', pivot=[65.1, 20.1], z=21, joints={}),
  'shoe_R': dict(parent='calf_R', joint='ankle', pivot=[34.3, 20.5], z=21, joints={}),
 },
 # swap slots registered on pivots; wrist/mouth pivot + draw direction measured on art
 'hand_swaps': {
  'relaxed': dict(pivot=[98, 14], dir=[-62, 66], scale=0.72),
  'open':    dict(pivot=[100, 20], dir=[-58, 52], scale=0.72),
  'fist':    dict(pivot=[16, 60],  dir=[46, -30], scale=0.76),
  'point':   dict(pivot=[12, 34],  dir=[112, -4], scale=0.70),
  'grip':    dict(pivot=[14, 42],  dir=[52, -8],  scale=0.76),
  'gesture': dict(pivot=[18, 64],  dir=[78, -28], scale=0.70),
 },
 'mouth_swaps': {k: dict(pivot=[c, h], scale=0.52) for k, c, h in [
   ('rest', 52, 28), ('A', 51, 42), ('E', 53, 36), ('O', 34, 43), ('U', 45, 38), ('FV', 54, 31)]},
 # named hidden underlaps: disc at joint, own nearest colour, ink rim; radius px (rig units)
 'underlaps': {
  'waist': dict(piece='upper_torso', r=58, color=[232, 168, 32]),
  'shoulder_L': dict(piece='upper_arm_L', r=22, color=list(SKIN)),
  'shoulder_R': dict(piece='upper_arm_R', r=22, color=list(SKIN)),
  'elbow_L': dict(piece='forearm_L', r=18, color=list(SKIN)),
  'elbow_R': dict(piece='forearm_R', r=18, color=list(SKIN)),
  'wrist_L': dict(piece='hand_L', r=13, color=list(SKIN)),
  'wrist_R': dict(piece='hand_R', r=13, color=list(SKIN)),
  'hip_L': dict(piece='thigh_L', r=44, color=list(SKIN_D)),
  'hip_R': dict(piece='thigh_R', r=44, color=list(SKIN_D)),
  'knee_L': dict(piece='calf_L', r=14, color=list(SKIN_D)),
  'knee_R': dict(piece='calf_R', r=14, color=list(SKIN_D)),
  'ankle_L': dict(piece='shoe_L', r=14, color=list(SKIN)),
  'ankle_R': dict(piece='shoe_R', r=14, color=list(SKIN)),
  'neck_base': dict(piece='neck', r=40, color=list(SKIN)),
  'head_base': dict(piece='head', r=34, color=list(SKIN)),
  'pelvis': dict(piece='lower_torso', r=38, color=list(SKIN_D)),
 },
 'rom_deg': {'upper_arm': [-170, 60], 'forearm': [-150, 10], 'thigh': [-70, 45],
             'calf': [0, 120], 'head': [-28, 28], 'upper_torso': [-24, 24]},
}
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
        im[..., 3] = np.clip((a - 0.45) / 0.55, 0, 1) * 255.0
        IMG[name] = im
    return IMG[name]

def mat(tx=0, ty=0, deg=0, sx=1, sy=1):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    return np.array([[c * sx, -s * sy, tx], [s * sx, c * sy, ty], [0, 0, 1.0]])

def apply(M, pt):
    v = M @ np.array([pt[0], pt[1], 1.0]); return v[:2]

def solve_ik(root, target, l1, l2, bend_sign):
    """2-bone IK in rig space; returns (angle1_deg_from_down, angle2_relative_deg).
    Limb drawn pointing +y (down); angle measured clockwise from down."""
    d = np.array(target, float) - np.array(root, float)
    dist = min(np.linalg.norm(d), (l1 + l2) * 0.999)
    base = math.atan2(d[0], d[1])  # clockwise from down
    cosk = np.clip((l1**2 + l2**2 - dist**2) / (2 * l1 * l2), -1, 1)
    knee_interior = math.acos(cosk)
    cosa = np.clip((l1**2 + dist**2 - l2**2) / (2 * l1 * dist), -1, 1)
    a1 = base + bend_sign * math.acos(cosa)
    a2 = a1 - bend_sign * (math.pi - knee_interior)
    return math.degrees(a1), math.degrees(a2 - a1)

class Pose:
    def __init__(self, **kw):
        self.pelvis = kw.get('pelvis', (540 / 0.82, 1215 / 0.82 - 565))  # rig units, canvas-mapped later
        self.angles = dict(lower_torso=0, upper_torso=0, neck=0, head=0, back_hair=0, front_hair=0,
            upper_arm_L=14, upper_arm_R=-14, forearm_L=-12, forearm_R=12,
            thigh_L=4, thigh_R=-4, calf_L=2, calf_R=2, shoe_L=0, shoe_R=0)
        self.angles.update(kw.get('angles', {}))
        self.hand_L = kw.get('hand_L', 'relaxed'); self.hand_R = kw.get('hand_R', 'relaxed')
        self.hand_ang_L = kw.get('hand_ang_L', -32); self.hand_ang_R = kw.get('hand_ang_R', 18)
        self.mouth = kw.get('mouth', 'rest')
        self.ankle_L = kw.get('ankle_L'); self.ankle_R = kw.get('ankle_R')  # rig-space targets rel pelvis
        self.wrist_L = kw.get('wrist_L'); self.wrist_R = kw.get('wrist_R')
        # arms front of torso top layer default; behind only on purpose
        self.arms_behind = kw.get('arms_behind', False)
        self.arms_behind_L = kw.get('arms_behind_L')
        self.arms_behind_R = kw.get('arms_behind_R')

def transforms(pose):
    """world (rig-space) affine per piece incl. swaps; pelvis at pose.pelvis."""
    ang = dict(pose.angles)
    # pelvis world first (root), then IK overrides using joint world positions
    W = {}; leg_scale = {}
    def compute(name):
        if name in W: return W[name]
        p = SPEC['pieces'][name]
        sy = leg_scale.get(name, 1.0)
        if p['parent'] is None:
            M = mat(pose.pelvis[0], pose.pelvis[1], ang[name]) @ mat(-p['pivot'][0], -p['pivot'][1])
        else:
            par = SPEC['pieces'][p['parent']]
            M = (compute(p['parent']) @ mat(*par['joints'][p['joint']])
                 @ mat(deg=ang[name], sy=sy) @ mat(-p['pivot'][0], -p['pivot'][1]))
        W[name] = M; return M
    for n in SPEC['pieces']: compute(n)
    # leg aim: ankle targets rig-space absolute; straight hip-ankle line,
    # segment foreshorten scale = dist/(l1+l2) (front-view knee bend)
    for side in ('L', 'R'):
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
    for side in ('L', 'R'):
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
            a1 = math.degrees(math.atan2(*(elbow - sh)[::-1][::-1])) if False else math.degrees(math.atan2((elbow - sh)[0], (elbow - sh)[1]))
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
    # swaps
    for side in ('L', 'R'):
        hs = SPEC['hand_swaps'][getattr(pose, f'hand_{side}')]
        fo = SPEC['pieces'][f'forearm_{side}']
        flip = -1 if side == 'R' else 1  # sheet hands drawn as left hand; mirror for right
        # hand draw dir angle from down; want dir continuing forearm direction + hand_ang
        dvec = np.array(hs['dir'], float); dvec[0] *= flip
        drawn = math.degrees(math.atan2(dvec[0], dvec[1]))
        fore_world = ang['lower_torso'] + ang['upper_torso'] + ang[f'upper_arm_{side}'] + ang[f'forearm_{side}']
        d2 = np.array(fo['joints']['wrist']) - np.array(fo['pivot'])
        fore_dir = math.degrees(math.atan2(d2[0], d2[1])) - fore_world
        rot = drawn - fore_dir - getattr(pose, f'hand_ang_{side}') - fore_world
        dn = dvec / np.linalg.norm(dvec)
        inset = dn * 34  # local px sunk into forearm so wrist art overlaps, no gap
        W[f'hand_{side}'] = (W[f'forearm_{side}'] @ mat(*fo['joints']['wrist'])
                             @ mat(deg=rot, sx=hs['scale'] * flip, sy=hs['scale'])
                             @ mat(-hs['pivot'][0] - inset[0] * flip, -hs['pivot'][1] - inset[1]))
    ms = SPEC['mouth_swaps'][pose.mouth]
    W['mouth'] = (W['head'] @ mat(*SPEC['pieces']['head']['joints']['mouth'])
                  @ mat(sx=ms['scale'], sy=ms['scale']) @ mat(-ms['pivot'][0], -ms['pivot'][1]))
    return W, ang

def warp_layer(img_rgba, M_rig, canvas):
    """premultiplied bicubic affine into full canvas; M_rig maps piece px -> rig units."""
    S = SPEC['scale']
    M = np.diag([S, S, 1.0]) @ M_rig
    h, w = img_rgba.shape[:2]
    corners = [apply(M, p) for p in [(0, 0), (w, 0), (0, h), (w, h)]]
    xs = [c[0] for c in corners]; ys = [c[1] for c in corners]
    x0, x1 = max(0, int(math.floor(min(xs))) - 2), min(canvas[0], int(math.ceil(max(xs))) + 2)
    y0, y1 = max(0, int(math.floor(min(ys))) - 2), min(canvas[1], int(math.ceil(max(ys))) + 2)
    if x1 <= x0 or y1 <= y0: return None
    Minv = np.linalg.inv(M)
    # ndimage indices are (row,col)=(y,x); convert Minv (x,y convention)
    m = Minv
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
                 'snow-leopard': (np.array([102., 108, 116]), 0.88)}
# PATTERN SCALE LAW (owner Dec 20 15:13 CST): pattern feature size is
# measured from the cold-open outfit art itself (baked print in torso
# pieces: Velvet spot median ~12px wide, Roxie stripe ~10px, Sable spot
# ~8-9px, in piece/rig units) and expressed in RIG UNITS multiplied by
# SPEC['scale'], so the print is the same size relative to her outfit
# at any render/shot scale, for any texture/pattern/colour/outfit.
# Never absolute canvas pixels: that made spots 16-34px wide (2.5x too
# big) and bigger still relative to the outfit in small-in-frame shots.
_CHOWDER_SCALE = {'cheetah': dict(step=30.0, rx=(3.5, 7.0), ry=(2.5, 5.0)),
                  'snow-leopard': dict(step=27.0, rx=(3.0, 6.0), ry=(2.0, 4.5)),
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
    small = np.asarray(Image.fromarray(np.clip(sub, 0, 255).astype(np.uint8)).resize(
        (max(8, (x1 - x0) // 3), max(8, (y1 - y0) // 3)), Image.BILINEAR)).astype(float)
    med_s = np.stack([ndimage.median_filter(small[..., c], size=9, mode='nearest')
                      for c in range(3)], axis=2)
    med = np.asarray(Image.fromarray(np.clip(med_s, 0, 255).astype(np.uint8)).resize(
        (x1 - x0, y1 - y0), Image.BILINEAR)).astype(float)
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
    order = sorted(zmap, key=lambda n: zmap[n])
    base = np.zeros((canvas[1], canvas[0], 4))
    outfit_mask = np.zeros((canvas[1], canvas[0]), bool)  # union, diagnostics only
    owner = np.zeros((canvas[1], canvas[0]), np.int8)
    for name in order:
        if name in JOINT_OF_PIECE:
            jn = JOINT_OF_PIECE[name]; uimg, uc = UNDER[jn]
            # disc centred on joint world = piece pivot world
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
            # undo swap scale for hand underlap size sanity: keep as is (r in rig units pre-scale ok)
            _ul = warp_layer(uimg, M, canvas)
            owner = _stamp_owner(owner, _ul)
            base = composite(base, _ul)
        img_name = name if name in SPEC['pieces'] else (
            f"hand_{getattr(pose, name)}" if name.startswith('hand') else f"mouth_{pose.mouth}")
        layer = warp_layer(load(img_name), W[name], canvas)
        if name in ('upper_torso', 'lower_torso') and layer is not None:
            lay, (x0, y0, x1, y1) = layer
            a = lay[..., 3] / 255.0
            rgb = np.where(a[..., None] > 0.05, lay[..., :3] / np.maximum(a[..., None], 0.05), 0)
            yellow = (rgb[..., 0] > 170) & (rgb[..., 1] > 110) & (rgb[..., 2] < 110) & (a > 0.6)
            outfit_mask[y0:y1, x0:x1] |= yellow
            owner = _stamp_owner(owner, layer, yellow)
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

def club_bg(canvas):
    w, h = canvas
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    t = yy / h
    top = np.array([38, 14, 62.]); mid = np.array([86, 30, 116.]); bot = np.array([24, 8, 40.])
    bg = np.where(t[..., None] < 0.72, top + (mid - top) * (t[..., None] / 0.72),
                  mid + (bot - mid) * ((t[..., None] - 0.72) / 0.28))
    # spotlight cone
    cone = np.exp(-((xx - w / 2) / (w * 0.34)) ** 2) * np.clip(1 - t * 0.55, 0, 1)
    bg += cone[..., None] * np.array([70, 34, 88.])
    # floor
    floor = yy > SPEC['ground_y'] + 6
    bg[floor] = bg[floor] * 0.55 + np.array([30, 10, 48.]) * 0.45
    # bokeh dots
    bok = Image.new('L', (w, h), 0); bd = ImageDraw.Draw(bok)
    rng = np.random.default_rng(7)
    for _ in range(46):
        cx, cy, r = rng.uniform(0, w), rng.uniform(0, h * 0.62), rng.uniform(4, 22)
        bd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=int(rng.uniform(40, 130)))
    bok = np.asarray(bok.filter(ImageFilter.GaussianBlur(9))).astype(np.float64) / 255.0
    bg += bok[..., None] * np.array([46, 16, 58.])
    return np.clip(bg, 0, 255)

# CHOWDER IDENTITY LOCK (owner Dec20 13:07 CST): exact cold-open pattern
# layer only (seed19, 300, rx7-16, ry5-11, x0.93) over her own outfit
# print/color. Never randomize/densify/recolor unless owner orders it.
def _spots(canvas):
    im = Image.new('L', canvas, 0); dr = ImageDraw.Draw(im)
    rng = np.random.default_rng(19)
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
BG = club_bg(tuple(SPEC['canvas']))

def render_scene(pose):
    char = render_character(pose)
    a = char[..., 3:4] / 255.0
    # contact shadow from silhouette
    sil = Image.fromarray((char[..., 3]).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    sh = np.asarray(sil).astype(np.float64) / 255.0
    sh = np.roll(sh, 16, axis=0)
    out = BG * (1 - 0.45 * sh[..., None])
    # magenta rim: blurred silhouette offset
    rim = np.roll(sh, -7, axis=1)
    out += rim[..., None] * np.array([52, 8, 44.]) * (1 - a)
    out = char[..., :3] + out * (1 - a)
    # post grade: gentle S-curve + vignette
    out = np.clip(out, 0, 255) / 255.0
    out = out * out * (3 - 2 * out) * 0.22 + out * 0.78
    h, w = out.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    vig = 1 - 0.34 * np.clip(((xx - w / 2) / (w * 0.72)) ** 2 + ((yy - h / 2) / (h * 0.72)) ** 2, 0, 1)
    return (np.clip(out * vig[..., None], 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    json.dump(SPEC, open(f'{ROOT}/velvet-rig-spec.json', 'w'), indent=1)
    print('segments', SEG)
    pose = Pose()
    # neutral: ankles planted under hips, rig space absolute
    px, py = pose.pelvis
    pose.ankle_L = (px - 92, py + 446); pose.ankle_R = (px + 92, py + 446)
    img = render_scene(pose)
    Image.fromarray(img).save(f'{ROOT}/neutral-assembly.png')
    char = render_character(pose)
    a = char[..., 3:4] / 255.0
    white = char[..., :3] + 255 * (1 - a)
    Image.fromarray(np.clip(white, 0, 255).astype(np.uint8)).save(f'{ROOT}/neutral-on-white.png')
    print('neutral saved', img.shape)
