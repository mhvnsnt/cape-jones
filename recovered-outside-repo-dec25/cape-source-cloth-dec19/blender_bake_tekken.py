import bpy,json,os,math
from mathutils import Matrix,Vector,Quaternion
BASE='/home/hatch/workspace/cape-source-cloth-dec19'
clips=json.load(open('/home/hatch/workspace/cape-tekken-bankB-dec19/proof/dnc_bake_clips.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(BASE,'cape_armature_only.glb'))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('ARM',arm.name,len(arm.data.bones),flush=True)
arm.animation_data_clear()
for pb in arm.pose.bones:
    pb.rotation_mode='QUATERNION';pb.rotation_quaternion=Quaternion((1,0,0,0));pb.location=(0,0,0);pb.scale=(1,1,1)
bpy.context.view_layer.update()
MAP={'Hips':'Hips','Spine':'Spine','Chest':'Spine2','Neck':'Neck','Head':'Head',
 'LeftShoulder':'LeftShoulder','LeftArm':'LeftArm','LeftForeArm':'LeftForeArm','LeftHand':'LeftHand',
 'RightShoulder':'RightShoulder','RightArm':'RightArm','RightForeArm':'RightForeArm','RightHand':'RightHand',
 'LeftUpLeg':'LeftUpLeg','LeftLeg':'LeftLeg','LeftFoot':'LeftFoot','LeftToeBase':'LeftToeBase',
 'RightUpLeg':'RightUpLeg','RightLeg':'RightLeg','RightFoot':'RightFoot','RightToeBase':'RightToeBase'}
PARENT={'Hips':None,'Spine':'Hips','Chest':'Spine','Neck':'Chest','Head':'Neck',
 'LeftShoulder':'Chest','LeftArm':'LeftShoulder','LeftForeArm':'LeftArm','LeftHand':'LeftForeArm',
 'RightShoulder':'Chest','RightArm':'RightShoulder','RightForeArm':'RightArm','RightHand':'RightForeArm',
 'LeftUpLeg':'Hips','LeftLeg':'LeftUpLeg','LeftFoot':'LeftLeg','LeftToeBase':'LeftFoot',
 'RightUpLeg':'Hips','RightLeg':'RightUpLeg','RightFoot':'RightLeg','RightToeBase':'RightFoot'}
restW={};restP={}
for wh,pb_name in MAP.items():
    m=arm.matrix_world@arm.data.bones[pb_name].matrix_local
    restW[wh]=m.to_quaternion();restP[wh]=(arm.matrix_world@arm.data.bones[pb_name].head_local).copy()
hips_rest=restP['Hips'].copy();foot_rest_z=min(restP[b].z for b in ('LeftFoot','RightFoot'))
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));Cq=C.to_quaternion();Cqi=Cq.inverted()
def depth(n):
    d=0
    while PARENT[n]:n=PARENT[n];d+=1
    return d
ORDER=sorted(MAP,key=depth)
def bone_depth(b):
    d=0
    while b.parent:d+=1;b=b.parent
    return d
ALL=sorted([b.name for b in arm.data.bones],key=lambda n:bone_depth(arm.data.bones[n]))
rest_local={}
for n in ALL:
    b=arm.data.bones[n];m=(b.parent.matrix_local.inverted()@b.matrix_local) if b.parent else b.matrix_local
    rest_local[n]=m.to_quaternion()
arm_rot_inv=arm.matrix_world.to_quaternion().inverted();INV={v:k for k,v in MAP.items()}
def pose_frame(clip,f):
    G={}
    for wh in ORDER:
        q=clip['rot_xyzw'][wh][f];lq=Quaternion((q[3],q[0],q[1],q[2]))
        G[wh]=lq if PARENT[wh] is None else G[PARENT[wh]]@lq
    des={wh:(Cqi@G[wh]@Cq@restW[wh]) for wh in ORDER}
    rt=clip['root_t'][f];rt0=clip['root_t'][0]
    delta=Vector((rt[0]-rt0[0],-(rt[2]-rt0[2]),rt[1]-0.97));P=hips_rest+delta
    A_root=arm.matrix_world.inverted()@Matrix.Translation(P)@des['Hips'].to_matrix().to_4x4()
    arm.pose.bones['Hips'].matrix=A_root;A_rot={'Hips':A_root.to_quaternion()}
    for n in ALL:
        if n=='Hips':continue
        b=arm.data.bones[n];pn=b.parent.name if b.parent else None
        if n in INV:
            wh=INV[n];A_des=arm_rot_inv@des[wh]
            basis=rest_local[n].inverted()@A_rot[pn].inverted()@A_des
            arm.pose.bones[n].rotation_quaternion=basis;A_rot[n]=A_rot[pn]@rest_local[n]@basis
        else:
            arm.pose.bones[n].rotation_quaternion=Quaternion((1,0,0,0))
            A_rot[n]=(A_rot[pn]@rest_local[n]) if pn else rest_local[n]
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get();ev=arm.evaluated_get(dg)
    z=min((arm.matrix_world@ev.pose.bones[n].head).z for n in ('LeftFoot','RightFoot'));dz=foot_rest_z-z
    if dz>0.001:
        A_root=arm.matrix_world.inverted()@Matrix.Translation(P+Vector((0,0,dz)))@des['Hips'].to_matrix().to_4x4()
        arm.pose.bones['Hips'].matrix=A_root;bpy.context.view_layer.update()
out={}
for key in ['rotsm_34','rotsm_586','rotsm_129']:
    clip=clips[key];frames=[]
    for f in range(0,len(clip['root_t']),5):
        pose_frame(clip,f)
        frames.append({'src_frame':f,'bones':{pb.name:[pb.rotation_quaternion.x,pb.rotation_quaternion.y,pb.rotation_quaternion.z,pb.rotation_quaternion.w] for pb in arm.pose.bones if pb.name in MAP.values()},'hips_loc':list(arm.pose.bones['Hips'].location)})
    out[key]={'source':clip['t7_source'],'frames':frames}
    print('BAKED',key,len(frames),flush=True)
json.dump(out,open(os.path.join(BASE,'tekken_on_cape_baked.json'),'w'))
print('DONE')
