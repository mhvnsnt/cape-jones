import sys, json; sys.path.insert(0,'tools')
import numpy as np, cj_sit_rig as R
from PIL import Image, ImageDraw
v=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
R._STEEPLE_CACHE.clear()
st=dict(R.STEEPLE,**v)
rig=R.steeple_rig()
rot,sc,sh,info=R.steeple_solution(rig,key='d',**{k:x for k,x in v.items() if k!='fa_len'})
m=rig.pose(rot=rot,scale=sc)
cv=np.zeros((1500,1100,4),np.float32)
R.draw_rig(cv,rig,m,np.eye(3),order=R.STEEPLE_ORDER)
im=(np.clip(cv[...,:3]/np.maximum(cv[...,3:4],1e-4),0,1)*255).astype(np.uint8)
bg=np.full_like(im,140); a=cv[...,3:4]; out=Image.fromarray((im*a+bg*(1-a)).astype(np.uint8))
d=ImageDraw.Draw(out)
for s,c in (("L",(255,0,0)),("R",(0,120,255))):
    S=rig.point(m,f"upperArm{s}",0.5,0); E=rig.point(m,f"forearm{s}",*rig.fa_pts[s][0]); W=rig.point(m,f"forearm{s}",*rig.fa_pts[s][1])
    Hw=rig.point(m,f"hand{s}",*rig.hand_wrist); T=rig.point(m,f"hand{s}",*st['hand_tip'])
    d.line([tuple(S),tuple(E),tuple(W)],fill=c,width=4); d.line([tuple(Hw),tuple(T)],fill=c,width=2)
    for P in (S,E,W,T): d.ellipse([P[0]-7,P[1]-7,P[0]+7,P[1]+7],outline=c,width=3)
    print(s,"S",S.round(),"E",E.round(),"W",W.round(),"T",T.round())
print(info)
out.crop((380,220,1000,840)).save('/tmp/dbg.png')
