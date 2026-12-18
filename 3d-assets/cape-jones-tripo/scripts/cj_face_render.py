import sys; sys.path.insert(0,'/home/user/work/scripts')
import bpy, math
from mathutils import Vector, Euler
from cj_common import setup_render, camera, still
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); out=sys.argv[-1]
arm=bpy.data.objects['Character']; eyes=bpy.data.objects['CapeJones_Eyes']
for o in bpy.data.objects:
    if o.type=='MESH' and not o.modifiers.get('Armature') and o.parent==arm:
        pass
setup_render(900,900,48)
cam=camera((0.0,0.62,1.63),(0,0.12,1.605),85)
def pose(blink=0, jaw=0):
    for k in eyes.data.shape_keys.key_blocks:
        if k.name.startswith('blink'): k.value=blink
    pb=arm.pose.bones['Jaw']; pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(jaw),0,0)
    bpy.context.view_layer.update()
for name,b,j in (('neutral',0,0),('blink',1,0),('open_half',0,-6),('open',0,-12)):
    pose(b,j); still(f'{out}/face_{name}.png')
