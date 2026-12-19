"""Local Fast/Model rebuild (round7 originals swept Dec19). Validated against
round8 metrics.json before use. API mirrors usage in core8/metrics8/render8."""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from glb_lib import load_glb, accessor

def quat_mat(q):
    x,y,z,w=q; n=np.sqrt(x*x+y*y+z*z+w*w)+1e-12; x,y,z,w=x/n,y/n,z/n,w/n
    return np.array([
        [1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
        [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
        [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def trs(t,r,s):
    M=np.eye(4); M[:3,:3]=quat_mat(r)*np.array(s)[None,:]; M[:3,3]=t; return M
def slerp(q0,q1,f):
    d=float(np.dot(q0,q1))
    if d<0: q1=-q1; d=-d
    if d>0.9995:
        q=q0+f*(q1-q0); return q/(np.linalg.norm(q)+1e-12)
    th=np.arccos(np.clip(d,-1,1)); s=np.sin(th)
    return (np.sin((1-f)*th)*q0+np.sin(f*th)*q1)/s

class Rig:
    def __init__(self,model):
        self.m=model; self.name2idx={n.get('name'):i for i,n in enumerate(model.js['nodes'])}
    def clip(self,name):
        for a in self.m.js['animations']:
            if a['name']==name: return a
        raise KeyError(name)
    def pose(self,anim,t):
        return self.m._pose(anim,t)

class Fast:
    def __init__(self,path):
        self.js,self.bin=load_glb(path); js=self.js
        self.rig=Rig(self)
        self.skin_joints=js['skins'][0]['joints']
        self.joint_names=[js['nodes'][j].get('name') for j in self.skin_joints]
        ibm=accessor(js,self.bin,js['skins'][0]['inverseBindMatrices']).astype(float)
        self.ibm=ibm.reshape(-1,4,4).transpose(0,2,1)  # column-major -> row
        self.meshes=[]
        for mi,m in enumerate(js['meshes']):
            p=m['primitives'][0]; at=p['attributes']
            d={'pos':accessor(js,self.bin,at['POSITION']).astype(float),
               'nor':accessor(js,self.bin,at['NORMAL']).astype(float),
               'idx':accessor(js,self.bin,p['indices']).astype(int).reshape(-1,3),
               'J':accessor(js,self.bin,at['JOINTS_0']).astype(int),
               'W':accessor(js,self.bin,at['WEIGHTS_0']).astype(float),
               'targets':[accessor(js,self.bin,tg['POSITION']).astype(float)
                          for tg in p.get('targets',[])]}
            d['color']=self._color(mi,p,at)
            self.meshes.append(d)
        self.node_mesh={i:n['mesh'] for i,n in enumerate(js['nodes']) if 'mesh' in n}
        self._anim_cache={}
    def _color(self,mi,p,at):
        js=self.js; n=len(accessor(js,self.bin,at['POSITION']))
        mat=js['materials'][p['material']] if 'material' in p else {}
        pbr=mat.get('pbrMetallicRoughness',{})
        base=np.array(pbr.get('baseColorFactor',[1,1,1,1])[:3],float)
        tex=pbr.get('baseColorTexture')
        if tex is None or 'TEXCOORD_0' not in at:
            return np.tile(base,(n,1))
        try:
            from PIL import Image
            import io
            img_idx=js['textures'][tex['index']]['source']
            bv=js['bufferViews'][js['images'][img_idx]['bufferView']]
            raw=bytes(self.bin[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']])
            im=np.asarray(Image.open(io.BytesIO(raw)).convert('RGB')).astype(float)/255.0
            uv=accessor(js,self.bin,at['TEXCOORD_0']).astype(float)
            u=np.clip((uv[:,0]%1.0)*(im.shape[1]-1),0,im.shape[1]-1).astype(int)
            v=np.clip((uv[:,1]%1.0)*(im.shape[0]-1),0,im.shape[0]-1).astype(int)
            return im[v,u]*base[None,:]
        except Exception:
            return np.tile(base,(n,1))
    def _anim_data(self,anim):
        key=id(anim)
        if key in self._anim_cache: return self._anim_cache[key]
        chans=[]
        for ch in anim['channels']:
            s=anim['samplers'][ch['sampler']]
            times=accessor(self.js,self.bin,s['input']).flatten().astype(float)
            vals=accessor(self.js,self.bin,s['output']).astype(float)
            if ch['target']['path']=='weights':  # SCALAR flattened: keys x targets
                node=ch['target']['node']; mi=self.js['nodes'][node].get('mesh')
                nt=len(self.js['meshes'][mi]['primitives'][0].get('targets',[])) if mi is not None else 1
                vals=vals.reshape(-1,max(nt,1))
            chans.append((ch['target']['node'],ch['target']['path'],
                          s.get('interpolation','LINEAR'),times,vals))
        dur=max(float(c[3].max()) for c in chans) if chans else 0.0
        self._anim_cache[key]=(chans,dur); return chans,dur
    def _sample(self,interp,times,vals,t,path):
        if t<=times[0]: return vals[0]
        if t>=times[-1]: return vals[-1]
        i=int(np.searchsorted(times,t)-1); f=(t-times[i])/(times[i+1]-times[i])
        if interp=='STEP': return vals[i]
        if path=='rotation': return slerp(vals[i],vals[i+1],f)
        return vals[i]*(1-f)+vals[i+1]*f
    def _pose(self,anim,t):
        js=self.js; chans,dur=self._anim_data(anim)
        local={}
        for i,n in enumerate(js['nodes']):
            local[i]=[np.array(n.get('translation',[0,0,0]),float),
                      np.array(n.get('rotation',[0,0,0,1]),float),
                      np.array(n.get('scale',[1,1,1]),float)]
        mw={}
        for node,path,interp,times,vals in chans:
            v=self._sample(interp,times,vals,t,path)
            if path=='translation': local[node][0]=v
            elif path=='rotation': local[node][1]=v
            elif path=='scale': local[node][2]=v
            elif path=='weights': mw[node]=v
        world={}
        def walk(i,parent):
            M=parent@trs(*local[i]); world[i]=M
            for c in js['nodes'][i].get('children',[]): walk(c,M)
        for r in js['scenes'][js.get('scene',0)]['nodes']: walk(r,np.eye(4))
        return world,mw
    def pose_at(self,clip,t):
        return self._pose(self.rig.clip(clip),t)
    def clip(self,name):
        anim=self.rig.clip(name); chans,dur=self._anim_data(anim)
        N=int(round(dur*30)); times=np.arange(N+1)/30.0
        return times,anim
    def joint_matrices(self,world):
        return np.array([world[j]@self.ibm[k] for k,j in enumerate(self.skin_joints)])
    def frames_JM(self,clip,step=1):
        anim=self.rig.clip(clip); chans,dur=self._anim_data(anim)
        N=int(round(dur*30))
        for fi in range(0,N,step):
            world,mw=self._pose(anim,fi/30.0)
            yield fi,self.joint_matrices(world)
    def skin(self,mi,JM,delta=None,subset=None):
        d=self.meshes[mi]
        pos=d['pos'] if delta is None else d['pos']+delta
        nor=d['nor']
        if subset is not None:
            pos=pos[subset]; nor=nor[subset]; J=d['J'][subset]; W=d['W'][subset]
        else:
            J=d['J']; W=d['W']
        M=np.einsum('nc,ncij->nij',W,JM[J])
        out=np.einsum('nij,nj->ni',M[:,:3,:3],pos)+M[:,:3,3]
        nout=np.einsum('nij,nj->ni',M[:,:3,:3],nor)
        nout/=np.linalg.norm(nout,axis=1,keepdims=True)+1e-12
        return out,nout

Model=Fast
