"""Edge-aware basis-weight pass: re-solve with stronger temporal/magnitude
regularization + per-frame scale toward neighbor mean until edge p95<=1.58.
Keep-if-better. Clips: run/talk/wave/laugh (solver edge>1.6)."""
import sys,os,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from solver3 import Solver3
from basis import solve_weights_frame, frame_A_sd
from plan8 import PLAN, make_basis
import numpy as np
def score(clip,ev,edge):
    s=ev['att_pen_pct']+8*max(0,edge-1.6)+0.15*max(0,ev['att_pen_worst_frame_pct']-4)
    if clip=='run_r6_clothsim': s+=0.6*max(0,ev['collar_gap40_pct']-1.27)
    else: s+=0.3*max(0,ev['collar_gap40_pct']-3.0)
    return s
t0=time.time(); core=Core(); J,W=core.reskin(fmax=0.5)
BASES={f:make_basis(core,f) for f in ('hunched','upright')}
z=np.load(OUT+'/reports/solution_partial.npz')
totals={k:z[k] for k in z.files if not k.startswith('bw__')}
basis_weights={k[4:]:z[k] for k in z.files if k.startswith('bw__')}
meta=json.load(open(OUT+'/reports/solution_meta.json'))['meta']
def key(c): return c.replace(' ','_')
CLIPS=['run_r6_clothsim','talk_gesture_r6_clothsim','wave_r7','react_laugh_r7']
for clip in CLIPS:
    init,_,_,wf,family=PLAN[clip]; mk=key(clip)
    phases=meta[mk]['phases']; centers=meta[mk]['centers']
    deltas=[totals[mk]] if phases==1 else [totals[f'{mk}__ph{i}'] for i in range(phases)]
    def dframe(k):
        if phases==1: return deltas[0]
        if k<=centers[0]: return deltas[0]
        if k>=centers[-1]: return deltas[-1]
        for ph in range(phases-1):
            if centers[ph]<=k<=centers[ph+1]:
                f=(k-centers[ph])/(centers[ph+1]-centers[ph]); return deltas[ph]*(1-f)+deltas[ph+1]*f
    S=Solver3(core,np.mean(deltas,axis=0),J,W); cd=S.clipdata(clip); nf=len(cd.frames)
    basis=BASES[family]; K=len(basis)
    ev0=meta[mk]['eval_hybrid']; edge0=meta[mk]['edge_p95_max']
    print(f"== {clip} before pen {ev0['att_pen_pct']} worst {ev0['att_pen_worst_frame_pct']} edge {edge0} gap40 {ev0['collar_gap40_pct']} score {score(clip,ev0,edge0):.3f}",flush=True)
    def evaluate(wseq):
        sds=[];edges=[];fpen=[]
        for k in range(nf):
            delta=dframe(k)+np.tensordot(wseq[k],basis,axes=1)
            sd=cd.sd_frame(cd.frames[k],delta[core.att])[0]; sds.append(sd)
            edges.append(core.edge_stats(delta)['p95']); fpen.append(float((sd<-0.005).mean()*100))
        return core.metrics_sd(np.array(sds)),float(np.max(edges)),edges,fpen
    def edge_scale(wseq,lim=1.58):
        w=wseq.copy()
        for k in range(nf):
            nb=[w[k-1]] if k>0 else []
            if k<nf-1: nb.append(wseq[k+1])
            ref=np.mean(nb,axis=0) if nb else np.zeros(K)
            def edge_at(s):
                delta=dframe(k)+np.tensordot(ref+s*(w[k]-ref),basis,axes=1)
                return core.edge_stats(delta)['p95']
            if edge_at(1.0)<=lim: continue
            lo,hi=0.0,1.0
            for _ in range(10):
                mid=(lo+hi)/2
                if edge_at(mid)<=lim: lo=mid
                else: hi=mid
            w[k]=ref+lo*(w[k]-ref)
        return w
    def resolve(lam,mu,hi,bwp=6.0,btarget=0.006):
        wseq=np.zeros((nf,K))
        for pas in range(2):
            order=range(nf) if pas%2==0 else range(nf-1,-1,-1)
            for k in order:
                if pas==0:
                    ref=wseq[k-1] if k>0 else np.zeros(K); winit=ref
                else:
                    nb=[wseq[k-1]] if k>0 else []
                    if k<nf-1: nb.append(wseq[k+1])
                    ref=np.mean(nb,axis=0) if nb else np.zeros(K); winit=wseq[k]
                A,sd0,fi=frame_A_sd(core,clip,k,dframe(k),basis,J,W,sub=1)
                wseq[k]=solve_weights_frame(A,sd0,core.collar_mask_att,w_init=winit,w_prev=ref,
                    wp=bwp,wf=0.5,target=btarget,float_lim_collar=0.032,iters=300,
                    lo=-0.5,hi=hi,lam_t=lam,mu=mu)
        return wseq
    cands=[('current+edgescale',edge_scale(basis_weights[mk].copy())),
           ('lam2mu0.1+es',edge_scale(resolve(2.0,0.10,1.1))),
           ('lam5mu0.25hi0.9+es',edge_scale(resolve(5.0,0.25,0.9))),
           ('lam5mu0.25hi0.9 raw',resolve(5.0,0.25,0.9))]
    best=None
    for name,wseq in cands:
        ev,edge,edges,fpen=evaluate(wseq); sc=score(clip,ev,edge)
        wk=int(np.argmax(fpen)); we=int(np.argmax(edges))
        print(f"  {name}: pen {ev['att_pen_pct']} worst {ev['att_pen_worst_frame_pct']} (k{wk} fi{cd.frames[wk]['fi']}) "
              f"edge {edge:.3f} (k{we}) gap40 {ev['collar_gap40_pct']} score {sc:.3f} bwjump {np.abs(np.diff(wseq,axis=0)).max():.2f}",flush=True)
        if best is None or sc<best[0]: best=(sc,name,wseq,ev,edge,edges)
    sc,name,wseq,ev,edge,edges=best
    if sc<score(clip,ev0,edge0):
        basis_weights[mk]=wseq
        meta[mk].update({'eval_hybrid':ev,'edge_p95_max':round(edge,3),
                         'edge_p95_mean':round(float(np.mean(edges)),3),'basis9':name})
        save={**totals,**{f'bw__{k}':v for k,v in basis_weights.items()}}
        np.savez(OUT+'/reports/solution_partial.npz',**save)
        json.dump({'meta':meta},open(OUT+'/reports/solution_meta.json','w'),indent=1,default=str)
        print('  KEPT',name,flush=True)
    else:
        print('  NOT KEPT',flush=True)
    del S,cd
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
