import sys; sys.path.insert(0,'/home/user/work/scripts')
import bpy
from cj_common import setup_render, camera, still
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); out=sys.argv[-1]
arm=bpy.data.objects['Character']
setup_render(420,620,10)
sc=bpy.context.scene
camera((2.6,2.6,1.15),(0,0,0.92),50)
for clip in ('idle','walk','run','wave','talk_gesture','react_laugh'):
    a=bpy.data.actions[clip]; arm.animation_data.action=a
    if hasattr(arm.animation_data,'action_slot') and a.slots: arm.animation_data.action_slot=a.slots[0]
    n=int(a['cj_frames'])
    for k,f in enumerate((1,n//3,2*n//3)):
        sc.frame_set(f); still(f'{out}/{clip}_{k}.png')
