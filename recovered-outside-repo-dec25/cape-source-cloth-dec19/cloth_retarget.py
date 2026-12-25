import sys,os,math,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render_lib_fix as R
from pose_fix import q, arm_pose, body_follow
# --- overrides injected into renderer node_world via monkey patch ---
ROT_OV={}; TRANS_OV={}
_orig_sample=R.sample
def sample2(node,path,t,default):
    if path=='rotation' and node in ROT_OV: return ROT_OV[node]
    if path=='translation' and node in TRANS_OV: return TRANS_OV[node]
    return _orig_sample(node,path,t,default)
R.sample=sample2
def qmul(a,b): return R.qmul(a,b)
def qinv(a): return np.array([-a[0],-a[1],-a[2],a[3]])
def qnorm(a): return a/np.linalg.norm(a)
def mat_quat(M):
    # rotation matrix to xyzw
    t=np.trace(M)
    if t>0:
        s=math.sqrt(t+1)*2; return qnorm(np.array([(M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s,s/4]))
    i=int(np.argmax(np.diag(M)))
    if i==0:
        s=math.sqrt(1+M[0,0]-M[1,1]-M[2,2])*2; return qnorm(np.array([s/4,(M[0,1]+M[1,0])/s,(M[0,2]+M[2,0])/s,(M[2,1]-M[1,2])/s]))
    if i==1:
        s=math.sqrt(1+M[1,1]-M[0,0]-M[2,2])*2; return qnorm(np.array([(M[0,1]+M[1,0])/s,s/4,(M[1,2]+M[2,1])/s,(M[0,2]-M[2,0])/s]))
    s=math.sqrt(1+M[2,2]-M[0,0]-M[1,1])*2; return qnorm(np.array([(M[0,2]+M[2,0])/s,(M[1,2]+M[2,1])/s,s/4,(M[1,0]-M[0,1])/s]))
# rest world
R.set_clip('idle_default_masc'); saved=R.CHAN; R.CHAN={}
rest_world=R.node_world(0); R.CHAN=saved
restW={i:mat_quat(rest_world[i][:3,:3]/np.linalg.norm(rest_world[i][:3,0])) for i in range(len(R.g['nodes']))}
parent={}
for i,n in enumerate(R.g['nodes']):
    for c in n.get('children',[]): parent[c]=i
NAME={n.get('name'):i for i,n in enumerate(R.g['nodes'])}
# Pantera (western-heart) rest world quats = source reference frame
import struct as _st
_pd=open('/home/hatch/workspace/cape-tekken-bankB-dec19/proof/pantera_classic_V6.glb','rb').read();_ln=_st.unpack('<I',_pd[12:16])[0];_pg=json.loads(_pd[20:20+_ln])
_ppar={}
for _i,_n in enumerate(_pg['nodes']):
 for _c in _n.get('children',[]): _ppar[_c]=_i
PAN_REST={}
def _pw(i):
 n=_pg['nodes'][i]; q=np.array(n.get('rotation',[0,0,0,1]),float)
 return qnorm(qmul(_pw(_ppar[i]),q)) if i in _ppar else q
for _i,_n in enumerate(_pg['nodes']):
 if _n.get('name'): PAN_REST[_n['name']]=_pw(_i)
# Tekken source clips (held decoded dnc bank)
TEK=json.load(open('/home/hatch/workspace/cape-tekken-bankB-dec19/proof/dnc_bake_clips.json'))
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
def tekken_pose(key,f):
    clip=TEK[key]; G={}
    for wh in MAP:
        # order by depth via repeated pass
        pass
    order=sorted(MAP,key=lambda n: sum(1 for _ in iter(lambda:None,None)) if False else 0)
    # depth sort
    def dep(n):
        d=0
        while PARENT[n]: n=PARENT[n]; d+=1
        return d
    for wh in sorted(MAP,key=dep):
        lq=qnorm(np.array(clip['rot_xyzw'][wh][f],float))
        G[wh]=lq if PARENT[wh] is None else qnorm(qmul(G[PARENT[wh]],lq))
    des={wh:qnorm(qmul(qmul(G[wh],qinv(PAN_REST[MAP[wh]])),restW[NAME[MAP[wh]]])) for wh in MAP}
    # local overrides top-down using desired parent world (approx through unmapped Spine1/helper = rest)
    worldq={}
    for i in range(len(R.g['nodes'])):
        p=parent.get(i)
        pw=worldq.get(p,np.array([0,0,0,1.])) if p is not None else np.array([0,0,0,1.])
        inv=[k for k,v in MAP.items() if NAME[v]==i]
        if inv:
            local=qnorm(qmul(qinv(pw),des[inv[0]])); ROT_OV[i]=local; worldq[i]=des[inv[0]]
        else:
            # rest local
            rl=qnorm(qmul(qinv(restW[p]),restW[i])) if p is not None else restW[i]
            worldq[i]=qnorm(qmul(pw,rl))
    rt=np.array(clip['root_t'][f]); rt0=np.array(clip['root_t'][0])
    hips_rest=rest_world[NAME['Hips']][:3,3]
    TRANS_OV[NAME['Hips']]=np.array(R.g['nodes'][NAME['Hips']].get('translation',[0,0,0]),float)+np.array([rt[0]-rt0[0],rt[1]-0.97,rt[2]-rt0[2]])
    # helper girdle follow (unmapped rig layer, not source bone): fraction of shoulder delta
    for sh,hp in [(113,112),(135,134)]:
        ROT_OV[hp]=qnorm(qmul(ROT_OV[sh],q(2,0)))  # helper follows clavicle rotation partially via slerp below
        ROT_OV[hp]=qnorm(np.array([0,0,0,1.])*0.6+ROT_OV[sh]*0.4)
# --- XPBD cape cloth 11 across x 8 down ---
NR,NC=11,8
R.set_clip('idle_default_masc'); w0=R.node_world(0.5)
P=np.array([w0[8+r*8+c][:3,3] for r in range(NR) for c in range(NC)],float).reshape(NR,NC,3)
V=np.zeros_like(P); Pprev=P.copy()
cons=[]
def add(a,b,k): cons.append((a,b,np.linalg.norm(P[a]-P[b]),k))
for r in range(NR):
 for c in range(NC):
  if r+1<NR: add((r,c),(r+1,c),1.0)
  if c+1<NC: add((r,c),(r,c+1),1.0)
  if r+1<NR and c+1<NC: add((r,c),(r+1,c+1),0.7); add((r+1,c),(r,c+1),0.7)
  if r+2<NR: add((r,c),(r+2,c),0.35)
  if c+2<NC: add((r,c),(r,c+2),0.35)
CAPS=[(139,138,.17),(138,137,.17),(137,136,.18),(136,116,.13),(116,115,.12),
 (113,111,.10),(111,110,.085),(110,109,.07),(135,133,.10),(133,132,.085),(132,131,.07)]
# legs by name
for a,b,rad in [('LeftUpLeg','LeftLeg',.11),('LeftLeg','LeftFoot',.09),('RightUpLeg','RightLeg',.11),('RightLeg','RightFoot',.09)]:
    if a in NAME and b in NAME: CAPS.append((NAME[a],NAME[b],rad))
gate={'max_pen':0.0,'max_stretch':0.0,'frames':0}
CA=np.array([a[0]*NC+a[1] for a,b,r,k in cons]);CB=np.array([b[0]*NC+b[1] for a,b,r,k in cons])
CREST=np.array([r for a,b,r,k in cons]);CK=np.array([k for a,b,r,k in cons])
CW=np.where(CA%NC==0,0.0,1.0);CW2=np.where(CB%NC==0,0.0,1.0)
def cloth_step(anchors,world,dt):
    global P,V
    sub=4;h=dt/sub
    segs=[(world[a][:3,3],world[b][:3,3],rad) for a,b,rad in CAPS]
    for s in range(sub):
        V[:,:,1]-=9.8*h;V*=0.985;V[:,:,2]+=0.25*h
        Pn=P+V*h;Pn[:,0]=anchors
        for it in range(20):
            flat=Pn.reshape(-1,3);d=flat[CB]-flat[CA];L=np.linalg.norm(d,axis=1)+1e-9
            diff=((L-CREST)/L*CK)[:,None]*d;tot=(CW+CW2);tot[tot==0]=1
            corr=np.zeros_like(flat)
            np.add.at(corr,CA,diff*(CW/tot)[:,None]);np.add.at(corr,CB,-diff*(CW2/tot)[:,None])
            flat=flat+corr*0.45;Pn=flat.reshape(NR,NC,3)
            for a,b,rad in segs:
                ab=b-a;t=np.clip(((Pn-a)@ab)/(ab@ab+1e-9),0,1)
                closest=a+t[...,None]*ab;d=Pn-closest;dist=np.linalg.norm(d,axis=2)+1e-9
                pen=rad+0.018-dist;m=(pen>0);m[:,0]=False
                if m.any():Pn[m]+=(d[m]/dist[m][:,None])*pen[m][:,None]
            if it%5==4:
                flat=Pn.reshape(-1,3);D=flat[:,None,:]-flat[None,:,:];dist=np.linalg.norm(D,axis=2)+1e-9
                ri=np.arange(len(flat))//NC;ci=np.arange(len(flat))%NC
                neigh=(np.abs(ri[:,None]-ri[None,:])<=1)&(np.abs(ci[:,None]-ci[None,:])<=1)
                m=(dist<0.04)&~neigh;m[:,::NC]=False
                push=np.where(m[...,None],D/dist[...,None]*(0.04-dist)[...,None]*0.5,0).sum(axis=1)
                Pn=(flat+push).reshape(NR,NC,3)
            Pn[:,0]=anchors;Pn[:,:,1]=np.maximum(Pn[:,:,1],0.02)
        V=(Pn-P)/h;P=Pn
    pen_max=0
    for a,b,rad in segs:
        ab=b-a;t=np.clip(((P-a)@ab)/(ab@ab+1e-9),0,1);closest=a+t[...,None]*ab
        dist=np.linalg.norm(P-closest,axis=2);pen_max=max(pen_max,float(np.max(rad-dist[:,1:])))
    flat=P.reshape(-1,3);stretch=float(np.max(np.abs(np.linalg.norm(flat[CB]-flat[CA],axis=1)-CREST)[CK==1.0]/CREST[CK==1.0]))
    gate['max_pen']=max(gate['max_pen'],pen_max);gate['max_stretch']=max(gate['max_stretch'],stretch);gate['frames']+=1
    return pen_max,stretch
def apply_cape(world):
    spine=world[136]; inv=np.linalg.inv(spine)
    for r in range(NR):
        for c in range(NC):
            node=8+r*8+c
            local=(inv@np.append(P[r,c],1))[:3]
            TRANS_OV[node]=local
            ROT_OV[node]=np.array(R.g['nodes'][node].get('rotation',[0,0,0,1]),float)
BAKED=json.load(open('/home/hatch/workspace/cape-source-cloth-dec19/tekken_on_cape_baked.json'))
def tekken_baked_pose(key,idx):
    fr=BAKED[key]['frames'][min(idx,len(BAKED[key]['frames'])-1)]
    for name,basis in fr['bones'].items():
        node=NAME[name]; rest_local=np.array(R.g['nodes'][node].get('rotation',[0,0,0,1]),float)
        ROT_OV[node]=qnorm(qmul(rest_local,np.array(basis,float)))
    # helper girdle follow
    for sh,hp in [(113,112),(135,134)]:
        ROT_OV[hp]=qnorm(np.array([0,0,0,1.])*0.6+ROT_OV[sh]*0.4)
