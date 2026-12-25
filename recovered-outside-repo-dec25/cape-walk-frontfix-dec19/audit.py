import sys, math, numpy as np
sys.path.insert(0,"/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA")
from glb_lib import load,Rig
for path in ["/home/hatch/workspace/cape-walk-cape-fix-dec19/out/cape-jones-spawn-walkmasc-capecloth.glb"]:
 g,B=load(path); r=Rig(g,B); idx=r.idx
 print(path, [a['name'] for a in g['animations']])
 print("rest positions")
 for n in ["Hips","Spine","Spine1","Spine2","Neck","Head","LeftShoulder","LeftArm","LeftForeArm","LeftHand","RightShoulder","RightArm","RightForeArm","RightHand","LeftUpLeg","RightUpLeg"]:
  print(n, np.round(r.restW_p[idx[n]],3), "scale",r.rest_s[idx[n]])
 def stats(clip):
  _,ch=r.clip_chan(clip); dur=max(v[0][-1] for v in ch.values())
  rows=[]
  for k in range(97):
   t=dur*k/96; Wq,Wp=r.fk(ch,t)
   def P(n): return Wp[idx[n]]
   row={}
   for pair in [("shoulder","LeftArm","RightArm"),("elbow","LeftForeArm","RightForeArm"),("wrist","LeftHand","RightHand"),("hip","LeftUpLeg","RightUpLeg")]:
    row[pair[0]+"_w"]=abs(P(pair[1])[0]-P(pair[2])[0])
   for s in ["Left","Right"]:
    ua=P(s+"ForeArm")-P(s+"Arm"); fa=P(s+"Hand")-P(s+"ForeArm")
    row[s+"_ua_len"]=np.linalg.norm(ua); row[s+"_fa_len"]=np.linalg.norm(fa)
    # frontal abduction: angle from straight down in XY plane, signed outward (+ = away from spine)
    out = 1 if P(s+"Arm")[0]>0 else -1
    row[s+"_ua_abd"]=math.degrees(math.atan2(out*ua[0],-ua[1]))
    row[s+"_fa_abd"]=math.degrees(math.atan2(out*fa[0],-fa[1]))
    row[s+"_elbow_x_rel_sh"]=out*(P(s+"ForeArm")[0]-P(s+"Arm")[0])
    row[s+"_wrist_x_rel_sh"]=out*(P(s+"Hand")[0]-P(s+"Arm")[0])
    row[s+"_wrist_z"]=P(s+"Hand")[2]
   row["spine2_y"]=P("Spine2")[1]; row["hips_y"]=P("Hips")[1]
   rows.append(row)
  print("\n",clip,"dur",round(dur,3))
  for key in rows[0]:
   v=np.array([x[key] for x in rows]); print(f" {key:22s} mean {v.mean():.3f} min {v.min():.3f} max {v.max():.3f}")
 for c in ["idle_default_r7","walk_default_r7","idle_default_masc","walk_default_masc","walk","idle","campy_hunched_walk"]:
  if any(a['name']==c for a in g['animations']): stats(c)
 # mesh extents rest (bind) per mesh, torso band widths bind
 from glb_lib import acc
 for mi,m in enumerate(g['meshes']):
  pr=m['primitives'][0]; pos=acc(g,B,pr['attributes']['POSITION'])
  print("mesh",mi,m.get('name'),"node?",[i for i,n in enumerate(g['nodes']) if n.get('mesh')==mi],"targets",len(pr.get('targets',[])),"extent",np.round(pos.max(0)-pos.min(0),3),"min",np.round(pos.min(0),3),"max",np.round(pos.max(0),3))
