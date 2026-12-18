import sys; sys.path.insert(0,'/home/user/work/scripts')
from cj_common import *
import bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); out=sys.argv[-1]
for o in list(bpy.context.scene.objects):
    if o.type in ('LIGHT','CAMERA') or o.name=='CapeJones_Cape': bpy.data.objects.remove(o)
setup_render(480,640,12)
cam=camera((0,-4.2,1.0),(0,0,0.88)); still(out+'_back.png')
aim(cam,(-3,-3,1.2),(0,0,1.0)); still(out+'_q.png')
