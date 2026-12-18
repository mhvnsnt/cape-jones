import bpy,sys,math,numpy as np
exec(open('/home/user/work/scripts/cj_shoulder_measure.py').read().split("res={}")[0].replace("glb,out=sys.argv[-2],sys.argv[-1]","glb,out='/home/user/work/out/step3c.blend','/tmp/x.json'"))
gi={g.index:g.name for g in body.vertex_groups}
dom=[]
for v in body.data.vertices:
    gs=sorted(v.groups,key=lambda g:-g.weight); dom.append(gi[gs[0].group] if gs else '-')
dom=np.array(dom)
a=bpy.data.actions['react_laugh']; arm.animation_data.action=a
for f in (40,58,70):
    sc.frame_set(f); dg.update(); c,_=mesh(); A=area(c,T)
    for s in ('Left','Right'):
        m=reg[s]&(A/A0<0.5); J=np.array(AW@arm.data.bones[s+'Arm'].head_local); cen=c0[T[m]].mean(1)-J
        from collections import Counter
        print('W',f,s,m.sum(),Counter(dom[T[m][:,0]]).most_common(4),'dz mean',cen[:,2].mean().round(3) if m.sum() else 0,'dy',cen[:,1].mean().round(3) if m.sum() else 0,'dx',cen[:,0].mean().round(3) if m.sum() else 0)
