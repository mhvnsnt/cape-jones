# Reload the exported GLB in a clean scene and check skin, morphs, clips, and that arms/cape actually move.
import bpy,sys,json,numpy as np
glb,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']; a=arms[0]
meshes={o.name:o for o in bpy.data.objects if o.type=='MESH'}
r={'meshes':{n:len(o.data.vertices) for n,o in meshes.items()},'bones':len(a.data.bones),
   'shape_keys':{n:[k.name for k in o.data.shape_keys.key_blocks] for n,o in meshes.items() if o.data.shape_keys},
   'actions':sorted(x.name for x in bpy.data.actions)}
import mathutils
def bone_dirs(act,bn,frames):
    a.animation_data.action=act; out=[]
    for f in frames:
        bpy.context.scene.frame_set(f); pb=a.pose.bones[bn]; v=(a.matrix_world@pb.tail)-(a.matrix_world@pb.head); out.append(np.array(v.normalized()))
    return np.array(out)
def rng(act,bn):
    fr=act.frame_range; fs=np.linspace(fr[0],fr[1],12).astype(int); d=bone_dirs(act,bn,fs)
    return float(np.degrees(max(np.arccos(np.clip(d@d[i],-1,1)).max() for i in range(len(d)))))
r['motion_deg']={}
for act in bpy.data.actions:
    nm=act.name.split('_Character')[0].split('|')[-1]
    r['motion_deg'][act.name]={b:round(rng(act,b),1) for b in ('LeftShoulder','RightArm','Spine1','Hips','LeftUpLeg','Jaw','cape_CC_5_8') if b in a.pose.bones}
json.dump(r,open(out,'w'),indent=1); print(json.dumps(r,indent=1)[:2500])
