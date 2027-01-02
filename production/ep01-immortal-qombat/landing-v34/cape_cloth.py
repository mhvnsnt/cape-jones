"""Cape cloth solver for Cape Jones GLB mesh1 (CapeJones_Cape).
GLB facts (inspected Dec 27): mesh1 23559 verts/25532 tris, mat6 CJ_Cape
baseColor tex4->image3 Color_2cad... (2048, same atlas family as body),
doubleSided. Skin: 88 cape bones cape_00_0..cape_10_7 (11 cols x 8 rows,
top row y=1.41 shoulders, hem y=0.29, back +Z in rest) ALL flat children
of Spine2 -> rigid board when posed. 21080 verts cape-bone dominant,
2479 Spine2 (collar). Solver: verlet/PBD on the 11x8 bone grid, top row
pinned to posed-Spine2 rigid-follow positions, structural+shear+bend
distance constraints at rest lengths, gravity, capsule collision vs posed
body joints (both grapple actors) + ground. Solved particle pos + grid-
tangent frame orientation written back to each cape bone (world), then
normal skinning. Cape tris midpoint-subdivided x2 for painter rendering
only (per-tri centroid texture sampling on 25k large tris = patchy).
Muse Fringe, Dec 27 2026."""
import numpy as np

COLS, ROWS = 11, 8
def bone_name(a,b): return f'cape_{a:02d}_{b}'

class CapeCloth:
    def __init__(self, rig, gravity=-9.8, damping=0.985, iterations=32, relax=0.35):
        self.rig=rig; self.g=gravity; self.damp=damping; self.iters=iterations; self.relax=relax
        self.rest=np.array([[rig.rest_pos[bone_name(a,b)] for b in range(ROWS)] for a in range(COLS)]) # [a,b,3]
        self.idx=[rig.name2i[bone_name(a,b)] for a in range(COLS) for b in range(ROWS)]
        self.rest_bone_q=[rig.wrot_q(i, rig.rest_world) for i in self.idx]
        self.rest_frames=self._frames(self.rest)
        # constraints (a1,b1,a2,b2,rest_len,stiffness)
        cons=[]
        def add(a1,b1,a2,b2,k):
            if 0<=a2<COLS and 0<=b2<ROWS:
                cons.append((a1*ROWS+b1,a2*ROWS+b2,float(np.linalg.norm(self.rest[a1,b1]-self.rest[a2,b2])),k))
        for a in range(COLS):
            for b in range(ROWS):
                add(a,b,a+1,b,1.0); add(a,b,a,b+1,1.0)          # structural
                add(a,b,a+1,b+1,0.9); add(a,b,a+1,b-1,0.9)      # shear
                add(a,b,a+2,b,0.35); add(a,b,a,b+2,0.35)        # bend
        self.cons=cons
        self.ci=np.array([c[0] for c in cons]); self.cj=np.array([c[1] for c in cons])
        self.cL=np.array([c[2] for c in cons]); self.ck=np.array([c[3] for c in cons])
        self.pin_mask=np.zeros(COLS*ROWS,bool); self.pin_mask[::ROWS]=True
        self.inv_mass=np.where(self.pin_mask,0.0,1.0)
        self.p=None; self.prev=None
    def _frames(self,P):
        # P [COLS,ROWS,3] -> rotation matrices columns e1(col dir),e2,e3(normal)
        F=np.zeros((COLS,ROWS,3,3))
        for a in range(COLS):
            for b in range(ROWS):
                tx=P[min(a+1,COLS-1),b]-P[max(a-1,0),b]
                ty=P[a,min(b+1,ROWS-1)]-P[a,max(b-1,0)]  # down the cape
                e1=tx/max(np.linalg.norm(tx),1e-9)
                e3=np.cross(e1,ty); n=np.linalg.norm(e3)
                e3=e3/n if n>1e-9 else np.array([0.,0,1])
                e2=np.cross(e3,e1)
                F[a,b]=np.stack([e1,e2,e3],axis=1)
        return F
    def rigid_follow(self):
        """Grid positions if cape stayed rigid on posed Spine2."""
        rig=self.rig; si=rig.bone('Spine2')
        W=rig._chain(si) if hasattr(rig,'_chain') else rig.world_mats()[si]; Wr=rig.rest_world[si]
        M=W@np.linalg.inv(Wr)
        P=self.rest.reshape(-1,3)
        return (np.c_[P,np.ones(len(P))]@M.T)[:,:3].reshape(COLS,ROWS,3)
    def reset(self):
        P=self.rigid_follow(); self.p=P.copy(); self.prev=P.copy()
        return P
    def step(self, capsules, dt=1/60, substeps=2):
        """capsules: list of (A,B,radius). Vectorized Jacobi PBD."""
        if self.p is None: self.reset()
        pins=self.rigid_follow()[:,0,:].reshape(-1,3)
        h=dt/substeps
        capA=np.array([c[0] for c in capsules]); capB=np.array([c[1] for c in capsules])
        capR=np.array([c[2] for c in capsules]); capAB=capB-capA
        capDen=np.maximum(np.einsum('ij,ij->i',capAB,capAB),1e-9)
        wi,wj=self.inv_mass[self.ci],self.inv_mass[self.cj]; wsum=np.maximum(wi+wj,1e-9)
        for _ in range(substeps):
            vel=(self.p-self.prev)*self.damp
            self.prev=self.p.copy(); self.p=self.p+vel
            self.p[:,:,1]+=self.g*h*h; self.p[:,0,:]=pins.reshape(COLS,3)
            P=self.p.reshape(-1,3).copy()
            for it in range(self.iters):
                d=P[self.cj]-P[self.ci]; dist=np.maximum(np.linalg.norm(d,axis=1),1e-9)
                corr=d*(((dist-self.cL)/dist*self.ck*self.relax)/wsum)[:,None]
                np.add.at(P,self.ci,corr*wi[:,None]); np.add.at(P,self.cj,-corr*wj[:,None])
                if it%4==3 or it==self.iters-1:
                    # capsule collision, strongest push per particle
                    rel=P[:,None,:]-capA[None,:,:]
                    t=np.clip(np.einsum('ncj,cj->nc',rel,capAB)/capDen[None,:],0,1)
                    C=capA[None,:,:]+t[:,:,None]*capAB[None,:,:]
                    dd=P[:,None,:]-C; dist2=np.linalg.norm(dd,axis=2)
                    pen=capR[None,:]-dist2; pen[self.pin_mask,:]=-1
                    cbest=np.argmax(pen,axis=1); pbest=pen[np.arange(len(P)),cbest]
                    hit=pbest>0
                    if hit.any():
                        nrm=dd[np.arange(len(P)),cbest]/np.maximum(dist2[np.arange(len(P)),cbest],1e-9)[:,None]
                        P[hit]+=nrm[hit]*pbest[hit,None]
                    P[~self.pin_mask,1]=np.maximum(P[~self.pin_mask,1],0.015)
                    P[self.pin_mask]=pins
            self.p=P.reshape(COLS,ROWS,3)
        return self.p
    def apply_to_bones(self):
        # direct local write vs Spine2 parent world (all cape bones its children)
        from wh_anim_applier import mat2q,qmat,qmul,qinv,qnorm
        rig=self.rig; F=self._frames(self.p)
        si=rig.bone('Spine2'); pm=rig._chain(si) if hasattr(rig,'_chain') else rig.world_mats()[si]
        pq=mat2q(pm[:3,:3]/np.linalg.norm(pm[:3,:3],axis=0)); ppos=pm[:3,3]
        ps=np.linalg.norm(pm[:3,0]) or 1
        k=0
        for a in range(COLS):
            for b in range(ROWS):
                Rw=(F[a,b]@self.rest_frames[a,b].T)@qmat(self.rest_bone_q[k])
                rig.lq[self.idx[k]]=qnorm(qmul(qinv(pq),mat2q(Rw)))
                rig.lt[self.idx[k]]=(np.linalg.inv(pm[:3,:3])@(self.p[a,b]-ppos))
                k+=1
    def metrics(self):
        P=self.p.reshape(-1,3); stretch=[]
        for i,j,L,k in self.cons:
            if k==1.0: stretch.append(abs(np.linalg.norm(P[j]-P[i])-L)/L)
        rigid=self.rigid_follow()
        return {'max_struct_stretch':round(float(max(stretch)),4),
                'mean_struct_stretch':round(float(np.mean(stretch)),4),
                'hem_y':round(float(self.p[:,ROWS-1,1].mean()),3),
                'max_dev_from_rigid_m':round(float(np.linalg.norm(self.p-rigid,axis=2).max()),3),
                'mean_dev_from_rigid_m':round(float(np.linalg.norm(self.p-rigid,axis=2).mean()),3)}

def body_capsules(rig, other=None):
    def P(n):  # requires fast_patch() chain wpos
        i=rig.bone(n); return rig.wpos(i) if i is not None else None
    caps=[]
    def seg(a,b,r):
        pa,pb=P(a),P(b)
        if pa is not None and pb is not None: caps.append((pa,pb,r))
    seg('Hips','Spine',0.16); seg('Spine','Chest',0.155); seg('Chest','Neck',0.15); seg('Neck','Head',0.10)
    for S in ('Left','Right'):
        seg(S+'Shoulder',S+'Arm',0.075); seg(S+'Arm',S+'ForeArm',0.06); seg(S+'ForeArm',S+'Hand',0.05)
        seg('Hips',S+'UpLeg',0.10); seg(S+'UpLeg',S+'Leg',0.09); seg(S+'Leg',S+'Foot',0.07)
    if other is not None:  # grapple partner torso/head only
        def Po(n):
            i=other.bone(n); return other.wpos(i) if i is not None else None
        for a,b,r in [('Hips','Chest',0.17),('Chest','Neck',0.16),('Neck','Head',0.10)]:
            pa,pb=Po(a),Po(b)
            if pa is not None and pb is not None: caps.append((pa,pb,r))
    return caps

def cape_tris_subdivided(rig, levels=2):
    """Skin mesh1 only, midpoint-subdivide (pos+uv) for painter texture sampling."""
    pos,idx,jnt,w,uv,mat=rig.meshes[1]
    mats=rig.skin_mats()
    sm=np.einsum('vwij,vw->vij',mats[jnt],w)
    p=np.einsum('vij,vj->vi',sm,np.c_[pos,np.ones(len(pos))])[:,:3]
    tri=idx.reshape(-1,3); tp=p[tri]; tu=uv[tri]
    for _ in range(levels):
        def mid(a,b): return (a+b)/2
        m01,m12,m20=mid(tp[:,0],tp[:,1]),mid(tp[:,1],tp[:,2]),mid(tp[:,2],tp[:,0])
        u01,u12,u20=mid(tu[:,0],tu[:,1]),mid(tu[:,1],tu[:,2]),mid(tu[:,2],tu[:,0])
        tp=np.concatenate([np.stack([tp[:,0],m01,m20],1),np.stack([m01,tp[:,1],m12],1),
                           np.stack([m20,m12,tp[:,2]],1),np.stack([m01,m12,m20],1)])
        tu=np.concatenate([np.stack([tu[:,0],u01,u20],1),np.stack([u01,tu[:,1],u12],1),
                           np.stack([u20,u12,tu[:,2]],1),np.stack([u01,u12,u20],1)])
    im=rig.tex[mat]; u=tu.mean(1)
    px=np.clip((u[:,0]%1)*(im.shape[1]-1),0,im.shape[1]-1).astype(int)
    py=np.clip((1-u[:,1]%1)*(im.shape[0]-1),0,im.shape[0]-1).astype(int)
    return tp, im[py,px]

# ---------- speed patch: ancestor-chain world queries ----------
# v25 Rig.world_mats() recomputes all 148 nodes (~8ms); pose() calls it
# ~114x/frame (0.91s/frame measured). Chain queries are identical math.
def fast_patch():
    import wh_anim_applier as WA
    Rig=WA.Rig
    def chain(self,i):
        path=[]
        while True:
            path.append(i)
            if i not in self.parent: break
            i=self.parent[i]
        M=np.eye(4)
        for j in reversed(path):
            L=np.eye(4); L[:3,:3]=WA.qmat(self.lq[j])*self.rest_s[j]; L[:3,3]=self.lt[j]
            M=M@L
        return M
    def wpos(self,i,W=None):
        return (W[i][:3,3].copy() if W is not None else chain(self,i)[:3,3].copy())
    def wrot_q(self,i,W=None):
        M=(W[i] if W is not None else chain(self,i))[:3,:3]
        return WA.mat2q(M/np.linalg.norm(M,axis=0))
    def set_world_rot(self,i,q):
        if i in self.parent:
            self.lq[i]=WA.qnorm(WA.qmul(WA.qinv(wrot_q(self,self.parent[i])),q))
        else: self.lq[i]=WA.qnorm(q)
    def set_world_pos(self,i,p):
        if i not in self.parent: self.lt[i]=np.asarray(p,float); return
        pm=chain(self,self.parent[i]); s=np.linalg.norm(pm[:3,0]) or 1
        self.lt[i]=WA.qrot(WA.qinv(wrot_q(self,self.parent[i])),np.asarray(p,float)-pm[:3,3])/s
    Rig._chain=chain; Rig.wpos=wpos; Rig.wrot_q=wrot_q
    Rig.set_world_rot=set_world_rot; Rig.set_world_pos=set_world_pos
    def _swing(rig,bi,ci,tgt):
        p=rig.wpos(bi)
        cur,want=WA._nrm(rig.wpos(ci)-p),WA._nrm(np.asarray(tgt,float)-p)
        if cur is None or want is None: return
        rig.set_world_rot(bi,WA.qmul(WA.q_from_unit(cur,want),rig.wrot_q(bi)))
    def _twist(rig,bi,axis,ai,ci,tgt_line):
        import math
        proj=lambda v: v-axis*(v@axis)
        cur=WA._nrm(proj(rig.wpos(ci)-rig.wpos(ai))); want=WA._nrm(proj(tgt_line))
        if cur is None or want is None: return
        ang=math.atan2(float(np.cross(cur,want)@axis),float(cur@want))
        qa=np.array([axis[0]*math.sin(ang/2),axis[1]*math.sin(ang/2),axis[2]*math.sin(ang/2),math.cos(ang/2)])
        rig.set_world_rot(bi,WA.qmul(qa,rig.wrot_q(bi)))
    WA._swing=_swing; WA._twist=_twist
