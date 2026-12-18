import sys; sys.path.insert(0,'/home/user/work/scripts')
import bpy
from cj_common import setup_render, camera, still
bpy.ops.wm.open_mainfile(filepath=sys.argv[-4]); clip,fr,out=sys.argv[-3],int(sys.argv[-2]),sys.argv[-1]
arm=bpy.data.objects['Character']; arm.animation_data.action=bpy.data.actions[clip]
setup_render(700,1000,16); import os; c=os.environ.get("CJ_CAM","1.4,3.6,1.0,0,0,0.9,45").split(","); c=[float(x) for x in c]; camera(tuple(c[0:3]),tuple(c[3:6]),c[6])
bpy.context.scene.frame_set(fr); still(out)
