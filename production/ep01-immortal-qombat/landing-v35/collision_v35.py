"""Cape Ep1 V35 arena collision + Euphoria-style foot IK - Muse Fringe Jan 1 2027.
Owner: collision on arena and models, no clip stairs/floor fighting;
start by stairs needs Euphoria-style IK stepping sensing stairs,
GTA5/Tekken decomp help. Exact held/gap: no Euphoria/GTA5/T8 IK or
PhysicsAsset bytes held (T8 content 0/7, PC copy owner money word);
system wired is the industry standard those engines use - arena
collision heightfield + capsule pushout + two-bone analytic foot IK
with ground sensing, plant/lift weighting, pelvis height follow.
Collision geometry derived EXACT from locked V34 temple_v34 build
params (floor, 13 steps, landing, cheek walls, columns, lamps,
stepping stones). V34 arena/walk/models locked, untouched; this is
an additive layer applied after pose, before render."""
import math
import numpy as np
from wh_anim_applier import qnorm, qmul, qinv, qrot, q_from_unit

# --- exact V34 arena collision geometry (temple_v34.py build()) ---
STEPS = []          # (x0,x1,z_half,top)
for i in range(13):
    x = 2.2 + i * 0.30; y = (i + 1) * 0.25; w = 2.85 - i * 0.06
    STEPS.append((x - 0.01, x + 0.31, w, y))
BOXES = [           # (cx,cz,sx,sz,top,name) walkable tops / solids
    (6.6, 0, 1.6, 3.6, 3.10, 'landing'),
    (2.7, 3.05, 2.0, 0.75, 0.84, 'cheek_wall_R'), (2.7, -3.05, 2.0, 0.75, 0.84, 'cheek_wall_L'),
    (1.5, 3.35, 1.5, 1.15, 0.40, 'platform_R'), (1.5, -3.35, 1.5, 1.15, 0.40, 'platform_L'),
    (4.6, 3.3, 2.4, 0.8, 1.80, 'side_wall_R'), (4.6, -3.3, 2.4, 0.8, 1.80, 'side_wall_L'),
    (7.3, 0, 0.4, 2.2, 5.20, 'portal'),
]
COLS = [(1.55,2.85,0.30),(1.55,-2.85,0.30),(3.1,3.7,0.27),(3.1,-3.7,0.27),
        (5.0,3.3,0.24),(5.0,-3.3,0.24),(6.6,2.5,0.22),(6.6,-2.5,0.22),
        (-0.7,4.3,0.32),(-0.7,-4.3,0.32)]
LAMPS = [(2.05, -2.05), (2.05, 2.05)]
STONES = [(-0.6,-1.7,0.34),(0.7,-2.3,0.28),(1.5,-1.4,0.22),(-1.8,-2.6,0.4),
          (-0.4,1.8,0.36),(0.9,2.4,0.3),(1.6,1.5,0.2),(-2.0,2.7,0.42),
          (-2.6,-0.9,0.3),(-2.7,1.0,0.32),(0.2,-3.4,0.3),(0.1,3.5,0.3)]

def ground_height(x, z):
    """Arena collision heightfield: highest walkable surface at (x,z)."""
    h = 0.0
    for x0, x1, zh, top in STEPS:
        if x0 <= x <= x1 and abs(z) <= zh: h = max(h, top)
    for cx, cz, sx, sz, top, _ in BOXES:
        if abs(x-cx) <= sx/2 and abs(z-cz) <= sz/2: h = max(h, top)
    for cx, cz, r in COLS:  # plinth top
        if abs(x-cx) <= r*1.4 and abs(z-cz) <= r*1.4: h = max(h, 0.34)
    for x0, z0, r in STONES:
        if (x-x0)**2 + (z-z0)**2 <= (r*0.82)**2: h = max(h, 0.035)
    return h

def ground_normal(x, z, e=0.06):
    dx = ground_height(x+e, z) - ground_height(x-e, z)
    dz = ground_height(x, z+e) - ground_height(x, z-e)
    n = np.array([-dx/(2*e), 1.0, -dz/(2*e)])
    # clamp slope: treads/floor flat, riser edge partial tilt only
    n[0] = np.clip(n[0], -0.6, 0.6); n[2] = np.clip(n[2], -0.6, 0.6)
    return n / np.linalg.norm(n)

def capsule_pushout(x, z, radius=0.34, feet_y=0.0):
    """Push character capsule (xz) out of solid columns/lamps/walls.
    Returns corrected (x,z,hit_name). Stair risers are step-up
    (0.25 <= max step), handled by heightfield+IK, not pushout."""
    hit = None
    for cx, cz, r in COLS:
        if feet_y > 0.34: continue
        d = np.array([x-cx, z-cz]); dist = np.linalg.norm(d); rr = r*1.18 + radius
        if dist < rr:
            d = d/dist if dist > 1e-6 else np.array([1., 0.]); x, z = cx+d[0]*rr, cz+d[1]*rr; hit = 'column'
    for cx, cz in LAMPS:
        d = np.array([x-cx, z-cz]); dist = np.linalg.norm(d); rr = 0.10 + radius
        if dist < rr:
            d = d/dist if dist > 1e-6 else np.array([1., 0.]); x, z = cx+d[0]*rr, cz+d[1]*rr; hit = 'lamp'
    for cx, cz, sx, sz, top, name in BOXES:
        if feet_y >= top - 0.28: continue  # can step onto it
        dx = abs(x-cx) - (sx/2 + radius); dz = abs(z-cz) - (sz/2 + radius)
        if dx < 0 and dz < 0:
            if dx > dz: x = cx + math.copysign(sx/2+radius, x-cx)
            else: z = cz + math.copysign(sz/2+radius, z-cz)
            hit = name
    return x, z, hit

def _swing(rig, node, from_dir, to_dir):
    """Rotate bone in world space by swing from_dir->to_dir."""
    q = q_from_unit(np.asarray(from_dir, float), np.asarray(to_dir, float))
    rig.set_world_rot(node, qnorm(qmul(q, rig.wrot_q(node))))

def two_bone_ik(rig, side, target):
    """Analytic two-bone IK: UpLeg/Leg reach Foot target, pole =
    current knee direction (authored bend plane preserved, knee
    never flips/backward). Foot orientation kept, then aligned
    to ground normal by caller."""
    iu, il, ifoot = (rig.name2i[side+s] for s in ('UpLeg', 'Leg', 'Foot'))
    W = rig.world_mats(); P = lambda i: W[i][:3, 3].copy()
    hip, knee, foot = P(iu), P(il), P(ifoot)
    l1 = np.linalg.norm(knee-hip); l2 = np.linalg.norm(foot-knee)
    d = np.asarray(target, float) - hip; dist = np.clip(np.linalg.norm(d), 0.05, (l1+l2)*0.999)
    dirn = d / np.linalg.norm(d)
    # desired knee via law of cosines, pole from authored knee
    a = (l1*l1 - l2*l2 + dist*dist) / (2*dist)
    h = math.sqrt(max(l1*l1 - a*a, 0.0))
    pole = (knee-hip) - dirn*np.dot(knee-hip, dirn)
    if np.linalg.norm(pole) < 1e-5: pole = np.array([0., 0, 1])
    pole /= np.linalg.norm(pole)
    knee_des = hip + dirn*a + pole*h
    _swing(rig, iu, knee-hip, knee_des-hip)
    W = rig.world_mats(); knee2, foot2 = W[il][:3, 3].copy(), W[ifoot][:3, 3].copy()
    _swing(rig, il, foot2-knee2, np.asarray(target, float)-knee2)
    return float(np.linalg.norm(rig.world_mats()[ifoot][:3, 3] - target))

class CollisionState:
    """Per-character Euphoria-style state: smoothed pelvis ground
    follow + per-foot plant tracking (foot locks when planted,
    releases on lift - stepping senses each tread)."""
    def __init__(self):
        self.root_y = None; self.plant = {}; self.prev_foot = {}

def solve(rig, anchor_xz, state, ankle=0.148, dt=1/30, max_step=0.30):
    """Apply after pose(): capsule pushout, pelvis ground follow,
    foot IK plant/lift. Returns gate dict (penetration etc).
    Root node translation adjusted only; locked clips untouched."""
    root = [i for i in range(len(rig.nodes)) if i not in rig.parent][0]
    ax, az = anchor_xz
    g_anchor = ground_height(ax, az)
    # capsule pushout vs solids, apply delta to root
    px, pz, hit = capsule_pushout(ax, az, feet_y=g_anchor)
    rig.lt[root][0] += px-ax; rig.lt[root][2] += pz-az; ax, az = px, pz
    g_anchor = ground_height(ax, az)
    # pelvis desired: highest planted-foot tread (Euphoria weight
    # stays on planted foot until lift), else anchor ground
    W0 = rig.world_mats(); fg = []
    for side in ('Left','Right'):
        f0 = W0[rig.name2i[side+'Foot']][:3,3]
        fg.append(ground_height(f0[0], f0[2]))
    desired = max(g_anchor, min(max(fg), g_anchor + 0.25))
    g_anchor = desired
    # pelvis follow: smooth toward anchor ground (stair stepping),
    # fast up (no clip into tread), slower down (weight settle)
    if state.root_y is None: state.root_y = g_anchor
    rate = 16.0 if g_anchor > state.root_y else 10.0
    state.root_y += (g_anchor - state.root_y) * min(1.0, rate*dt)
    if abs(g_anchor - state.root_y) < 0.002: state.root_y = g_anchor
    rig.lt[root][1] += state.root_y
    # foot IK: sense ground under each foot
    info = {'ground_anchor': round(g_anchor, 3), 'root_y': round(state.root_y, 3),
            'capsule_hit': hit, 'feet': {}}
    for side in ('Left', 'Right'):
        W = rig.world_mats(); foot = W[rig.name2i[side+'Foot']][:3, 3].copy()
        toe = W[rig.name2i[side+'ToeBase']][:3, 3].copy()
        tip = toe + (toe-foot)/max(np.linalg.norm(toe-foot),1e-6)*0.14
        g = max(ground_height(foot[0], foot[2]), ground_height(toe[0], toe[2]), ground_height(tip[0], tip[2]))
        sole_y = min(foot[1]-ankle, toe[1]-0.055)
        prev = state.prev_foot.get(side, foot)
        speed = np.linalg.norm(foot-prev)/max(dt, 1e-6); state.prev_foot[side] = foot.copy()
        # plant weight: full when sole at/below surface or slow+low,
        # zero in swing (authored lift preserved)
        clearance = sole_y - g
        if clearance <= 0.01: w = 1.0
        elif clearance < 0.07 and speed < 0.9: w = 1.0 - (clearance-0.01)/0.06*0.6
        else: w = 0.0
        err = 0.0
        if w > 0:
            target = foot.copy(); target[1] = foot[1] + (g + ankle - foot[1]) * w
            # never pull foot below surface, never yank swing foot down hard
            target[1] = max(target[1], g + ankle - 0.005)
            err = two_bone_ik(rig, side, target)
            # plant sole flat: pitch foot so toe sits on surface
            W = rig.world_mats(); f3 = W[rig.name2i[side+'Foot']][:3,3].copy()
            t3 = W[rig.name2i[side+'ToeBase']][:3,3].copy()
            cur = t3-f3; des = cur.copy(); des[1] = (g+0.055)-f3[1]
            # scale xz so |des|=|cur| (toe length preserved, sole flat)
            xz = np.linalg.norm(cur[[0,2]]); want = math.sqrt(max(np.linalg.norm(cur)**2-des[1]**2, 1e-6))
            if xz > 1e-6: des[[0,2]] *= want/xz
            if np.linalg.norm(cur) > 1e-6 and np.linalg.norm(des) > 1e-6:
                _swing(rig, rig.name2i[side+'Foot'], cur, des)
            # align foot to ground normal (partial, keep authored yaw)
            if w >= 0.99:
                n = ground_normal(foot[0], foot[2])
                if abs(n[1]) < 0.999:
                    fi = rig.name2i[side+'Foot']
                    q = q_from_unit(np.array([0., 1, 0]), n)
                    # damp: half rotation
                    q = qnorm(np.array([q[0]*0.5, q[1]*0.5, q[2]*0.5, q[3]+0.5]))
                    rig.set_world_rot(fi, qnorm(qmul(q, rig.wrot_q(fi))))
        # post gate: sole penetration vs heightfield
        W = rig.world_mats(); foot2 = W[rig.name2i[side+'Foot']][:3, 3]; toe2 = W[rig.name2i[side+'ToeBase']][:3, 3]
        g2 = max(ground_height(foot2[0], foot2[2]), ground_height(toe2[0], toe2[2]))
        pen = g2 - min(foot2[1]-ankle, toe2[1]-0.055)
        info['feet'][side] = {'ground': round(float(g), 3), 'clearance': round(float(clearance), 3),
            'weight': round(float(w), 2), 'ik_err': round(float(err), 4),
            'penetration': round(float(pen), 4), 'foot': [round(float(v), 3) for v in foot2]}
    info['max_penetration'] = max(f['penetration'] for f in info['feet'].values())
    return info

def mesh_penetration(rig, skip_meshes=(), sample=4000):
    """Gate: skinned mesh verts vs heightfield (lower verts).
    Returns (max_penetration, worst_xyz). Cape cloth mesh skipped
    by caller; cape hem may touch floor authored - excluded."""
    tris, _ = rig.skinned_tris(skip_meshes=skip_meshes)
    v = tris.reshape(-1, 3)
    if len(v) > sample:
        idx = np.linspace(0, len(v)-1, sample).astype(int); v = v[idx]
    worst, wp = -9, None
    for p in v:
        if p[1] > 2.4: continue
        pen = ground_height(p[0], p[2]) - p[1]
        if pen > worst: worst, wp = pen, p
    return float(worst), (None if wp is None else [round(float(x), 3) for x in wp])

def export_collision_json(path):
    import json
    data = {'name': 'temple-arena-collision-v35', 'source': 'temple_v34 exact build params',
      'floor': {'y': 0.0, 'x_range': [-6, 2.2], 'z_range': [-6, 6]},
      'steps': [{'x0': a, 'x1': b, 'z_half': zh, 'top': t} for a, b, zh, t in STEPS],
      'boxes': [{'cx': cx, 'cz': cz, 'sx': sx, 'sz': sz, 'top': t, 'name': n} for cx, cz, sx, sz, t, n in BOXES],
      'columns': [{'cx': cx, 'cz': cz, 'r': r*1.18, 'plinth_top': 0.34} for cx, cz, r in COLS],
      'lamps': [{'cx': cx, 'cz': cz, 'r': 0.10} for cx, cz in LAMPS],
      'stepping_stones': [{'cx': x, 'cz': z, 'r': r*0.82, 'top': 0.035} for x, z, r in STONES],
      'character_capsule': {'radius': 0.34, 'max_step_up': 0.30},
      'foot_ik': {'type': 'two-bone analytic, pole=authored knee plane',
                  'plant': 'sole<=surface+0.01 full, swing authored preserved',
                  'pelvis_follow': 'smoothed heightfield, fast up slow down'}}
    json.dump(data, open(path, 'w'), indent=1)
    return data
