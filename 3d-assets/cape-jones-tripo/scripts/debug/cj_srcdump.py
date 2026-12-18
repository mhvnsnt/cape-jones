# Dump CMU clip (western-heart, T7 rig) armature-space rest + per-frame pose matrices to npz
import bpy,sys,numpy as np
src,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
act=arm.animation_data.action
f0,f1=act.frame_range; sc=bpy.context.scene
fps=sc.render.fps/sc.render.fps_base
names=[b.name for b in arm.data.bones]
rest=np.array([np.array(b.matrix_local) for b in arm.data.bones])
frames=np.arange(int(round(f0)),int(round(f1))+1)
P=np.zeros((len(frames),len(names),4,4))
for i,f in enumerate(frames):
    sc.frame_set(int(f))
    for j,n in enumerate(names): P[i,j]=np.array(arm.pose.bones[n].matrix)
np.savez(out,names=np.array(names),rest=rest,pose=P,fps=fps,world=np.array(arm.matrix_world))
print('dumped',src,len(frames),'frames fps',fps, [n for n in names if 'Hand' in n or 'Index' in n][:12])
