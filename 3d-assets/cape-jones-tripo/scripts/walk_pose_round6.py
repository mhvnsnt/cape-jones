"""Cape Jones walk pose audit + correction core (round 6, lane D).

Self-contained (numpy only). Works on any GLB with the Cape Jones rig node
names (Hips/Spine/Spine1/Spine2/Neck/Head, Left/Right Shoulder/Arm/ForeArm/
Hand + ShoulderHelper), regardless of extra clips/morphs/cape work added by
other lanes: it only APPENDS new animation clips and never edits existing
channels, meshes, morphs, materials or nodes.

World convention (verified from round5 GLB): Y up, character faces -Z,
character's left is -X. Limb bones point along local +Y (child offset +Y).
"""
import json, struct, copy
import numpy as np

# ---------- GLB io ----------
def load_glb(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'glTF', 'not a GLB'
    ver, length = struct.unpack('<II', d[4:12])
    off = 12; js = None; binchunk = b''
    while off < length:
        cl, ct = struct.unpack('<I4s', d[off:off+8]); off += 8
        chunk = d[off:off+cl]; off += cl
        if ct == b'JSON': js = json.loads(chunk)
        elif ct == b'BIN\x00': binchunk = chunk
    return js, bytearray(binchunk)

def save_glb(path, js, binchunk):
    jb = json.dumps(js, separators=(',', ':')).encode()
    jb += b' ' * ((-len(jb)) % 4)
    bb = bytes(binchunk); bb += b'\x00' * ((-len(bb)) % 4)
    total = 12 + 8 + len(jb) + 8 + len(bb)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, total))
        f.write(struct.pack('<I4s', len(jb), b'JSON')); f.write(jb)
        f.write(struct.pack('<I4s', len(bb), b'BIN\x00')); f.write(bb)

CT = {5120: ('b',1), 5121: ('B',1), 5122: ('h',2), 5123: ('H',2), 5125: ('I',4), 5126: ('f',4)}
NCOMP = {'SCALAR':1, 'VEC2':2, 'VEC3':3, 'VEC4':4, 'MAT4':16}

def accessor(js, binchunk, idx):
    a = js['accessors'][idx]
    fmt, sz = CT[a['componentType']]; n = NCOMP[a['type']]
    if 'bufferView' in a:
        bv = js['bufferViews'][a['bufferView']]
        stride = bv.get('byteStride', sz*n)
        start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        raw = np.frombuffer(binchunk, dtype=np.uint8)
        arr = np.lib.stride_tricks.as_strided(raw[start:], shape=(a['count'], sz*n),
                                              strides=(stride, 1)).copy()
        arr = arr.view(np.dtype(fmt)).reshape(a['count'], n)
    else:
        arr = np.zeros((a['count'], n), dtype=np.dtype(fmt))
    if 'sparse' in a:
        sp = a['sparse']; cnt = sp['count']
        ibv = js['bufferViews'][sp['indices']['bufferView']]
        ifmt, isz = CT[sp['indices']['componentType']]
        istart = ibv.get('byteOffset', 0) + sp['indices'].get('byteOffset', 0)
        idxs = np.frombuffer(binchunk[istart:istart+cnt*isz], dtype=np.dtype(ifmt))
        vbv = js['bufferViews'][sp['values']['bufferView']]
        vstart = vbv.get('byteOffset', 0) + sp['values'].get('byteOffset', 0)
        vals = np.frombuffer(binchunk[vstart:vstart+cnt*sz*n],
                             dtype=np.dtype(fmt)).reshape(cnt, n)
        arr = arr.astype(vals.dtype); arr[idxs] = vals
    if a.get('normalized'):
        maxv = {5121:255, 5123:65535, 5120:127, 5122:32767}[a['componentType']]
        arr = arr.astype(np.float64) / maxv
    return arr

def append_accessor(js, binchunk, data, typ, component=5126, minmax=False):
    data = np.asarray(data)
    fmt = {5126:'<f4', 5125:'<u4', 5123:'<u2'}[component]
    raw = data.astype(fmt).tobytes()
    while len(binchunk) % 4: binchunk.append(0)
    off = len(binchunk); binchunk.extend(raw)
    js['bufferViews'].append({'buffer':0, 'byteOffset':off, 'byteLength':len(raw)})
    acc = {'bufferView':len(js['bufferViews'])-1, 'componentType':component,
           'count':len(data), 'type':typ}
    if minmax:
        acc['min'] = data.min(axis=0).tolist() if data.ndim > 1 else [float(data.min())]
        acc['max'] = data.max(axis=0).tolist() if data.ndim > 1 else [float(data.max())]
    js['accessors'].append(acc)
    js['buffers'][0]['byteLength'] = len(binchunk)
    return len(js['accessors']) - 1

# ---------- quaternions (xyzw) ----------
def qmul(a, b):
    ax,ay,az,aw = a; bx,by,bz,bw = b
    return np.array([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx,
                     aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz])
def qconj(q): return np.array([-q[0], -q[1], -q[2], q[3]], float)
def qnorm(q):
    q = np.asarray(q, float); return q / np.linalg.norm(q)
def qaxis(axis, deg):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a)
    s = np.sin(np.radians(deg)/2)
    return np.array([a[0]*s, a[1]*s, a[2]*s, np.cos(np.radians(deg)/2)])
def qrot(q, v):
    return qmul(qmul(q, np.array([v[0], v[1], v[2], 0.])), qconj(q))[:3]
def qangle(a, b):
    return float(np.degrees(2*np.arccos(min(1.0, abs(np.dot(qnorm(a), qnorm(b)))))))
def qmat(q):
    x,y,z,w = qnorm(q)
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def q_from_to(a, b):
    """Shortest-arc quaternion rotating unit a to unit b."""
    a = np.asarray(a, float); a /= np.linalg.norm(a)
    b = np.asarray(b, float); b /= np.linalg.norm(b)
    d = float(np.dot(a, b))
    if d > 0.999999: return np.array([0.,0.,0.,1.])
    if d < -0.999999:
        axis = np.cross(a, [1.,0.,0.])
        if np.linalg.norm(axis) < 1e-6: axis = np.cross(a, [0.,1.,0.])
        return qaxis(axis, 180.0)
    axis = np.cross(a, b)
    return qnorm(np.array([axis[0], axis[1], axis[2], 1.0 + d]))

def unit(v):
    v = np.asarray(v, float); n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v
def ang_between(a, b):
    return float(np.degrees(np.arccos(np.clip(
        np.dot(unit(a), unit(b)), -1, 1))))

# ---------- rig / FK ----------
class Rig:
    def __init__(self, js, binchunk):
        self.js, self.bin = js, binchunk
        self.nodes = js['nodes']
        self.name2idx = {n.get('name'): i for i, n in enumerate(self.nodes)}
        self.parent = {}
        for i, n in enumerate(self.nodes):
            for c in n.get('children', []): self.parent[c] = i
        self.order = []
        def visit(i):
            self.order.append(i)
            for c in self.nodes[i].get('children', []): visit(c)
        for i in range(len(self.nodes)):
            if i not in self.parent: visit(i)
        self.rest_t = {i: np.array(n.get('translation', [0,0,0]), float)
                       for i, n in enumerate(self.nodes)}
        self.rest_q = {i: qnorm(n.get('rotation', [0,0,0,1]))
                       for i, n in enumerate(self.nodes)}
        self.rest_s = {i: np.array(n.get('scale', [1,1,1]), float)
                       for i, n in enumerate(self.nodes)}

    @classmethod
    def from_path(cls, path):
        js, b = load_glb(path); return cls(js, b)

    def clip(self, name):
        hits = [a for a in self.js.get('animations', []) if a['name'] == name]
        return hits[0] if hits else None

    def clip_channel_data(self, name):
        """node idx -> {path: (times, values, interpolation)}"""
        a = self.clip(name); assert a is not None, f'clip {name!r} not found'
        data = {}
        for ch in a['channels']:
            samp = a['samplers'][ch['sampler']]
            t = accessor(self.js, self.bin, samp['input']).flatten().astype(float)
            v = accessor(self.js, self.bin, samp['output']).astype(float)
            data.setdefault(ch['target']['node'], {})[ch['target']['path']] = (
                t, v, samp.get('interpolation', 'LINEAR'))
        return data

    def clip_frames(self, name):
        """Sample every node at the Hips rotation key times (this rig's clips
        key all body channels on one time base; static channels hold).
        Returns (times, [ {node:(t,q,s)} per frame ])."""
        data = self.clip_channel_data(name)
        hips = self.name2idx['Hips']
        times = data[hips]['rotation'][0]
        frames = []
        for fi, tm in enumerate(times):
            local = {}
            for i in range(len(self.nodes)):
                d = data.get(i, {})
                def get(path, rest):
                    if path not in d: return rest.copy()
                    t, v, _ = d[path]
                    if len(v) == len(times): return v[fi].copy()
                    # static / endpoint channel: sample by time (linear/slerp)
                    if tm <= t[0]: return v[0].copy()
                    if tm >= t[-1]: return v[-1].copy()
                    k = np.searchsorted(t, tm) - 1
                    f = (tm - t[k]) / (t[k+1] - t[k])
                    if path == 'rotation':
                        qa, qb = qnorm(v[k]), qnorm(v[k+1])
                        if np.dot(qa, qb) < 0: qb = -qb
                        return qnorm(qa + f*(qb-qa))
                    return v[k]*(1-f) + v[k+1]*f
                local[i] = (get('translation', self.rest_t[i]),
                            qnorm(get('rotation', self.rest_q[i])),
                            get('scale', self.rest_s[i]))
            frames.append(local)
        return times, frames

    def pose_local(self, local):
        world = {}
        for i in self.order:
            t, q, s = local[i]
            L = np.eye(4); L[:3,:3] = qmat(q) @ np.diag(s); L[:3,3] = t
            p = self.parent.get(i)
            if p is None:
                M = L; wq = q
            else:
                M = world[p][2] @ L; wq = qnorm(qmul(world[p][1], q))
            world[i] = (M[:3,3].copy(), wq, M)
        return world

    def pos(self, world, name): return world[self.name2idx[name]][0]
    def wq(self, world, name): return world[self.name2idx[name]][1]

    def rest_world(self):
        return self.pose_local({i: (self.rest_t[i], self.rest_q[i], self.rest_s[i])
                                for i in range(len(self.nodes))})

def apply_world_delta(rig, local, node_name, delta_q):
    """Premultiply node world orientation by delta_q, rewriting its local q.
    Children follow. Returns new local dict entry applied in place."""
    i = rig.name2idx[node_name]
    world = rig.pose_local(local)
    p = rig.parent.get(i)
    parent_wq = world[p][1] if p is not None else np.array([0.,0.,0.,1.])
    t, q, s = local[i]
    local_q = qnorm(qmul(qmul(qmul(qconj(parent_wq), delta_q), parent_wq), q))
    local[i] = (t, local_q, s)
    return local_q

# ---------- pose metrics ----------
FWD = np.array([0., 0., -1.])   # character forward
UP = np.array([0., 1., 0.])
DOWN = np.array([0., -1., 0.])

def swing_deg(d):
    """Sagittal angle of a limb direction from straight down; + = forward."""
    return float(np.degrees(np.arctan2(-d[2], -d[1])))
def abduct_deg(d, side):
    """Frontal angle from straight down; + = away from midline."""
    sgn = -1.0 if side == 'Left' else 1.0   # left is -X
    return float(np.degrees(np.arctan2(sgn*d[0], -d[1])))
def dir_from_swing_abduct(swing, abduct, side):
    """Unit direction with given sagittal swing / frontal abduction (deg).
    Built as down rotated by swing about X-ish then abduction; exact inverse
    of swing_deg/abduct_deg up to the usual spherical coupling."""
    sgn = -1.0 if side == 'Left' else 1.0
    # solve: tan(swing) = -z/-y ; tan(abduct) = sgn*x/-y ; |d|=1, y<0
    ty = 1.0
    x = sgn * np.tan(np.radians(abduct)) * ty
    z = -np.tan(np.radians(swing)) * ty
    return unit(np.array([x, -ty, z]))

def palm_normal(rig, world, side):
    """Palm-facing direction from finger-base geometry.
    hand_dir = wrist->middle finger base; across = pinky->index.
    normal = across x hand_dir, sign calibrated so rest-pose palm faces
    forward-ish/down in T-pose is NOT assumed: caller interprets components.
    We fix sign by thumb: palm normal points away from thumb side of the
    hand plane is ambiguous, so use anatomical check at rest in audit."""
    hand = rig.pos(world, side+'Hand')
    mid = rig.pos(world, side+'HandMiddle1')
    idx = rig.pos(world, side+'HandIndex1')
    pky = rig.pos(world, side+'HandPinky1')
    hd = unit(mid - hand)
    across = unit(idx - pky)
    n = unit(np.cross(across, hd))
    # sign calibration: at rest (T-pose) both palms face DOWN; the raw cross
    # product gives +Y for Left, -Y for Right, so flip Left.
    if side == 'Left': n = -n
    return n, hd

def pose_metrics(rig, world, local=None):
    P = lambda n: rig.pos(world, n)
    hips, sp, sp1, sp2, neck, head = (P('Hips'), P('Spine'), P('Spine1'),
                                      P('Spine2'), P('Neck'), P('Head'))
    torso = neck - hips
    m = {}
    m['torso_fwd_lean_deg'] = float(np.degrees(np.arctan2(-torso[2], torso[1])))
    m['torso_roll_deg'] = float(np.degrees(np.arctan2(torso[0], torso[1])))
    # spine segment bends
    m['spine_seg1_bend_deg'] = ang_between(sp-hips, sp1-sp)
    m['spine_seg2_bend_deg'] = ang_between(sp1-sp, sp2-sp1)
    m['spine_seg3_bend_deg'] = ang_between(sp2-sp1, neck-sp2)
    m['chest_hip_dist_m'] = float(np.linalg.norm(sp2-hips))
    m['neck_hip_dist_m'] = float(np.linalg.norm(neck-hips))
    m['hips_y'] = float(hips[1]); m['neck_y'] = float(neck[1]); m['head_y'] = float(head[1])
    # shoulder girdle: arm joints relative to chest (Spine2)
    for side in ('Left', 'Right'):
        shj, arm = P(side+'Shoulder'), P(side+'Arm')
        m[side+'_shoulder_joint_fwd_of_chest_m'] = float(-(shj-sp2)[2])
        m[side+'_arm_joint_fwd_of_chest_m'] = float(-(arm-sp2)[2])
        m[side+'_arm_joint_above_chest_m'] = float((arm-sp2)[1])
        m[side+'_arm_joint_out_m'] = float(abs(arm[0]-sp2[0]))
    sh_line = P('RightArm') - P('LeftArm')
    hip_line = P('RightUpLeg') - P('LeftUpLeg')
    m['shoulder_line_roll_deg'] = float(np.degrees(np.arctan2(sh_line[1], sh_line[0])))
    m['shoulder_yaw_deg'] = float(np.degrees(np.arctan2(-sh_line[2], sh_line[0])))
    m['hip_yaw_deg'] = float(np.degrees(np.arctan2(-hip_line[2], hip_line[0])))
    m['chest_vs_hip_yaw_deg'] = m['shoulder_yaw_deg'] - m['hip_yaw_deg']
    # head facing: Head local +Z is forward at rest (verified: jaw/mouth -Z world)
    head_fwd = qrot(rig.wq(world, 'Head'), [0,0,1])
    m['head_pitch_deg'] = float(np.degrees(np.arctan2(head_fwd[1],
                                    np.hypot(head_fwd[0], head_fwd[2]))))  # + looking up
    m['head_yaw_deg'] = float(np.degrees(np.arctan2(head_fwd[0], -head_fwd[2])))
    m['head_vs_torso_deg'] = ang_between(head-neck, torso)

    for side in ('Left', 'Right'):
        sgn = -1.0 if side == 'Left' else 1.0
        sh, el, wr = P(side+'Arm'), P(side+'ForeArm'), P(side+'Hand')
        upper = unit(el-sh); fore = unit(wr-el)
        pn, hand_dir = palm_normal(rig, world, side)
        # elbow flex + direction the forearm deviates from upper-arm line
        flex = ang_between(upper, fore)
        dev = fore - upper*np.dot(fore, upper)
        dev = unit(dev) if np.linalg.norm(dev) > 1e-9 else np.zeros(3)
        m[side+'_upper_swing_deg'] = swing_deg(upper)
        m[side+'_upper_abduct_deg'] = abduct_deg(upper, side)
        m[side+'_upper_from_down_deg'] = ang_between(upper, DOWN)
        m[side+'_elbow_flex_deg'] = flex
        m[side+'_elbow_dev_fwd'] = float(np.dot(dev, FWD))     # +1 bends forward
        m[side+'_elbow_dev_up'] = float(np.dot(dev, UP))
        m[side+'_elbow_dev_out'] = float(sgn*dev[0])
        m[side+'_fore_swing_deg'] = swing_deg(fore)
        m[side+'_fore_abduct_deg'] = abduct_deg(fore, side)
        m[side+'_fore_from_down_deg'] = ang_between(fore, DOWN)
        # wrist: total deviation + signed sagittal (extension = hand tips
        # backward/up relative forearm = swing decreases... defined below)
        m[side+'_wrist_total_deg'] = ang_between(fore, hand_dir)
        # signed: + flexion (palm-side bend, hand swing increases past forearm
        # toward forward/down), - extension (backward bend, user complaint)
        m[side+'_wrist_sagittal_deg'] = swing_deg(hand_dir) - swing_deg(fore)
        m[side+'_wrist_frontal_deg'] = abduct_deg(hand_dir, side) - abduct_deg(fore, side)
        m[side+'_hand_swing_deg'] = swing_deg(hand_dir)
        m[side+'_hand_abduct_deg'] = abduct_deg(hand_dir, side)
        m[side+'_hand_from_down_deg'] = ang_between(hand_dir, DOWN)
        # palm orientation components
        m[side+'_palm_fwd'] = float(np.dot(pn, FWD))
        m[side+'_palm_up'] = float(np.dot(pn, UP))
        m[side+'_palm_inward'] = float(-sgn*pn[0])   # +1 palm faces thigh/midline
        # thumb direction (forward in anatomical neutral at side)
        thumb = unit(P(side+'HandThumb1') - wr)
        m[side+'_thumb_fwd'] = float(np.dot(thumb, FWD))
        m[side+'_thumb_up'] = float(np.dot(thumb, UP))
        m[side+'_hand_y'] = float(wr[1])
        m[side+'_hand_fwd_m'] = float(-wr[2])
        m[side+'_hand_out_m'] = float(sgn*wr[0])
        m[side+'_elbow_y'] = float(el[1])
        m[side+'_hand_minus_elbow_y_m'] = float(wr[1]-el[1])
        m[side+'_hand_behind_elbow_m'] = float((wr-el)[2])  # + = behind elbow
        # upper-arm twist proxy: elbow pole = direction elbow point faces,
        # approx -deviation direction; report its fwd/up/out components
        m[side+'_elbow_pole_fwd'] = float(-np.dot(dev, FWD))
        m[side+'_elbow_pole_up'] = float(-np.dot(dev, UP))
    # legs (must stay unchanged)
    for side in ('Left', 'Right'):
        up, kn, ft, toe = (P(side+'UpLeg'), P(side+'Leg'),
                           P(side+'Foot'), P(side+'ToeBase'))
        m[side+'_knee_flex_deg'] = ang_between(unit(kn-up), unit(ft-kn))
        m[side+'_toe_y'] = float(toe[1]); m[side+'_toe_fwd_m'] = float(-toe[2])
        m[side+'_foot_y'] = float(ft[1])
    m['stride_fwd_sep_m'] = abs(m['Left_toe_fwd_m'] - m['Right_toe_fwd_m'])
    if local is not None:
        for name in ('Spine','Spine1','Spine2','Neck','Head',
                     'LeftShoulder','LeftArm','LeftForeArm','LeftHand',
                     'RightShoulder','RightArm','RightForeArm','RightHand'):
            i = rig.name2idx[name]
            m[name+'_local_dev_from_rest_deg'] = qangle(local[i][1], rig.rest_q[i])
    return m

def summarize(rows):
    out = {}
    for k in rows[0]:
        v = np.array([r[k] for r in rows], float)
        out[k] = {'min': round(float(v.min()),3), 'max': round(float(v.max()),3),
                  'mean': round(float(v.mean()),3),
                  'range': round(float(v.max()-v.min()),3)}
    return out

def clip_metrics(rig, name):
    times, frames = rig.clip_frames(name)
    rows = [pose_metrics(rig, rig.pose_local(fr), fr) for fr in frames]
    return times, frames, rows, summarize(rows)

def ancestor_chain(rig, name):
    i = rig.name2idx[name]; chain = []
    while i is not None:
        chain.append(i); i = rig.parent.get(i)
    return list(reversed(chain))

def world_of(rig, local, name):
    """World (pos, quat) of one node via its ancestor chain only (fast path;
    assumes unit scales on the chain, true for this rig's body bones --
    verified in audit: all body scale channels are 1)."""
    pos = np.zeros(3); wq = np.array([0.,0.,0.,1.])
    for i in ancestor_chain(rig, name):
        t, q, s = local[i]
        pos = pos + qrot(wq, t * s)
        wq = qnorm(qmul(wq, q))
    return pos, wq

def apply_world_delta_fast(rig, local, node_name, delta_q):
    i = rig.name2idx[node_name]
    p = rig.parent.get(i)
    if p is None:
        parent_wq = np.array([0.,0.,0.,1.])
    else:
        _, parent_wq = world_of(rig, local, rig.nodes[p]['name'])
    t, q, s = local[i]
    local_q = qnorm(qmul(qmul(qmul(qconj(parent_wq), delta_q), parent_wq), q))
    local[i] = (t, local_q, s)
    return local_q

def palm_normal_local(rig, local, side):
    hand, _ = world_of(rig, local, side+'Hand')
    mid, _ = world_of(rig, local, side+'HandMiddle1')
    idx, _ = world_of(rig, local, side+'HandIndex1')
    pky, _ = world_of(rig, local, side+'HandPinky1')
    hd = unit(mid - hand)
    across = unit(idx - pky)
    n = unit(np.cross(across, hd))
    if side == 'Left': n = -n
    return n, hd
