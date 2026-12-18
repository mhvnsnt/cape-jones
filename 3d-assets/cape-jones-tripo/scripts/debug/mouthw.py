import bpy,numpy as np
from collections import defaultdict
for f in ('step4','step4b'):
    bpy.ops.wm.open_mainfile(filepath=f'/home/user/work/out/{f}.blend'); body=bpy.data.objects['CapeJones_Body']; me=body.data; vg={g.index:g.name for g in body.vertex_groups}
    acc=defaultdict(list)
    for v in me.vertices:
        w=body.matrix_world@v.co
        if abs(w.x)<0.03 and 1.57<w.z<1.60 and w.y>0.15:
            for g in v.groups: acc[vg[g.group]].append(g.weight)
    print(f,'upper lip/philtrum',{k:(len(x),round(float(np.mean(x)),2)) for k,x in acc.items()})
    acc=defaultdict(list)
    for v in me.vertices:
        w=body.matrix_world@v.co
        if abs(w.x)<0.03 and 1.535<w.z<1.56 and w.y>0.15:
            for g in v.groups: acc[vg[g.group]].append(g.weight)
    print(f,'lower lip',{k:(len(x),round(float(np.mean(x)),2)) for k,x in acc.items()})
