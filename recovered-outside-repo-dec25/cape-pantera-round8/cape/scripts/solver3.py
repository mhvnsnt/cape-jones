"""Solver3: linearized signed-distance + edge-gradient energy, L-BFGS-B.
Variables = total morph delta (mm) at solve verts (bind y>=1.15).
Outer rounds re-linearize sd (nearest body point/normal) at current delta."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core8 import *
from solver2 import ClipData
import numpy as np
from scipy.optimize import minimize
from scipy import sparse as sp

class Solver3:
    def __init__(self, core, base, J=None, W=None, y_solve=0.95):
        self.core=core; self.base=base; self.J=J; self.W=W
        self.att=core.att
        self.solve_idx=np.where(core.pos[:,1]>=y_solve)[0]
        self.sidx={v:i for i,v in enumerate(self.solve_idx)}
        self.att_in_solve=np.array([self.sidx[v] for v in self.att])
        p=core.pos
        neck_d=np.linalg.norm(p[:,[0,2]]-np.array([0.0,-0.007]),axis=1)
        pin=np.clip((neck_d-0.025)/0.045,0,1)
        pin=np.where(p[:,1]>1.40,pin,1.0)
        pin*=np.clip((p[:,1]-0.90)/0.35,0,1)
        self.pin=pin
        self.collar_att=p[self.att,1]>1.42
        # edges with both ends in solve set, plus boundary edges to fixed verts
        e=core.edges
        in_s=np.zeros(len(p),bool); in_s[self.solve_idx]=True
        m=in_s[e[:,0]]|in_s[e[:,1]]
        self.e=e[m]; self.el=core.el0[m]
        self.e_w=1.0/((self.el*1000)**2+25.0)
        evec=(p[self.e[:,0]]-p[self.e[:,1]])
        self.e_hat=evec/np.maximum(np.linalg.norm(evec,axis=1,keepdims=True),1e-9)
        self.el_mm=np.maximum(self.el*1000,10.0)
        self._cd={}
    def clipdata(self,clip):
        if clip not in self._cd: self._cd[clip]=ClipData(self.core,clip,self.J,self.W)
        return self._cd[clip]
    def full_delta(self,x_mm):
        d=self.base.copy(); d[self.solve_idx]=x_mm.reshape(-1,3)/1000.0
        return d
    def evaluate(self,clip,x_mm,frame_idx=None):
        cd=self.clipdata(clip); d=self.full_delta(x_mm)
        idxs=frame_idx if frame_idx is not None else range(len(cd.frames))
        sds=[cd.sd_frame(cd.frames[k],d[self.att])[0] for k in idxs]
        return self.core.metrics_sd(np.array(sds))
    def linearize(self,clip,x_mm,frame_idx):
        """returns sd0 (F,att) mm at x, G (F,att,3) d sd_mm / d delta_mm"""
        cd=self.clipdata(clip); d=self.full_delta(x_mm)
        sd0=[]; G=[]
        for k in frame_idx:
            fr=cd.frames[k]
            sd,n,cp=cd.sd_frame(fr,d[self.att])
            g=np.einsum('nji,nj->ni',fr['M'],n)  # M^T n
            sd0.append(sd*1000); G.append(g)
        return np.array(sd0),np.array(G)
    def solve(self,clip,frame_idx=None,x_init=None,alpha=60.0,wp=1.0,wf=0.25,
              target_mm=2.0,float_lim_mm=32.0,beta=0.002,rounds=5,maxiter=250,label='',prox=0.002,step_cap=40.0,sub=2,wp_vert=None):
        cd=self.clipdata(clip)
        idxs=list(frame_idx) if frame_idx is not None else list(range(len(cd.frames)))
        if x_init is None: x=(self.base[self.solve_idx]*1000).reshape(-1).copy()
        else: x=x_init.copy()
        x_base=(self.base[self.solve_idx]*1000).reshape(-1)
        pin_s=self.pin[self.solve_idx]
        anchor_w=beta+0.5*(1-pin_s)**2   # per vert
        # edge structures in solve-index space; fixed endpoint delta = base
        e=self.e; base_mm=self.base*1000
        ea=np.array([self.sidx.get(v,-1) for v in e[:,0]])
        eb=np.array([self.sidx.get(v,-1) for v in e[:,1]])
        fixed_a=base_mm[e[:,0]]; fixed_b=base_mm[e[:,1]]
        collar=self.collar_att
        # sparse incidence for edge gradient (r9 speed): dd = D@X + const
        N=len(self.solve_idx); E=len(e)
        rows=[];cols=[];vals=[]; const=np.zeros((E,3))
        ma=ea>=0; mb=eb>=0
        rows+=list(np.where(ma)[0]); cols+=list(ea[ma]); vals+=[1.0]*int(ma.sum())
        rows+=list(np.where(mb)[0]); cols+=list(eb[mb]); vals+=[-1.0]*int(mb.sum())
        const[~ma]+=fixed_a[~ma]; const[~mb]-=fixed_b[~mb]
        D=sp.csr_matrix((vals,(rows,cols)),shape=(E,N)); DT=D.T.tocsr()
        best_x=x.copy(); best_score=None
        for rnd in range(rounds):
            sd0,G=self.linearize(clip,x,idxs)
            sd0=sd0[:,::sub]; G=G[:,::sub]
            att_sub=self.att_in_solve[::sub]; collar_sub=collar[::sub]
            wpv=np.ones(len(att_sub)) if wp_vert is None else wp_vert[::sub]
            x_att0=x.reshape(-1,3)[att_sub]
            x_round=x.copy()
            # sd_lin = sd0 + sum_c G*(x_att - x_att0)
            def loss_grad(xv):
                X=xv.reshape(-1,3)
                dx=X[att_sub]-x_att0
                sd=sd0+np.einsum('fac,ac->fa',G,dx)     # F,att mm
                pen=np.minimum(sd-target_mm,0.0)
                flo=np.maximum(sd-float_lim_mm,0.0)
                wv_f=np.where(collar_sub,1.0,0.2)
                F,A=sd.shape
                loss=wp*np.mean(wpv[None,:]*pen**2)+wf*np.mean((flo**2)*wv_f[None,:])
                # d loss/d sd
                dsd=(wp*2*wpv[None,:]*pen+wf*2*flo*wv_f[None,:])/(F*A)
                grad=np.zeros_like(X)
                np.add.at(grad,att_sub,np.einsum('fa,fac->ac',dsd,G))
                dd=D@X+const
                ew=self.e_w
                loss+=alpha*np.mean(ew*np.sum(dd**2,axis=1))
                gdd=alpha*(2*ew/len(dd))[:,None]*dd
                grad+=DT@gdd
                # anchor
                diff=X-x_base.reshape(-1,3)
                loss+=np.mean(anchor_w[:,None]*diff**2)
                grad+=2*anchor_w[:,None]*diff/len(X)
                pdiff=X-x_round.reshape(-1,3)
                loss+=prox*np.mean(pdiff**2)
                grad+=2*prox*pdiff/len(X)
                return loss,grad.reshape(-1)
            res=minimize(loss_grad,x,jac=True,method='L-BFGS-B',
                         bounds=[(float(max(-260,v-step_cap)),float(min(260,v+step_cap))) for v in x_round],
                         options={'maxiter':maxiter,'ftol':1e-9,'gtol':1e-7})
            x=res.x
            ev=self.evaluate(clip,x,idxs)
            d=self.full_delta(x); ep95=self.core.edge_stats(d)["p95"]
            print(f'  {label or clip} round{rnd} loss {res.fun:.2f} nit {res.nit} pen {ev["att_pen_pct"]} '
                  f'worst {ev["att_pen_worst_frame_pct"]} collarpen {ev["collar_pen_pct"]} gap40 {ev["collar_gap40_pct"]} '
                  f'edgep95 {ep95}',flush=True)
            # r9: keep best round (pen + edge excess + float excess), rounds oscillate
            sc=ev["att_pen_pct"]+8*max(0,ep95-1.6)+0.3*max(0,ev["collar_gap40_pct"]-3.0)
            if best_score is None or sc<best_score:
                best_score=sc; best_x=x.copy()
        return best_x
