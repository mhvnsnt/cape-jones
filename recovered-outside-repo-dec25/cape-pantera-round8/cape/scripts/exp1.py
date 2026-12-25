import sys,os,json,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core8 import *
import numpy as np
t0=time.time(); core=Core(); print('loaded',round(time.time()-t0),flush=True)
cape=core.cape
r6m=Fast(R6); r6delta=r6m.meshes[1]['targets'][0]
shared=cape['targets'][0]
# pin: don't smooth free cape much / neck
pin=np.clip((core.pos[:,1]-1.10)/0.15,0,1)
variants={}
variants['zero']=np.zeros_like(core.pos)
variants['r6']=r6delta
variants['r7shared']=shared
for it in (10,30,80):
    variants[f'r7shared_smooth{it}']=core.smooth(shared,iters=it,pin=pin)
    variants[f'r6_smooth{it}']=core.smooth(r6delta,iters=it,pin=pin)
for n,d in variants.items():
    print(n,'edge',core.edge_stats(d),'attmag mm',round(np.linalg.norm(d[core.att],axis=1).mean()*1000,1),flush=True)
np.savez(OUT+'/reports/exp1_variants.npz',**variants)
# subset clips for exp
EXP=['idle_r6_clothsim','walk_clean_r6_clothsim','run_r6_clothsim','talk_gesture_r6_clothsim','walk_default_r6','walk_default_r7','idle_default_r7','talk_gesture_r7','wave_r7']
res={}
# shipped baseline
for clip in EXP:
    d,w=core.shipped_delta(clip)
    sd=core.sd_att(clip,d); res.setdefault(clip,{})['shipped']=core.metrics_sd(sd)
    print(clip,'shipped w',w.round(2),res[clip]['shipped'],round(time.time()-t0),flush=True)
for name in ['zero','r6','r7shared','r7shared_smooth30','r6_smooth30']:
    for clip in EXP:
        sd=core.sd_att(clip,variants[name]); res[clip][name]=core.metrics_sd(sd)
    print(name,{c:(res[c][name]['att_pen_pct'],res[c][name]['collar_gap40_pct']) for c in EXP},round(time.time()-t0),flush=True)
# reskin variants
for fmax in (0.5,0.8,1.0):
    J,W=core.reskin(fmax=fmax)
    for name in ['r6','r7shared','r7shared_smooth30','zero']:
        for clip in EXP:
            sd=core.sd_att(clip,variants[name],J=J,W=W); res[clip][f'reskin{fmax}_{name}']=core.metrics_sd(sd)
        print(f'reskin{fmax}_{name}',{c:(res[c][f'reskin{fmax}_{name}']['att_pen_pct'],res[c][f'reskin{fmax}_{name}']['collar_gap40_pct']) for c in EXP},round(time.time()-t0),flush=True)
json.dump(res,open(OUT+'/reports/exp1.json','w'),indent=1)
print('DONE',round(time.time()-t0))
