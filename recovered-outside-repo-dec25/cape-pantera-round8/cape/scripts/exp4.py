"""Exp4: solver2 test on idle / talk phases / walk_r7 / run."""
import sys, os, json, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from solver2 import Solver
import numpy as np
ap=argparse.ArgumentParser()
ap.add_argument('--reskin',type=float,default=0.5)
ap.add_argument('--base-scale',type=float,default=0.65)
ap.add_argument('--gamma',type=float,default=0.55)
args=ap.parse_args()
t0=time.time(); core=Core()
base=np.load(OUT+'/reports/shared_smooth30.npy')*args.base_scale
J=W=None
if args.reskin>0: J,W=core.reskin(fmax=args.reskin)
S=Solver(core,base,J,W)
print('base edge',core.edge_stats(base),round(time.time()-t0),flush=True)
def report(clip,corr,label):
    ev=S.evaluate(clip,corr)
    print(label,ev,'edge total',core.edge_stats(base+corr),
          'corr att mag mm',round(float(np.linalg.norm(corr[core.att],axis=1).mean()*1000),1),round(time.time()-t0),flush=True)
    return ev
for clip in ['idle_r6_clothsim','run_r6_clothsim','walk_default_r7','idle_default_r7']:
    print(clip,'base-only',S.evaluate(clip,np.zeros_like(base)),flush=True)
    corr,hist=S.solve_corr(clip,gamma=args.gamma,float_goal_pct=3.0)
    report(clip,corr,clip+' solved')
    np.save(f"{OUT}/reports/exp4_corr_{clip}.npy",corr)
# talk phases
clip='talk_gesture_r6_clothsim'
cd=S.clipdata(clip); nf=len(cd.frames); P=4
print(clip,'frames',nf,'base-only',S.evaluate(clip,np.zeros_like(base)),flush=True)
corrs=[]; centers=[]
for ph in range(P):
    lo=int(ph*nf/P); hi=int((ph+1)*nf/P)
    # solve on phase frames with 1-frame overlap each side
    idxs=list(range(max(0,lo-1),min(nf,hi+1)))
    corr,hist=S.solve_corr(clip,frame_idx=idxs,gamma=args.gamma,label=f'talk phase{ph}',float_goal_pct=3.0)
    corrs.append(corr); centers.append((lo+hi-1)/2)
    np.save(f"{OUT}/reports/exp4_corr_talk_phase{ph}.npy",corr)
# evaluate with triangular weight interpolation over frame index
sds=[]
for k in range(nf):
    # weights
    w=np.zeros(P)
    if k<=centers[0]: w[0]=1
    elif k>=centers[-1]: w[-1]=1
    else:
        for ph in range(P-1):
            if centers[ph]<=k<=centers[ph+1]:
                f=(k-centers[ph])/(centers[ph+1]-centers[ph]); w[ph]=1-f; w[ph+1]=f
    corr=sum(wi*c for wi,c in zip(w,corrs))
    sd,_,_=cd.sd_frame(cd.frames[k],(base+corr)[core.att]); sds.append(sd)
print('talk phase-interp',core.metrics_sd(np.array(sds)),flush=True)
for ph,c in enumerate(corrs): print(' talk phase',ph,'edge total',core.edge_stats(base+c))
print('DONE',round(time.time()-t0))
