#!/usr/bin/env python3
"""Gate: drawn pieces clean-alpha complete shapes, no square cuts/windows."""
import hashlib,json,os,sys
import numpy as np
from PIL import Image
B=os.path.expanduser('~/workspace/cape-jones-rig')
block=set()
try:
 d=json.load(open(f'{B}/assets/UNUSED-BLOCKLIST.json'))
 block=set(d.get('hashes',d if isinstance(d,list) else []))
except Exception as e: print('blocklist unread',e)
fails=[]
for n in ['cape','head_cowl','face','eyes','mouth','torso','arm_L','arm_R','hand_L','hand_R','pelvis','leg_L','leg_R','boots']:
 p=f'{B}/assets/drawn-pieces-front/{n}.png'; im=Image.open(p).convert('RGBA'); a=im.getchannel('A')
 corners=[a.getpixel(x) for x in [(0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1)]]
 fill=sum(1 for v in a.getdata() if v>10)/(im.width*im.height)
 m=np.asarray(a)>10
 edge=max(m[:,0].mean(),m[:,-1].mean(),m[0,:].mean(),m[-1,:].mean())
 h=hashlib.sha256(open(p,'rb').read()).hexdigest()
 bad=[]
 if max(corners)>10: bad.append('opaque-corner')
 if fill>0.92: bad.append(f'fill{fill:.2f}')
 if edge>0.95: bad.append(f'straight-edge{edge:.2f}')
 if h in block: bad.append('blocklisted')
 print(n,im.size,f'fill={fill:.2f} edge={edge:.2f}',bad or 'PASS')
 if bad: fails.append((n,bad))
print('GATE','FAIL '+str(fails) if fails else 'PASS 14/14 drawn pieces, 0 square cuts')
sys.exit(1 if fails else 0)
