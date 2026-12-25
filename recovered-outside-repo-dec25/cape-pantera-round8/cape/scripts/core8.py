"""Round8 cape core: cached frames, skinning variants, metrics."""
import sys, os, json, hashlib
os.environ.setdefault('OMP_NUM_THREADS','2'); os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))  # local rebuild, round7 swept
from fast import Fast
from glb_lib import accessor
from scipy.spatial import cKDTree
from scipy import sparse as sp

FINAL='/home/hatch/workspace/cape-pantera-round8/cape/cape-jones-tripo-rigged-round8.glb'  # r7 source swept; bind/body identical, cape already reskin0.5 (cache used), shipped_delta NOT valid
R6='/home/hatch/workspace/cape-pantera-round6/cape-tripo/cape-jones-tripo-rigged-round6-final.glb'
OUT='/home/hatch/workspace/cape-pantera-round8/cape'
CLIPS=['idle_r6_clothsim','walk_clean_r6_clothsim','run_r6_clothsim','talk_gesture_r6_clothsim',
 'walk_default_r6','idle_default_r6','walk_default_r7','campy walk_r7','idle_default_r7',
 'talk_gesture_r7','run_r7','wave_r7','react_laugh_r7',
 'stance_jojo_leanback_armsfolded_r7','stance_hunchforward_armsfolded_r7','stance_hand_on_hip_r7',
 'stance_heroic_hands_on_hips_r7','stance_jojo_point_r7',
 'campy walk','walk_default_r6_hunched_option','campy walk_hunched_option','idle_default_r6_hunched_option']
STEP={c:(3 if c.startswith(('idle','talk','wave','react','stance')) else 2) for c in CLIPS}

class Core:
    def __init__(self,path=FINAL):
        self.m=Fast(path); self.cape=self.m.meshes[1]; self.body=self.m.meshes[0]
        self.pos=self.cape['pos']; self.att=np.where(self.pos[:,1]>=1.25)[0]
        self.collar_mask_att=self.pos[self.att,1]>1.42
        idx=self.cape['idx']
        e=np.concatenate([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]])
        self.edges=np.unique(np.sort(e,axis=1),axis=0)
        self.el0=np.linalg.norm(self.pos[self.edges[:,0]]-self.pos[self.edges[:,1]],axis=1)
        # laplacian
        rows=[];cols=[]
        for a,b,c in idx: rows+=[a,a,b,b,c,c]; cols+=[b,c,a,c,a,b]
        A=sp.csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(self.pos),)*2); A.data[:]=1.0
        deg=np.asarray(A.sum(1)).flatten(); deg[deg==0]=1
        self.L=sp.diags(1.0/deg)@A; self.deg=deg
        self.bsub=np.where(self.body['pos'][:,1]>0.80)[0][::2]
        bp0=self.body['pos'][self.bsub]
        self.bmask=np.where((bp0[:,1]>0.92)&(bp0[:,1]<1.72)&(np.abs(bp0[:,0])<0.62))[0]
        self._trees={}
        self._frames={}
    def frames(self,clip,step=None):
        step=step or STEP[clip]
        key=(clip,step)
        if key in self._frames: return self._frames[key]
        cdir=f"{OUT}/reports/fc2_{clip.replace(' ','_')}_{step}"
        if os.path.exists(cdir+'/bp.npy'):
            fi=np.load(cdir+'/fi.npy'); JM=np.load(cdir+'/JM.npy',mmap_mode='r')
            bp=np.load(cdir+'/bp.npy',mmap_mode='r'); bn=np.load(cdir+'/bn.npy',mmap_mode='r')
            out=[(int(fi[i]),np.array(JM[i],dtype=float),bp[i],bn[i]) for i in range(len(fi))]
            self._frames[key]=out; return out
        cache=f"{OUT}/reports/fc_{clip.replace(' ','_')}_{step}.npz"
        if os.path.exists(cache):
            z=np.load(cache)
            fi=z['fi']; JM=z['JM']; bp=z['bp'][:,self.bmask]; bn=z['bn'][:,self.bmask]
        else:
            rows=[]
            for fi_,JM_ in self.m.frames_JM(clip,step=step):
                bp_,bn_=self.m.skin(0,JM_,subset=self.bsub)
                rows.append((fi_,JM_,bp_.astype(np.float32)[self.bmask],bn_.astype(np.float32)[self.bmask]))
            fi=np.array([r[0] for r in rows]); JM=np.array([r[1] for r in rows],dtype=np.float32)
            bp=np.array([r[2] for r in rows]); bn=np.array([r[3] for r in rows])
        os.makedirs(cdir,exist_ok=True)
        np.save(cdir+'/fi.npy',fi); np.save(cdir+'/JM.npy',JM.astype(np.float32))
        np.save(cdir+'/bp.npy',bp); np.save(cdir+'/bn.npy',bn)
        out=[(int(fi[i]),JM[i].astype(float),bp[i],bn[i]) for i in range(len(fi))]
        self._frames[key]=out; return out
    def skin_cape(self,JM,delta,subset,J=None,W=None):
        d=self.cape; pos=d['pos'][subset]+delta[subset]
        J=d['J'][subset] if J is None else J[subset]
        W=d['W'][subset] if W is None else W[subset]
        out=np.zeros_like(pos)
        for c in range(4):
            A=JM[J[:,c]]
            out+=W[:,c,None]*(np.einsum('nij,nj->ni',A[:,:3,:3],pos)+A[:,:3,3])
        return out
    def skin_M(self,JM,subset,J=None,W=None):
        d=self.cape
        J=d['J'][subset] if J is None else J[subset]
        W=d['W'][subset] if W is None else W[subset]
        M=np.zeros((len(subset),3,3))
        for c in range(4): M+=W[:,c,None,None]*JM[J[:,c],:3,:3]
        return M
    def sd_att(self,clip,delta,J=None,W=None,step=None,weights_seq=None,basis=None):
        """returns sd array (frames, att) ; delta base, optional per-frame basis weights"""
        rows=[]
        for k,(fi,JM,bp,bn) in enumerate(self.frames(clip,step)):
            d=delta
            if basis is not None:
                d=delta+np.tensordot(weights_seq[k],basis,axes=1)
            cp=self.skin_cape(JM,d,self.att,J,W)
            tk=(clip,step,k)
            tree=self._trees.get(tk)
            if tree is None: tree=cKDTree(bp); self._trees[tk]=tree
            dist,ii=tree.query(cp,workers=2)
            rows.append(np.einsum('ij,ij->i',cp-bp[ii],bn[ii]))
        return np.array(rows)
    def metrics_sd(self,sd):
        att=sd; col=sd[:,self.collar_mask_att]
        return {'att_pen_pct':round(float((att<-0.005).mean()*100),2),
                'att_pen_worst_frame_pct':round(float((att<-0.005).mean(1).max()*100),2),
                'att_mean_sd_mm':round(float(att.mean()*1000),1),
                'max_depth_mm':round(float(max(0,-att.min())*1000),1),
                'collar_pen_pct':round(float((col<-0.005).mean()*100),2),
                'collar_gap40_pct':round(float((col>0.04).mean()*100),2),
                'collar_mean_sd_mm':round(float(col.mean()*1000),1)}
    def edge_stats(self,delta):
        l1=np.linalg.norm((self.pos+delta)[self.edges[:,0]]-(self.pos+delta)[self.edges[:,1]],axis=1)
        r=l1/np.maximum(self.el0,1e-9)
        return {'p50':round(float(np.percentile(r,50)),3),'p90':round(float(np.percentile(r,90)),3),
                'p95':round(float(np.percentile(r,95)),3),'p99':round(float(np.percentile(r,99)),3),
                'max':round(float(r.max()),2)}
    def smooth(self,delta,iters=40,lam=0.5,mu=-0.53,pin=None):
        d=delta.copy()
        if pin is None: pin=np.ones(len(d))
        for _ in range(iters):
            d=d+lam*(self.L@d-d)*pin[:,None]
            d=d+mu*(self.L@d-d)*pin[:,None]
        return d
    def shipped_delta(self,clip):
        node=self.m.rig.name2idx['CapeJones_Cape']; a=self.m.rig.clip(clip)
        for ch in a['channels']:
            if ch['target'].get('node')==node and ch['target']['path']=='weights':
                s=a['samplers'][ch['sampler']]
                v=accessor(self.m.js,self.m.bin,s['output']).flatten().astype(float)
                v=v.reshape(-1,len(self.cape['targets']))[0]
                return sum(wi*t for wi,t in zip(v,self.cape['targets'])),v
        return np.zeros_like(self.pos),np.zeros(len(self.cape['targets']))
    def reskin(self,fmax=0.7,x0=0.10,x1=0.30,y0=1.12,y1=1.30):
        """transfer Spine2 weight -> shoulder helper by |x|, taper in y. Returns J,W."""
        cache=f'{OUT}/reports/reskin_{fmax}_{x0}_{x1}_{y0}_{y1}.npz'
        if os.path.exists(cache):
            z=np.load(cache); return z['J'],z['W']
        J=self.cape['J'].copy(); W=self.cape['W'].copy()
        jn={n:i for i,n in enumerate(self.m.joint_names)}
        sp2=jn['Spine2']; lh=jn['LeftShoulderHelper']; rh=jn['RightShoulderHelper']
        p=self.pos
        fx=np.clip((np.abs(p[:,0])-x0)/(x1-x0),0,1); fx=fx*fx*(3-2*fx)
        fy=np.clip((p[:,1]-y0)/(y1-y0),0,1); fy=fy*fy*(3-2*fy)
        f=fmax*fx*fy
        for i in range(len(p)):
            if f[i]<=0: continue
            # find Spine2 slot
            slots=[c for c in range(4) if J[i,c]==sp2 and W[i,c]>0]
            if not slots: continue
            c=slots[0]; take=W[i,c]*f[i]
            helper=lh if p[i,0]<0 else rh
            # existing helper slot?
            hs=[c2 for c2 in range(4) if J[i,c2]==helper]
            if hs:
                W[i,c]-=take; W[i,hs[0]]+=take
            else:
                # use smallest-weight slot if its weight < take, else skip portion
                c2=int(np.argmin(W[i]))
                if W[i,c2]>=take and W[i,c2]>0.02: continue
                W[i,c]-=take; W[i,c2]=take; J[i,c2]=helper
        W=W/np.maximum(W.sum(1,keepdims=True),1e-9)
        np.savez(cache,J=J,W=W)
        return J,W

def reskin2(core,fmax=0.6,x0=0.08,x1=0.28,y0=1.08,y1=1.28):
    """Transfer fraction of Spine2 + cape_*_0 weight to shoulder helper by |x|."""
    cache=f'{OUT}/reports/reskin2_{fmax}.npz'
    if os.path.exists(cache):
        z=np.load(cache); return z['J'],z['W']
    J=core.cape['J'].copy(); W=core.cape['W'].copy()
    jn={n:i for i,n in enumerate(core.m.joint_names)}
    donors=set([jn['Spine2']]+[jn[f'cape_{r:02d}_0'] for r in range(11)])
    lh,rh=jn['LeftShoulderHelper'],jn['RightShoulderHelper']
    p=core.pos
    fx=np.clip((np.abs(p[:,0])-x0)/(x1-x0),0,1); fx=fx*fx*(3-2*fx)
    fy=np.clip((p[:,1]-y0)/(y1-y0),0,1); fy=fy*fy*(3-2*fy)
    f=fmax*fx*fy
    for i in range(len(p)):
        if f[i]<=0.01: continue
        helper=lh if p[i,0]<0 else rh
        donor_slots=[c for c in range(4) if J[i,c] in donors and W[i,c]>0]
        if not donor_slots: continue
        take=sum(W[i,c]*f[i] for c in donor_slots)
        hs=[c for c in range(4) if J[i,c]==helper]
        if hs:
            for c in donor_slots: W[i,c]*=(1-f[i])
            W[i,hs[0]]+=take
        else:
            # convert smallest donor slot to helper
            cmin=min(donor_slots,key=lambda c:W[i,c])
            for c in donor_slots:
                if c!=cmin: W[i,c]*=(1-f[i])
            W[i,cmin]=take; J[i,cmin]=helper
    W=W/np.maximum(W.sum(1,keepdims=True),1e-9)
    np.savez(cache,J=J,W=W)
    return J,W
