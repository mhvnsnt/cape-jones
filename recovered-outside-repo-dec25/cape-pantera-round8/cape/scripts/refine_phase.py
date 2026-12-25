"""Phase-split refinement for short clips + wave/talk/laugh edge pass."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from solver3 import Solver3
from basis import solve_weights_frame, frame_A_sd
from plan8 import PLAN, make_basis
import numpy as np
t0=time.time(); core=Core(); J,W=core.reskin(fmax=0.5)
BASES={f:make_basis(core,f) for f in ('hunched','upright')}
z=np.load(OUT+'/reports/solution_partial.npz')
totals={k:z[k] for k in z.files if not k.startswith('bw__')}
basis_weights={k[4:]:z[k] for k in z.files if k.startswith('bw__')}
meta=json.load(open(OUT+'/reports/solution_meta.json'))['meta']
def key(c): return c.replace(' ','_')
def score(ev,edge_max): return ev['att_pen_pct']+8*max(0,edge_max-1.6)+0.3*max(0,ev['collar_gap40_pct']-3.0)
# clip -> (new_phases, alpha)
JOBS={'walk_clean_r6_clothsim':(3,3.0),'run_r6_clothsim':(3,3.0),
      'walk_default_r6':(3,3.0),'campy walk':(3,3.0),'campy walk_r7':(3,3.0),
      'wave_r7':(8,8.0),'talk_gesture_r6_clothsim':(4,8.0),'react_laugh_r7':(4,8.0)}
for clip,(new_phases,alpha) in JOBS.items():
    init_clip,old_phases,alpha0,wf,family=PLAN[clip]; mk=key(clip)
    ev0=meta[mk]['eval_hybrid']; edge0=meta[mk]['edge_p95_max']
    ship,_=core.shipped_delta(init_clip)
    S=Solver3(core,ship.copy(),J,W); cd=S.clipdata(clip); nf=len(cd.frames)
    old_deltas=[totals[mk]] if old_phases==1 else [totals[f'{mk}__ph{ph}'] for ph in range(old_phases)]
    old_centers=meta[mk]['centers']
    def init_delta(k):
        if old_phases==1: return old_deltas[0]
        if k<=old_centers[0]: return old_deltas[0]
        if k>=old_centers[-1]: return old_deltas[-1]
        for ph in range(old_phases-1):
            if old_centers[ph]<=k<=old_centers[ph+1]:
                f=(k-old_centers[ph])/(old_centers[ph+1]-old_centers[ph])
                return old_deltas[ph]*(1-f)+old_deltas[ph+1]*f
    phase_deltas=[]; centers=[]
    for ph in range(new_phases):
        lo=int(ph*nf/new_phases); hi=int((ph+1)*nf/new_phases)
        idxs=list(range(max(0,lo-1),min(nf,hi+1))); centers.append((lo+hi-1)/2)
        cur=init_delta(int(round(centers[-1])))
        sds=np.array([cd.sd_frame(cd.frames[k],cur[core.att])[0] for k in idxs])
        wp_vert=1.0+6.0*(sds<-0.005).mean(0)
        x=S.solve(clip,frame_idx=idxs,x_init=(cur[S.solve_idx]*1000).reshape(-1),
                  alpha=alpha,wp=3.0,wf=wf,rounds=8,target_mm=5.0,prox=0.005,step_cap=14,
                  beta=0.001,label=f'{clip} ph{ph}/{new_phases}',wp_vert=wp_vert)
        phase_deltas.append(S.full_delta(x))
    basis=BASES[family]; K=len(basis); wseq=[]; wprev=None
    def dframe_at(k):
        if k<=centers[0]: return phase_deltas[0]
        if k>=centers[-1]: return phase_deltas[-1]
        for ph in range(new_phases-1):
            if centers[ph]<=k<=centers[ph+1]:
                f=(k-centers[ph])/(centers[ph+1]-centers[ph])
                return phase_deltas[ph]*(1-f)+phase_deltas[ph+1]*f
    for k in range(nf):
        A,sd0,fi=frame_A_sd(core,clip,k,dframe_at(k),basis,J,W,sub=1)
        w=solve_weights_frame(A,sd0,core.collar_mask_att,
                              w_init=wprev if wprev is not None else np.zeros(K),w_prev=wprev,
                              wp=6.0,wf=0.5,target=0.004,float_lim_collar=0.032,
                              iters=250,lo=-0.5,hi=1.3,lam_t=0.05)
        wseq.append(w); wprev=w
    wseq=np.array(wseq); sds=[]; edges=[]
    for k in range(nf):
        delta=dframe_at(k)+np.tensordot(wseq[k],basis,axes=1)
        sd,_,_=cd.sd_frame(cd.frames[k],delta[core.att]); sds.append(sd)
        edges.append(core.edge_stats(delta)['p95'])
    ev=core.metrics_sd(np.array(sds)); edge_max=float(np.max(edges))
    print('PHASE-REFINE',clip,'phases',old_phases,'->',new_phases,'pen',ev0['att_pen_pct'],'->',ev['att_pen_pct'],
          'edge',edge0,'->',round(edge_max,3),'gap40',ev0['collar_gap40_pct'],'->',ev['collar_gap40_pct'],
          'score',round(score(ev0,edge0),2),'->',round(score(ev,edge_max),2),'t',round(time.time()-t0),flush=True)
    if score(ev,edge_max)<score(ev0,edge0):
        # remove old keys, add new
        totals.pop(mk,None)
        for ph in range(old_phases): totals.pop(f'{mk}__ph{ph}',None)
        if new_phases==1: totals[mk]=phase_deltas[0]
        else:
            for ph in range(new_phases): totals[f'{mk}__ph{ph}']=phase_deltas[ph]
        basis_weights[mk]=wseq
        meta[mk].update({'phases':new_phases,'centers':centers,'eval_hybrid':ev,
                         'edge_p95_max':round(edge_max,3),'edge_p95_mean':round(float(np.mean(edges)),3),
                         'phase_refined':True})
        save={**totals,**{f'bw__{k}':v for k,v in basis_weights.items()}}
        np.savez(OUT+'/reports/solution_partial.npz',**save)
        json.dump({'meta':meta},open(OUT+'/reports/solution_meta.json','w'),indent=1,default=str)
main=[]
for clip in PLAN:
    mk=key(clip); phases=meta[mk]['phases']
    if phases==1:
        if mk in totals: main.append(totals[mk])
    elif f'{mk}__ph0' in totals:
        main.append(np.mean([totals[f'{mk}__ph{ph}'] for ph in range(phases)],axis=0))
shared=np.mean(main,axis=0)
out={'shared':shared,'basis_hunched':BASES['hunched'],'basis_upright':BASES['upright']}
for k,v in totals.items(): out['corr__'+k]=v-shared
for k,v in basis_weights.items(): out['bw__'+k]=v
np.savez(OUT+'/reports/solution.npz',**out)
json.dump({'meta':meta,'shared_edge':core.edge_stats(shared)},
          open(OUT+'/reports/solution_meta.json','w'),indent=1,default=str)
print('shared edge',core.edge_stats(shared),'DONE',round(time.time()-t0))
