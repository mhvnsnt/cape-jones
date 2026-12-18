# Retarget the CMU clips (western-heart T7 rig dumps) onto the Tripo Cape Jones Mixamo-standard skeleton.
# Per bone world-rotation delta, parent-first, pure math. Source faces -Y, target faces +Y -> C = 180 deg about Z.
# Hips translation scaled by leg length; horizontal travel removed (in place) and stored as root speed.
import bpy,sys,json,numpy as np, math
from mathutils import Matrix, Quaternion, Vector
inp,outblend=sys.argv[-3],sys.argv[-2]; clips=sys.argv[-1].split(',')
bpy.ops.wm.open_mainfile(filepath=inp)
arm=bpy.data.objects['Character']
A=np.array(arm.matrix_world)[:3,:3]; A/=np.linalg.norm(A[:,0])
C=np.diag([-1.0,-1.0,1.0])
OVR={'Spine2':'ValveBiped.Bip01_Spine4'}
bones=[b for b in arm.data.bones]   # parent-first order
L={b.name:np.array(b.matrix_local) for b in bones}
def rot(m): r=m[:3,:3].copy(); return r/np.linalg.norm(r,axis=0)
report={}
sc=bpy.context.scene; sc.render.fps=24
for clip in clips:
    d=np.load(f'/home/user/work/out/clips/{clip}.npz')
    sn=list(d['names']); idx={n:i for i,n in enumerate(sn)}; srest=d['rest']; spose=d['pose']; nf=len(spose)
    leg_t=np.linalg.norm(L['LeftUpLeg'][:3,3]-L['LeftFoot'][:3,3]); leg_s=np.linalg.norm(srest[idx['LeftUpLeg']][:3,3]-srest[idx['LeftFoot']][:3,3])
    k=leg_t/leg_s
    # remove the clip's own facing (some CMU takes face sideways or backwards): yaw of the hips at frame 0
    d0=rot(spose[0,idx['Hips']])@rot(srest[idx['Hips']]).T
    fw=d0@np.array([0,-1.0,0]); yaw=math.atan2(fw[0],-fw[1])
    cy,sy=math.cos(yaw),math.sin(yaw); Y=np.array([[cy,sy,0],[-sy,cy,0],[0,0,1.0]])
    chk=Y@fw; print(clip,'yaw removed',round(math.degrees(yaw),1),'fw now',chk.round(2))
    hs=(spose[:,idx['Hips'],:3,3]-srest[idx['Hips']][:3,3])@Y.T
    # in place: remove linear horizontal travel
    t=np.arange(nf); travel=np.zeros(2)
    for ax in (0,1):
        p=np.polyfit(t,hs[:,ax],1); hs[:,ax]-=np.polyval(p,t)-np.polyval(p,0)*0; hs[:,ax]-=hs[0,ax]*0; travel[ax]=p[0]
    speed=float(np.hypot(*travel)*k*d['fps'])
    act=bpy.data.actions.new(clip); arm.animation_data_create(); arm.animation_data.action=act
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'
    keys={b.name:np.zeros((nf,4)) for b in bones}; hipsloc=np.zeros((nf,3))
    maxang={}
    for f in range(nf):
        PR={}
        ARM={}
        for side in ('Left','Right'):
            si=idx[side+'Arm']; ci=idx['ValveBiped.Bip01_Spine4']
            da=Y@rot(spose[f,si])@rot(srest[si]).T; dc=Y@rot(spose[f,ci])@rot(srest[ci]).T
            rel=dc.T@da          # arm swing relative to the chest, world-delta form
            q=Matrix(rel.tolist()).to_quaternion(); qc=Quaternion().slerp(q,0.28)
            ARM[side]=dc@np.array(qc.to_matrix())
        for b in bones:
            n=b.name; s=OVR.get(n,n)
            Lb=rot(L[n])
            if n in ('LeftShoulder','RightShoulder'):
                Pb=A.T@C@ARM[n[:-8]]@C.T@A@Lb
            elif s in idx:
                si=idx[s]; delta=Y@rot(spose[f,si])@rot(srest[si]).T
                Pb=A.T@C@delta@C.T@A@Lb
            else:
                Pb=None
            if b.parent:
                pn=b.parent.name; Lrel=rot(L[pn]).T@Lb
                if Pb is None: Pb=PR[pn]@Lrel
                basis=Lrel.T@PR[pn].T@Pb
            else:
                basis=Lb.T@Pb
                dh=A.T@C@hs[f]*k
                hipsloc[f]=Lb.T@dh
            PR[n]=Pb
            q=Matrix(basis.tolist()).to_quaternion(); keys[n][f]=tuple(q)
            if f>0 and np.dot(keys[n][f],keys[n][f-1])<0: keys[n][f]*=-1
            ang=2*math.degrees(math.acos(min(1,abs(keys[n][f][0]))))
            maxang[n]=max(maxang.get(n,0),ang)
    # write fcurves fast
    for b in bones:
        pb=arm.pose.bones[b.name]
        pb.rotation_quaternion=(1,0,0,0); pb.keyframe_insert('rotation_quaternion',frame=1)
        if not b.parent: pb.location=(0,0,0); pb.keyframe_insert('location',frame=1)
    fcs={}
    for fc in (act.layers[0].strips[0].channelbags[0].fcurves if hasattr(act,'layers') and act.layers else act.fcurves):
        fcs[(fc.data_path,fc.array_index)]=fc
    for b in bones:
        for i in range(4):
            fc=fcs[(f'pose.bones["{b.name}"].rotation_quaternion',i)]
            fc.keyframe_points.clear(); fc.keyframe_points.add(nf)
            co=np.empty(nf*2); co[0::2]=np.arange(1,nf+1); co[1::2]=keys[b.name][:,i]
            fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',[1]*nf) if False else None
            fc.update()
        if not b.parent:
            for i in range(3):
                fc=fcs[(f'pose.bones["{b.name}"].location',i)]
                fc.keyframe_points.clear(); fc.keyframe_points.add(nf)
                co=np.empty(nf*2); co[0::2]=np.arange(1,nf+1); co[1::2]=hipsloc[:,i]; fc.keyframe_points.foreach_set('co',co); fc.update()
    act.use_fake_user=True; act['cj_speed_mps']=speed; act['cj_frames']=nf
    gate={n:round(maxang.get(n,0),1) for n in ('Hips','Spine','Spine1','Spine2','Neck','LeftShoulder','RightShoulder','LeftArm','RightArm','LeftUpLeg','RightUpLeg')}
    report[clip]={'frames':nf,'fps':24,'root_speed_mps':round(speed,3),'max_rotation_deg':gate}
    print(clip,nf,'speed',round(speed,2),gate)
json.dump(report,open('/home/user/work/out/retarget_report.json','w'),indent=1)
arm.animation_data.action=bpy.data.actions[clips[0]]
bpy.ops.wm.save_as_mainfile(filepath=outblend)
