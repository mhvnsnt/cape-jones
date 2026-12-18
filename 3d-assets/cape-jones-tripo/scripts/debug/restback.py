import sys; sys.path.insert(0,'/home/user/work/scripts')
import bpy
from cj_common import setup_render, camera, still
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); arm=bpy.data.objects['Character']; arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
setup_render(700,1000,16); camera((-0.8,-2.6,1.3),(0,0,1.15),50); still(sys.argv[-1])
