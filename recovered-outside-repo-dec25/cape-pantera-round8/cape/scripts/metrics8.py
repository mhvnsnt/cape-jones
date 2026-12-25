"""Round8 metrics: exact round6 method (body/cape subsampled x2, frames every
2-3, per-frame morph weights interpolated) before=r7 final, after=round8.
Plus edge stats and collar float vs round6 baseline."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from glb_lib import accessor
import numpy as np
from scipy.spatial import cKDTree

CLIPS22=CLIPS+['talk_gesture_r7','run_r7']
# dedupe preserve order
CLIPS22=list(dict.fromkeys(CLIPS22))
R6_FLOAT={'idle_r6_clothsim':10.99,'walk_clean_r6_clothsim':7.91,'run_r6_clothsim':1.27,
          'talk_gesture_r6_clothsim':6.60,'walk_default_r6':2.62,'idle_default_r6':2.54}

def penetration(m,clip):
    cape,body=m.meshes[1],m.meshes[0]
    bsub=np.arange(0,len(body['pos']),2); csub=np.arange(0,len(cape['pos']),2)
    bind_y=cape['pos'][csub,1]
    node=m.rig.name2idx['CapeJones_Cape']
    wt=None; wv=None
    for ch in m.rig.clip(clip)['channels']:
        if ch['target'].get('node')==node and ch['target']['path']=='weights':
            samp=m.rig.clip(clip)['samplers'][ch['sampler']]
            wt=accessor(m.js,m.bin,samp['input']).flatten().astype(float)
            wv=accessor(m.js,m.bin,samp['output']).flatten().astype(float).reshape(-1,len(cape['targets']))
    times,data=m.clip(clip); N=len(times)-1
    step=3 if N>40 else 2
    rows=[]; collar_sd=[]; edge_p95s=[]
    # edge stats setup
    idx=cape['idx']; e=np.concatenate([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]])
    e=np.unique(np.sort(e,axis=1),axis=0)
    el0=np.linalg.norm(cape['pos'][e[:,0]]-cape['pos'][e[:,1]],axis=1)
    for fi in range(0,N,step):
        t=fi/30
        if wt is None: wvec=np.zeros(len(cape['targets']))
        elif t<=wt[0]: wvec=wv[0]
        elif t>=wt[-1]: wvec=wv[-1]
        else:
            i=np.searchsorted(wt,t)-1; f=(t-wt[i])/(wt[i+1]-wt[i]); wvec=wv[i]*(1-f)+wv[i+1]*f
        delta=sum(wi*tt for wi,tt in zip(wvec,cape['targets'])) if len(cape['targets']) else np.zeros_like(cape['pos'])
        if fi%(step*4)==0:
            l1=np.linalg.norm((cape['pos']+delta)[e[:,0]]-(cape['pos']+delta)[e[:,1]],axis=1)
            edge_p95s.append(float(np.percentile(l1/np.maximum(el0,1e-9),95)))
        world,_=m.rig.pose(data,t); JM=m.joint_matrices(world)
        bp,bn=m.skin(0,JM,subset=bsub)
        cp,cn=m.skin(1,JM,delta=delta,subset=csub)
        sd,ii,dist=signed_dist(cp,bp,bn) if False else (None,None,None)
        dist,ii=cKDTree(bp).query(cp,workers=2)
        sd=np.einsum('ij,ij->i',cp-bp[ii],bn[ii])
        row={}
        for zone,mask in [('attachment',bind_y>=1.25),('free',bind_y<1.25),('all',np.ones(len(sd),bool))]:
            s=sd[mask]
            row[zone]={'pen':float((s<-0.005).mean()),'max_depth':float(max(0,-s.min())*1000),
                       'mean_sd':float(s.mean()*1000)}
        rows.append(row); collar_sd.append(sd[bind_y>1.42])
    agg={'frames_sampled':len(rows),'edge_p95_mean':round(float(np.mean(edge_p95s)),3) if edge_p95s else None,
         'edge_p95_max':round(float(np.max(edge_p95s)),3) if edge_p95s else None}
    for zone in rows[0]:
        agg[zone]={'pen_pct':round(float(np.mean([r[zone]['pen'] for r in rows]))*100,2),
                   'pen_worst_frame_pct':round(float(np.max([r[zone]['pen'] for r in rows]))*100,2),
                   'max_depth_mm':round(float(np.max([r[zone]['max_depth'] for r in rows])),1),
                   'mean_sd_mm':round(float(np.mean([r[zone]['mean_sd'] for r in rows])),1)}
    cs=np.concatenate(collar_sd)
    agg['collar']={'pen_pct':round(float((cs<-0.005).mean()*100),2),
                   'gap40_pct':round(float((cs>0.04).mean()*100),2),
                   'mean_sd_mm':round(float(cs.mean()*1000),1)}
    return agg

if __name__=='__main__':
    t0=time.time()
    before=Fast(FINAL); after=Fast(OUT+'/cape-jones-tripo-rigged-round8.glb')
    out={}
    for clip in CLIPS22:
        b=penetration(before,clip); a=penetration(after,clip)
        out[clip]={'before_r7final':b,'after_r8':a}
        if clip in R6_FLOAT: out[clip]['collar_gap40_r6_baseline']=R6_FLOAT[clip]
        print(clip,'att pen',b['attachment']['pen_pct'],'->',a['attachment']['pen_pct'],
              '| collar gap40',b['collar']['gap40_pct'],'->',a['collar']['gap40_pct'],
              ('(r6 '+str(R6_FLOAT[clip])+')') if clip in R6_FLOAT else '',
              '| edge p95 max',a['edge_p95_max'],'t',round(time.time()-t0),flush=True)
        json.dump(out,open(OUT+'/reports/metrics.json','w'),indent=1)
    print('saved',round(time.time()-t0))
