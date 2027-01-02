"""wh-anim/1 pair applier — Python port of the Western Heart in-engine route.

WH in-engine (wh-lane1-dec26/repo/game/js/):
  1. t3anims.js retargetT3Clips: clip local quats -> SOURCE world quats G(c)
     (source skeleton rest rotations are identity, king/skeleton.json), then
     world delta D(c) = F G(c) F^-1 A(c) applied on the target rig's rest
     world orientation. F = facing conversion (game flips models to +Z in
     instance space, assets.js, so F is identity there; the raw GLBs here
     rest facing -Z, character-left = -X, so offline F = yaw-180 flip of
     the rig into source space and D = G).
  2. t7-fbik.js: t7FkPose (source FK: G = parent G * local, joint pos from
     source rest offsets, hips = root_t), t7PairWorldJoints (shared pair
     space: fwd = root_t.x - o.x + (joint.z - hips.z),
     lat = root_t.z - o.z + (joint.x - hips.x), up = joint.y;
     o = receiver root_t[0]), t7RigTargets + solveT7FullBody (global-mode
     chain targets at the rig's own bone lengths, swing+twist solve).
  3. fighter.js _t7PairFullBody: both actors solved in the one pair frame,
     scene scale s = thrower hip scale, receiver hips-height lift blend.

V23 bug (render_v23.py pose_mats): rot_xyzw was written as the TARGET rig's
local bone rotation, replacing non-identity rest locals (Hips rest local is
a ~90deg axis conversion under a rotated 'Character' ancestor, which was
also dropped), and root_t was mapped [x, y, -z] per actor with no shared
origin — root_t.x is pair FORWARD and root_t.z is pair LATERAL, not glTF
x/z. Both bodies were therefore twisted and misplaced independently.

This module: delta-pose (step 1, A=identity: both rigs rest T-pose like
the source after the yaw flip) then the FBIK solve (step 2) per actor.
Sign: Muse Fringe, Dec 27 2026.
"""
import json, math, os, struct
import numpy as np

# ---------- quaternion helpers (xyzw) ----------
def qnorm(q):
    q = np.asarray(q, float); n = np.linalg.norm(q)
    return q / n if n > 1e-12 else np.array([0., 0, 0, 1])
def qmul(a, b):
    x, y, z, w = a; X, Y, Z, W = b
    return np.array([w*X + x*W + y*Z - z*Y, w*Y - x*Z + y*W + z*X,
                     w*Z + x*Y - y*X + z*W, w*W - x*X - y*Y - z*Z])
def qinv(q): return np.array([-q[0], -q[1], -q[2], q[3]])
def qrot(q, v):
    x, y, z, w = q; v = np.asarray(v, float)
    t = 2 * np.cross([x, y, z], v)
    return v + w * t + np.cross([x, y, z], t)
def qmat(q):
    x, y, z, w = qnorm(q)
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def mat2q(m):
    tr = np.trace(m)
    if tr > 0:
        s = 0.5 / math.sqrt(tr + 1)
        return qnorm([(m[2,1]-m[1,2])*s, (m[0,2]-m[2,0])*s, (m[1,0]-m[0,1])*s, 0.25/s])
    i = int(np.argmax(np.diag(m))); j, k = (i+1) % 3, (i+2) % 3
    s = 2 * math.sqrt(1 + m[i,i] - m[j,j] - m[k,k])
    q = np.zeros(4); q[i] = 0.25 * s; q[j] = (m[j,i]+m[i,j]) / s
    q[k] = (m[k,i]+m[i,k]) / s; q[3] = (m[k,j]-m[j,k]) / s
    return qnorm(q)
def q_from_unit(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    r = float(a @ b) + 1
    if r < 1e-8:
        q = np.array([-a[1], a[0], 0, 0.]) if abs(a[0]) > abs(a[2]) else np.array([0, -a[2], a[1], 0.])
    else:
        c = np.cross(a, b); q = np.array([c[0], c[1], c[2], r])
    return qnorm(q)
YAW180 = np.array([0., 1, 0, 0])  # rig rest (-Z facing) -> source space (+Z)

# ---------- GLB ----------
class Rig:
    def __init__(self, path):
        d = open(path, 'rb').read()
        ln = struct.unpack('<I', d[12:16])[0]
        g = json.loads(d[20:20+ln]); off = 20 + ln
        bln = struct.unpack('<I', d[off:off+4])[0]; buf = d[off+8:off+8+bln]
        def acc(i):
            a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]
            comp = {5126: ('f', 4), 5123: ('H', 2), 5125: ('I', 4), 5121: ('B', 1)}[a['componentType']]
            n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
            o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
            stride = v.get('byteStride', comp[1]*n)
            cnt = a['count']*n if stride == comp[1]*n else a['count']*stride//comp[1]
            raw = np.frombuffer(buf, dtype=np.dtype('<'+comp[0]), count=cnt, offset=o)
            raw = raw.reshape(a['count'], stride//comp[1])[:, :n] if stride != comp[1]*n else raw.reshape(a['count'], n)
            return raw.astype(np.float64) if comp[0] == 'f' else raw
        self.nodes = g['nodes']
        self.parent = {}
        for i, n in enumerate(self.nodes):
            for c in n.get('children', []): self.parent[c] = i
        self.name2i = {}
        for i, n in enumerate(self.nodes):
            if n.get('name') and n['name'] not in self.name2i: self.name2i[n['name']] = i
        skin = g['skins'][0]; self.joints = skin['joints']
        self.ibm = acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.jnames = [self.nodes[j].get('name') for j in self.joints]
        self.meshes = []
        for m in g['meshes']:
            for pr in m['primitives']:
                at = pr['attributes']
                if 'JOINTS_0' not in at: continue
                self.meshes.append((acc(at['POSITION']), acc(pr['indices']).ravel().astype(int),
                                    acc(at['JOINTS_0']).astype(int), acc(at['WEIGHTS_0']),
                                    acc(at['TEXCOORD_0']) if 'TEXCOORD_0' in at else None,
                                    pr.get('material')))
        self.tex = {}
        for mi, mat in enumerate(g.get('materials', [])):
            try:
                ti = mat['pbrMetallicRoughness']['baseColorTexture']['index']
                img = g['images'][g['textures'][ti]['source']]
                bv = g['bufferViews'][img['bufferView']]; o = bv.get('byteOffset', 0)
                from io import BytesIO
                from PIL import Image
                self.tex[mi] = np.asarray(Image.open(BytesIO(buf[o:o+bv['byteLength']])).convert('RGB')).astype(np.float64)
            except Exception:
                pass
        # rest local TRS per node
        self.rest_t = [np.array(n.get('translation', [0, 0, 0]), float) for n in self.nodes]
        self.rest_q = [qnorm(n.get('rotation', [0, 0, 0, 1])) for n in self.nodes]
        self.rest_s = [np.array(n.get('scale', [1, 1, 1]), float) for n in self.nodes]
        self.reset()
        self.rest_world = self.world_mats()
        self.rest_pos = {self.nodes[i].get('name'): self.rest_world[i][:3, 3] for i in range(len(self.nodes))}
        self.hips_rest_y = float(self.rest_pos['Hips'][1])
    def reset(self):
        self.lt = [t.copy() for t in self.rest_t]
        self.lq = [q.copy() for q in self.rest_q]
    def world_mats(self):
        W = [None] * len(self.nodes)
        def solve(i):
            if W[i] is not None: return W[i]
            M = np.eye(4); M[:3, :3] = qmat(self.lq[i]) * self.rest_s[i]; M[:3, 3] = self.lt[i]
            if i in self.parent: M = solve(self.parent[i]) @ M
            W[i] = M; return M
        for i in range(len(self.nodes)): solve(i)
        return W
    def bone(self, name):  # alias Chest->Spine2 like t7-fbik T7_FBIK_ALIAS
        for n in {'Chest': ['Chest', 'Spine2'], 'Spine': ['Spine', 'Spine1']}.get(name, [name]):
            if n in self.name2i: return self.name2i[n]
        return None
    def wpos(self, i, W=None):
        return (W or self.world_mats())[i][:3, 3].copy()
    def wrot_q(self, i, W=None):
        M = (W or self.world_mats())[i][:3, :3]
        M = M / np.linalg.norm(M, axis=0)
        return mat2q(M)
    def set_world_rot(self, i, q):
        if i in self.parent:
            pq = self.wrot_q(self.parent[i])
            self.lq[i] = qnorm(qmul(qinv(pq), q))
        else:
            self.lq[i] = qnorm(q)
    def set_world_pos(self, i, p):
        if i not in self.parent:
            self.lt[i] = np.asarray(p, float); return
        W = self.world_mats(); pm = W[self.parent[i]]
        s = np.linalg.norm(pm[:3, 0]) or 1
        self.lt[i] = qrot(qinv(self.wrot_q(self.parent[i], W)), np.asarray(p, float) - pm[:3, 3]) / s
    def skin_mats(self):
        W = self.world_mats()
        return np.array([W[j] @ self.ibm[k] for k, j in enumerate(self.joints)])
    def skinned_tris(self, skip_meshes=()):
        mats = self.skin_mats(); tris, cols = [], []
        for mi, (pos, idx, jnt, w, uv, mat) in enumerate(self.meshes):
            if mi in skip_meshes: continue
            sm = np.einsum('vwij,vw->vij', mats[jnt], w)
            p = np.einsum('vij,vj->vi', sm, np.c_[pos, np.ones(len(pos))])[:, :3]
            t = p[idx].reshape(-1, 3, 3)
            if uv is not None and mat in self.tex:
                im = self.tex[mat]; u = uv[idx].reshape(-1, 3, 2).mean(1)
                px = np.clip((u[:, 0] % 1) * (im.shape[1]-1), 0, im.shape[1]-1).astype(int)
                py = np.clip((1 - u[:, 1] % 1) * (im.shape[0]-1), 0, im.shape[0]-1).astype(int)
                c = im[py, px]
            else:
                c = np.tile(np.array([180., 140, 120]), (len(t), 1))
            tris.append(t); cols.append(c)
        return np.concatenate(tris), np.concatenate(cols)

# ---------- source FK + pair space (t7-fbik.js port) ----------
SRC_PARENT = {}
def load_skeleton(path):
    s = json.load(open(path))
    for j in s['joints']: SRC_PARENT[j['name']] = j['parent']
    return s
def t7_fk(skel, rec, f):
    """Returns (joint positions in skeleton space, world quats G)."""
    rest = {j['name']: np.array(j['rest'], float) for j in skel['joints']}
    out, G = {}, {}
    for j in skel['joints']:
        arr = rec['rot_xyzw'].get(j['name'])
        L = qnorm(arr[min(f, len(arr)-1)]) if arr else np.array([0., 0, 0, 1])
        if j['parent'] is None:
            G[j['name']] = L
            out[j['name']] = np.array(rec['root_t'][min(f, len(rec['root_t'])-1)], float)
            # NOTE hips pos here is root_t (pair axes); pair mapping below
            # uses only offsets from hips + root_t, exactly like t7FkPose +
            # t7PairWorldJoints (hips offset is zero by construction).
        else:
            G[j['name']] = qmul(G[j['parent']], L)
            out[j['name']] = out[j['parent']] + qrot(G[j['parent']], rest[j['name']] - rest[j['parent']])
    return out, G
def t7_pair_world(skel, rec, f, origin, scale=1.0, anchor=(0.0, 0.0), ground_y=0.0):
    """World joints, pair frame Zw=+Z (fwd), Xw=+X (lat): world=[lat, up, fwd]."""
    p, G = t7_fk(skel, rec, f)
    rt = np.array(rec['root_t'][min(f, len(rec['root_t'])-1)], float)
    h = p['Hips']; out = {}
    for k, v in p.items():
        fwd = rt[0] - origin[0] + (v[2] - h[2])
        lat = rt[2] - origin[2] + (v[0] - h[0])
        out[k] = np.array([anchor[0] + scale * lat, ground_y + scale * v[1], anchor[1] + scale * fwd])
    return out, G, p

# ---------- FBIK (t7-fbik.js t7RigTargets + solveT7FullBody port) ----------
FBIK_JOINTS = ['Hips', 'Spine', 'Chest', 'Neck', 'Head', 'LeftArm', 'LeftForeArm', 'LeftHand',
               'RightArm', 'RightForeArm', 'RightHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot',
               'RightUpLeg', 'RightLeg', 'RightFoot']
SWINGS = [['Spine', 'Chest'], ['Chest', 'Neck'], ['Neck', 'Head'],
          ['LeftShoulder', 'LeftArm'], ['LeftArm', 'LeftForeArm'], ['LeftForeArm', 'LeftHand'],
          ['RightShoulder', 'RightArm'], ['RightArm', 'RightForeArm'], ['RightForeArm', 'RightHand'],
          ['LeftUpLeg', 'LeftLeg'], ['LeftLeg', 'LeftFoot'], ['RightUpLeg', 'RightLeg'], ['RightLeg', 'RightFoot']]
def _nrm(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else None
def _basis(axis, line):
    x = _nrm(axis)
    if x is None: return None
    y = _nrm(line - x * (line @ x))
    if y is None: return None
    return [x, y, np.cross(x, y)]
def _carry(F7, Fw, v):
    return F7[0] * (v @ Fw[0]) + F7[1] * (v @ Fw[1]) + F7[2] * (v @ Fw[2])
def rig_targets(rig, t7w, hips_target):
    W = rig.world_mats()
    def P(j):
        i = rig.bone(j)
        return W[i][:3, 3].copy() if i is not None else None
    T = {'Hips': np.asarray(hips_target, float)}
    hw, sw = P('Hips'), P('Spine')
    def L(a, b):
        pa, pb = P(a), P(b)
        return np.linalg.norm(pb - pa) if pa is not None and pb is not None else None
    def dirv(a, b):
        return _nrm(t7w[b] - t7w[a]) if a in t7w and b in t7w else None
    def chain_to(j, par, a, b):
        d, l = dirv(a, b), L(par, j)
        if par in T and d is not None and l is not None and rig.bone(j) is not None:
            T[j] = T[par] + d * l
    lu, ru = P('LeftUpLeg'), P('RightUpLeg')
    F7p = _basis(t7w['Chest'] - t7w['Hips'], t7w['RightUpLeg'] - t7w['LeftUpLeg'])
    Fwp = _basis(sw - hw, ru - lu) if sw is not None and lu is not None and ru is not None else None
    if F7p and Fwp:
        T['Spine'] = T['Hips'] + _carry(F7p, Fwp, sw - hw)
        T['LeftUpLeg'] = T['Hips'] + _carry(F7p, Fwp, lu - hw)
        T['RightUpLeg'] = T['Hips'] + _carry(F7p, Fwp, ru - hw)
    else:
        chain_to('Spine', 'Hips', 'Hips', 'Chest')
        chain_to('LeftUpLeg', 'Hips', 'Hips', 'LeftUpLeg')
        chain_to('RightUpLeg', 'Hips', 'Hips', 'RightUpLeg')
    chain_to('Chest', 'Spine', 'Hips', 'Chest')
    cw, nw = P('Chest'), P('Neck')
    ls = rig.wpos(rig.name2i['LeftShoulder'], W) if 'LeftShoulder' in rig.name2i else P('LeftArm')
    rs = rig.wpos(rig.name2i['RightShoulder'], W) if 'RightShoulder' in rig.name2i else P('RightArm')
    l7 = 'LeftShoulder' if 'LeftShoulder' in t7w else 'LeftArm'
    r7 = 'RightShoulder' if 'RightShoulder' in t7w else 'RightArm'
    F7c = _basis(t7w['Neck'] - t7w['Chest'], t7w[r7] - t7w[l7])
    Fwc = _basis(nw - cw, rs - ls) if cw is not None and nw is not None and ls is not None and rs is not None else None
    if 'Chest' in T and F7c and Fwc:
        T['Neck'] = T['Chest'] + _carry(F7c, Fwc, nw - cw)
        for S in ('Left', 'Right'):
            sh = rig.name2i.get(S + 'Shoulder')
            if sh is not None and S + 'Shoulder' in t7w:
                T[S + 'Shoulder'] = T['Chest'] + _carry(F7c, Fwc, W[sh][:3, 3] - cw)
                d, arm = dirv(S + 'Shoulder', S + 'Arm'), P(S + 'Arm')
                if d is not None and arm is not None:
                    T[S + 'Arm'] = T[S + 'Shoulder'] + d * np.linalg.norm(arm - W[sh][:3, 3])
            else:
                a = P(S + 'Arm')
                if a is not None: T[S + 'Arm'] = T['Chest'] + _carry(F7c, Fwc, a - cw)
    else:
        chain_to('Neck', 'Chest', 'Chest', 'Neck')
        chain_to('LeftArm', 'Chest', 'Chest', 'LeftArm')
        chain_to('RightArm', 'Chest', 'Chest', 'RightArm')
    chain_to('Head', 'Neck', 'Neck', 'Head')
    for S in ('Left', 'Right'):
        chain_to(S + 'ForeArm', S + 'Arm', S + 'Arm', S + 'ForeArm')
        chain_to(S + 'Hand', S + 'ForeArm', S + 'ForeArm', S + 'Hand')
        chain_to(S + 'Leg', S + 'UpLeg', S + 'UpLeg', S + 'Leg')
        chain_to(S + 'Foot', S + 'Leg', S + 'Leg', S + 'Foot')
    return T
def _swing(rig, bi, ci, tgt):
    W = rig.world_mats()
    p = W[bi][:3, 3]
    cur, want = _nrm(W[ci][:3, 3] - p), _nrm(np.asarray(tgt, float) - p)
    if cur is None or want is None: return
    rig.set_world_rot(bi, qmul(q_from_unit(cur, want), rig.wrot_q(bi, W)))
def _twist(rig, bi, axis, ai, ci, tgt_line):
    W = rig.world_mats()
    proj = lambda v: v - axis * (v @ axis)
    cur = _nrm(proj(W[ci][:3, 3] - W[ai][:3, 3])); want = _nrm(proj(tgt_line))
    if cur is None or want is None: return
    ang = math.atan2(float(np.cross(cur, want) @ axis), float(cur @ want))
    qa = np.array([axis[0]*math.sin(ang/2), axis[1]*math.sin(ang/2), axis[2]*math.sin(ang/2), math.cos(ang/2)])
    rig.set_world_rot(bi, qmul(qa, rig.wrot_q(bi, W)))
def solve_full_body(rig, t7w, hips=None):
    T = rig_targets(rig, t7w, hips if hips is not None else t7w['Hips'])
    hi = rig.bone('Hips')
    rig.set_world_pos(hi, T['Hips'])
    sp = rig.bone('Spine')
    if sp is not None and sp != hi and 'Spine' in T:
        _swing(rig, hi, sp, T['Spine'])
        lu, ru = rig.bone('LeftUpLeg'), rig.bone('RightUpLeg')
        W = rig.world_mats()
        ax = _nrm(W[sp][:3, 3] - W[hi][:3, 3])
        if lu is not None and ru is not None and ax is not None and 'LeftUpLeg' in T and 'RightUpLeg' in T:
            _twist(rig, hi, ax, lu, ru, T['RightUpLeg'] - T['LeftUpLeg'])
    for drv, child in SWINGS:
        b = rig.name2i.get(drv, rig.bone(drv)); c = rig.bone(child)
        if b is None or c is None or child not in T or b == c: continue
        _swing(rig, b, c, T[child])
        if child == 'Neck':
            la = rig.name2i.get('LeftShoulder', rig.bone('LeftArm'))
            ra = rig.name2i.get('RightShoulder', rig.bone('RightArm'))
            tl = T.get('LeftShoulder', T.get('LeftArm')); tr = T.get('RightShoulder', T.get('RightArm'))
            W = rig.world_mats(); ax = _nrm(W[c][:3, 3] - W[b][:3, 3])
            if la is not None and ra is not None and ax is not None and tl is not None and tr is not None:
                _twist(rig, b, ax, la, ra, tr - tl)
    W = rig.world_mats(); err = {}
    for j in FBIK_JOINTS:
        i = rig.bone(j)
        if i is not None and j in T:
            err[j] = float(np.linalg.norm(W[i][:3, 3] - T[j]))
    return {'targets': T, 'err': err, 'max': max(err.values()) if err else 0.0}

# ---------- full pair pose ----------
MAP = {'Chest': 'Spine2'}
def delta_pose(rig, G, yaw=None):
    if yaw is None: yaw=YAW180
    """Step 1 (mixer-retarget equivalent): desired world rot per mapped bone
    = G_src @ YAW180 @ rest_world_rot. Unmapped bones keep rest local."""
    rig.reset()
    # flip whole rig into source space via the Hips ancestor chain root:
    # apply yaw180 as world delta on every mapped bone instead (below).
    order = ['Hips', 'Spine', 'Chest', 'Neck', 'Head', 'LeftShoulder', 'LeftArm',
             'LeftForeArm', 'LeftHand', 'RightShoulder', 'RightArm', 'RightForeArm',
             'RightHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase',
             'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase']
    for wh in order:
        i = rig.bone(wh)
        if i is None or wh not in G: continue
        rest_q = mat2q(rig.rest_world[i][:3, :3] / np.linalg.norm(rig.rest_world[i][:3, :3], axis=0))
        rig.set_world_rot(i, qmul(G[wh], qmul(yaw, rest_q)))
def pose_pair(skel, atk_rig, rec_rig, atk_clip, rec_clip, f, scale=None):
    """Pose both rigs for pair frame f. Returns metrics dict."""
    origin = rec_clip['root_t'][0]
    if scale is None:
        scale = atk_rig.hips_rest_y / float(skel.get('root_rest_y', 1.15))
    wA, GA, pA = t7_pair_world(skel, atk_clip, f, origin, scale)
    wB, GB, pB = t7_pair_world(skel, rec_clip, f, origin, scale)
    delta_pose(atk_rig, GA); delta_pose(rec_rig, GB)
    # receiver hips height: own scale grounded, thrower scale while lifted
    # (fighter.js #1881 blend; here both rigs share hips height so kR==scale)
    resA = solve_full_body(atk_rig, wA)
    resB = solve_full_body(rec_rig, wB)
    return {'scale': scale, 'atk': resA, 'rec': resB, 'wA': wA, 'wB': wB, 'pA': pA, 'pB': pB}

# ---------- V25 orientation fix (Muse Fringe Dec 27) ----------
# Diagnosis: FBIK swing-only solve leaves bone ROLL unconstrained.
# Measured vs source desired orientation G@YAW180@rest: Pantera Hips
# 57deg off, UpLeg 22-35deg, Foot inherits shin roll, toe never aimed.
# Fix: parent-first set world rot to source desired exactly, then minimal
# swing back onto FBIK child target (preserves roll, restores positions).
# Foot swings onto ToeBase target. Two passes.
ORIENT_ORDER=[('Hips','Spine'),('Spine','Chest'),('Chest','Neck'),('Neck','Head'),
 ('LeftShoulder','LeftArm'),('LeftArm','LeftForeArm'),('LeftForeArm','LeftHand'),
 ('RightShoulder','RightArm'),('RightArm','RightForeArm'),('RightForeArm','RightHand'),
 ('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot'),('LeftFoot','LeftToeBase'),
 ('RightUpLeg','RightLeg'),('RightLeg','RightFoot'),('RightFoot','RightToeBase')]
def desired_q(rig,bone,G,yaw=None):
    if yaw is None: yaw=YAW180
    i=rig.bone(bone)
    rest_q=mat2q(rig.rest_world[i][:3,:3]/np.linalg.norm(rig.rest_world[i][:3,:3],axis=0))
    return qmul(G[bone],qmul(yaw,rest_q))
def fix_orientation(rig,G,T,w,yaw=None):
    # toe targets at rig length along source Foot->Toe direction
    T=dict(T)
    for S in ('Left','Right'):
        fi,ti=rig.bone(S+'Foot'),rig.bone(S+'ToeBase')
        if fi is not None and ti is not None and S+'Foot' in T:
            L=np.linalg.norm(rig.rest_pos[S+'ToeBase']-rig.rest_pos[S+'Foot'])
            d=_nrm(w[S+'ToeBase']-w[S+'Foot'])
            if d is not None: T[S+'ToeBase']=T[S+'Foot']+d*L
    for _ in range(2):
        for bone,child in ORIENT_ORDER:
            i=rig.bone(bone)
            if i is None or bone not in G: continue
            rig.set_world_rot(i,desired_q(rig,bone,G,yaw))
            c=rig.bone(child)
            if c is not None and child in T and bone!='Hips':  # pelvis exact source orientation; spine re-solved downstream
                _swing(rig,i,c,T[child])
    # terminal bones exact source orientation
    for bone in ('Head','LeftHand','RightHand'):
        i=rig.bone(bone)
        if i is not None and bone in G: rig.set_world_rot(i,desired_q(rig,bone,G,yaw))
    return T

# ---------- V27 mesh-facing fix (Muse Fringe Dec 27) ----------
# Pantera GLB: MESH faces +Z (eyes/teeth/boot toes +Z) but template
# skeleton toes -Z and named-Left at -X = mesh RIGHT. WH analyzeRig
# (t3anims.js) detects this: swapLR anatomical sides from mesh, no
# facing flip in +Z instance space, toe-behind-heel foot guard.
# Painter assumed mesh -Z like Cape: yaw180 + no swap reversed her
# whole mesh front/back vs skeleton (knees/boots/pelvis wrong way).
# Cape mesh faces -Z (eyes -Z, cape +Z back): yaw180, no swap, correct.
IDENT_Q=np.array([0.,0,0,1])
def swap_lr(d):
    out={}
    for k,v in d.items():
        if k.startswith('Left'): out['Right'+k[4:]]=v
        elif k.startswith('Right'): out['Left'+k[5:]]=v
        else: out[k]=v
    return out
# per-fighter config: (swap source L/R onto named bones, rest yaw)
PANTERA_CFG={'swap':True,'yaw':IDENT_Q,'mesh_front_rest':np.array([0.,0,1])}
CAPE_CFG={'swap':False,'yaw':YAW180,'mesh_front_rest':np.array([0.,0,-1])}
def cfg_pose(rig,G,w,cfg):
    if cfg['swap']: G,w=swap_lr(G),swap_lr(w)
    delta_pose(rig,G,yaw=cfg['yaw'])
    res=solve_full_body(rig,w)
    fix_orientation(rig,G,res['targets'],w,yaw=cfg['yaw'])
    return res
