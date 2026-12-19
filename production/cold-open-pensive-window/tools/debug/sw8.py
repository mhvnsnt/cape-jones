import sys; sys.path.insert(0,'tools')
import numpy as np, cj_sit_rig as R, cv2, itertools
rig=R.steeple_rig()
def ev(ht, dx, wy, ty, eo):
    R._STEEPLE_CACHE.clear()
    v=dict(hand_tip=ht, wL=(703-dx,wy), wR=(703+dx,wy), tL=(701,ty), tR=(705,ty), eL=(703-dx-125-eo,wy+95), eR=(703+dx+120+eo,wy+100))
    rot,sc,sh,info=R.steeple_solution(rig,key='x',**v)
    m=rig.pose(rot=rot,scale=sc)
    ms=[cv2.warpAffine((rig.img[p][...,3]>0.5).astype(np.uint8),m[p][:2],(1500,1500),flags=cv2.INTER_NEAREST) for p in ('handL','handR')]
    ov=(ms[0]&ms[1]).sum()
    # touching: dilate one by 3 and intersect
    touch=(cv2.dilate(ms[0],np.ones((5,5),np.uint8))&ms[1]).sum()
    ys=np.where(ms[0].any(1)|ms[1].any(1))[0]
    # gap width at mid-height of hands
    mid=int((ys.min()+ys.max())/2)
    xl=np.where(ms[0][mid])[0]; xr=np.where(ms[1][mid])[0]
    gap=(xr.min()-xl.max()) if len(xl) and len(xr) else -99
    return ov,touch,gap,info
best=[]
for ht in [(0.40,0.03),(0.30,0.05),(0.2,0.1)]:
  for dx in (60,75,90,105):
    for wy in (540,560):
      ov,t,g,info=ev(ht,dx,wy,372,0)
      b=max(abs(info['L']['wrist_bend']),abs(info['R']['wrist_bend']))
      print(ht,dx,wy,'ov',ov,'touch',t,'gap',g,'bend',round(b,1),'tip',round(info['L']['tip_gap'],1),round(info['R']['tip_gap'],1))
