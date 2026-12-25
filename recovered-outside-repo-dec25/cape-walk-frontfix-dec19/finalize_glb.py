#!/usr/bin/env python3
"""Append de-shared cape translation accessors to a GLB from baked deltas.
Cape translation accessors in the source are SHARED across clip families
(all walk-family clips share one accessor set), so in-place payload edits
clobber sibling clips. This appends fresh bufferViews/accessors per baked
clip and repoints only those clips' samplers; every other clip untouched.
Usage: finalize_glb.py ORIGINAL.glb OUT.glb baked-deltas.npz [idle_fixed.glb]"""
import sys, os, json, struct, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from cape_cloth import GLB, Pose
from apply_cape_cloth import COLS, ROWS

orig_path, out_path, npz_path = sys.argv[1], sys.argv[2], sys.argv[3]
idle_fixed = sys.argv[4] if len(sys.argv) > 4 else None
glb = GLB(orig_path)
deltas = dict(np.load(npz_path))
idle_local = {}
if idle_fixed:
    idle_local = dict(np.load(idle_fixed))

g = json.loads(json.dumps(glb.g))
bin_data = bytearray(glb.data[glb.bin0:glb.bin0+glb.bin_len])
def pad4(b, byte=0):
    while len(b) % 4: b.append(byte)
    return b
pad4(bin_data)
clips = ['idle','walk','walk_default_masc','idle_default_masc','run','wave','talk_gesture',
         'campy_walk','campy_hunched_walk']
for clip in clips:
    pose = Pose(glb, clip)
    parent_R = []
    for t in pose.key_times:
        M, JM, W = pose.model_mats(t)
        parent_R.append(M[glb.name2joint['Spine2']][:3,:3].copy())
    anim = [a for a in g['animations'] if a['name'] == clip][0]
    chan = {(c['target']['node'], c['target']['path']): c for c in anim['channels']}
    for ci in range(COLS):
        for r in range(ROWS):
            if r == 0: continue
            name = f'cape_{ci:02d}_{r}'
            node = glb.name2node[name]
            c = chan[(node, 'translation')]
            s = anim['samplers'][c['sampler']]
            orig_vals = glb.accessor(s['output']).astype(np.float64)
            if clip in ('idle','idle_default_ik') and name in idle_local:
                vals = idle_local[name]
            else:
                d = deltas[clip][:, ci*ROWS+r]
                local = np.array([parent_R[fi].T @ d[fi] for fi in range(len(d))])
                vals = orig_vals + local
            raw = vals.astype('<f4').tobytes()
            off = len(bin_data); bin_data += raw; pad4(bin_data)
            g['bufferViews'].append(dict(buffer=0, byteOffset=off, byteLength=len(raw)))
            g['accessors'].append(dict(bufferView=len(g['bufferViews'])-1,
                componentType=5126, count=len(vals), type='VEC3',
                min=vals.min(0).tolist(), max=vals.max(0).tolist()))
            s['output'] = len(g['accessors']) - 1
    print(clip, 'de-shared', flush=True)
g['buffers'][0]['byteLength'] = len(bin_data)
json_bytes = pad4(bytearray(json.dumps(g, separators=(',', ':')).encode()), 0x20)
total = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
out = bytearray()
out += struct.pack('<III', 0x46546C67, 2, total)
out += struct.pack('<II', len(json_bytes), 0x4E4F534A) + json_bytes
out += struct.pack('<II', len(bin_data), 0x004E4942) + bin_data
open(out_path, 'wb').write(out)
print('wrote', out_path, len(out), 'sha256', hashlib.sha256(bytes(out)).hexdigest())
