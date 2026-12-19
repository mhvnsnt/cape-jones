"""Runtime foot IK proof (round5): the same two-bone solver shipped in
viewer/runtime_foot_ik.js, run per-frame in Python on uneven ground.
Input is the baked clip pose each frame; the solver adjusts hips height and
leg IK at runtime toward ground height h(x,z)+toe target. This is NOT baked:
change h() and the pose adapts (proof uses slope+wave terrain the clip was
never baked for). Stance gating by toe height above cycle minimum mirrors the
JS viewer's height/velocity gate."""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fk import *

TARGET_TOE = 0.016
def ground_h(x, z):
    """Uneven proof terrain: cross slope + wave along facing axis."""
    return 0.055*np.sin(2.3*z+0.6) + 0.035*x

def world_q_of(rig, local, idx):
    chain=[]; j=idx
    while j is not None: chain.append(j); j=rig.parent.get(j)
    q=np.array([0,0,0,1.],float)
    for j in chain[::-1]: q=qnorm(qmul(q,local[j][1]))
    return q
def apply_world_delta(rig, local, idx, dq):
    p=rig.parent.get(idx)
    pw=world_q_of(rig,local,p) if p is not None else np.array([0,0,0,1.],float)
    w=world_q_of(rig,local,idx)
    desired=qnorm(qmul(dq,w)); t,oq,s=local[idx]
    local[idx]=(t,qnorm(qmul(qconj(pw),desired)),s)
def aim_delta(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b)
    d=float(np.clip(np.dot(a,b),-1,1))
    if d>0.999999: return np.array([0,0,0,1.],float)
    axis=np.cross(a,b); n=np.linalg.norm(axis)
    if n<1e-9: return qaxis([1,0,0],180)
    return qaxis(axis/n, math.degrees(math.acos(d)))

def solve_frame(rig, local, stance_w, h_fn=ground_h, passes=2):
    """Mutates local pose dict. stance_w: {'Left':0..1,'Right':0..1}."""
    hips_i=rig.name2idx['Hips']
    for _ in range(passes):
        w=rig.pose_local(local)
        errs={}
        for s in ('Left','Right'):
            toe=rig.pos(w,s+'ToeBase')
            errs[s]=toe[1]-(h_fn(toe[0],toe[2])+TARGET_TOE)  # >0 floating
        # hips share: correct toward the more-planted foot, capped
        main=max(stance_w, key=lambda s: stance_w[s])
        if stance_w[main]>0.05:
            drop=float(np.clip(0.55*errs[main]*stance_w[main],-0.035,0.035))/passes
            if abs(drop)>1e-5:
                p=rig.parent.get(hips_i)
                pw=world_q_of(rig,local,p) if p is not None else np.array([0,0,0,1.],float)
                t,q,s_=local[hips_i]
                local[hips_i]=(t+qrot(qconj(pw),np.array([0,-drop,0.])),q,s_)
        for s in ('Left','Right'):
            if stance_w[s]<=0.02: continue
            w=rig.pose_local(local)
            toe=rig.pos(w,s+'ToeBase')
            err=toe[1]-(h_fn(toe[0],toe[2])+TARGET_TOE)
            d=float(np.clip(err,-0.04,0.05))*stance_w[s]/passes  # extend leg down by d
            if abs(d)<0.0004: continue
            H=rig.pos(w,s+'UpLeg'); K=rig.pos(w,s+'Leg'); A=rig.pos(w,s+'Foot')
            foot_wq=w[rig.name2idx[s+'Foot']][1]
            L1=np.linalg.norm(K-H); L2=np.linalg.norm(A-K)
            A_des=A+np.array([0,-d,0.])
            dist=np.linalg.norm(A_des-H); maxd=(L1+L2)*0.999
            if dist>maxd:
                A_des=H+(A_des-H)*(maxd/dist); dist=maxd
            u=(A_des-H)/dist
            a_=(L1**2-L2**2+dist**2)/(2*dist)
            h=math.sqrt(max(L1**2-a_**2,0.0))
            pole=(K-H)-u*np.dot(K-H,u); pn=np.linalg.norm(pole)
            pole=pole/pn if pn>1e-6 else np.array([0,0,-1.])
            K_des=H+a_*u+h*pole
            apply_world_delta(rig,local,rig.name2idx[s+'UpLeg'],aim_delta(K-H,K_des-H))
            w=rig.pose_local(local)
            K2=rig.pos(w,s+'Leg'); A2=rig.pos(w,s+'Foot')
            apply_world_delta(rig,local,rig.name2idx[s+'Leg'],aim_delta(A2-K2,A_des-K_des))
            w=rig.pose_local(local)
            apply_world_delta(rig,local,rig.name2idx[s+'Foot'],
                              qnorm(qmul(foot_wq,qconj(w[rig.name2idx[s+'Foot']][1]))))
    return local

def clip_frames(rig, clip):
    times,data=rig.clip_frames(clip); N=len(times)-1
    return [{i:(rig.sample(data,i,'translation',fi/30),
                qnorm(rig.sample(data,i,'rotation',fi/30)),
                rig.sample(data,i,'scale',fi/30)) for i in range(len(rig.nodes))}
            for fi in range(N)]

def evaluate(rig, clip, h_fn=ground_h):
    frames=clip_frames(rig,clip); N=len(frames)
    toe0={s:np.zeros(N) for s in ('Left','Right')}
    for fi,f in enumerate(frames):
        w=rig.pose_local(f)
        for s in toe0: toe0[s][fi]=rig.pos(w,s+'ToeBase')[1]
    stance={s:np.clip(1-(toe0[s]-toe0[s].min())/0.055,0,1) for s in toe0}
    if clip.startswith('idle'): stance={s:np.ones(N) for s in toe0}
    def measure(frame_list):
        errs={s:[] for s in toe0}; pen=0; swing_max={s:0 for s in toe0}
        for fi,f in enumerate(frame_list):
            w=rig.pose_local(f)
            for s in toe0:
                toe=rig.pos(w,s+'ToeBase')
                err=toe[1]-(h_fn(toe[0],toe[2])+TARGET_TOE)
                if stance[s][fi]>0.5: errs[s].append(abs(err))
                if err<-0.008 and stance[s][fi]>0.5: pen+=1
                swing_max[s]=max(swing_max[s],toe[1]-h_fn(toe[0],toe[2]))
        return {'stance_abs_err_cm_mean':{s:round(float(np.mean(errs[s])*100),2) if errs[s] else None for s in errs},
                'stance_frames':{s:len(errs[s]) for s in errs},
                'penetration_stance_frames_err_lt_-8mm':pen,
                'max_toe_clearance_m':{s:round(float(swing_max[s]),3) for s in swing_max}}
    before=measure(frames)
    solved=[]
    for fi,f in enumerate(frames):
        local={i:(f[i][0].copy(),f[i][1].copy(),f[i][2].copy()) for i in f}
        solve_frame(rig,local,{s:float(stance[s][fi]) for s in stance},h_fn)
        solved.append(local)
    after=measure(solved)
    return {'clip':clip,'frames':N,'before_runtime_ik':before,'after_runtime_ik':after}, solved, stance

if __name__=='__main__':
    rig=Rig('/home/hatch/workspace/cape-pantera-round5/cape-tripo/cape-jones-tripo-rigged-round5.glb')
    out={'terrain':'h(x,z)=0.055*sin(2.3z+0.6)+0.035x (slope+wave, clip never baked for it)',
         'target_toe_above_ground_m':TARGET_TOE,'clips':{}}
    for clip in ['idle_r4','walk_clean_r4','run_r4','bended up comedic arms and walk_r4']:
        res,_,_=evaluate(rig,clip); out['clips'][clip]=res
        print(clip,json.dumps(res))
    # flat-ground sanity
    res,_,_=evaluate(rig,'walk_clean_r4',h_fn=lambda x,z:0.0)
    out['flat_ground_walk_clean_r4']=res; print('flat',json.dumps(res))
    json.dump(out,open('/home/hatch/workspace/cape-pantera-round5/cape-tripo/reports/runtime_foot_ik.json','w'),indent=1)
