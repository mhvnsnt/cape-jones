"""Exp3: per-frame basis weight solve test."""
import sys, os, json, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from basis import build_basis, solve_weights_frame, frame_A_sd
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('--reskin', type=float, default=0.5)
ap.add_argument('--base-scale', type=float, default=0.55)
ap.add_argument('--K', type=int, default=36)
ap.add_argument('--sigma', type=float, default=0.065)
ap.add_argument('--clips', default='idle_r6_clothsim,talk_gesture_r6_clothsim,walk_default_r7,idle_default_r7,wave_r7,run_r6_clothsim')
ap.add_argument('--wp', type=float, default=1.0)
ap.add_argument('--wf', type=float, default=0.35)
ap.add_argument('--target', type=float, default=0.002)
ap.add_argument('--float-collar', type=float, default=0.032)
args = ap.parse_args()

t0=time.time(); core=Core(); cape=core.cape
basis_parts=[]
for dn in ('hunched','upright'):
    d=np.load(f'{OUT}/reports/dirs_{dn}.npy')
    b,c,_=build_basis(core,K=args.K//2,sigma=args.sigma,dirs_override=d)
    basis_parts.append(b)
basis=np.concatenate(basis_parts,axis=0)
base = np.load(OUT+'/reports/shared_smooth30.npy')*args.base_scale
J=W=None
if args.reskin>0: J,W = core.reskin(fmax=args.reskin)
print('base edge', core.edge_stats(base), 'reskin', args.reskin, flush=True)

def solve_clip(clip, rounds=2):
    frames = core.frames(clip); nf=len(frames); K=basis.shape[0]
    wseq = np.zeros((nf,K))
    for rnd in range(rounds):
        wprev=None
        for k in range(nf):
            A,sd0,fi = frame_A_sd(core,clip,k,base,basis,J,W,w_cur=wseq[k] if rnd>0 else None,sub=2)
            wseq[k] = solve_weights_frame(A,sd0,core.collar_mask_att[::2],
                        w_init=wseq[k] if rnd>0 else (wprev if wprev is not None else np.zeros(K)),
                        w_prev=wprev, wp=args.wp, wf=args.wf, target=args.target,
                        float_lim_collar=args.float_collar)
            wprev=wseq[k]
        sd = core.sd_att(clip,base,J=J,W=W,weights_seq=wseq,basis=basis)
        print(clip,'round',rnd,core.metrics_sd(sd),'w mean/max',round(float(wseq.mean()),3),round(float(np.abs(wseq).max()),2),
              'dw max',round(float(np.abs(np.diff(wseq,axis=0)).max()) if nf>1 else 0,3),round(time.time()-t0),flush=True)
    # edge per frame
    p95s=[]
    for k in range(nf):
        d=base+np.tensordot(wseq[k],basis,axes=1)
        p95s.append(core.edge_stats(d)['p95'])
    print(clip,'edge p95 mean/max',round(float(np.mean(p95s)),3),round(float(np.max(p95s)),3),flush=True)
    return wseq, sd

out={}
for clip in args.clips.split(','):
    wseq,sd=solve_clip(clip)
    out[clip]={'metrics':core.metrics_sd(sd),'w_mean':wseq.mean(0).tolist()}
    np.save(f"{OUT}/reports/exp3_w_{clip.replace(' ','_')}.npy",wseq)
json.dump(out,open(OUT+'/reports/exp3.json','w'),indent=1)
print('DONE',round(time.time()-t0))
