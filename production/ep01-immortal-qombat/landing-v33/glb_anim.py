"""GLB-native animation sampler (interaction clips held in model GLBs).
Muse Fringe Jan 1 2027. Samples translation/rotation/scale channels,
LINEAR/STEP, slerp rotations. Morph weights ignored (painter has none)."""
import struct, json
import numpy as np
from wh_anim_applier import qnorm

class GlbAnims:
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
            return raw.astype(np.float64)
        self.clips = {}
        for a in g.get('animations', []):
            chans = []
            dur = 0.0
            for ch in a['channels']:
                s = a['samplers'][ch['sampler']]
                times = acc(s['input']).ravel()
                vals = acc(s['output'])
                dur = max(dur, float(times[-1]) if len(times) else 0)
                chans.append((ch['target']['node'], ch['target']['path'],
                              times, vals, s.get('interpolation', 'LINEAR')))
            self.clips[a['name']] = (dur, chans)
    def duration(self, name):
        return self.clips[name][0]
    def apply(self, rig, name, t, loop=True):
        """Pose rig from GLB clip at time t (seconds). Returns duration."""
        dur, chans = self.clips[name]
        rig.reset()
        if dur > 0:
            t = (t % dur) if loop else min(max(t, 0.0), dur)
        for node, path, times, vals, interp in chans:
            if path in ('weights', 'scale'):
                continue  # V33: scale channels squash/stretch (talk_gesture 0.82-1.18) and persisted via rest_s; ignore
            if len(times) == 1 or t <= times[0]:
                v = vals[0]
            elif t >= times[-1]:
                v = vals[-1]
            else:
                i = int(np.searchsorted(times, t)) - 1
                if interp == 'STEP':
                    v = vals[i]
                else:
                    k = (t - times[i]) / max(times[i+1] - times[i], 1e-9)
                    if path == 'rotation':
                        q0, q1 = qnorm(vals[i]), qnorm(vals[i+1])
                        if np.dot(q0, q1) < 0: q1 = -q1
                        v = qnorm(q0 * (1-k) + q1 * k)
                    else:
                        v = vals[i] * (1-k) + vals[i+1] * k
            if path == 'translation':
                rig.lt[node] = np.array(v[:3], float)
            elif path == 'rotation':
                rig.lq[node] = qnorm(np.array(v[:4], float))
            elif path == 'scale':
                rig.rest_s[node] = np.array(v[:3], float)
        return dur

def place(rig, anchor_xz, yaw_deg):
    """Rotate whole rig about Y at origin then translate to anchor (x,z).
    Applied on root scene node local TRS after clip sampling: root local
    rotation is X-90 (Y-up conversion); premultiply world Y yaw in the
    parentless frame by composing lt/lq directly is wrong, so instead
    rotate every node's rest-frame position via root: we set root lt/lq
    = yaw * clip_root. Root clip TRS is in glTF Y-up world already."""
    from wh_anim_applier import qmul
    root = [i for i in range(len(rig.nodes)) if i not in rig.parent][0]
    half = np.radians(yaw_deg) / 2
    yawq = np.array([0, np.sin(half), 0, np.cos(half)])
    # rotate root translation around Y, then offset
    lt = rig.lt[root].copy()
    c, s = np.cos(np.radians(yaw_deg)), np.sin(np.radians(yaw_deg))
    rig.lt[root] = np.array([c*lt[0] + s*lt[2] + anchor_xz[0], lt[1],
                             -s*lt[0] + c*lt[2] + anchor_xz[1]])
    rig.lq[root] = qnorm(qmul(yawq, rig.lq[root]))
