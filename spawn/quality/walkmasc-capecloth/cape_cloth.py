"""Cape cloth collision: bone colliders measured from body mesh + XPBD grid sim.

Space convention: "model space" = glTF skinning space,
  M_bone = inverse(world(mesh node)) @ world(bone)
axes: x side, y horizontal (bind-pose front +Y, cape -Y), z up; gravity -Z.
Bind mesh positions (Y-up) map to model space via (x,y,z)->(x,-z,y).
Cape bones cape_CC_RR (11 cols x 8 rows) are siblings under Spine2; the sim
moves their origins, baked as animation translation-channel edits (no new
morphs, no structural GLB change).
"""
import json, struct, math
import numpy as np

DT = {5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}
NC = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}

class GLB:
    def __init__(self, path):
        self.path = path
        self.data = bytearray(open(path,'rb').read())
        assert self.data[:4] == b'glTF'
        jl = struct.unpack('<I', self.data[12:16])[0]
        self.g = json.loads(bytes(self.data[20:20+jl]))
        off = 20+jl
        bl = struct.unpack('<I', self.data[off:off+4])[0]
        assert self.data[off+4:off+8] == b'BIN\x00'
        self.bin0 = off+8; self.bin_len = bl
        self.parent = {}
        for i,n in enumerate(self.g['nodes']):
            for c in n.get('children',[]): self.parent[c]=i
        self.name2node = {n.get('name'):i for i,n in enumerate(self.g['nodes'])}
        self.joints = self.g['skins'][0]['joints']
        self.joint_names = [self.g['nodes'][j].get('name') for j in self.joints]
        self.name2joint = {n:i for i,n in enumerate(self.joint_names)}
        self._acc_cache={}
    def accessor(self, i):
        if i in self._acc_cache: return self._acc_cache[i]
        a = self.g['accessors'][i]; n = NC[a['type']]
        if 'bufferView' in a:
            bv = self.g['bufferViews'][a['bufferView']]
            stride = bv.get('byteStride')
            base = self.bin0 + bv.get('byteOffset',0) + a.get('byteOffset',0)
            dt = np.dtype(DT[a['componentType']])
            if stride and stride != dt.itemsize*n:
                raw = np.frombuffer(self.data, dtype=np.uint8,
                        count=stride*a['count'], offset=base).reshape(a['count'],stride)
                out = raw[:,:dt.itemsize*n].copy().view(dt).reshape(a['count'],n)
            else:
                out = np.frombuffer(self.data, dtype=dt,
                        count=a['count']*n, offset=base).reshape(a['count'],n).copy()
        else:
            out = np.zeros((a['count'],n), dtype=np.dtype(DT[a['componentType']]))
        if 'sparse' in a:
            sp = a['sparse']
            idx = self._sparse_part(sp['indices'], sp['count'], 1).ravel()
            val = self._sparse_part(sp['values'], sp['count'], n, DT[a['componentType']])
            out[idx] = val
        if a.get('normalized'):
            mx = {'u1':255,'u2':65535,'i1':127,'i2':32767}[DT[a['componentType']]]
            out = np.maximum(out.astype(np.float64)/mx, -1.0)
        self._acc_cache[i]=out
        return out
    def _sparse_part(self, part, count, n, dtname=None):
        bv = self.g['bufferViews'][part['bufferView']]
        dt = np.dtype(dtname or DT[part['componentType']])
        return np.frombuffer(self.data, dtype=dt, count=count*n,
            offset=self.bin0+bv.get('byteOffset',0)+part.get('byteOffset',0)).reshape(count,n).copy()
    def accessor_offset(self, i):
        a = self.g['accessors'][i]; bv = self.g['bufferViews'][a['bufferView']]
        assert 'sparse' not in a and not bv.get('byteStride')
        return self.bin0 + bv.get('byteOffset',0) + a.get('byteOffset',0)

def quat_mat(q):
    x,y,z,w = q; n = math.sqrt(x*x+y*y+z*z+w*w) or 1.0; x,y,z,w = x/n,y/n,z/n,w/n
    return np.array([
      [1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
      [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
      [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]],dtype=np.float64)

def trs(t,r,s):
    M = np.eye(4); M[:3,:3] = quat_mat(r)*np.asarray(s,dtype=np.float64)[None,:]; M[:3,3]=t
    return M

def slerp(q0,q1,u):
    q0=np.asarray(q0,float); q1=np.asarray(q1,float)
    d=float(np.dot(q0,q1))
    if d<0: q1=-q1; d=-d
    if d>0.9995:
        q=q0+u*(q1-q0); return q/np.linalg.norm(q)
    th=math.acos(min(d,1.0)); s=math.sin(th)
    return (math.sin((1-u)*th)*q0+math.sin(u*th)*q1)/s

class Pose:
    """Sample one clip; world matrices + skinning matrices in model space."""
    def __init__(self, glb, clip_name):
        self.glb=glb
        anim=[a for a in glb.g['animations'] if a['name']==clip_name]
        assert anim, clip_name
        self.anim=anim[0]; self.channels={}
        for c in self.anim['channels']:
            s=self.anim['samplers'][c['sampler']]
            times=glb.accessor(s['input']).ravel().astype(np.float64)
            vals=glb.accessor(s['output']).astype(np.float64)
            self.channels[(c['target']['node'],c['target']['path'])]=(times,vals,s.get('interpolation','LINEAR'))
        self.duration=max(v[0][-1] for v in self.channels.values())
        # cape bone key times = master clock
        cape_node=glb.name2node['cape_05_4']
        self.key_times=self.channels[(cape_node,'translation')][0]
        self.ibm=glb.accessor(glb.g['skins'][0]['inverseBindMatrices']).astype(np.float64).reshape(-1,4,4)
        # column-major in file
        self.ibm=np.transpose(self.ibm,(0,2,1))
        mesh_node=glb.name2node['CapeJones_Cape']
        self.mesh_node=mesh_node
    def sample_channel(self,node,path,t,default):
        ch=self.channels.get((node,path))
        if ch is None: return np.asarray(default,dtype=np.float64)
        times,vals,interp=ch
        if path=='weights':
            vals=vals.reshape(len(times),-1)
        if interp=='CUBICSPLINE':
            vals=vals.reshape(len(times),3,-1)[:,1,:]
        if t<=times[0]: return vals[0].copy()
        if t>=times[-1]: return vals[-1].copy()
        i=int(np.searchsorted(times,t))-1
        u=(t-times[i])/(times[i+1]-times[i])
        if interp=='STEP': return vals[i].copy()
        if path=='rotation': return slerp(vals[i],vals[i+1],u)
        return vals[i]*(1-u)+vals[i+1]*u
    def world(self,t,cape_local_delta=None):
        """cape_local_delta: {node: vec3} added to cape translation channel value."""
        g=self.glb.g; W={}
        order=[]
        def visit(i):
            order.append(i)
            for c in g['nodes'][i].get('children',[]): visit(c)
        for r in g['scenes'][0]['nodes']: visit(r)
        for i in order:
            n=g['nodes'][i]
            if 'matrix' in n:
                M=np.array(n['matrix'],float).reshape(4,4).T
            else:
                tr=self.sample_channel(i,'translation',t,n.get('translation',[0,0,0]))
                if cape_local_delta and i in cape_local_delta: tr=tr+cape_local_delta[i]
                ro=self.sample_channel(i,'rotation',t,n.get('rotation',[0,0,0,1]))
                sc=self.sample_channel(i,'scale',t,n.get('scale',[1,1,1]))
                M=trs(tr,ro,sc)
            p=self.glb.parent.get(i)
            W[i]=W[p]@M if p is not None else M
        return W
    def model_mats(self,t,cape_local_delta=None):
        """Per-joint model-space matrix M and joint matrix JM=M@IBM."""
        W=self.world(t,cape_local_delta)
        inv_mesh=np.linalg.inv(W[self.mesh_node])
        M=np.stack([inv_mesh@W[j] for j in self.glb.joints])
        JM=np.einsum('nij,njk->nik',M,self.ibm)
        return M,JM,W
    def weights(self,t):
        return self.sample_channel(self.mesh_node,'weights',t,np.zeros(80))

class CapeMesh:
    def __init__(self,glb):
        prim=glb.g['meshes'][1]['primitives'][0]
        self.pos=glb.accessor(prim['attributes']['POSITION']).astype(np.float64)
        self.joints=glb.accessor(prim['attributes']['JOINTS_0']).astype(np.int64)
        self.weights=glb.accessor(prim['attributes']['WEIGHTS_0']).astype(np.float64)
        self.targets=[]
        for tg in prim.get('targets',[]):
            a=glb.g['accessors'][tg['POSITION']]
            if 'sparse' in a:
                sp=a['sparse']
                idx=glb._sparse_part(sp['indices'],sp['count'],1).ravel().astype(np.int64)
                val=glb._sparse_part(sp['values'],sp['count'],3,DT[a['componentType']]).astype(np.float64)
            else:
                val=glb.accessor(tg['POSITION']).astype(np.float64)
                idx=np.arange(len(val))
            self.targets.append((idx,val))
        # attachment mask: majority weight on row-0 cape bones / Spine2 / shoulder helpers
        att_joints=set()
        for jn in glb.joint_names:
            if jn in ('Spine2','LeftShoulderHelper','RightShoulderHelper') or (jn.startswith('cape_') and jn.endswith('_0')):
                att_joints.add(glb.name2joint[jn])
        w_att=np.zeros(len(self.pos))
        for k in range(4):
            m=np.isin(self.joints[:,k],list(att_joints))
            w_att+=np.where(m,self.weights[:,k],0)
        self.collar_weight=w_att
        # attachment/shoulder zone (round8 definition): bind height >=1.25m;
        # cape wraps shoulders there by design, gated separately from free cape
        self.attachment=self.pos[:,1]>=1.25
    def skin(self,JM,morph_w,idx=None):
        if idx is not None:
            p=self.pos[idx].copy()
            for wi,(ti,val) in zip(morph_w,self.targets):
                if abs(wi)>1e-5:
                    m=np.isin(ti,idx)
                    # map target indices to subset positions
                    pos_of={v:i for i,v in enumerate(idx)}
                    sel=[pos_of[v] for v in ti[m]]
                    p[sel]+=wi*val[m]
            ph=np.concatenate([p,np.ones((len(p),1))],axis=1)
            out=np.zeros((len(p),3))
            for k in range(4):
                Mk=JM[self.joints[idx,k]]
                out+=self.weights[idx,k:k+1]*np.einsum('nij,nj->ni',Mk,ph)[:,:3]
            return out
        p=self.pos.copy()
        for wi,(idx,val) in zip(morph_w,self.targets):
            if abs(wi)>1e-5: p[idx]+=wi*val
        ph=np.concatenate([p,np.ones((len(p),1))],axis=1)
        out=np.zeros((len(p),3))
        for k in range(4):
            Mk=JM[self.joints[:,k]]            # (N,4,4)
            out+=self.weights[:,k:k+1]*np.einsum('nij,nj->ni',Mk,ph)[:,:3]
        return out

def seg_dist(p,a,b):
    """p (N,3), a/b (3,) -> dist (N,), closest (N,3), t (N,)"""
    ab=b-a; L2=float(ab@ab) or 1e-12
    t=np.clip(((p-a)@ab)/L2,0,1)
    c=a+t[:,None]*ab
    return np.linalg.norm(p-c,axis=1),c,t

def to_model(p):
    """Bind-pose mesh positions (Y-up) -> model space (Z-up)."""
    p=np.asarray(p,dtype=np.float64)
    return np.stack([p[:,0],-p[:,2],p[:,1]],axis=1)

# ---------------- colliders ----------------
LIMB_CAPSULES=[('LeftUpLeg','LeftLeg'),('RightUpLeg','RightLeg'),
 ('LeftLeg','LeftFoot'),('RightLeg','RightFoot'),
 ('LeftFoot','LeftToeBase'),('RightFoot','RightToeBase'),
 ('LeftArm','LeftForeArm'),('RightArm','RightForeArm'),
 ('LeftForeArm','LeftHand'),('RightForeArm','RightHand')]
TORSO_BONES=['Hips','Spine','Spine1','Spine2']

def bind_model_mats(glb):
    p=Pose(glb,glb.g['animations'][0]['name']); p.channels={}
    M,_,_=p.model_mats(0.0); return M

def measure_colliders(glb):
    """Radii measured from body mesh in bind pose (model space).
    Limb capsule: axis offset toward bind front, radius from front/back extents (p97), capped [p50,p85] radial; verts = of body verts whose
    dominant joint is the segment start bone, projecting onto the segment.
    (p95+ is coat-tail outliers; p70 still covers coat back surface.)
    Torso ellipsoid from horizontal slice extents at the joint height,
    |x|<0.24 (excludes T-pose arms), 2nd/98th percentiles.
    """
    Mb=bind_model_mats(glb)
    prim=glb.g['meshes'][0]['primitives'][0]
    bp=to_model(glb.accessor(prim['attributes']['POSITION']).astype(float))
    bj=glb.accessor(prim['attributes']['JOINTS_0']).astype(int)
    bw=glb.accessor(prim['attributes']['WEIGHTS_0']).astype(float)
    dom=bj[np.arange(len(bp)),np.argmax(bw,axis=1)]
    colliders=[]
    for a,b in LIMB_CAPSULES:
        ja,jb=glb.name2joint[a],glb.name2joint[b]
        pa,pb=Mb[ja][:3,3],Mb[jb][:3,3]; ab=pb-pa
        p=bp[dom==ja]; t=((p-pa)@ab)/(ab@ab); m=(t>=-0.05)&(t<=1.05); p,t=p[m],t[m]
        closest=pa+np.clip(t,0,1)[:,None]*ab; rel=p-closest
        d=np.linalg.norm(rel,axis=1)
        # fitted capsule: axis offset toward bind front (+Y) so back surface
        # matches body/coat back (cape side), radius from front/back extents
        axis=ab/np.linalg.norm(ab); front=np.array([0,1,0.])-axis*(axis[1])
        front/=np.linalg.norm(front)+1e-9
        proj=rel@front
        f_ext=float(np.percentile(proj,97)); b_ext=float(np.percentile(-proj,97))
        offset=float(np.clip((f_ext-b_ext)/2,-0.04,0.04))
        r=float(np.clip((f_ext+b_ext)/2,np.percentile(d,50),np.percentile(d,85)))
        colliders.append(dict(name=f'capsule_{a}_{b}',type='capsule',bone_a=a,bone_b=b,
            radius=r,bind_a=pa.tolist(),bind_b=pb.tolist(),
            bind_offset=(front*offset).tolist(),
            measured=dict(n_verts=int(len(p)),radial_p50=float(np.percentile(d,50)),
            radial_p70=float(np.percentile(d,70)),radial_p85=float(np.percentile(d,85)),
            radial_p95=float(np.percentile(d,95)),front_extent_p97=f_ext,back_extent_p97=b_ext,
            axis_offset_front=offset,segment_len=float(np.linalg.norm(ab)))))
    for bone in TORSO_BONES:
        j=glb.name2joint[bone]; c=Mb[j][:3,3]
        m=(np.abs(bp[:,0])<0.24)&(np.abs(bp[:,2]-c[2])<0.045); q=bp[m]
        x2,x98=np.percentile(q[:,0],[2,98]); y2,y98=np.percentile(q[:,1],[2,98])
        center=np.array([(x2+x98)/2,(y2+y98)/2,c[2]])
        radii=np.array([(x98-x2)/2,(y98-y2)/2,0.085])
        colliders.append(dict(name=f'ellipsoid_{bone}',type='ellipsoid',bone=bone,
            bind_center=center.tolist(),radii=radii.tolist(),
            measured=dict(n_verts=int(m.sum()),slice_x=[float(x2),float(x98)],
            slice_y=[float(y2),float(y98)])))
    # neck capsule + shoulder/hip/hand spheres, radii from adjacent measured capsules
    rmap={c['name']:c['radius'] for c in colliders if c['type']=='capsule'}
    colliders.append(dict(name='capsule_Neck_Head',type='capsule',bone_a='Neck',bone_b='Head',
        radius=0.065,bind_a=Mb[glb.name2joint['Neck']][:3,3].tolist(),
        bind_b=Mb[glb.name2joint['Head']][:3,3].tolist(),bind_offset=[0,0,0],measured=dict(note='neck slice z~1.41-1.45 half-depth; no dominant Neck verts in body skin')))
    for side in ('Left','Right'):
        colliders.append(dict(name=f'sphere_{side}Shoulder',type='sphere',bone=f'{side}Arm',
            bind_center=Mb[glb.name2joint[f'{side}Arm']][:3,3].tolist(),
            radius=rmap[f'capsule_{side}Arm_{side}ForeArm'],
            measured=dict(note='upper-arm capsule radius (deltoid cap)')))
        colliders.append(dict(name=f'sphere_{side}Hip',type='sphere',bone=f'{side}UpLeg',
            bind_center=Mb[glb.name2joint[f'{side}UpLeg']][:3,3].tolist(),
            radius=rmap[f'capsule_{side}UpLeg_{side}Leg'],
            measured=dict(note='thigh capsule radius')))
        colliders.append(dict(name=f'sphere_{side}Hand',type='sphere',bone=f'{side}Hand',
            bind_center=Mb[glb.name2joint[f'{side}Hand']][:3,3].tolist(),radius=0.05,
            measured=dict(note='hand half-width')))
    return colliders,Mb

def colliders_world(glb,colliders,M,Mb):
    """Pose-space colliders. Ellipsoid/sphere bind centers carried by bone delta
    D = M_pose @ inv(M_bind); axes = rotation part of D (bind axes = model axes)."""
    out=[]
    for c in colliders:
        if c['type']=='capsule':
            ja,jb=glb.name2joint[c['bone_a']],glb.name2joint[c['bone_b']]
            off=np.array(c.get('bind_offset',[0,0,0]),float)
            Da=M[ja]@np.linalg.inv(Mb[ja]); Db=M[jb]@np.linalg.inv(Mb[jb])
            a=Da[:3,:3]@(np.array(c['bind_a'])+off)+Da[:3,3]
            b=Db[:3,:3]@(np.array(c['bind_b'])+off)+Db[:3,3]
            out.append(('capsule',c['name'],a,b,c['radius']))
        else:
            j=glb.name2joint[c['bone']]
            D=M[j]@np.linalg.inv(Mb[j])
            center=D[:3,:3]@np.array(c['bind_center'])+D[:3,3]
            if c['type']=='sphere':
                out.append(('sphere',c['name'],center,None,c['radius']))
            else:
                # orthonormalize axes
                U,_,Vt=np.linalg.svd(D[:3,:3]); axes=U@Vt
                out.append(('ellipsoid',c['name'],center,axes,np.array(c['radii'],float)))
    return out

def penetration(points,world,margin=0.0):
    """Depth (m) inside nearest collider surface+margin; 0 outside.
    Returns depth (N,), collider index (N,)."""
    depth=np.zeros(len(points)); which=np.full(len(points),-1)
    for ci,col in enumerate(world):
        if col[0]=='capsule':
            _,_,a,b,r=col
            cen=(a+b)/2; bound=np.linalg.norm(b-a)/2+r+margin
            cand=np.linalg.norm(points-cen,axis=1)<bound
            dep=np.full(len(points),-1.0)
            if cand.any():
                d,_,_=seg_dist(points[cand],a,b); dep[cand]=(r+margin)-d
        elif col[0]=='sphere':
            _,_,c,_,r=col; dep=(r+margin)-np.linalg.norm(points-c,axis=1)
        else:
            _,_,c,axes,radii=col
            local=(points-c)@axes; q=local/(radii+margin); nq=np.linalg.norm(q,axis=1)
            # ray depth to ellipsoid surface
            dep=np.where(nq<1.0,np.linalg.norm(points-c,axis=1)*(1.0/np.maximum(nq,1e-9)-1.0),-1.0)
        m=dep>depth; depth[m]=dep[m]; which[m]=ci
    return depth,which

def push_out(points,world,margin=0.0):
    """Move points out of colliders (in place copy returned). Returns (pts, hit_mask, normals)."""
    pts=points.copy(); hit=np.zeros(len(pts),bool); normals=np.zeros_like(pts)
    for col in world:
        if col[0]=='capsule':
            _,_,a,b,r=col; d,closest,_=seg_dist(pts,a,b); R=r+margin
            m=d<R
            if m.any():
                n=(pts[m]-closest[m])/np.maximum(d[m],1e-9)[:,None]
                pts[m]=closest[m]+n*R; hit[m]=True; normals[m]=n
        elif col[0]=='sphere':
            _,_,c,_,r=col; v=pts-c; d=np.linalg.norm(v,axis=1); R=r+margin; m=d<R
            if m.any():
                n=v[m]/np.maximum(d[m],1e-9)[:,None]
                pts[m]=c+n*R; hit[m]=True; normals[m]=n
        else:
            _,_,c,axes,radii=col; R=radii+margin
            local=(pts-c)@axes; q=local/R; nq=np.linalg.norm(q,axis=1); m=nq<1.0
            if m.any():
                # radial-ray projection onto ellipsoid, then normal from gradient
                new_local=local[m]/np.maximum(nq[m],1e-9)[:,None]
                pts[m]=c+new_local@axes.T
                g=(new_local/(R*R))@axes.T; g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
                hit[m]=True; normals[m]=g
    return pts,hit,normals

def push_out_biased(points,world,margin=0.0,back_dir=None):
    """push_out with back-side exit bias for deeply buried points (tunneled guide):
    exit direction blended toward character back so cloth leaves on the back side."""
    pts,hit,normals=push_out(points,world,margin)
    if back_dir is None: return pts,hit,normals
    # second pass: points that were deep inside a capsule get re-projected
    for col in world:
        if col[0]!='capsule': continue
        _,_,a,b,r=col; R=r+margin
        d,closest,_=seg_dist(points,a,b)
        deep=d<0.45*R
        if not deep.any(): continue
        n=(points[deep]-closest[deep])/np.maximum(d[deep],1e-9)[:,None]
        n=n+1.4*np.asarray(back_dir)[None,:]
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        cand=closest[deep]+n*R
        # only accept if it does not worsen other colliders much
        dep_old,_=penetration(pts[deep],world,margin)
        dep_new,_=penetration(cand,world,margin)
        acc=dep_new<=dep_old+0.01
        idx=np.where(deep)[0][acc]
        pts[idx]=cand[acc]; normals[idx]=n[acc]; hit[idx]=True
    pts,hit2,normals2=push_out(pts,world,margin)
    return pts,hit|hit2,np.where(hit2[:,None],normals2,normals)

def penetration_push(points,world,margin=0.0,back_dir=None):
    """depth, push-out vector to surface+margin (deepest collider), which."""
    depth=np.zeros(len(points)); push=np.zeros_like(points,dtype=np.float64)
    which=np.full(len(points),-1)
    for ci,col in enumerate(world):
        if col[0]=='capsule':
            _,_,a,b,r=col; R=r+margin
            cen=(a+b)/2; bound=np.linalg.norm(b-a)/2+R
            cand=np.linalg.norm(points-cen,axis=1)<bound
            dep=np.full(len(points),-1.0); pv=np.zeros_like(points,dtype=np.float64)
            if cand.any():
                d,closest,_=seg_dist(points[cand],a,b); dep[cand]=R-d
                n=(points[cand]-closest)/np.maximum(d,1e-9)[:,None]
                if back_dir is not None:
                    deep=d<0.55*R
                    if deep.any():
                        nb=n[deep]+1.4*np.asarray(back_dir)[None,:]
                        nb/=np.maximum(np.linalg.norm(nb,axis=1,keepdims=True),1e-9)
                        n[deep]=nb
                pv[cand]=n*np.maximum(dep[cand],0)[:,None]
        elif col[0]=='sphere':
            _,_,c,_,r=col; v=points-c; d=np.linalg.norm(v,axis=1); dep=(r+margin)-d
            pv=v/np.maximum(d,1e-9)[:,None]*np.maximum(dep,0)[:,None]
        else:
            _,_,c,axes,radii=col; R=radii+margin
            local=(points-c)@axes; q=local/R; nq=np.linalg.norm(q,axis=1)
            dep=np.where(nq<1.0,np.linalg.norm(points-c,axis=1)*(1.0/np.maximum(nq,1e-9)-1.0),-1.0)
            target=c+(local/np.maximum(nq,1e-9)[:,None])@axes.T
            pv=np.where((dep>0)[:,None],target-points,0.0)
        m=dep>depth; depth[m]=dep[m]; push[m]=pv[m]; which[m]=ci
    return depth,push,which
