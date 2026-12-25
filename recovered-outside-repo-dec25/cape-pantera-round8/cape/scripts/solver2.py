"""Round8 solver2: smoothing + edge-gradient-constrained corrective re-solve.
Per-clip / per-phase correctives on top of a smooth shared base.
Precomputed per-frame skinning M/t/invM on attachment verts for fast passes."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
import numpy as np
from scipy.spatial import cKDTree

class ClipData:
    def __init__(self, core, clip, J=None, W=None, step=None):
        self.clip = clip; self.core = core
        self.frames = []
        att = core.att
        for fi, JM, bp, bn in core.frames(clip, step):
            M = core.skin_M(JM, att, J, W)
            # translation: skin of origin offset: t = sum W*JM[:, :3,3]
            d = core.cape
            JJ = d['J'][att] if J is None else J[att]
            WW = d['W'][att] if W is None else W[att]
            t = np.zeros((len(att),3))
            for c in range(4):
                t += WW[:,c,None]*JM[JJ[:,c],:3,3]
            invM = None
            self.frames.append({'fi':fi,'M':M.astype(np.float32),'t':t.astype(np.float32),
                                'invM':invM,'bp':bp,'bn':bn,
                                'tree':cKDTree(bp),'bp2':bp,'bn2':bn})
    def sd_frame(self, fr, delta_att):
        cp = np.einsum('nij,nj->ni', fr['M'], self.core.pos[self.core.att]+delta_att) + fr['t']
        dist, ii = fr['tree'].query(cp, workers=2)
        n = fr['bn2'][ii]
        sd = np.einsum('ij,ij->i', cp-fr['bp2'][ii], n)
        return sd, n, cp

class Solver:
    def __init__(self, core, base, J=None, W=None):
        self.core=core; self.base=base; self.J=J; self.W=W
        self.att=core.att
        p=core.pos
        # pin: 0 at neck ring top-center, taper below y1.12
        neck_d=np.linalg.norm(p[:,[0,2]]-np.array([0.0,-0.007]),axis=1)
        pin=np.clip((neck_d-0.025)/0.045,0,1)
        pin=np.where(p[:,1]>1.40,pin,1.0)
        pin*=np.clip((p[:,1]-1.10)/0.14,0,1)
        self.pin=pin
        self.collar_att = p[self.att,1]>1.42
        # edges for gradient projection (att-involved)
        e=core.edges; attset=np.zeros(len(p),bool); attset[self.att]=True
        m=attset[e[:,0]]|attset[e[:,1]]
        self.e=e[m]; self.el=core.el0[m]
        self._clipdata={}
    def clipdata(self,clip):
        if clip not in self._clipdata:
            self._clipdata[clip]=ClipData(self.core,clip,self.J,self.W)
        return self._clipdata[clip]
    def smooth_step(self, step, iters=25, lam=0.5):
        d=step.copy()
        for _ in range(iters):
            d=d+lam*(self.core.L@d-d)*self.pin[:,None]
        return d*self.pin[:,None]
    def project_edge(self, corr, gamma=0.55, slack=0.0015, iters=10):
        """Constrain |delta_i-delta_j| <= gamma*len+slack on att edges by adjusting corr."""
        core=self.core
        for _ in range(iters):
            total=self.base+corr
            dd=total[self.e[:,0]]-total[self.e[:,1]]
            dn=np.linalg.norm(dd,axis=1)
            lim=gamma*self.el+slack
            viol=dn>lim
            if not viol.any(): break
            # move each endpoint half the excess toward the other (only if pin>0)
            excess=(dn[viol]-lim[viol])/np.maximum(dn[viol],1e-9)
            move=dd[viol]*(0.5*excess)[:,None]
            adj=np.zeros_like(corr)
            np.add.at(adj,self.e[viol,0],-move*self.pin[self.e[viol,0],None])
            np.add.at(adj,self.e[viol,1], move*self.pin[self.e[viol,1],None])
            corr=corr+0.25*adj
            cm=np.linalg.norm(corr,axis=1,keepdims=True)
            corr=corr*np.minimum(1.0,0.10/np.maximum(cm,1e-9))
        return corr
    def evaluate(self, clip, corr, frame_idx=None):
        cd=self.clipdata(clip)
        idxs=frame_idx if frame_idx is not None else range(len(cd.frames))
        sds=[]
        for k in idxs:
            sd,_,_=cd.sd_frame(cd.frames[k],(self.base+corr)[self.att])
            sds.append(sd)
        return self.core.metrics_sd(np.array(sds))
    def solve_corr(self, clip, frame_idx=None, corr_init=None, passes=24,
                   target=0.002, float_lim=0.030, float_goal=0.020,
                   cap_out=0.010, cap_in=0.007, gain=1.0, smooth_iters=25,
                   gamma=0.55, label='', pen_goal=1.0, float_goal_pct=None):
        core=self.core; cd=self.clipdata(clip)
        idxs=list(frame_idx) if frame_idx is not None else list(range(len(cd.frames)))
        corr=np.zeros_like(self.base) if corr_init is None else corr_init.copy()
        hist=[]
        for p in range(1,passes+1):
            worst_sd=np.full(len(self.att),9e9)
            worst_push=np.zeros((len(self.att),3))
            for k in idxs:
                fr=cd.frames[k]
                sd,n,cp=cd.sd_frame(fr,(self.base+corr)[self.att])
                upd=sd<worst_sd
                if not upd.any(): continue
                push_w=np.zeros((len(self.att),3))
                need_out=upd&(sd<target)
                push_w[need_out]=n[need_out]*np.clip(target-sd[need_out],0,cap_out)[:,None]
                need_in=upd&self.collar_att&(sd>float_lim)
                push_w[need_in]=-n[need_in]*np.clip(sd[need_in]-float_goal,0,cap_in)[:,None]
                act=need_out|need_in
                if act.any():
                    invM=fr['invM'] if fr['invM'] is not None else np.linalg.inv(fr['M'].astype(float))
                    sol=np.einsum('nij,nj->ni',invM[act],push_w[act])
                    sn=np.linalg.norm(sol,axis=1,keepdims=True)
                    sol=sol*np.minimum(1.0,(cap_out*1.6)/np.maximum(sn,1e-9))
                    worst_push[act]=sol
                worst_push[upd&~act]=0.0
                worst_sd[upd]=sd[upd]
            step=np.zeros_like(corr)
            step[self.att]=worst_push*self.pin[self.att,None]
            step=self.smooth_step(step,iters=smooth_iters)
            corr=corr+gain*step
            cm=np.linalg.norm(corr,axis=1,keepdims=True)
            corr=corr*np.minimum(1.0,0.10/np.maximum(cm,1e-9))
            corr=self.project_edge(corr,gamma=gamma)
            if p%4==0 or p==passes:
                ev=self.evaluate(clip,corr,idxs)
                hist.append({'pass':p,**ev})
                print(f'  {label or clip} pass{p} pen {ev["att_pen_pct"]} worst {ev["att_pen_worst_frame_pct"]} '
                      f'collarpen {ev["collar_pen_pct"]} gap40 {ev["collar_gap40_pct"]} maxdepth {ev["max_depth_mm"]}',
                      flush=True)
                if ev['att_pen_pct']<pen_goal and (float_goal_pct is None or ev['collar_gap40_pct']<=float_goal_pct):
                    break
        return corr,hist
