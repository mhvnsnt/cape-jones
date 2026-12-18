# Cloth cape: his own Tripo cape mesh driven by a simulated cloth grid baked into bones.
#  - grid of particles laid on the cape's outer surface (columns by angle around the body, rows by height)
#  - top row pinned to Spine2 (the collar); collar verts above it ride Spine2 rigidly
#  - Verlet + distance constraints (structural, shear, bend), gravity, air drag, body capsules (torso, thighs,
#    shins, upper arms, forearms) from the animated skeleton, the clip's own forward speed applied as real travel
#  - each column of particles becomes a chain of cape bones (children of Spine2), keyed per frame into the clip's action,
#    so the GLB plays the cloth anywhere; cape verts are weighted bilinearly to those bones.
import bpy,sys,json,math,numpy as np
from mathutils import Matrix, Vector
inp,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=inp)
arm=bpy.data.objects['Character']; cape=bpy.data.objects['CapeJones_Cape']; body=bpy.data.objects['CapeJones_Body']
AM=np.array(arm.matrix_world); AMi=np.linalg.inv(AM)
NC,NR=11,9; YC=0.02; ZTOP=1.405
# ---- lighten the cape mesh
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active=cape; cape.select_set(True)
dm=cape.modifiers.new('dec','DECIMATE'); dm.ratio=0.45
cape.modifiers.move(len(cape.modifiers)-1,0); bpy.ops.object.modifier_apply(modifier='dec')
cmw=np.array(cape.matrix_world); me=cape.data; nv=len(me.vertices)
co=np.zeros(nv*3); me.vertices.foreach_get('co',co); V=(np.c_[co.reshape(-1,3),np.ones(nv)]@cmw.T)[:,:3]
phi=np.arctan2(V[:,0],-(V[:,1]-YC)); rad=np.hypot(V[:,0],V[:,1]-YC)
cloth=(V[:,2]<ZTOP)&(V[:,1]<0.10)
pmin,pmax=np.percentile(phi[cloth],[0.5,99.5]); zbot=V[cloth,2].min()
PH=np.linspace(pmin,pmax,NC); ZS=np.linspace(ZTOP,zbot,NR); dph=PH[1]-PH[0]; dz=ZS[0]-ZS[1]
print('cape verts',nv,'cloth verts',int(cloth.sum()),'phi',round(math.degrees(pmin)),round(math.degrees(pmax)),'zbot',round(zbot,3))
X0=np.zeros((NC,NR,3))
for c in range(NC):
    for r in range(NR):
        m=cloth&(np.abs(phi-PH[c])<dph*0.6)&(np.abs(V[:,2]-ZS[r])<dz*0.6)
        if m.sum()<3: m=cloth&(np.abs(phi-PH[c])<dph*1.2)&(np.abs(V[:,2]-ZS[r])<dz*1.2)
        R=np.percentile(rad[m],80) if m.sum() else np.median(rad[cloth])
        X0[c,r]=(math.sin(PH[c])*R,YC-math.cos(PH[c])*R,ZS[r])
# ---- cape bones
for o in bpy.context.view_layer.objects: o.select_set(False)
arm.select_set(True); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
ami=arm.matrix_world.inverted(); BN={}
for c in range(NC):
    for r in range(NR-1):
        n=f'cape_{c:02d}_{r}'; b=arm.data.edit_bones.new(n); b.head=ami@Vector(X0[c,r]); b.tail=ami@Vector(X0[c,r+1])
        b.parent=arm.data.edit_bones['Spine2']; b.use_connect=False; b.use_deform=True; BN[(c,r)]=n
bpy.ops.object.mode_set(mode='OBJECT')
# ---- skin the cape to them
cape.vertex_groups.clear(); G={n:cape.vertex_groups.new(name=n) for n in BN.values()}; gS=cape.vertex_groups.new(name='Spine2')
u=np.clip((phi-pmin)/dph,0,NC-1-1e-6); t=(ZTOP-V[:,2])/dz
for i in range(nv):
    if not cloth[i] or t[i]<=0: gS.add([i],1.0,'REPLACE'); continue
    c0=int(u[i]); fc=u[i]-c0; ti=min(t[i],NR-1-1e-6)
    ws={}
    for s in range(-1,NR-1):
        w=max(0.0,1-abs(ti-(s+0.5)))
        if w<=0: continue
        for cc,wc in ((c0,1-fc),(min(c0+1,NC-1),fc)):
            key='Spine2' if s<0 else BN[(cc,s)]; ws[key]=ws.get(key,0)+w*wc
    tot=sum(ws.values())
    for k,w in ws.items():
        if w/tot>0.005: (gS if k=='Spine2' else G[k]).add([i],w/tot,'REPLACE')
if not any(m.type=='ARMATURE' for m in cape.modifiers):
    mm=cape.modifiers.new('Armature','ARMATURE'); mm.object=arm
# ---- simulation per clip
for o in bpy.data.objects:
    if o.type=='MESH': o.hide_viewport=True
sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get
def bonemat(n): return AM@np.array(arm.pose.bones[n].matrix)
def seg(n): pb=arm.pose.bones[n]; return (AM@np.append(np.array(pb.head),1))[:3],(AM@np.append(np.array(pb.tail),1))[:3]
CAPS=[('Hips','Neck',0.15),('LeftUpLeg','LeftLeg',0.085),('RightUpLeg','RightLeg',0.085),('LeftLeg','LeftFoot',0.06),('RightLeg','RightFoot',0.06),
      ('LeftArm','LeftForeArm',0.055),('RightArm','RightForeArm',0.055),('LeftForeArm','LeftHand',0.045),('RightForeArm','RightHand',0.045)]
def cap_ends(a,b,o):
    return np.array(seg(a)[0])+o, np.array(seg(b)[0])+o
# rest radii: never start inside a capsule
for p in arm.pose.bones: p.matrix_basis=Matrix()
bpy.context.view_layer.update()
RADII=[]
for a,b,r in CAPS:
    A,B=cap_ends(a,b,0); d=B-A; t=np.clip(((X0[:,1:]-A)@d)/(d@d),0,1); dist=np.linalg.norm(X0[:,1:]-(A+t[...,None]*d),axis=-1).min()
    RADII.append(min(r,0.92*dist))
print('capsule radii',[round(x,3) for x in RADII])
S2rest=AM@np.array(arm.data.bones['Spine2'].matrix_local)
cons=[]
def addc(a,b):
    cons.append((a,b,np.linalg.norm(X0[a]-X0[b])))
for c in range(NC):
    for r in range(NR):
        if r+1<NR: addc((c,r),(c,r+1))
        if c+1<NC: addc((c,r),(c+1,r))
        if c+1<NC and r+1<NR: addc((c,r),(c+1,r+1)); addc((c+1,r),(c,r+1))
        if r+2<NR: addc((c,r),(c,r+2))
        if c+2<NC: addc((c,r),(c+2,r))
ci=np.array([[a[0]*NR+a[1],b[0]*NR+b[1]] for a,b,_ in cons]); cl=np.array([l for *_,l in cons])
CNT=np.bincount(ci.ravel(),minlength=NC*NR).astype(float)
SUB=10; ITER=10; g=np.array([0,0,-9.81])
# ---- body-surface collision (Dec 18): the capsules alone let the cape sink into his back when the arms come down.
# Sample the back half of the posed body (linear-blend skinned here from the body's weights) and keep every
# particle at least MARGIN outside it, along the surface normal.
body=bpy.data.objects['CapeJones_Body']; bme=body.data; BMW=np.array(body.matrix_world)
bco=np.array([BMW@np.append(np.array(v.co),1) for v in bme.vertices])[:,:3]
bno=np.array([BMW[:3,:3]@np.array(v.normal) for v in bme.vertices]); bno/=np.linalg.norm(bno,axis=1,keepdims=True)+1e-9
rng=np.random.default_rng(3); cand=np.where((bco[:,1]<0.06)&(bco[:,2]>0.35)&(bco[:,2]<1.52))[0]
SI=rng.choice(cand,min(4000,len(cand)),replace=False); SP=bco[SI]; SN=bno[SI]
dbones=[b.name for b in arm.data.bones if b.use_deform and not b.name.startswith('cape_')]
bgi={g.name:g.index for g in body.vertex_groups}; SW=np.zeros((len(SI),len(dbones)))
for k,i in enumerate(SI):
    for gg in bme.vertices[i].groups:
        nm=body.vertex_groups[gg.group].name
        if nm in dbones: SW[k,dbones.index(nm)]=gg.weight
SW/=SW.sum(1,keepdims=True)+1e-9
AMi=np.linalg.inv(AM); RESTI=[np.linalg.inv(np.array(arm.data.bones[n].matrix_local)) for n in dbones]
def body_samples():
    D=np.array([AM@np.array(arm.pose.bones[n].matrix)@RESTI[j]@AMi for j,n in enumerate(dbones)])   # B x4x4 world deform
    M=np.einsum('kb,bij->kij',SW,D)
    P=np.einsum('kij,kj->ki',M[:,:3,:3],SP)+M[:,:3,3]; N=np.einsum('kij,kj->ki',M[:,:3,:3],SN); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    return P,N
MARGIN=0.035
def push_out(X,P,N):
    d2=((X[:,None,:]-P[None,:,:])**2).sum(-1); j=d2.argmin(1); s=P[j]; n=N[j]
    dn=((X-s)*n).sum(1); tang=np.linalg.norm((X-s)-dn[:,None]*n,axis=1)
    hit=(dn<MARGIN)&(dn>-0.08)&(tang<0.05); hit[0::NR]=False
    D=np.zeros_like(X); D[hit]=(MARGIN-dn[hit])[:,None]*n[hit]; return X+D, D
report={}
for act in [a for a in bpy.data.actions if 'cj_frames' in a]:
    arm.animation_data.action=act; nf=int(act['cj_frames']); speed=float(act.get('cj_speed_mps',0)); dt=1/30/SUB
    # precompute skeleton per frame
    frames=[]
    for f in range(1,nf+1):
        sc.frame_set(f)
        S2=bonemat('Spine2'); caps=[(np.array(seg(a)[0]),np.array(seg(b)[0])) for a,b,_ in CAPS]
        frames.append((S2,caps,np.array(arm.pose.bones['Spine2'].matrix),body_samples()))
    X=X0.reshape(-1,3).copy(); Xp=X.copy()
    rec=[]
    loops=3
    for L in range(loops):
        for f in range(nf):
            S2,caps,_,(BP,BN_)=frames[f]; S2n,capsn,_,(BPn,BNn)=frames[(f+1)%nf]
            for s in range(SUB):
                a=s/SUB; tt=(L*nf+f+a)/30.0; off=np.array([0,speed*tt,0])
                S=S2*(1-a)+S2n*a
                pin=(S@np.linalg.inv(S2rest)@np.c_[X0[:,0],np.ones(NC)].T).T[:,:3]+off
                v=(X-Xp)*0.985; Xp=X.copy(); X=X+v+g*dt*dt
                for it in range(ITER):
                    A=X[ci[:,0]]; B=X[ci[:,1]]; d=B-A; ln=np.linalg.norm(d,axis=1)+1e-9
                    corr=(d*((ln-cl)/ln)[:,None])*0.5
                    acc=np.zeros_like(X); np.add.at(acc,ci[:,0],corr); np.add.at(acc,ci[:,1],-corr)
                    X=X+acc/CNT[:,None]*1.6
                    X[0::NR]=pin
                    for k,(ca,cb) in enumerate(caps):
                        ca2=ca*(1-a)+capsn[k][0]*a+off; cb2=cb*(1-a)+capsn[k][1]*a+off; dd=cb2-ca2
                        t=np.clip(((X-ca2)@dd)/(dd@dd),0,1); q=ca2+t[:,None]*dd; w=X-q; dist=np.linalg.norm(w,axis=1)+1e-9
                        hit=dist<RADII[k]; hit[0::NR]=False
                        X[hit]=q[hit]+w[hit]/dist[hit,None]*RADII[k]
                X,Dp=push_out(X,BP*(1-a)+BPn*a+off,BN_*(1-a)+BNn*a); Xp=Xp+Dp   # move, don't launch
                X[0::NR]=pin
            if L==loops-1: rec.append((X-np.array([0,speed*(L*nf+f+1)/30.0,0])).reshape(NC,NR,3).copy())
    # loop seam: blend the last 8 frames toward the first
    for j in range(8):
        w=(j+1)/9; rec[nf-8+j]=rec[nf-8+j]*(1-w)+rec[0]*w
    # ---- bake into bones
    cb_=act.layers[0].strips[0].channelbags[0]
    for (c,r),n in BN.items():
        bone=arm.data.bones[n]; Lb=np.array(bone.matrix_local); Lp=np.array(bone.parent.matrix_local); rel=np.linalg.inv(Lp)@Lb
        h0=X0[c,r]; t0=X0[c,r+1]; a0=X0[min(c+1,NC-1),r]-X0[max(c-1,0),r]
        def frame(dv,av):
            y=dv/np.linalg.norm(dv); z=np.cross(av,y); z/=np.linalg.norm(z)+1e-9; x=np.cross(y,z); return np.c_[x,y,z]
        F0=frame(t0-h0,a0); L0=np.linalg.norm(t0-h0)
        rot=np.zeros((nf,4)); loc=np.zeros((nf,3)); scl=np.ones((nf,3))
        for f in range(nf):
            P=rec[f]; h=P[c,r]; tl=P[c,r+1]; av=P[min(c+1,NC-1),r]-P[max(c-1,0),r]
            Rw=frame(tl-h,av)@F0.T
            M=np.eye(4); M[:3,:3]=AMi[:3,:3]@Rw@AM[:3,:3]@Lb[:3,:3]; M[:3,3]=(AMi@np.append(h,1))[:3]
            Pp=frames[f][2]
            basis=np.linalg.inv(rel)@np.linalg.inv(Pp)@M
            mb=Matrix(basis.tolist()); l,q,_=mb.decompose()
            q=np.array(q)
            if f and np.dot(q,rot[f-1])<0: q=-q
            rot[f]=q; loc[f]=l; scl[f]=(1,np.linalg.norm(tl-h)/L0,1)
        pb=arm.pose.bones[n]; pb.rotation_mode='QUATERNION'
        for prop,arr,dim in (('rotation_quaternion',rot,4),('location',loc,3),('scale',scl,3)):
            for j in range(dim):
                fc=cb_.fcurves.find(f'pose.bones["{n}"].{prop}',index=j) or cb_.fcurves.new(f'pose.bones["{n}"].{prop}',index=j,group_name=n)
                fc.keyframe_points.clear(); fc.keyframe_points.add(nf); cc=np.empty(nf*2); cc[0::2]=np.arange(1,nf+1); cc[1::2]=arr[:,j]
                fc.keyframe_points.foreach_set('co',cc); fc.keyframe_points.foreach_set('interpolation',[2]*nf); fc.update()
    sw=np.array([np.degrees(np.arccos(np.clip(np.dot((rec[f][NC//2,-1]-rec[f][NC//2,0])/np.linalg.norm(rec[f][NC//2,-1]-rec[f][NC//2,0]),[0,0,-1]),-1,1))) for f in range(nf)])
    report[act.name]={'hem_swing_deg_min':round(float(sw.min()),1),'hem_swing_deg_max':round(float(sw.max()),1),'grid':[NC,NR]}
    print(act.name,'cape centre hem angle from vertical',report[act.name])
for o in bpy.data.objects:
    if o.type=='MESH': o.hide_viewport=False
json.dump({'grid':[NC,NR],'pinned_row':'Spine2 (collar)','rest_particles':X0.round(4).tolist(),'capsules':[[a,b,round(r,3)] for (a,b,_),r in zip(CAPS,RADII)],'clips':report},open('/home/user/work/out/cloth_report.json','w'))
arm.animation_data.action=bpy.data.actions['walk']
bpy.ops.wm.save_as_mainfile(filepath=out)
