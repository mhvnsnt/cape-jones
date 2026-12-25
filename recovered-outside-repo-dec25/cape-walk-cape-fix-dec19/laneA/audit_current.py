import sys,json,math
sys.path.insert(0,"/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA")
import numpy as np
from glb_lib import *
g,BIN=load(); rig=Rig(g,BIN); idx=rig.idx
# sole offsets in world at rest (facing -Z): heel back +Z, toe tip -Z
HEEL=np.array([0,-0.132,0.067]); BALL=np.array([0,-0.132,-0.141]); TIP=np.array([0,-0.132,-0.221])
def sole_pts(Wq,Wp,side):
 # foot world orientation relative rest: apply delta to rest offsets
 dq=Wq[idx[side+"Foot"]]*rig.restW_q[idx[side+"Foot"]].inv()
 a=Wp[idx[side+"Foot"]]
 return a+dq.apply(HEEL),a+dq.apply(BALL),a+dq.apply(TIP),dq
def audit(name):
 clip,chan=rig.clip_chan(name)
 T=max(v[0][-1] for v in chan.values()); N=240
 rows=[]
 for k in range(N):
  t=T*k/N; Wq,Wp=rig.fk(chan,t)
  r={"t":t}
  r["hips"]=Wp[idx["Hips"]]
  # pelvis roll/yaw from upleg line
  l=Wp[idx["LeftUpLeg"]]; rr=Wp[idx["RightUpLeg"]]; v=rr-l
  r["pelvis_roll"]=math.degrees(math.atan2(v[1],abs(v[0])))
  r["pelvis_yaw"]=math.degrees(math.atan2(v[2],abs(v[0])))
  ls=Wp[idx["LeftArm"]]; rs=Wp[idx["RightArm"]]; sv=rs-ls
  r["shoulder_yaw"]=math.degrees(math.atan2(sv[2],abs(sv[0])))
  for side in ("Left","Right"):
   heel,ball,tip,dq=sole_pts(Wq,Wp,side)
   r[side+"_heel"]=heel; r[side+"_ball"]=ball; r[side+"_tip"]=tip
   r[side+"_ankle"]=Wp[idx[side+"Foot"]]
   # sole pitch: toe-up positive = tip above heel line
   r[side+"_pitch"]=math.degrees(math.atan2(tip[1]-heel[1],abs(tip[2]-heel[2])))
   # arm swing: hand z rel shoulder, elbow angle
   sh,el,ha=Wp[idx[side+"Arm"]],Wp[idx[side+"ForeArm"]],Wp[idx[side+"Hand"]]
   r[side+"_hand_z"]=ha[2]-sh[2]; r[side+"_hand_x_out"]=abs(ha[0]-sh[0])
   a1=(sh-el)/np.linalg.norm(sh-el); a2=(ha-el)/np.linalg.norm(ha-el)
   r[side+"_elbow"]=math.degrees(math.acos(np.clip(a1@a2,-1,1)))
   # knee angle
   hip,knee,ank=Wp[idx[side+"UpLeg"]],Wp[idx[side+"Leg"]],Wp[idx[side+"Foot"]]
   b1=(hip-knee)/np.linalg.norm(hip-knee); b2=(ank-knee)/np.linalg.norm(ank-knee)
   r[side+"_knee"]=math.degrees(math.acos(np.clip(b1@b2,-1,1)))
  rows.append(r)
 def amp(key): 
  v=np.array([r[key] for r in rows]); return float(v.max()-v.min())
 def rng(key):
  v=np.array([r[key] for r in rows]); return [float(v.min()),float(v.max())]
 hips=np.array([r["hips"] for r in rows])
 out={"clip":name,"duration_s":float(T),"extras":clip.get("extras"),
  "hips_x_sway_pp_m":float(hips[:,0].max()-hips[:,0].min()),
  "hips_y_bob_pp_m":float(hips[:,1].max()-hips[:,1].min()),"hips_y_range": [float(hips[:,1].min()),float(hips[:,1].max())],
  "pelvis_roll_pp_deg":amp("pelvis_roll"),"pelvis_yaw_pp_deg":amp("pelvis_yaw"),"shoulder_yaw_pp_deg":amp("shoulder_yaw")}
 for side in ("Left","Right"):
  ank=np.array([r[side+"_ankle"] for r in rows]); heel=np.array([r[side+"_heel"] for r in rows]); tip=np.array([r[side+"_tip"] for r in rows]); ball=np.array([r[side+"_ball"] for r in rows])
  pitch=np.array([r[side+"_pitch"] for r in rows])
  # stance approx: lowest sole point <0.03
  low=np.minimum(heel[:,1],tip[:,1]); stance=low<0.03
  out[side]={"ankle_z_excursion_m":float(ank[:,2].max()-ank[:,2].min()),
   "ankle_x_mean":float(ank[:,0].mean()),"ankle_x_range":[float(ank[:,0].min()),float(ank[:,0].max())],
   "sole_pitch_deg_range":[float(pitch.min()),float(pitch.max())],
   "stance_frames_frac":float(stance.mean()),
   "stance_pitch_mean_deg":float(pitch[stance].mean()) if stance.any() else None,
   "stance_heel_y_mean":float(heel[stance,1].mean()) if stance.any() else None,
   "stance_tip_y_mean":float(tip[stance,1].mean()) if stance.any() else None,
   "stance_tip_minus_heel_y_mean":float((tip[stance,1]-heel[stance,1]).mean()) if stance.any() else None,
   "heel_y_min":float(heel[:,1].min()),"tip_y_min":float(tip[:,1].min()),"ball_y_min":float(ball[:,1].min()),
   "hand_z_swing_pp_m":amp(side+"_hand_z"),"elbow_deg_range":rng(side+"_elbow"),"knee_deg_range":rng(side+"_knee")}
 # step width: ankle x separation when both low / mean abs
 la=np.array([r["Left_ankle"] for r in rows]); ra=np.array([r["Right_ankle"] for r in rows])
 out["ankle_x_separation_mean_m"]=float(np.abs(la[:,0]-ra[:,0]).mean())
 out["ankle_x_separation_min_m"]=float(np.abs(la[:,0]-ra[:,0]).min())
 out["crossover_frames"]=int(np.sum(la[:,0]>ra[:,0]))  # left ankle right of right ankle (left is -X)
 return out
res={n:audit(n) for n in ["walk_default_r7","walk_default_ik","idle_default_r7","idle_default_ik","walk_legacy_hunched_option"]}
print(json.dumps(res,indent=1,default=str))
json.dump(res,open("/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA/audit_current.json","w"),indent=1,default=str)
