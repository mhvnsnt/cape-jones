"""Round8 full solve v2: reskin0.5 + solver3 per-clip/phase total delta
+ per-frame hybrid basis weights. Checkpoint after each clip."""
import sys, os, json, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from solver3 import Solver3
from basis import solve_weights_frame, frame_A_sd
import numpy as np

ap=argparse.ArgumentParser()
ap.add_argument('--only',default='')
ap.add_argument('--rounds',type=int,default=10)
args=ap.parse_args()
t0=time.time(); core=Core(); cape=core.cape
J,W=core.reskin(fmax=0.5)

# clip: init_clip, phases, alpha, wf, basis_family
PLAN={
 'idle_r6_clothsim':('idle_r6_clothsim',1,3.0,0.15,'hunched'),
 'walk_clean_r6_clothsim':('walk_clean_r6_clothsim',1,3.5,0.3,'hunched'),
 'run_r6_clothsim':('run_r6_clothsim',1,3.5,0.6,'hunched'),
 'talk_gesture_r6_clothsim':('talk_gesture_r6_clothsim',4,6.0,0.3,'hunched'),
 'walk_default_r6':('walk_default_r6',1,3.5,0.15,'hunched'),
 'idle_default_r6':('idle_default_r6',1,3.5,0.15,'hunched'),
 'campy walk':('campy walk',1,3.5,0.15,'hunched'),
 'walk_default_r7':('walk_default_r6',1,3.0,0.15,'upright'),
 'campy walk_r7':('campy walk',1,3.0,0.15,'upright'),
 'idle_default_r7':('idle_default_r6',1,3.0,0.15,'upright'),
 'wave_r7':('talk_gesture_r6_clothsim',4,6.0,0.3,'hunched'),
 'react_laugh_r7':('talk_gesture_r6_clothsim',4,6.0,0.3,'hunched'),
 'stance_jojo_leanback_armsfolded_r7':('idle_r6_clothsim',1,4.0,0.2,'upright'),
 'stance_hunchforward_armsfolded_r7':('idle_r6_clothsim',1,4.0,0.2,'hunched'),
 'stance_hand_on_hip_r7':('idle_r6_clothsim',1,4.0,0.2,'upright'),
 'stance_heroic_hands_on_hips_r7':('idle_r6_clothsim',1,4.0,0.2,'upright'),
 'stance_jojo_point_r7':('idle_r6_clothsim',1,4.0,0.2,'upright'),
}

def make_basis(family):
    dirs=np.load(f'{OUT}/reports/dirs_{family}.npy')
    centers=[]
    for xx in (-0.29,-0.20,0.20,0.29):
        for y in (1.30,1.40,1.49): centers.append([xx,y,0.07])
    for xx in (-0.12,0.0,0.12):
        centers.append([xx,1.46,0.10]); centers.append([xx,1.36,0.12])
    centers=np.array(centers); sigma=0.075; amp=0.05
    taper=np.clip((core.pos[:,1]-0.90)/0.35,0,1); taper=taper*taper*(3-2*taper)
    return np.array([(np.exp(-(np.linalg.norm(core.pos-c,axis=1)/sigma)**2)*taper*amp)[:,None]*dirs
                     for c in centers])
BASES={f:make_basis(f) for f in ('hunched','upright')}

def solve_one(S,clip,idxs,x0,alpha,wf,label):
    x=S.solve(clip,frame_idx=idxs,x_init=x0,alpha=alpha,wp=2.0,wf=wf,rounds=args.rounds,
              target_mm=4.0,prox=0.003,step_cap=20,beta=0.002,label=label)
    d=S.full_delta(x); ev=S.evaluate(clip,x,idxs); edge=core.edge_stats(d)['p95']
    print('  ->',label,ev,'edgep95',edge,flush=True)
    # adaptive retry once
    if edge>1.68 and alpha<10:
        print('  retry alpha',alpha*1.7,'for edge',flush=True)
        x2=S.solve(clip,frame_idx=idxs,x_init=x0,alpha=alpha*1.7,wp=2.0,wf=wf,rounds=args.rounds,
                   target_mm=4.0,prox=0.003,step_cap=20,beta=0.002,label=label+' retryA')
        d2=S.full_delta(x2); ev2=S.evaluate(clip,x2,idxs); edge2=core.edge_stats(d2)['p95']
        print('  -> retry',ev2,'edgep95',edge2,flush=True)
        if edge2<edge and ev2['att_pen_pct']<ev['att_pen_pct']+1.0:
            x,d,ev,edge=x2,d2,ev2,edge2
    elif ev['att_pen_pct']>2.8 and edge<1.5:
        print('  retry alpha',alpha*0.55,'for pen',flush=True)
        x2=S.solve(clip,frame_idx=idxs,x_init=x0,alpha=alpha*0.55,wp=2.0,wf=wf,rounds=args.rounds,
                   target_mm=4.0,prox=0.003,step_cap=20,beta=0.002,label=label+' retryP')
        d2=S.full_delta(x2); ev2=S.evaluate(clip,x2,idxs); edge2=core.edge_stats(d2)['p95']
        print('  -> retry',ev2,'edgep95',edge2,flush=True)
        if ev2['att_pen_pct']<ev['att_pen_pct']:
            x,d,ev,edge=x2,d2,ev2,edge2
    return x,d,ev,edge

totals={}; basis_weights={}; meta={}
only=args.only.split(',') if args.only else None
# resume from checkpoint if exists and not only
ckpt=OUT+'/reports/solution_partial.npz'
if os.path.exists(ckpt) and not only:
    z=np.load(ckpt)
    for k in z.files:
        if k.startswith('bw__'): basis_weights[k[4:].replace('_',' ',1) if False else k[4:]]=z[k]
        else: totals[k]=z[k]
    print('resumed totals',list(totals.keys()),'bw',list(basis_weights.keys()),flush=True)
    if os.path.exists(OUT+'/reports/solution_meta.json'):
        meta=json.load(open(OUT+'/reports/solution_meta.json')).get('meta',{})

def key(clip): return clip.replace(' ','_')
for clip,(init_clip,phases,alpha,wf,family) in PLAN.items():
    if only and clip not in only: continue
    if key(clip) in meta and not only:
        print('skip done',clip,flush=True); continue
    ship,_=core.shipped_delta(init_clip)
    S=Solver3(core,ship.copy(),J,W)
    x0=(ship[S.solve_idx]*1000).reshape(-1)
    cd=S.clipdata(clip); nf=len(cd.frames)
    print(f'== {clip} frames {nf} init {init_clip} alpha {alpha} wf {wf} basis {family} t={round(time.time()-t0)}',flush=True)
    print(' init eval',S.evaluate(clip,x0),flush=True)
    phase_deltas=[]; centers=[]
    if phases==1:
        x,d,ev,edge=solve_one(S,clip,list(range(nf)),x0,alpha,wf,clip)
        totals[key(clip)]=d; phase_deltas=[d]; centers=[0]
    else:
        for ph in range(phases):
            lo=int(ph*nf/phases); hi=int((ph+1)*nf/phases)
            idxs=list(range(max(0,lo-1),min(nf,hi+1)))
            centers.append((lo+hi-1)/2)
            x,d,ev,edge=solve_one(S,clip,idxs,x0,alpha,wf,f'{clip} ph{ph}')
            totals[f'{key(clip)}__ph{ph}']=d; phase_deltas.append(d)
    # hybrid basis weights per cached frame on interpolated phase delta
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
                              wp=4.0,wf=0.35,target=0.003,float_lim_collar=0.032,
                              iters=250,lo=-0.5,hi=1.0,lam_t=0.05)
        wseq.append(w); wprev=w
    wseq=np.array(wseq); basis_weights[key(clip)]=wseq
    # true eval with phase interp + basis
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
    ev=core.metrics_sd(np.array(sds))
    meta[key(clip)]={'clip':clip,'init':init_clip,'phases':phases,'centers':centers,
                     'frame_fi':[int(cd.frames[k]['fi']) for k in range(nf)],
                     'basis_family':family,'eval_hybrid':ev,
                     'edge_p95_mean':round(float(np.mean(edges)),3),
                     'edge_p95_max':round(float(np.max(edges)),3)}
    print('DONE',clip,ev,'edge mean/max',meta[key(clip)]['edge_p95_mean'],meta[key(clip)]['edge_p95_max'],
          't=',round(time.time()-t0),flush=True)
    save={**totals,**{f'bw__{k}':v for k,v in basis_weights.items()}}
    np.savez(OUT+'/reports/solution_partial.npz',**save)
    json.dump({'meta':meta},open(OUT+'/reports/solution_meta.json','w'),indent=1,default=str)

# shared = mean of clip totals (phase mean per clip)
main=[]
for clip,(init_clip,phases,alpha,wf,family) in PLAN.items():
    if phases==1:
        if key(clip) in totals: main.append(totals[key(clip)])
    else:
        if f'{key(clip)}__ph0' in totals:
            main.append(np.mean([totals[f'{key(clip)}__ph{ph}'] for ph in range(phases)],axis=0))
shared=np.mean(main,axis=0)
print('shared from',len(main),'clips edge',core.edge_stats(shared),flush=True)
out={'shared':shared,'basis_hunched':BASES['hunched'],'basis_upright':BASES['upright']}
for k,v in totals.items(): out['corr__'+k]=v-shared
for k,v in basis_weights.items(): out['bw__'+k]=v
np.savez(OUT+'/reports/solution.npz',**out)
json.dump({'meta':meta,'shared_edge':core.edge_stats(shared)},
          open(OUT+'/reports/solution_meta.json','w'),indent=1,default=str)
print('ALL DONE',round(time.time()-t0))
