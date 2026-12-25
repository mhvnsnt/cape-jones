"""Residual refine: sub=1 focal re-solve, more phases, frame upweighting,
temporally-smoothed basis weights. Keep-if-better per clip, checkpoint each.
Usage: python3 refine9.py [--dry] [clip ...]  (clip names with _ for space ok)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from solver3 import Solver3
from basis import solve_weights_frame, frame_A_sd
from plan8 import PLAN, make_basis
import numpy as np

DRY='--dry' in sys.argv
ONLY=[a.replace('_',' ') if a not in PLAN else a for a in sys.argv[1:] if not a.startswith('--')]
# allow exact keys too
ONLY=[a if a in PLAN else a.replace(' ','_') if a.replace(' ','_') in PLAN else a for a in ONLY]

# clip: phases, alpha, wp, wf, float_lim, target, focal_k, basis(wp,lam_t,mu,hi,target_mm)
CFG={
 'walk_clean_r6_clothsim': dict(phases=6, alpha=2.2, wp=5.0, wf=0.15, float_lim=32, target=8, focal=18,
                                bwp=6.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=6),
 'campy walk':             dict(phases=6, alpha=2.2, wp=5.0, wf=0.15, float_lim=32, target=8, focal=18,
                                bwp=6.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=6),
 'campy walk_r7':          dict(phases=6, alpha=2.2, wp=5.0, wf=0.15, float_lim=32, target=8, focal=18,
                                bwp=6.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=6),
 'run_r6_clothsim':        dict(phases=6, alpha=7.0, wp=5.0, wf=1.2, float_lim=26, target=8, focal=18,
                                bwp=6.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=6),
 'talk_gesture_r6_clothsim':dict(phases=8, alpha=13.0, wp=4.0, wf=0.2, float_lim=32, target=8, focal=20,
                                bwp=6.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=6),
 'wave_r7':                dict(phases=16, alpha=35.0, wp=4.0, wf=0.3, float_lim=32, target=8, focal=20,
                                bwp=5.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=6),
 'stance_heroic_hands_on_hips_r7':dict(phases=4, alpha=2.6, wp=5.0, wf=0.2, float_lim=32, target=8, focal=18,
                                bwp=6.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=6),
 'walk_default_r7':        dict(phases=3, alpha=4.5, wp=4.0, wf=0.2, float_lim=32, target=7, focal=14,
                                bwp=5.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=5),
 'stance_jojo_leanback_armsfolded_r7':dict(phases=4, alpha=5.0, wp=4.0, wf=0.2, float_lim=32, target=7, focal=14,
                                bwp=5.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=5),
 'react_laugh_r7':         dict(phases=8, alpha=15.0, wp=4.0, wf=0.5, float_lim=28, target=7, focal=14,
                                bwp=5.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=5),
 'idle_default_r7':        dict(phases=4, alpha=3.5, wp=4.0, wf=0.2, float_lim=32, target=7, focal=14,
                                bwp=5.0, blam=5.0, bmu=0.25, bhi=0.9, btarget=5),
}
def score(clip,ev,edge):
    s=ev['att_pen_pct']+25*max(0,edge-1.58)+0.15*max(0,ev['att_pen_worst_frame_pct']-4)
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
p_att=core.pos[core.att]
zone=((p_att[:,1]>1.35)&(np.abs(p_att[:,0])>0.07)&(np.abs(p_att[:,0])<0.28)&(p_att[:,2]>-0.03)&(p_att[:,2]<0.13)).astype(float)

for clip,cfg in CFG.items():
    if ONLY and clip not in ONLY: continue
    init_clip,old_phases0,alpha0,wf0,family=PLAN[clip]; mk=key(clip)
    ev0=meta[mk]['eval_hybrid']; edge0=meta[mk]['edge_p95_max']
    old_phases=meta[mk]['phases']; old_centers=meta[mk]['centers']
    old_deltas=[totals[mk]] if old_phases==1 else [totals[f'{mk}__ph{i}'] for i in range(old_phases)]
    def init_delta(k,old_deltas=old_deltas,old_phases=old_phases,old_centers=old_centers):
        if old_phases==1: return old_deltas[0]
        if k<=old_centers[0]: return old_deltas[0]
        if k>=old_centers[-1]: return old_deltas[-1]
        for ph in range(old_phases-1):
            if old_centers[ph]<=k<=old_centers[ph+1]:
                f=(k-old_centers[ph])/(old_centers[ph+1]-old_centers[ph])
                return old_deltas[ph]*(1-f)+old_deltas[ph+1]*f
    base_delta=np.mean(old_deltas,axis=0)  # r7 shipped swept; anchor/non-solve from current totals
    S=Solver3(core,base_delta.copy(),J,W); cd=S.clipdata(clip); nf=len(cd.frames)
    new_phases=cfg['phases']; centers=[]; phase_deltas=[]
    print(f"== {clip} nf={nf} phases {old_phases}->{new_phases} cfg={cfg} t={round(time.time()-t0)}",flush=True)
    print('  before pen',ev0['att_pen_pct'],'worst',ev0['att_pen_worst_frame_pct'],'edge',edge0,
          'gap40',ev0['collar_gap40_pct'],'score',round(score(clip,ev0,edge0),3),flush=True)
    for ph in range(new_phases):
        lo=int(ph*nf/new_phases); hi=int((ph+1)*nf/new_phases)
        idxs=list(range(max(0,lo-1),min(nf,hi+1))); centers.append((lo+hi-1)/2)
        cur=init_delta(int(round(centers[-1])))
        sds=np.array([cd.sd_frame(cd.frames[k],cur[core.att])[0] for k in idxs])
        penfreq=(sds<-0.005).mean(0)
        depth=np.clip(-sds,0,0.05).mean(0)*1000  # mm mean depth-ish
        wp_vert=np.minimum(1.0+cfg['focal']*penfreq+0.15*depth+2.0*zone*penfreq,8.0)
        # upweight worst frames by duplication
        fpen=(sds<-0.005).mean(1); idx_w=list(idxs)
        for j,k in enumerate(idxs):
            if fpen[j]>0.035: idx_w += [k,k]
            elif fpen[j]>0.025: idx_w += [k]
        x=S.solve(clip,frame_idx=idx_w,x_init=(cur[S.solve_idx]*1000).reshape(-1),
                  alpha=cfg['alpha'],wp=cfg['wp'],wf=cfg['wf'],rounds=3,maxiter=100,
                  target_mm=cfg['target'],float_lim_mm=cfg['float_lim'],prox=0.003,step_cap=16,
                  beta=0.0003,label=f'{clip} r9 ph{ph}/{new_phases}',wp_vert=wp_vert,sub=1)
        phase_deltas.append(S.full_delta(x))
    def dframe_at(k):
        if new_phases==1: return phase_deltas[0]
        if k<=centers[0]: return phase_deltas[0]
        if k>=centers[-1]: return phase_deltas[-1]
        for ph in range(new_phases-1):
            if centers[ph]<=k<=centers[ph+1]:
                f=(k-centers[ph])/(centers[ph+1]-centers[ph])
                return phase_deltas[ph]*(1-f)+phase_deltas[ph+1]*f
    # basis weights: 3 passes (fwd, bwd, fwd) with neighbor reference for temporal smoothing
    basis=BASES[family]; K=len(basis)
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
            A,sd0,fi=frame_A_sd(core,clip,k,dframe_at(k),basis,J,W,sub=1)
            wseq[k]=solve_weights_frame(A,sd0,core.collar_mask_att,w_init=winit,w_prev=ref,
                              wp=cfg['bwp'],wf=0.5,target=cfg['btarget']/1000,float_lim_collar=0.032,
                              iters=300,lo=-0.5,hi=cfg['bhi'],lam_t=cfg['blam'],mu=cfg['bmu'])
    sds=[]; edges=[]
    for k in range(nf):
        delta=dframe_at(k)+np.tensordot(wseq[k],basis,axes=1)
        sds.append(cd.sd_frame(cd.frames[k],delta[core.att])[0])
        edges.append(core.edge_stats(delta)['p95'])
    ev=core.metrics_sd(np.array(sds)); edge_max=float(np.max(edges))
    print('REFINE9',clip,'pen',ev0['att_pen_pct'],'->',ev['att_pen_pct'],'worst',ev0['att_pen_worst_frame_pct'],'->',ev['att_pen_worst_frame_pct'],
          'edge',edge0,'->',round(edge_max,3),'gap40',ev0['collar_gap40_pct'],'->',ev['collar_gap40_pct'],
          'collarpen',ev0['collar_pen_pct'],'->',ev['collar_pen_pct'],
          'score',round(score(clip,ev0,edge0),3),'->',round(score(clip,ev,edge_max),3),
          'bwjump',round(float(np.abs(np.diff(wseq,axis=0)).max()),2) if nf>1 else 0,
          't',round(time.time()-t0),flush=True)
    if not DRY and score(clip,ev,edge_max)<score(clip,ev0,edge0):
        totals.pop(mk,None)
        for ph in range(old_phases): totals.pop(f'{mk}__ph{ph}',None)
        if new_phases==1: totals[mk]=phase_deltas[0]
        else:
            for ph in range(new_phases): totals[f'{mk}__ph{ph}']=phase_deltas[ph]
        basis_weights[mk]=wseq
        meta[mk].update({'phases':new_phases,'centers':centers,'eval_hybrid':ev,
                         'edge_p95_max':round(edge_max,3),'edge_p95_mean':round(float(np.mean(edges)),3),
                         'refine9':cfg})
        save={**totals,**{f'bw__{k}':v for k,v in basis_weights.items()}}
        np.savez(OUT+'/reports/solution_partial.npz',**save)
        json.dump({'meta':meta},open(OUT+'/reports/solution_meta.json','w'),indent=1,default=str)
        print('  KEPT',clip,flush=True)
    else:
        print('  NOT KEPT',clip,'(dry)' if DRY else '',flush=True)
    del S,cd
if not DRY:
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
    print('shared edge',core.edge_stats(shared))
print('DONE',round(time.time()-t0))
