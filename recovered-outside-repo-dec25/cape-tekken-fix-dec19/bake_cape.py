import bpy, json, os, math, sys
from mathutils import Matrix, Vector, Quaternion
BASE='/home/hatch/workspace/cape-tekken-fix-dec19'
clips=json.load(open('/home/hatch/workspace/cape-tekken-bankB-dec19/proof/dnc_bake_clips.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/hatch/workspace/cape-tekken-fix-dec19/cape_armature_only.glb')
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('ARM',arm.name,'bones',[b.name for b in arm.data.bones])
arm.animation_data_clear()
for pb in arm.pose.bones:
    pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=Quaternion((1,0,0,0)); pb.location=(0,0,0); pb.scale=(1,1,1)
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
# rest world rotations/positions in Blender space
restW={}; restP={}
for wh,pb_name in MAP.items():
    m=arm.matrix_world @ arm.data.bones[pb_name].matrix_local
    restW[wh]=m.to_quaternion(); restP[wh]=(arm.matrix_world @ arm.data.bones[pb_name].head_local).copy()
hips_rest=restP['Hips'].copy()
foot_rest_z=min(restP[b].z for b in ('LeftFoot','RightFoot'))
print('hips_rest',list(hips_rest),'foot_z',foot_rest_z)
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
Cq=C.to_quaternion(); Cqi=Cq.inverted()
def depth(n):
    d=0
    while PARENT[n]: n=PARENT[n]; d+=1
    return d
ORDER=sorted(MAP,key=depth)
# armature-space rest local rotations for mapped bones (parent in armature may be unmapped e.g. Spine1)
def bone_depth(b):
    d=0
    while b.parent: d+=1; b=b.parent
    return d
ALL=sorted([b.name for b in arm.data.bones],key=lambda n:bone_depth(arm.data.bones[n]))
rest_local={}
for n in ALL:
    b=arm.data.bones[n]
    m=(b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local
    rest_local[n]=m.to_quaternion()
arm_rot_inv=arm.matrix_world.to_quaternion().inverted()
INV={v:k for k,v in MAP.items()}

def pose_frame(clip,f):
    # wh world quats
    G={}
    for wh in ORDER:
        q=clip['rot_xyzw'][wh][f]; lq=Quaternion((q[3],q[0],q[1],q[2]))
        G[wh]=lq if PARENT[wh] is None else G[PARENT[wh]] @ lq
    SRC=json.load(open('/home/hatch/workspace/cape-tekken-fix-dec19/pantera_rest_blender.json'))
    des={}
    for wh in ORDER:
        src_rest=Quaternion((SRC[MAP[wh]][3],SRC[MAP[wh]][0],SRC[MAP[wh]][1],SRC[MAP[wh]][2]))
        des_src=Cqi @ G[wh] @ Cq @ src_rest
        delta=des_src @ src_rest.inverted()
        des[wh]=delta @ restW[wh]
    # root position: wh root_t glTF (x right,y up,z facing) -> Blender (x,-z,y), delta from clip median-ish first frame hips height handled by grounding
    rt=clip['root_t'][f]
    # center XZ on clip start for intro (starts offset), keep travel
    rt0=clip['root_t'][0]
    delta=Vector((rt[0]-rt0[0], -(rt[2]-rt0[2]), rt[1]-0.97))
    P=hips_rest+delta
    # set Hips via matrix, others via basis solve in armature space
    A_root=arm.matrix_world.inverted() @ Matrix.Translation(P) @ des['Hips'].to_matrix().to_4x4()
    arm.pose.bones['Hips'].matrix=A_root
    A_rot={'Hips':A_root.to_quaternion()}
    for n in ALL:
        if n=='Hips': continue
        b=arm.data.bones[n]; pn=b.parent.name if b.parent else None
        if n in INV:
            wh=INV[n]; A_des=arm_rot_inv @ des[wh]
            basis=rest_local[n].inverted() @ A_rot[pn].inverted() @ A_des
            arm.pose.bones[n].rotation_quaternion=basis
            A_rot[n]=A_rot[pn] @ rest_local[n] @ basis
        else:
            arm.pose.bones[n].rotation_quaternion=Quaternion((1,0,0,0))
            A_rot[n]=(A_rot[pn] @ rest_local[n]) if pn else rest_local[n]
    bpy.context.view_layer.update()
    # grounding: pin lower foot to rest height (only lift, cap sink correction)
    dg=bpy.context.evaluated_depsgraph_get(); ev=arm.evaluated_get(dg)
    z=min((arm.matrix_world @ ev.pose.bones[n].head).z for n in ('LeftFoot','RightFoot'))
    dz=foot_rest_z-z
    if dz>0.001:
        A_root=arm.matrix_world.inverted() @ Matrix.Translation(P+Vector((0,0,dz))) @ des['Hips'].to_matrix().to_4x4()
        arm.pose.bones['Hips'].matrix=A_root
        bpy.context.view_layer.update()
    return dz

# scene setup
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'; scene.display.shading.color_type='TEXTURE'
scene.render.resolution_x=640; scene.render.resolution_y=640; scene.render.resolution_percentage=100
scene.render.fps=30
# ground
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,0))
# camera front 3/4: character faces? try -Y front
cam_data=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cam_data); scene.collection.objects.link(cam)
cam.location=(1.15,-2.55,1.35); cam_data.lens=40
cam.rotation_euler=(Vector((0,0,0.95))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.camera=cam
sun_data=bpy.data.lights.new('sun','SUN'); sun=bpy.data.objects.new('sun',sun_data); scene.collection.objects.link(sun)
sun.rotation_euler=(math.radians(50),0,math.radians(30))

mode=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'stills'
if mode=='stills':
    for name in ['rotsm_129','rotsm_586','rotsm_34']:
        clip=clips[name]; n=len(clip['root_t'])
        for f in [0,n//3,2*n//3,n-1]:
            dz=pose_frame(clip,f)
            scene.render.filepath=os.path.join(BASE,f'still_{name}_{f}.png')
            bpy.ops.render.render(write_still=True)
            print('STILL',name,f,'dz',round(dz,3))
else:
    # bake actions + timeline video
    seq=[('rotsm_129','dnc_kamae_stance'),('rotsm_586','dnc_direct'),('rotsm_34','dnc_intro')]
    # pass 1: one action per clip (keyed from frame 1) for GLB export
    ranges={}; total=0
    for key,label in seq:
        clip=clips[key]; act=bpy.data.actions.new(label)
        arm.animation_data_create(); arm.animation_data.action=act
        f=1
        for sf in range(0,len(clip['root_t']),2):
            pose_frame(clip,sf)
            for pb in arm.pose.bones: pb.keyframe_insert('rotation_quaternion',frame=f)
            arm.pose.bones['Hips'].keyframe_insert('location',frame=f)
            f+=1
        ranges[label]=(total+1,total+f-1); total+=f-1
    print('RANGES',ranges,'total',total)
    json.dump(ranges,open(os.path.join(BASE,'proof_ranges.json'),'w'))
    bpy.ops.export_scene.gltf(filepath=os.path.join(BASE,'cape_tekken_actions.glb'),export_format='GLB',export_animations=True,export_animation_mode='ACTIONS')
    # pass 2: single combined timeline action for the proof video
    for act in list(bpy.data.actions): bpy.data.actions.remove(act)
    act=bpy.data.actions.new('dnc_bank_proof_timeline')
    arm.animation_data.action=act
    frame=1
    for key,label in seq:
        clip=clips[key]
        for sf in range(0,len(clip['root_t']),2):
            pose_frame(clip,sf)
            for pb in arm.pose.bones: pb.keyframe_insert('rotation_quaternion',frame=frame)
            arm.pose.bones['Hips'].keyframe_insert('location',frame=frame)
            frame+=1
    scene.frame_start=1; scene.frame_end=frame-1
    scene.render.image_settings.file_format='FFMPEG'
    scene.render.ffmpeg.format='MPEG4'; scene.render.ffmpeg.codec='H264'; scene.render.ffmpeg.constant_rate_factor='MEDIUM'
    scene.render.filepath=os.path.join(BASE,'dnc_bank_on_pantera_proof.mp4')
    bpy.ops.render.render(animation=True)
    print('VIDEO DONE')
