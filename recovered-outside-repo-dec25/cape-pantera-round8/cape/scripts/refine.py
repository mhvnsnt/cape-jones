"""Refine clips with pen>threshold: focal-weighted resolve warm from current
total + stronger basis weights. Keeps result only if score improves."""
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
def score(ev,edge_max):
    return ev['att_pen_pct']+8*max(0,edge_max-1.6)+0.3*max(0,ev['collar_gap40_pct']-3.0)

for clip,(init_clip,phases,alpha,wf,family) in PLAN.items():
    mk=key(clip)
    if mk not in meta: continue
    ev0=meta[mk]['eval_hybrid']; edge0=meta[mk]['edge_p95_max']
    if ev0['att_pen_pct']<=1.9 and edge0<=1.62:
        print('skip good',clip,ev0['att_pen_pct'],edge0,flush=True); continue
    ship,_=core.shipped_delta(init_clip)
    S=Solver3(core,ship.copy(),J,W)
    cd=S.clipdata(clip); nf=len(cd.frames); centers=meta[mk]['centers']
    phase_deltas=[]
    for ph in range(phases):
        cur=totals[mk] if phases==1 else totals[f'{mk}__ph{ph}']
        lo=int(ph*nf/phases); hi=int((ph+1)*nf/phases)
        idxs=list(range(max(0,lo-1),min(nf,hi+1))) if phases>1 else list(range(nf))
        # focal weights from current pen frequency
        sds=np.array([cd.sd_frame(cd.frames[k],cur[core.att])[0] for k in idxs])
        penfreq=(sds<-0.005).mean(0)
        wp_vert=1.0+6.0*penfreq
        x_init=(cur[S.solve_idx]*1000).reshape(-1)
        x=S.solve(clip,frame_idx=idxs,x_init=x_init,alpha=alpha*0.7,wp=3.0,wf=wf,rounds=8,
                  target_mm=5.0,prox=0.005,step_cap=14,beta=0.001,label=f'{clip} refine ph{ph}',
                  wp_vert=wp_vert)
        phase_deltas.append(S.full_delta(x))
    basis=BASES[family]; K=len(basis); wseq=[]; wprev=None
    for k in range(nf):
        if phases==1: dframe=phase_deltas[0]
        else:
            if k<=centers[0]: dframe=phase_deltas[0]
            elif k>=centers[-1]: dframe=phase_deltas[-1]
            else:
                for ph in range(phases-1):
                    if centers[ph]<=k<=centers[ph+1]:
                        f=(k-centers[ph])/(centers[ph+1]-centers[ph])
                        dframe=phase_deltas[ph]*(1-f)+phase_deltas[ph+1]*f
        A,sd0,fi=frame_A_sd(core,clip,k,dframe,basis,J,W,sub=1)
        w=solve_weights_frame(A,sd0,core.collar_mask_att,
                              w_init=wprev if wprev is not None else np.zeros(K),w_prev=wprev,
                              wp=6.0,wf=0.5,target=0.004,float_lim_collar=0.032,
                              iters=250,lo=-0.5,hi=1.3,lam_t=0.05)
        wseq.append(w); wprev=w
    wseq=np.array(wseq)
    sds=[]; edges=[]
    for k in range(nf):
        if phases==1: dframe=phase_deltas[0]
        else:
            if k<=centers[0]: dframe=phase_deltas[0]
            elif k>=centers[-1]: dframe=phase_deltas[-1]
            else:
                for ph in range(phases-1):
                    if centers[ph]<=k<=centers[ph+1]:
                        f=(k-centers[ph])/(centers[ph+1]-centers[ph])
                        dframe=phase_deltas[ph]*(1-f)+phase_deltas[ph+1]*f
        delta=dframe+np.tensordot(wseq[k],basis,axes=1)
        sd,_,_=cd.sd_frame(cd.frames[k],delta[core.att]); sds.append(sd)
        edges.append(core.edge_stats(delta)['p95'])
    ev=core.metrics_sd(np.array(sds)); edge_max=float(np.max(edges))
    print('REFINE',clip,'pen',ev0['att_pen_pct'],'->',ev['att_pen_pct'],'edge',edge0,'->',round(edge_max,3),
          'gap40',ev0['collar_gap40_pct'],'->',ev['collar_gap40_pct'],
          'score',round(score(ev0,edge0),2),'->',round(score(ev,edge_max),2),'t',round(time.time()-t0),flush=True)
    if score(ev,edge_max)<score(ev0,edge0):
        if phases==1: totals[mk]=phase_deltas[0]
        else:
            for ph in range(phases): totals[f'{mk}__ph{ph}']=phase_deltas[ph]
        basis_weights[mk]=wseq
        meta[mk]['eval_hybrid']=ev; meta[mk]['edge_p95_max']=round(edge_max,3)
        meta[mk]['edge_p95_mean']=round(float(np.mean(edges)),3); meta[mk]['refined']=True
        save={**totals,**{f'bw__{k}':v for k,v in basis_weights.items()}}
        np.savez(OUT+'/reports/solution_partial.npz',**save)
        json.dump({'meta':meta},open(OUT+'/reports/solution_meta.json','w'),indent=1,default=str)
# rebuild solution.npz
main=[]
for clip,(init_clip,phases,alpha,wf,family) in PLAN.items():
    mk=key(clip)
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
