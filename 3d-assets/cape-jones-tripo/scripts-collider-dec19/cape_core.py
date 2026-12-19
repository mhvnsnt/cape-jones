"""Cape Jones (3D/Spawn context) collider rig + XPBD cloth + idle fix.

Law (user Dec19 13:01): bent-up arms ONLY in labelled campy pose, never
normal idle/fight/walk; default idle upright unhunched, arms natural
down/slight guard. Cape gets bone-collider sensing: capsule/sphere
colliders per bone (radii measured from body mesh) + XPBD cloth with
capsule pushout, friction, self-collision approx, attachment row pinned
to the authored skinned+morph drape (kinematic guide, height-weighted).
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fast import Fast

SRC = '/home/hatch/workspace/cape-pantera-round8/cape/cape-jones-tripo-rigged-round8.glb'
LANE = '/home/hatch/workspace/cape-fight-v2-dec19/cape'

# ---------------- skinning (float32, morph-aware) ----------------
def prep(m):
    for d in m.meshes:
        d['pos32'] = d['pos'].astype(np.float32); d['nor32'] = d['nor'].astype(np.float32)
        d['W32'] = d['W'].astype(np.float32); d['color32'] = d['color'].astype(np.float32)
        d['targets32'] = [t.astype(np.float32) for t in d['targets']]
    return m

def skin_fast(m, mi, JM32, weights):
    d = m.meshes[mi]; pos = d['pos32'].copy()
    if weights is not None and d['targets32']:
        for w, delta in zip(weights, d['targets32']):
            if abs(w) > 1e-6: pos = pos + np.float32(w) * delta
    J, W, nor = d['J'], d['W32'], d['nor32']
    out = np.empty_like(pos); nout = np.empty_like(nor)
    for s0 in range(0, len(pos), 16384):
        e = min(s0 + 16384, len(pos))
        M = np.einsum('nc,ncij->nij', W[s0:e], JM32[J[s0:e]])
        ph = np.concatenate([pos[s0:e], np.ones((e - s0, 1), np.float32)], 1)
        out[s0:e] = np.einsum('nij,nj->ni', M, ph)[:, :3]
        nout[s0:e] = np.einsum('nij,nj->ni', M[:, :3, :3], nor[s0:e])
    nout /= np.linalg.norm(nout, axis=1, keepdims=True) + 1e-12
    return out, nout

def cape_node(m):
    return [n for n, mi in m.node_mesh.items() if mi == 1][0]

CAPE_DONOR = {'idle_default_r7': 'idle_default_r6',
              'walk_default_r7': 'walk_default_r6',
              'campy walk_r7': 'campy walk'}

def correct_spine_from_donor(m, world, donor_world):
    """r7 upright clips pitch Spine1/Spine2 ~35deg (hunch), flipping the
    cape forward through the body. Transplant the whole upper body
    (spine chain, neck/head, shoulders/arms, cape bones) from the r6
    upright donor, translated by the hips delta; hips/legs/timing keep
    the r7 clip. Donor cape morph weights are used with it."""
    world = {k: v.copy() for k, v in world.items()}
    hips, spine = m.rig.name2idx['Hips'], m.rig.name2idx['Spine']
    delta = world[hips][:3, 3] - donor_world[hips][:3, 3]
    for n in descendants(m, spine):
        if n in donor_world:
            w = donor_world[n].copy(); w[:3, 3] += delta; world[n] = w
    return world

def pose(m, clip, t, idle_fix=False, spine_fix=False):
    world, mw = m.pose_at(clip, t)
    donor = CAPE_DONOR.get(clip)
    if (idle_fix or spine_fix) and donor:
        dworld, dmw = m.pose_at(donor, t)
        world = correct_spine_from_donor(m, world, dworld)
        if cape_node(m) in dmw:
            mw = dict(mw); mw[cape_node(m)] = dmw[cape_node(m)]
    if idle_fix:
        world = fix_idle_world(m, world)
    return world, mw

# ---------------- idle fix: upright spine, arms down/guard ----------------
def descendants(m, node):
    out = [node]
    for c in m.js['nodes'][node].get('children', []):
        out += descendants(m, c)
    return out

def rot_axis(axis, ang):
    axis = axis / (np.linalg.norm(axis) + 1e-12)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * (K @ K)

def rotate_subtree(m, world, node, R, pivot):
    T = np.eye(4); T[:3, :3] = R; T[:3, 3] = pivot - R @ pivot
    for n in descendants(m, node):
        if n in world: world[n] = T @ world[n]

def align_dir(m, world, bone, child, target_dir, strength=1.0):
    ni, ci = m.rig.name2idx[bone], m.rig.name2idx[child]
    p, q = world[ni][:3, 3], world[ci][:3, 3]
    cur = (q - p); cur = cur / (np.linalg.norm(cur) + 1e-12)
    tgt = target_dir / np.linalg.norm(target_dir)
    axis = np.cross(cur, tgt); s = np.linalg.norm(axis)
    if s < 1e-6: return
    ang = np.arctan2(s, float(cur @ tgt)) * strength
    rotate_subtree(m, world, ni, rot_axis(axis, ang), p)

def fix_idle_world(m, world):
    """Upright unhunched spine + arms natural down, slight guard bend,
    hands in line with forearm (no bent-up campy hand)."""
    world = {k: v.copy() for k, v in world.items()}
    jp = lambda n: world[m.rig.name2idx[n]][:3, 3]
    for side, out in [('Left', -1.0), ('Right', 1.0)]:
        align_dir(m, world, side + 'Arm', side + 'ForeArm',
                  np.array([out * 0.12, -1.0, -0.04]), 0.92)
        align_dir(m, world, side + 'ForeArm', side + 'Hand',
                  np.array([out * 0.07, -1.0, -0.16]), 0.92)   # slight guard
        align_dir(m, world, side + 'Hand', side + 'HandMiddle1',
                  np.array([out * 0.05, -1.0, -0.18]), 0.85)   # hand hangs natural
    return world

def pose_metrics(m, world):
    jp = lambda n: world[m.rig.name2idx[n]][:3, 3]
    def ang(a, b, c):
        u, v = a - b, c - b
        return float(np.degrees(np.arccos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1))))
    v = jp('Neck') - jp('Hips')
    out = {'spine_lean_deg': round(float(np.degrees(np.arccos(v[1] / np.linalg.norm(v)))), 2),
           'head_y': round(float(jp('Head')[1]), 3)}
    for s in ('Left', 'Right'):
        ua = jp(s + 'ForeArm') - jp(s + 'Arm'); ua /= np.linalg.norm(ua)
        fa = jp(s + 'Hand') - jp(s + 'ForeArm'); fa /= np.linalg.norm(fa)
        out[s + '_elbow_interior_deg'] = round(ang(jp(s + 'Arm'), jp(s + 'ForeArm'), jp(s + 'Hand')), 1)
        out[s + '_upperarm_from_down_deg'] = round(float(np.degrees(np.arccos(np.clip(-ua[1], -1, 1)))), 1)
        out[s + '_forearm_from_down_deg'] = round(float(np.degrees(np.arccos(np.clip(-fa[1], -1, 1)))), 1)
        out[s + '_hand_y'] = round(float(jp(s + 'Hand')[1]), 3)
    return out

# ---------------- collider rig spec (radii measured from mesh) ----------------
# Elliptical capsules for torso (chest is wide in x, shallow in z; a round
# capsule at chest width would float the cape off the back). Limbs round.
# (name, bone_a, bone_b_or_None, kind)  kind: torso|limb|sphere
COLLIDER_DEFS = [
    ('head',        'Head',        None,              'sphere'),
    ('neck',        'Neck',        'Head',            'limb'),
    ('chest',       'Spine1',      'Spine2',          'torso'),
    ('abdomen',     'Spine',       'Spine1',          'torso'),
    ('pelvis',      'Hips',        'Spine',           'torso'),
    ('pelvis_bar',  'LeftUpLeg',   'RightUpLeg',      'pelvis_bar'),
    ('shoulder_L',  'LeftArm',     None,              'sphere'),
    ('shoulder_R',  'RightArm',    None,              'sphere'),
    ('upperarm_L',  'LeftArm',     'LeftForeArm',     'limb'),
    ('upperarm_R',  'RightArm',    'RightForeArm',    'limb'),
    ('forearm_L',   'LeftForeArm', 'LeftHand',        'limb'),
    ('forearm_R',   'RightForeArm','RightHand',       'limb'),
    ('hand_L',      'LeftHand',    'LeftHandMiddle1', 'limb'),
    ('hand_R',      'RightHand',   'RightHandMiddle1','limb'),
    ('thigh_L',     'LeftUpLeg',   'LeftLeg',         'limb'),
    ('thigh_R',     'RightUpLeg',  'RightLeg',        'limb'),
    ('shin_L',      'LeftLeg',     'LeftFoot',        'limb'),
    ('shin_R',      'RightLeg',    'RightFoot',       'limb'),
]
RADIUS_CAPS = {'head':0.115,'neck':0.065,'shoulder_L':0.090,'shoulder_R':0.090,
    'upperarm_L':0.075,'upperarm_R':0.075,'forearm_L':0.065,'forearm_R':0.065,
    'hand_L':0.052,'hand_R':0.052,'thigh_L':0.105,'thigh_R':0.105,
    'shin_L':0.090,'shin_R':0.090}

def bind_world(m):
    world, _ = m._pose({'channels': [], 'samplers': []}, 0.0)
    return world

def seg_dist(P, A, B):
    AB = B - A; t = np.clip(((P - A) @ AB) / max(AB @ AB, 1e-12), 0, 1)
    C = A + np.outer(t, AB)
    return np.linalg.norm(P - C, axis=1), C, t

def measure_colliders(m):
    """Radii from body verts dominantly weighted to bone_a, mid-segment only
    (end verts belong to the next joint's bulk). Torso: rx/rz separately."""
    world = bind_world(m)
    jp = lambda n: world[m.rig.name2idx[n]][:3, 3].astype(float)
    body = m.meshes[0]
    jn = {n: i for i, n in enumerate(m.joint_names)}
    dom = body['J'][np.arange(len(body['pos'])), np.argmax(body['W'], 1)]
    spec = []
    for name, a, b, kind in COLLIDER_DEFS:
        A = jp(a); B = jp(b) if b else A.copy()
        if name == 'head': A = jp('Head') + np.array([0, 0.09, 0]); B = A.copy()
        if kind in ('torso',):
            sel = np.isin(dom, [jn[a], jn[b]])
        elif kind == 'pelvis_bar':
            sel = np.isin(dom, [jn['Hips'], jn['LeftUpLeg'], jn['RightUpLeg']])
        else:
            sel = dom == jn[a]
        if sel.sum() < 20:  # neck: no dominant verts; use verts near segment
            dall, _, tall = seg_dist(body['pos'], A, B)
            sel = (dall < 0.13) & (tall > 0.05) & (tall < 0.95)
        P = body['pos'][sel]
        d, C, t = seg_dist(P, A, B)
        if kind == 'sphere':
            near = d < 0.17; P, d = P[near], d[near]
            r = float(min(np.percentile(d, 92) + 0.004, RADIUS_CAPS[name]))
            rx = rz = r; used = int(near.sum())
        elif kind == 'torso' or kind == 'pelvis_bar':
            # cross-section band around segment midpoint, arms excluded
            mid_y = 0.5 * (A[1] + B[1]); axis_x, axis_z = 0.5 * (A[0] + B[0]), 0.5 * (A[2] + B[2])
            band = (np.abs(body['pos'][:, 1] - mid_y) < 0.055) & (np.abs(body['pos'][:, 0]) < 0.30)
            Q = body['pos'][band]
            rx = float(np.percentile(np.abs(Q[:, 0] - axis_x), 92) + 0.004)
            rz = float(max(np.percentile(Q[:, 2] - axis_z, 92),
                           np.percentile(axis_z - Q[:, 2], 92)) + 0.004)
            if kind == 'pelvis_bar': rx = rz = 0.095  # round bar across hips
            rx, rz = min(rx, 0.190), min(rz, 0.135)
            r = rz; used = int(band.sum())
        else:
            mid = (t > 0.08) & (t < 0.92)
            r = float(min(np.percentile(d[mid], 92) + 0.004, RADIUS_CAPS[name]))
            rx = rz = r; used = int(mid.sum())
        # fit inside costume surface: capsule approx overestimates a flat
        # back / tapered limb; authored cape hugs the surface (body-SD pen ~1%)
        if kind == 'torso': rx, rz = rx * 0.88, rz * (0.72 if name == 'pelvis' else 0.84)
        elif kind == 'pelvis_bar': rx = rz = rx * 0.88
        else: rx = rz = rx * 0.86
        r = rz
        spec.append({'name': name, 'type': 'sphere' if b is None else 'elliptical_capsule' if rx != rz else 'capsule',
                     'bone_a': a, 'bone_b': b, 'radius_m': round(r, 4),
                     'radius_x_m': round(rx, 4), 'radius_z_m': round(rz, 4),
                     'measured_from_verts': used,
                     'bind_a': np.round(A, 4).tolist(), 'bind_b': np.round(B, 4).tolist()})
    return spec

def collider_segments(m, spec, world):
    """Returns A,B,RX,RZ,Xaxis,Zaxis per collider in world space."""
    jp = lambda n: world[m.rig.name2idx[n]][:3, 3].astype(float)
    A, B, RX, RZ, X, Z = [], [], [], [], [], []
    for c in spec:
        a = jp(c['bone_a']); b = jp(c['bone_b']) if c['bone_b'] else a.copy()
        if c['name'] == 'head':
            up = world[m.rig.name2idx['Head']][:3, 1]; up = up / (np.linalg.norm(up) + 1e-12)
            a = a + up * 0.09; b = a.copy()
        axis = b - a; L = np.linalg.norm(axis)
        axis = axis / L if L > 1e-9 else np.array([0., 1, 0])
        x = world[m.rig.name2idx[c['bone_a']]][:3, 0].astype(float)
        x = x - axis * (x @ axis)
        if np.linalg.norm(x) < 1e-6: x = np.array([1., 0, 0]) - axis * axis[0]
        x /= np.linalg.norm(x); z = np.cross(axis, x)
        A.append(a); B.append(b); RX.append(c['radius_x_m']); RZ.append(c['radius_z_m'])
        X.append(x); Z.append(z)
    return (np.array(A), np.array(B), np.array(RX), np.array(RZ),
            np.array(X), np.array(Z))

def _ellipse_q(P, A, B, rx, rz, X, Z):
    AB = B - A; t = np.clip(((P - A) @ AB) / max(AB @ AB, 1e-12), 0, 1)
    C = A + np.outer(t, AB); rel = P - C
    cx, cz = rel @ X, rel @ Z
    q = np.sqrt((cx / rx) ** 2 + (cz / rz) ** 2)
    return q, C, cx, cz

def collider_clearance(P, seg):
    """Approx signed clearance to nearest collider surface (m); <0 inside."""
    A, B, RX, RZ, X, Z = seg
    best = np.full(len(P), 1e9); which = np.zeros(len(P), int)
    for i in range(len(RX)):
        q, _, _, _ = _ellipse_q(P, A[i], B[i], RX[i], RZ[i], X[i], Z[i])
        cl = (q - 1.0) * min(RX[i], RZ[i])
        upd = cl < best; best[upd] = cl[upd]; which[upd] = i
    return best, which

# ---------------- XPBD cloth ----------------
class CapeCloth:
    def __init__(self, m, spec):
        self.m, self.spec = m, spec
        cape = m.meshes[1]; self.bind = cape['pos'].astype(float); self.idx = cape['idx']
        e = np.concatenate([self.idx[:, [0, 1]], self.idx[:, [1, 2]], self.idx[:, [2, 0]]])
        self.edges = np.unique(np.sort(e, axis=1), axis=0)
        self.rest = np.linalg.norm(self.bind[self.edges[:, 0]] - self.bind[self.edges[:, 1]], axis=1)
        # bending: second-neighbour pairs across shared vertex (subsampled)
        from collections import defaultdict
        nbr = defaultdict(set)
        for a, b in self.edges[::1]:
            nbr[a].add(b); nbr[b].add(a)
        bend = set()
        for v, ns in nbr.items():
            ns = sorted(ns)
            for i in range(len(ns)):
                for j in range(i + 1, len(ns)):
                    if ns[j] not in nbr[ns[i]]:
                        bend.add((ns[i], ns[j]))
        self.bend = np.array(sorted(bend))[::3]
        self.bend_rest = np.linalg.norm(self.bind[self.bend[:, 0]] - self.bind[self.bend[:, 1]], axis=1)
        y = self.bind[:, 1]
        self.pin_w = np.clip((y - 1.30) / 0.12, 0, 1)          # attachment row
        self.pin_w = self.pin_w * self.pin_w * (3 - 2 * self.pin_w)
        self.guide_w = 0.55 * np.clip((y - 0.45) / 0.95, 0, 1) ** 1.5 + 0.30
        self.inv_mass = 1.0 - self.pin_w
        self.thickness = 0.006

    def _dist_solve(self, x, pairs, rest, stiff):
        a, b = pairs[:, 0], pairs[:, 1]
        d = x[b] - x[a]; L = np.linalg.norm(d, axis=1) + 1e-12
        C = (L - rest) / L
        wa, wb = self.inv_mass[a], self.inv_mass[b]
        wsum = wa + wb + 1e-12
        corr = (stiff * C / wsum)[:, None] * d
        n = len(x)
        for k in range(3):
            x[:, k] += np.bincount(a, corr[:, k] * wa, n) - np.bincount(b, corr[:, k] * wb, n)

    def _collide(self, x, seg, friction_store):
        A, B, RX, RZ, X, Z = seg
        free = self.inv_mass > 0.01
        for i in range(len(RX)):
            q, C, cx, cz = _ellipse_q(x, A[i], B[i], RX[i], RZ[i], X[i], Z[i])
            qmin = 1.0 + self.thickness / min(RX[i], RZ[i])
            hit = (q < qmin) & free & (q > 1e-6)
            if not hit.any(): continue
            scale = qmin / np.maximum(q[hit], 1e-6)
            target = (C[hit] + np.outer(cx[hit] * scale, X[i])
                      + np.outer(cz[hit] * scale, Z[i]))
            # keep axial component of rel (capsule ends): add back along axis
            AB = B[i] - A[i]; L = np.linalg.norm(AB)
            if L > 1e-9:
                axis = AB / L
                target = target + np.outer((x[hit] - C[hit]) @ axis, axis)
            n = target - x[hit]
            nl = np.linalg.norm(n, axis=1, keepdims=True)
            step = np.minimum(1.0, 0.035 / np.maximum(nl, 1e-9))
            x[hit] = x[hit] + n * step
            friction_store[hit] = n / (nl + 1e-12)

    def _self_collide(self, x, min_dist=0.012):
        sub = np.arange(0, len(x), 2)
        xs = x[sub]
        cell = min_dist
        key = np.floor(xs / cell).astype(np.int64)
        h = (key[:, 0] * 73856093) ^ (key[:, 1] * 19349663) ^ (key[:, 2] * 83492791)
        order = np.argsort(h); hs = h[order]
        starts = np.flatnonzero(np.r_[True, hs[1:] != hs[:-1]])
        ends = np.r_[starts[1:], len(hs)]
        pairs = []
        for s, e in zip(starts, ends):
            if e - s < 2 or e - s > 60: continue
            idx = sub[order[s:e]]
            for ii in range(len(idx)):
                for jj in range(ii + 1, len(idx)):
                    pairs.append((idx[ii], idx[jj]))
        if not pairs: return 0
        pairs = np.array(pairs)
        bd = np.linalg.norm(self.bind[pairs[:, 0]] - self.bind[pairs[:, 1]], axis=1)
        pairs = pairs[bd > 0.035]                      # exempt mesh neighbours
        if len(pairs) == 0: return 0
        d = x[pairs[:, 1]] - x[pairs[:, 0]]; L = np.linalg.norm(d, axis=1) + 1e-12
        push = np.clip(min_dist - L, 0, None) / L * 0.5
        corr = push[:, None] * d
        n = len(x)
        for k in range(3):
            x[:, k] += (np.bincount(pairs[:, 1], corr[:, k] * self.inv_mass[pairs[:, 1]], n)
                        - np.bincount(pairs[:, 0], corr[:, k] * self.inv_mass[pairs[:, 0]], n))
        return int((push > 0).sum())

    def simulate(self, frames, substeps=2, iters=4, gravity=-9.8, friction=0.55):
        """frames: list of dicts {guide (N,3) skinned+morph cape, A,B,R colliders}.
        Returns list of simulated positions + per-frame stats."""
        x = frames[0]['guide'].copy(); v = np.zeros_like(x)
        # rest lengths from authored drape (first guide frame), not bind
        self.rest = np.linalg.norm(x[self.edges[:, 0]] - x[self.edges[:, 1]], axis=1)
        self.bend_rest = np.linalg.norm(x[self.bend[:, 0]] - x[self.bend[:, 1]], axis=1)
        out, stats = [], []
        dt = 1.0 / 30.0
        for fi, fr in enumerate(frames):
            guide, seg = fr['guide'].copy(), fr['seg']
            # pre-project authored guide out of colliders (buttocks/shoulder
            # poke-through in shipped drape) so guide pull never fights pushout
            dummy = np.zeros_like(guide)
            for _ in range(3):
                self._collide(guide, seg, dummy)
            fr = dict(fr); fr['guide'] = guide
            contact_n = np.zeros_like(x)
            for _ in range(substeps):
                x_prev = x.copy()
                v[:, 1] += gravity * dt / substeps
                v *= 0.98
                x = x + v * (dt / substeps)
                # attachment row + authored-drape guide (kinematic sensing)
                x += (guide - x) * np.maximum(self.pin_w, self.guide_w)[:, None] * 0.5
                contact_n[:] = 0
                for _ in range(iters):
                    self._dist_solve(x, self.edges, self.rest, 0.12)
                    self._dist_solve(x, self.bend, self.bend_rest, 0.02)
                for _ in range(3):
                    self._collide(x, seg, contact_n)
                    self._dist_solve(x, self.edges, self.rest, 0.12)
                self._collide(x, seg, contact_n)
                x += (guide - x) * self.pin_w[:, None]       # pin exact
                v = (x - x_prev) / (dt / substeps)
                sp = np.linalg.norm(v, axis=1, keepdims=True)
                v *= np.minimum(1.0, 3.0 / np.maximum(sp, 1e-9))
                # friction: kill tangential velocity at contacts
                hit = np.linalg.norm(contact_n, axis=1) > 0.5
                if hit.any():
                    vn = np.einsum('ij,ij->i', v[hit], contact_n[hit])[:, None] * contact_n[hit]
                    v[hit] -= friction * (v[hit] - vn)
                    v[hit] -= np.minimum(vn, 0) * 0.0
            nself = self._self_collide(x) if fi % 5 == 0 else 0
            self._collide(x, seg, contact_n)
            x += (guide - x) * self.pin_w[:, None]
            assert np.isfinite(x).all(), f'cloth NaN frame {fi}'
            out.append(x.copy())
            cl, _ = collider_clearance(x, seg)
            stats.append({'frame': fi, 'self_collision_pairs_pushed': nself,
                          'contact_verts': int((np.abs(cl) < 0.008).sum())})
        return out, stats

def vertex_normals(pos, idx):
    n = np.zeros_like(pos, dtype=float)
    p0, p1, p2 = pos[idx[:, 0]], pos[idx[:, 1]], pos[idx[:, 2]]
    fn = np.cross(p1 - p0, p2 - p0)
    for k in range(3): np.add.at(n, idx[:, k], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return n
