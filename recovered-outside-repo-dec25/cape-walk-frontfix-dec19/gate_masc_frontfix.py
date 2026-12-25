#!/usr/bin/env python3
"""Measured gate for walk_default_masc / idle_default_masc: sole contact per
gait phase, planted-pivot skate vs ground speed, pitch limits, masculine
metrics vs old walk_default_ik, loop continuity, aliases, campy kept."""
import sys,json,math
sys.path.insert(0,"/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA")
import numpy as np
from glb_lib import load,Rig
GLB="/home/hatch/workspace/cape-walk-cape-fix-dec19/../cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-frontfix.glb"
g,BIN=load(GLB); rig=Rig(g,BIN); idx=rig.idx
HEEL=np.array([0,-0.132,0.067]); BALL=np.array([0,-0.132,-0.141]); TIP=np.array([0,-0.132,-0.221])
TIP_TOE=np.array([0,-0.014,-0.080])  # tip rel toe joint
SPEED=1.12; T=56/60; S=0.62
def frames(name,N):
 clip,chan=rig.clip_chan(name); dur=max(v[0][-1] for v in chan.values())
 out=[]
 for k in range(N):
  t=dur*k/N; Wq,Wp=rig.fk(chan,t); r={"t":t,"ph":(t/dur)%1.0,"hips":Wp[idx["Hips"]]}
  l,rr=Wp[idx["LeftUpLeg"]],Wp[idx["RightUpLeg"]]; v=rr-l
  r["pelvis_roll"]=math.degrees(math.atan2(v[1],abs(v[0])))
  r["pelvis_yaw"]=math.degrees(math.atan2(v[2],abs(v[0])))
  for side in ("Left","Right"):
   dq=Wq[idx[side+"Foot"]]*rig.restW_q[idx[side+"Foot"]].inv()
   a=Wp[idx[side+"Foot"]]
   r[side+"_ankle"]=a; r[side+"_heel"]=a+dq.apply(HEEL); r[side+"_ball"]=a+dq.apply(BALL)
   dtq=Wq[idx[side+"ToeBase"]]*rig.restW_q[idx[side+"ToeBase"]].inv()
   r[side+"_tip"]=Wp[idx[side+"ToeBase"]]+dtq.apply(TIP_TOE)
   r[side+"_pitch"]=math.degrees(math.atan2((a+dq.apply(TIP))[1]-r[side+"_heel"][1],
                                            abs((a+dq.apply(TIP))[2]-r[side+"_heel"][2])))
   sh,el,ha=Wp[idx[side+"Arm"]],Wp[idx[side+"ForeArm"]],Wp[idx[side+"Hand"]]
   r[side+"_hand_z"]=ha[2]-sh[2]
   a1=(sh-el)/np.linalg.norm(sh-el); a2=(ha-el)/np.linalg.norm(ha-el)
   r[side+"_elbow"]=math.degrees(math.acos(np.clip(a1@a2,-1,1)))
   hip,knee,ank=Wp[idx[side+"UpLeg"]],Wp[idx[side+"Leg"]],a
   b1=(hip-knee)/np.linalg.norm(hip-knee); b2=(ank-knee)/np.linalg.norm(ank-knee)
   r[side+"_knee"]=math.degrees(math.acos(np.clip(b1@b2,-1,1)))
  out.append(r)
 return clip,dur,out
def pp(rows,k): v=np.array([r[k] for r in rows]); return float(v.max()-v.min())
res={"glb":GLB}
clip,dur,rows=frames("walk_default_masc",480)
res["walk"]={"duration_s":dur,"speed_mps":SPEED}
hips=np.array([r["hips"] for r in rows])
res["walk"]["hips_x_sway_pp_m"]=float(hips[:,0].max()-hips[:,0].min())
res["walk"]["hips_y_bob_pp_m"]=float(hips[:,1].max()-hips[:,1].min())
res["walk"]["pelvis_roll_pp_deg"]=pp(rows,"pelvis_roll")
res["walk"]["pelvis_yaw_pp_deg"]=pp(rows,"pelvis_yaw")
la=np.array([r["Left_ankle"] for r in rows]); ra=np.array([r["Right_ankle"] for r in rows])
res["walk"]["ankle_x_separation_mean_m"]=float(np.abs(la[:,0]-ra[:,0]).mean())
res["walk"]["ankle_x_separation_min_m"]=float(np.abs(la[:,0]-ra[:,0]).min())
fails=[]
for side,off in (("Left",0.0),("Right",0.5)):
 ph=np.array([(r["ph"]+off)%1.0 for r in rows])
 heel=np.array([r[side+"_heel"] for r in rows]); ball=np.array([r[side+"_ball"] for r in rows])
 tip=np.array([r[side+"_tip"] for r in rows]); pitch=np.array([r[side+"_pitch"] for r in rows])
 d={}
 for label,mask,pts in [("loading_heel",ph<0.10,heel),("flat_heel",(ph>=0.10)&(ph<0.42),heel),
                        ("flat_ball",(ph>=0.10)&(ph<0.42),ball),("flat_tip",(ph>=0.10)&(ph<0.42),tip),
                        ("heelrise_ball",(ph>=0.42)&(ph<S),ball),("heelrise_tip",(ph>=0.42)&(ph<S),tip)]:
  d[label+"_y_maxabs_m"]=float(np.abs(pts[mask,1]).max())
  if d[label+"_y_maxabs_m"]>0.010: fails.append(f"{side} {label} sole y {d[label+'_y_maxabs_m']:.3f}")
 d["flat_pitch_maxabs_deg"]=float(np.abs(pitch[(ph>=0.10)&(ph<0.42)]).max())
 if d["flat_pitch_maxabs_deg"]>3: fails.append(f"{side} flat pitch")
 d["pitch_range_deg"]=[float(pitch.min()),float(pitch.max())]
 if pitch.min()<-42 or pitch.max()>20: fails.append(f"{side} pitch limits {d['pitch_range_deg']}")
 # skate: planted pivot z velocity rel root must equal +SPEED during contact
 dt=dur/480
 for label,mask,pts in [("loading_heel",(ph>0.01)&(ph<0.09),heel),
                        ("flat_heel",(ph>0.11)&(ph<0.41),heel),
                        ("heelrise_ball",(ph>0.43)&(ph<S-0.01),ball)]:
  vel=((np.roll(pts[:,2],-1)-np.roll(pts[:,2],1))/(2*dt))[mask]
  d[label+"_skate_err_max_mps"]=float(np.abs(vel-SPEED).max())
  if d[label+"_skate_err_max_mps"]>0.08: fails.append(f"{side} {label} skate {d[label+'_skate_err_max_mps']:.3f}")
 # swing toe clearance (middle 70% of swing)
 sw=(ph>S+0.05)&(ph<0.95)
 d["swing_tip_clearance_min_m"]=float(tip[sw,1].min())
 if d["swing_tip_clearance_min_m"]<0.012: fails.append(f"{side} toe clearance {d['swing_tip_clearance_min_m']:.3f}")
 d["sole_y_min_m"]=float(min(heel[:,1].min(),ball[:,1].min(),tip[:,1].min()))
 if d["sole_y_min_m"]<-0.010: fails.append(f"{side} sole sink {d['sole_y_min_m']:.3f}")
 d["hand_z_swing_pp_m"]=pp(rows,side+"_hand_z")
 d["elbow_deg_range"]=[float(min(r[side+"_elbow"] for r in rows)),float(max(r[side+"_elbow"] for r in rows))]
 knee=np.array([r[side+"_knee"] for r in rows])
 d["knee_stance_range_deg"]=[float(knee[ph<S].min()),float(knee[ph<S].max())]
 d["knee_swing_min_deg"]=float(knee[ph>=S].min())
 if knee.max()>178: fails.append(f"{side} knee hyperextension {knee.max():.1f}")
 res["walk"][side]=d
if res["walk"]["hips_x_sway_pp_m"]>0.04: fails.append("hip sway too big")
if res["walk"]["pelvis_roll_pp_deg"]>9: fails.append("pelvis roll too big")
if res["walk"]["ankle_x_separation_min_m"]<0.18: fails.append("stance too narrow")
for side in ("Left","Right"):
 if res["walk"][side]["hand_z_swing_pp_m"]<0.35: fails.append(f"{side} arm swing weak")
# idle
clip2,dur2,irows=frames("idle_default_masc",240)
res["idle"]={"duration_s":dur2}
for side in ("Left","Right"):
 heel=np.array([r[side+"_heel"] for r in irows]); tip=np.array([r[side+"_tip"] for r in irows])
 ank=np.array([r[side+"_ankle"] for r in irows]); pitch=np.array([r[side+"_pitch"] for r in irows])
 res["idle"][side]={"heel_y_maxabs_m":float(np.abs(heel[:,1]).max()),"tip_y_maxabs_m":float(np.abs(tip[:,1]).max()),
  "pitch_maxabs_deg":float(np.abs(pitch).max()),"ankle_x_mean":float(ank[:,0].mean()),
  "ankle_move_pp_m":float(np.abs(ank.max(0)-ank.min(0)).max()),
  "elbow_deg_mean":float(np.mean([r[side+"_elbow"] for r in irows]))}
 if res["idle"][side]["heel_y_maxabs_m"]>0.01 or res["idle"][side]["tip_y_maxabs_m"]>0.01: fails.append(f"idle {side} sole not flat on floor")
 if res["idle"][side]["ankle_move_pp_m"]>0.004: fails.append(f"idle {side} foot moves")
# aliases + campy + loop continuity
names=[a["name"] for a in g["animations"]]
res["clips_present"]={n:(n in names) for n in ["walk","idle","walk_default_masc","idle_default_masc",
 "campy_hunched_walk","campy_walk","walk_default_ik","idle_default_ik"]}
by={a["name"]:a for a in g["animations"]}
res["alias_walk_is_masc"]=by["walk"]["channels"]==by["walk_default_masc"]["channels"]
res["alias_idle_is_masc"]=by["idle"]["channels"]==by["idle_default_masc"]["channels"]
for nm in ("walk_default_masc","idle_default_masc"):
 _,chan=rig.clip_chan(nm); dur=max(v[0][-1] for v in chan.values())
 _,p0=rig.fk(chan,0); _,p1=rig.fk(chan,dur)
 res[nm+"_loop_hips_gap_m"]=float(np.linalg.norm(p0[idx["Hips"]]-p1[idx["Hips"]]))
 res[nm+"_loop_ankle_gap_m"]=float(max(np.linalg.norm(p0[idx[s+"Foot"]]-p1[idx[s+"Foot"]]) for s in ("Left","Right")))
res["fails"]=fails; res["PASS"]=not fails
print(json.dumps(res,indent=1))
json.dump(res,open("/home/hatch/workspace/cape-walk-frontfix-dec19/gate_masc_results.json","w"),indent=1)
