import os, numpy as np
from PIL import Image
root=os.path.expanduser("~/workspace/cape-brotherman-fla-dec19")
fails=[]
for f in sorted(os.listdir(root+"/pieces")):
    if not f.endswith(".png"): continue
    a=np.array(Image.open(f"{root}/pieces/{f}"))[:,:,3]
    border=int((a[0]>8).sum()+(a[-1]>8).sum()+(a[:,0]>8).sum()+(a[:,-1]>8).sum())
    # straight runs on alpha edge rows/cols
    edge=(a>128)
    maxrun=0
    for line in list(edge)+list(edge.T):
        d=np.diff(np.concatenate([[0],line.view(np.int8),[0]]))
        starts=np.where(d==1)[0]; ends=np.where(d==-1)[0]
        if len(starts): maxrun=max(maxrun,int((ends-starts).max()))
    print(f,"border",border,"maxrun",maxrun,"alpha_px",int((a>8).sum()))
    if border>0: fails.append(f)
print("GATE", "FAIL "+str(fails) if fails else "PASS border=0 all pieces")
