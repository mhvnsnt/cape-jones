# Retarget real CMU mocap (repo 3d-assets/animation/mocap-cmu, dumped at 30 fps by cj_bvhdump.py)
# onto the Tripo Cape Jones Mixamo-standard skeleton (49 joints).
#  - per bone: target world rot = Cf * (Rs_t Rs_rest^-1) * C0^-1 * Rcorr * T_rest
#    C0 / Cf = yaw that turns the source (rest / clip start) to face the target's forward (+Y),
#    Rcorr = smallest rotation taking the target rest bone direction onto the source rest direction
#    (so CMU's rest pose and the Tripo T-pose need not match).
#  - clavicles, spine, hips and head come straight from the mocap (CMU has real clavicle channels).
#  - fingers get a relaxed curl; hips translation is scaled by leg length; locomotion made in place.
import bpy,sys,json,math,numpy as np
from mathutils import Matrix, Vector, Quaternion
inp,outblend=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=inp)
arm=bpy.data.objects['Character']
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
AW=np.array(arm.matrix_world)[:3,:3]
MAP={'Hips':'Hips','Spine':'LowerBack','Spine1':'Spine','Spine2':'Spine1','Neck':'Neck','Head':'Head',
     'LeftShoulder':'LeftShoulder','LeftArm':'LeftArm','LeftForeArm':'LeftForeArm','LeftHand':'LeftHand',
     'RightShoulder':'RightShoulder','RightArm':'RightArm','RightForeArm':'RightForeArm','RightHand':'RightHand',
     'LeftUpLeg':'LeftUpLeg','LeftLeg':'LeftLeg','LeftFoot':'LeftFoot','LeftToeBase':'LeftToeBase',
     'RightUpLeg':'RightUpLeg','RightLeg':'RightLeg','RightFoot':'RightFoot','RightToeBase':'RightToeBase'}
CLIPS={'idle':('18_08','calm',None,120,True),'walk':('02_01','loop',None,None,False),'run':('02_03','loop',None,None,False),
       'wave':('13_26','wave',None,120,True),'talk_gesture':('18_08','energy',None,120,True),'react_laugh':('13_14','energy',None,120,True)}
bones=list(arm.data.bones)
TL={b.name:AW@np.array(b.matrix_local)[:3,:3] for b in bones}          # target rest rotations, world
for k in TL: TL[k]/=np.linalg.norm(TL[k],axis=0)
TH={b.name:np.array(arm.matrix_world@b.head_local) for b in bones}
def rot(m): r=np.array(m)[:3,:3].copy(); return r/np.linalg.norm(r,axis=0)
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.0]])
def facing(hl,hr):   # forward = up x (left->right)
    r=hr-hl; f=np.cross([0,0,1.0],r); return math.atan2(f[1],f[0])
def minrot(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=np.dot(a,b)
    if c<-0.9999: return -np.eye(3)
    vx=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+vx+vx@vx/(1+c)
report={}; sc=bpy.context.scene; sc.render.fps=30
for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'
for clip,(cmu,mode,start,length,xfade) in CLIPS.items():
    d=np.load(f'/home/user/work/out/clips/cmu_{cmu}.npz'); sn=list(d['names']); I={n:i for i,n in enumerate(sn)}
    R=d['rest']; P=d['pose']; N=len(P)
    pos=lambda n: P[:,I[n],:3,3]
    hipsrel=lambda f: np.concatenate([P[f,I[n],:3,3]-P[f,I['Hips'],:3,3] for n in ('LeftHand','RightHand','LeftFoot','RightFoot','Head')])
    if mode=='span': s0,L=start,length
    elif mode=='loop':
        best=(1e9,0,0)
        for s in range(0,N-20):
            for e in range(s+18,min(N,s+50)):
                dd=np.linalg.norm(hipsrel(s)-hipsrel(e))
                if dd<best[0]: best=(dd,s,e)
        s0,L=best[1],best[2]-best[1]; print(clip,'loop',best)
    elif mode=='wave':
        lift=np.maximum(pos('RightHand')[:,2]-pos('Head')[:,2],pos('LeftHand')[:,2]-pos('Head')[:,2])
        c=int(np.convolve(lift>0,np.ones(length),'valid').argmax()); s0,L=c,length
    elif mode=='calm':
        hand=np.linalg.norm(np.diff(pos('LeftHand')-pos('Hips'),axis=0),axis=1)+np.linalg.norm(np.diff(pos('RightHand')-pos('Hips'),axis=0),axis=1)+np.linalg.norm(np.diff(pos('Hips'),axis=0),axis=1)*3
        s0=int(np.convolve(hand,np.ones(length),'valid').argmin()); L=length
    else:
        hand=np.linalg.norm(np.diff(pos('LeftHand')-pos('Hips'),axis=0),axis=1)+np.linalg.norm(np.diff(pos('RightHand')-pos('Hips'),axis=0),axis=1)
        sp=np.linalg.norm(np.diff(pos('Hips')[:,:2],axis=0),axis=1)
        e=hand-3*sp; s0=int(np.convolve(e,np.ones(length),'valid').argmax()); L=length
    fr=list(range(s0,s0+L)); nf=len(fr)
    yaw_rest=facing(R[I['LeftUpLeg'],:3,3],R[I['RightUpLeg'],:3,3])
    yaw0=facing(P[fr[0],I['LeftUpLeg'],:3,3],P[fr[0],I['RightUpLeg'],:3,3])
    if mode=='loop':
        tr=P[fr[-1],I['Hips'],:3,3]-P[fr[0],I['Hips'],:3,3]; yaw0=math.atan2(tr[1],tr[0])
    C0=rz(math.pi/2-yaw_rest)
    yaws=np.unwrap([facing(P[f,I['LeftUpLeg'],:3,3],P[f,I['RightUpLeg'],:3,3]) for f in fr])
    if mode!='loop':      # keep quick turns of the body, remove slow drift so he keeps facing camera/forward
        kern=np.ones(31)/31; ys=np.convolve(np.pad(yaws,15,mode='edge'),kern,'valid')
        CF=[rz(math.pi/2-y) for y in ys]
        hx=np.array([P[f,I['Hips'],:3,3] for f in fr]); hsm=np.array([np.convolve(np.pad(hx[:,j],15,mode='edge'),kern,'valid') for j in range(3)]).T
    else:
        CF=[rz(math.pi/2-yaw0)]*nf
    Cf=CF[0]
    Rc={}
    for t,s in MAP.items():
        sdir=C0@rot(R[I[s]])[:,1]; tdir=TL[t][:,1]
        Rc[t]=minrot(tdir,sdir)
    # hips path
    k=np.linalg.norm(TH['LeftUpLeg']-TH['LeftFoot'])/np.linalg.norm(R[I['LeftUpLeg'],:3,3]-R[I['LeftFoot'],:3,3])
    if mode=='loop': hp=np.array([Cf@(P[f,I['Hips'],:3,3]-P[fr[0],I['Hips'],:3,3]) for f in fr])
    else:
        hp=np.array([CF[i]@(P[f,I['Hips'],:3,3]-hsm[i]) for i,f in enumerate(fr)])
    toes=[I['LeftToeBase'],I['RightToeBase']]
    g_s=float(P[fr][:,toes,2,3].min()); g_r=float(R[toes,2,3].min())
    hp[:,2]=np.array([(P[f,I['Hips'],2,3]-g_s)-(R[I['Hips'],2,3]-g_r) for f in fr])
    speed=0.0
    if mode=='loop':
        v=(hp[-1]-hp[0])/(nf); speed=float(np.linalg.norm(v[:2])*k*30)
        hp[:,:2]-=np.outer(np.arange(nf),v[:2])
    else:
        hp[:,:2]-=hp[:,:2].mean(0)*0
    hp*=k
    keys={b.name:np.zeros((nf,4)) for b in bones}; loc=np.zeros((nf,3)); W={}; contact=np.zeros(nf)
    for i,f in enumerate(fr):
        PW={}; Cf=CF[i]
        Dc=rot(P[f,I['Spine1']])@rot(R[I['Spine1']]).T
        for b in bones:
            n=b.name
            if n in ('LeftShoulder','RightShoulder'):     # CMU clavicle channels are flat: clavicle follows 30% of the arm's swing
                si=I[n.replace('Shoulder','Arm')]; Da=rot(P[f,si])@rot(R[si]).T
                qa=Matrix((Dc.T@Da).tolist()).to_quaternion(); Dcl=Dc@np.array(Quaternion().slerp(qa,0.30).to_matrix())
                Wt=Cf@Dcl@C0.T@Rc[n]@TL[n]
            elif n in MAP:
                si=I[MAP[n]]; Wt=Cf@rot(P[f,si])@rot(R[si]).T@C0.T@Rc[n]@TL[n]
            else:
                pn=b.parent.name; Wt=PW[pn]@(TL[pn].T@TL[n])
                if 'Hand' in n and n[-1] in '123' and 'Thumb' not in n:   # relaxed finger curl about the bone's local X
                    Wt=Wt@np.array(Matrix.Rotation(math.radians(18 if n[-1]=='1' else 24),3,'X'))
            PW[n]=Wt
            if b.parent: basis=(TL[b.parent.name].T@TL[n]).T@PW[b.parent.name].T@Wt
            else:
                basis=TL[n].T@Wt; loc[i]=TL[n].T@hp[i]
            q=np.array(Matrix(basis.tolist()).to_quaternion())
            if i and np.dot(q,keys[n][i-1])<0: q=-q
            keys[n][i]=q
        # FK heads of feet for ground contact
        HD={}
        for b in bones:
            n=b.name
            HD[n]=(TH[n]+hp[i]) if not b.parent else HD[b.parent.name]+PW[b.parent.name]@(TL[b.parent.name].T@(TH[n]-TH[b.parent.name]))
        contact[i]=min(HD['LeftFoot'][2]-TH['LeftFoot'][2],HD['RightFoot'][2]-TH['RightFoot'][2],
                       HD['LeftToeBase'][2]-TH['LeftToeBase'][2],HD['RightToeBase'][2]-TH['RightToeBase'][2])
    # plant the feet: lift/lower the hips so the lowest foot touches the ground (smoothed, keeps the bob)
    cs=np.convolve(np.pad(contact,3,mode='wrap' if mode=='loop' else 'edge'),np.ones(7)/7,'valid')
    for i in range(nf):
        hp[i][2]-=cs[i]; loc[i]=TL['Hips'].T@hp[i]
    if xfade:   # cross-fade the last 12 frames into the first so the clip loops
        m=12
        for n in keys:
            for j in range(m):
                w=(j+1)/(m+1); a=Quaternion(keys[n][nf-m+j]); b=Quaternion(keys[n][0])
                if np.dot(keys[n][nf-m+j],keys[n][0])<0: b=-b
                keys[n][nf-m+j]=np.array(a.slerp(b,w))
        for j in range(m):
            w=(j+1)/(m+1); loc[nf-m+j]=loc[nf-m+j]*(1-w)+loc[0]*w
    act=bpy.data.actions.new(clip); arm.animation_data_create(); arm.animation_data.action=act
    for b in bones:
        pb=arm.pose.bones[b.name]; pb.rotation_quaternion=(1,0,0,0); pb.keyframe_insert('rotation_quaternion',frame=1)
        if not b.parent: pb.location=(0,0,0); pb.keyframe_insert('location',frame=1)
    cb=act.layers[0].strips[0].channelbags[0]; fcs={(fc.data_path,fc.array_index):fc for fc in cb.fcurves}
    def put(fc,vals):
        fc.keyframe_points.clear(); fc.keyframe_points.add(nf); co=np.empty(nf*2); co[0::2]=np.arange(1,nf+1); co[1::2]=vals
        fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',[2]*nf); fc.update()   # LINEAR
    for b in bones:
        for j in range(4): put(fcs[(f'pose.bones["{b.name}"].rotation_quaternion',j)],keys[b.name][:,j])
        if not b.parent:
            for j in range(3): put(fcs[(f'pose.bones["{b.name}"].location',j)],loc[:,j])
    act.use_fake_user=True; act['cj_speed_mps']=speed; act['cj_frames']=nf; act['cj_source']=f'CMU {cmu} frames {s0*4}-{(s0+L)*4} @120fps'
    # gate: rotation RANGE over the clip (not offset from rest) for the full-body bones
    rng={}
    for n in ('Hips','Spine','Spine1','Spine2','Neck','LeftShoulder','RightShoulder','LeftArm','RightArm','LeftUpLeg','RightUpLeg'):
        q=keys[n]; qm=q.mean(0); qm/=np.linalg.norm(qm)
        rng[n]=round(float(max(2*math.degrees(math.acos(min(1,abs(np.dot(x,qm))))) for x in q)),1)
    report[clip]={'source':act['cj_source'],'frames':nf,'fps':30,'root_speed_mps':round(speed,3),'rotation_range_deg':rng}
    print(clip,nf,'speed',round(speed,2),rng)
json.dump(report,open('/home/user/work/out/retarget_report.json','w'),indent=1)
arm.animation_data.action=bpy.data.actions['idle']
bpy.ops.wm.save_as_mainfile(filepath=outblend)
