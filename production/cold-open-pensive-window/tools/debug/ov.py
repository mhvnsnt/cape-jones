import sys, json; sys.path.insert(0,'tools')
import numpy as np, cj_sit_rig as R, cv2
v=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
R._STEEPLE_CACHE.clear()
rig=R.steeple_rig()
rot,sc,sh,info=R.steeple_solution(rig,key='o',**v)
m=rig.pose(rot=rot,scale=sc)
def mask(pid):
    a=rig.img[pid][...,3]; h,w=a.shape
    M=m[pid][:2]
    return cv2.warpAffine((a>0.5).astype(np.uint8),M,(1500,1500),flags=cv2.INTER_NEAREST)
mL,mR=mask('handL'),mask('handR')
tip=min(rig.point(m,'handL',*R.STEEPLE['hand_tip'])[1],rig.point(m,'handR',*R.STEEPLE['hand_tip'])[1])
ov=(mL&mR); ys,xs=np.where(ov)
print('info',{k:{a:round(b,1) for a,b in d.items()} for k,d in info.items()})
print('tip y',round(tip),'overlap px',ov.sum(),'lowest overlap y',ys.max() if len(ys) else None, 'below tip+40:',(ys>tip+40).sum())
