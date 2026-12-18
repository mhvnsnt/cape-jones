import sys; sys.path.insert(0,'/home/user/work/scripts')
from cj_common import *
import bpy, numpy as np
reset(); arm,mesh=load('/home/user/work/src/cape-jones-tripo-raw.glb')
mw=mesh.matrix_world
vg=mesh.vertex_groups.new(name='keep')
idx=[v.index for v in mesh.data.vertices if (mw@v.co).z>1.47]
vg.add(idx,0.45,"REPLACE")
for inv,fac in ((True,1.0),):
    d=mesh.modifiers.new('dec','DECIMATE'); d.ratio=0.12; d.vertex_group='keep'; d.vertex_group_factor=fac; d.invert_vertex_group=inv
    while mesh.modifiers[0].name!='dec': bpy.context.view_layer.objects.active=mesh; bpy.ops.object.modifier_move_up(modifier='dec')
    dg=bpy.context.evaluated_depsgraph_get(); ev=mesh.evaluated_get(dg); me=ev.to_mesh()
    z=np.array([ (mw@p.center).z for p in me.polygons]); print("fac",fac,'total',len(z),'head faces',(z>1.5).sum())
    ev.to_mesh_clear(); mesh.modifiers.remove(mesh.modifiers['dec'])
