import sys; sys.path.insert(0,'/home/user/work/scripts')
from cj_common import *
import bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); out=sys.argv[-1]
for o in list(bpy.context.scene.objects):
    if o.type in ('LIGHT','CAMERA'): bpy.data.objects.remove(o)
cape=bpy.data.objects['CapeJones_Cape']
m=bpy.data.materials.new('red'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.9,0.05,0.05,1)
cape.data.materials.clear(); cape.data.materials.append(m)
setup_render(480,640,12)
cam=camera((0,4.2,1.0))
for name,loc in [('front',(0,4.2,1.0)),('side',(4.2,0,1.0)),('back',(0,-4.2,1.0))]:
    aim(cam,loc,(0,0,0.88)); still(f'{out}_{name}.png')
