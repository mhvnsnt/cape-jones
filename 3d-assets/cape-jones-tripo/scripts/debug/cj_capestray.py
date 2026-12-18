import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
c=bpy.data.objects['CapeJones_Cape']; mw=c.matrix_world
P=np.array([tuple(mw@p.center) for p in c.data.polygons])
m=np.abs(P[:,0])>0.32
m&=P[:,2]>1.25
q=P[m]; print('stray faces',m.sum())
import collections
h=collections.Counter([ (round(x,1),round(y,1),round(z,1)) for x,y,z in q])
for k,v in sorted(h.items()): print(k,v)
