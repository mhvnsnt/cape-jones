# Dump a CMU BVH (repo 3d-assets/animation/mocap-cmu) at 30 fps (every 4th 120 fps frame): world rest + pose matrices.
import bpy,sys,numpy as np
src,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_anim.bvh(filepath=src, global_scale=0.056444, axis_forward='-Z', axis_up='Y', rotate_mode='NATIVE',
                        update_scene_fps=False, update_scene_duration=False, use_fps_scale=False)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; sc=bpy.context.scene
a=arm.animation_data.action; f0,f1=[int(round(x)) for x in a.frame_range]
names=[b.name for b in arm.data.bones]; W=arm.matrix_world
rest=np.array([np.array(W@b.matrix_local) for b in arm.data.bones])
frames=list(range(f0,f1+1,4)); P=np.zeros((len(frames),len(names),4,4))
for i,f in enumerate(frames):
    sc.frame_set(f)
    for j,n in enumerate(names): P[i,j]=np.array(W@arm.pose.bones[n].matrix)
np.savez(out,names=np.array(names),rest=rest,pose=P,fps=30.0)
print('dumped',src.split('/')[-1],len(frames))
