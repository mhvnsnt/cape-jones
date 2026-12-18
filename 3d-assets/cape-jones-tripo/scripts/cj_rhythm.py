# Shoulder rhythm (Dec 18). In a real shoulder the collarbone lifts as the arm goes above shoulder height
# (about 1 degree of collarbone for every 2-3 of arm). Mocap retargeted onto a T-pose rig puts all of that
# lift in the upper-arm joint, so the skin there creases and the chest squashes. This pass moves a share K of
# every above-horizontal arm lift into the clavicle and counter-rotates the upper arm so the arm keeps its
# exact world direction. Hands shift up a little, the way a real shrug does.
import bpy,sys,os,math
from mathutils import Matrix,Vector,Quaternion
inp,out=sys.argv[-2],sys.argv[-1]; K=float(os.environ.get('CJ_RHYTHM_K','0.35'))
bpy.ops.wm.open_mainfile(filepath=inp)
arm=bpy.data.objects['Character']; sc=bpy.context.scene; vl=bpy.context.view_layer
pb=arm.pose.bones; rep={}
for a in bpy.data.actions:
    arm.animation_data.action=a
    if a.slots: arm.animation_data.action_slot=a.slots[0]
    f0,f1=int(a.frame_range[0]),int(a.frame_range[1]); mx=0
    for f in range(f0,f1+1):
        sc.frame_set(f)
        up=(pb['Spine2'].matrix.to_3x3()@Vector((0,1,0))).normalized()
        for s in ('Left','Right'):
            sh,ua=pb[s+'Shoulder'],pb[s+'Arm']
            Ma=ua.matrix.copy(); d=(Ma.to_3x3()@Vector((0,1,0))).normalized()
            el=math.asin(max(-1,min(1,d.dot(up))))
            if el<=0: 
                sh.keyframe_insert('rotation_quaternion',frame=f,group=s+'Shoulder'); continue
            h=(d-up*d.dot(up)).normalized(); ax=h.cross(d).normalized()
            Q=Quaternion(ax,K*el); mx=max(mx,math.degrees(K*el))
            Ms=sh.matrix.copy(); hd=Ms.translation.copy()
            R=Q.to_matrix().to_4x4(); sh.matrix=Matrix.Translation(hd)@R@Matrix.Translation(-hd)@Ms; vl.update()
            new=ua.matrix.copy(); new3=Ma.to_3x3(); M=new3.to_4x4(); M.translation=new.translation; ua.matrix=M; vl.update()
            sh.keyframe_insert('rotation_quaternion',frame=f,group=s+'Shoulder'); ua.keyframe_insert('rotation_quaternion',frame=f,group=s+'Arm')
    rep[a.name]=round(mx,1)
print('rhythm max clavicle lift added (deg):',rep)
bpy.ops.wm.save_as_mainfile(filepath=out)
