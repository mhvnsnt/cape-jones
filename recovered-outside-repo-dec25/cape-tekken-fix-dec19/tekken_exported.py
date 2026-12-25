import json,struct,os
import numpy as np
p='/home/hatch/workspace/cape-tekken-fix-dec19/cape_tekken_actions.glb'
d=open(p,'rb').read();ln=struct.unpack('<I',d[12:16])[0];g=json.loads(d[20:20+ln]);off=20+ln;bln=struct.unpack('<I',d[off:off+4])[0];BIN=d[off+8:off+8+bln]
def acc(i):
 a=g['accessors'][i];dt={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 bv=g['bufferViews'][a['bufferView']]
 return np.frombuffer(BIN,dtype=dt,count=a['count']*n,offset=bv.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],n).astype(float)
ANIMS={}
for a in g.get('animations',[]):
 chans={}
 for c in a['channels']:
  s=a['samplers'][c['sampler']]; node=g['nodes'][c['target']['node']].get('name')
  chans[(node,c['target']['path'])]=(acc(s['input']).ravel(),acc(s['output']))
 ANIMS[a['name']]=chans
 print(a['name'],len(chans),max(v[0][-1] for v in chans.values()))
def sample(ch,t):
 times,vals=ch;i=min(max(np.searchsorted(times,t),1),len(times)-1)
 if times[i]==times[i-1]:return vals[i-1]
 u=(t-times[i-1])/(times[i]-times[i-1]);a,b=vals[i-1],vals[i]
 if len(a)==4 and np.dot(a,b)<0:b=-b
 q=a*(1-u)+b*u
 return q/np.linalg.norm(q) if len(a)==4 else q
