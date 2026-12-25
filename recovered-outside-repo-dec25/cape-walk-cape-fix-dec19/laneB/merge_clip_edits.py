#!/usr/bin/env python3
"""Copy cape-bone translation channel values for given clips from SRC.glb
into DST.glb (in place payload rewrite; same structure required).
Usage: merge_clip_edits.py SRC.glb DST.glb clip[:dstclip] ..."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from cape_cloth import GLB

src, dst = GLB(sys.argv[1]), GLB(sys.argv[2])
out = bytearray(dst.data)
for spec in sys.argv[3:]:
    sclip, _, dclip = spec.partition(':'); dclip = dclip or sclip
    sa = [a for a in src.g['animations'] if a['name'] == sclip][0]
    da = [a for a in dst.g['animations'] if a['name'] == dclip][0]
    schan = {(c['target']['node'], c['target']['path']): c for c in sa['channels']}
    n = 0
    for c in da['channels']:
        node = c['target']['node']
        if c['target']['path'] != 'translation': continue
        if not dst.g['nodes'][node].get('name', '').startswith('cape_'): continue
        svals = src.accessor(sa['samplers'][schan[(node, 'translation')]['sampler']]['output'])
        acc = da['samplers'][c['sampler']]['output']
        assert dst.accessor(acc).shape == svals.shape, (dclip, node)
        off = dst.accessor_offset(acc); raw = svals.astype('<f4').tobytes()
        out[off:off+len(raw)] = raw; n += 1
    print(dclip, 'channels copied', n)
open(sys.argv[2], 'wb').write(out)
print('wrote', sys.argv[2], len(out))
