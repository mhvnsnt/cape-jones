import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core8 import *
import numpy as np
from scipy.spatial import cKDTree
t0=time.time(); core=Core()
base=np.load(OUT+'/reports/shared_smooth30.npy')*0.55
J,W=core.reskin(fmax=0.5)
groups={'hunched':['idle_r6_clothsim','talk_gesture_r6_clothsim','walk_default_r6','run_r6_clothsim'],
        'upright':['walk_default_r7','idle_default_r7']}
pin=np.clip((core.pos[:,1]-1.10)/0.15,0,1)
sub=core.att[::3]
def smooth_dirs(d,anchor_idx):
    full=np.zeros_like(core.pos); full[anchor_idx]=d
    for _ in range(60):
        full=full+0.5*(core.L@full-full)*pin[:,None]
        full[anchor_idx]=0.65*full[anchor_idx]+0.35*d
    n=np.linalg.norm(full,axis=1,keepdims=True); return full/np.maximum(n,1e-9)
dirs={}
for g,clips in groups.items():
    acc=np.zeros((len(sub),3)); cnt=0
    for clip in clips:
        frames=core.frames(clip)
        for k in range(0,len(frames),max(1,len(frames)//4)):
            fi,JM,bp,bn=frames[k]
            cp=core.skin_cape(JM,base,sub,J,W)
            dist,ii=cKDTree(bp[::2]).query(cp,workers=2); n=bn[::2][ii]
            M=core.skin_M(JM,sub,J,W)
            x=np.linalg.solve(M,n[:,:,None])[:,:,0]
            x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-12
            acc+=x; cnt+=1
        print(g,clip,round(time.time()-t0),flush=True)
    d=acc/cnt; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12
    dirs[g]=smooth_dirs(d,sub)
    np.save(f'{OUT}/reports/dirs_{g}.npy',dirs[g])
    print(g,'dir att mean',dirs[g][core.att].mean(0).round(3),flush=True)
out=np.load(OUT+'/reports/dirs_outward.npy'); dd=np.load(OUT+'/reports/dirs_delta.npy')
for a in dirs:
    for bname,b in [('outward',out),('delta',dd)]+[(k,v) for k,v in dirs.items()]:
        cos=np.einsum('ij,ij->i',dirs[a][core.att],b[core.att])
        print(a,'vs',bname,'cos mean/med/p10',round(float(cos.mean()),3),round(float(np.median(cos)),3),round(float(np.percentile(cos,10)),3))
