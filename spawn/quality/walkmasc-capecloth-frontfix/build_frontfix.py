#!/usr/bin/env python3
"""Masculine walk/idle rebuild for Cape Jones (parametric, labelled) with true
floor-tracking bake: heel strike -> flat foot -> heel rise/toe-off, planted
pivot moves backward at exactly ground speed during contact (no skate),
sole contact measured by gate_masc.py. Replaces feminine CMU 02_01-derived
walk_default_ik (heel-standing sole pitch +34deg) as default walk/idle.
Campy hunched option untouched. Upper-body base pose = idle_default_r7 mean
(arms down, upright); fingers/jaw/cape/morph channels phase-resampled from
walk_default_r7 / idle_default_r7. Legs: two-bone IK to ankle targets whose
trajectory is defined by the planted sole pivot, not by ankle keyframes."""
import sys,json,math,copy,hashlib,struct
sys.path.insert(0,"/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA")
import numpy as np
from scipy.spatial.transform import Rotation as R
from glb_lib import load,Rig,SRC
OUT="/home/hatch/workspace/cape-walk-frontfix-dec19/cape-jones-spawn-walkmasc-frontfix.glb"
g,BIN=load(); rig=Rig(g,BIN); idx=rig.idx; names=rig.names
D=math.radians
def Rx(a): return R.from_euler('x',a)
def Ry(a): return R.from_euler('y',a)
def Rz(a): return R.from_euler('z',a)
def smooth(u): u=min(max(u,0),1); return u*u*(3-2*u)
def hermite(u,p0,p1,m0,m1):  # u in 0..1, slopes per unit u
 h00=2*u**3-3*u**2+1; h10=u**3-2*u**2+u; h01=-2*u**3+3*u**2; h11=u**3-u**2
 return h00*p0+h10*m0+h01*p1+h11*m1
# ---- base pose: idle_default_r7 mean local quats ----
_,idle_chan=rig.clip_chan("idle_default_r7")
base_local={}
for i in rig.order:
 qs=[]
 for k in range(24):
  q=rig.sample(idle_chan,i,"rotation",4.0*k/24,rig.rest_q[i].as_quat())
  if qs and np.dot(q,qs[0])<0: q=-q
  qs.append(q)
 q=np.mean(qs,0); base_local[i]=R.from_quat(q/np.linalg.norm(q))
baseW={}
for i in rig.order:
 p=rig.par.get(i); baseW[i]=base_local[i] if p is None else baseW[p]*base_local[i]
# leg lengths / sole geometry (measured rest, facing -Z)
L1=float(np.linalg.norm(rig.restW_p[idx["LeftLeg"]]-rig.restW_p[idx["LeftUpLeg"]]))
L2=float(np.linalg.norm(rig.restW_p[idx["LeftFoot"]]-rig.restW_p[idx["LeftLeg"]]))
ANKLE_H=0.132; HEEL_OFF=np.array([0,-ANKLE_H,0.067]); BALL_OFF=np.array([0,-ANKLE_H,-0.141])
print("L1 L2",round(L1,3),round(L2,3))
# ---- gait parameters ----
T=56/60; SPEED=1.12; S=0.62           # cycle s, m/s, stance fraction
D_PIVOT=SPEED*T*S                     # planted pivot travel rel root in stance
GS=D_PIVOT/S                          # ground speed in m per unit phase (=SPEED*T)
HEEL_Z0=-0.300; ANKLE_X=0.115; TOEOUT=D(6)
STRIKE_PITCH=D(16); TOEOFF_PITCH=D(-38)
def foot_traj(ph):
 """ph in [0,1) for one foot, 0=heel strike. Returns ankle (y,z rel root), pitch, toe_pitch, contact"""
 if ph<S:
  if ph<0.10:  # loading: rotate about planted heel, toe lowers to flat
   th=STRIKE_PITCH*(1-smooth(ph/0.10))
   heel_z=HEEL_Z0+GS*ph
   off=Rx(th).apply(-HEEL_OFF)        # ankle rel heel
   return (off[1],heel_z+off[2]),th,th,"heel"
  # ankle z at end of loading
  heel10=HEEL_Z0+GS*0.10; ank10_z=heel10-HEEL_OFF[2]
  if ph<0.42:  # flat foot, whole sole planted
   return (ANKLE_H,ank10_z+GS*(ph-0.10)),0.0,0.0,"flat"
  # heel rise about planted ball; toe segment stays flat
  ank42_z=ank10_z+GS*0.32; ball42_z=ank42_z+BALL_OFF[2]
  u=(ph-0.42)/(S-0.42); th=TOEOFF_PITCH*smooth(u)
  ball_z=ball42_z+GS*(ph-0.42)
  off=Rx(th).apply(-BALL_OFF)         # ankle rel ball
  ay=off[1]
  toe_y=ay+Rx(th).apply(np.array([0,-0.118,-0.141]))[1]
  tp=0.0
  for _ in range(8):  # solve tip y = 0 (toe segment flat on floor)
   f=toe_y-0.014*math.cos(tp)+0.080*math.sin(tp)
   tp-=f/(0.014*math.sin(tp)+0.080*math.cos(tp))
  return (ay,ball_z+off[2]),th,tp,"ball"
 # swing
 (y0,z0),_,_,_=foot_traj(S-1e-6)
 (y1,z1),_,_,_=foot_traj(0.0)
 u=(ph-S)/(1-S)
 z=hermite(u,z0,z1,0.35*(1-S),GS*(1-S))   # end slope = ground speed: no strike skate
 y=hermite(u,y0,y1,0.35*(1-S),-0.10*(1-S))+0.05*math.sin(math.pi*u**0.85)**1.2
 # pitch: toe-off plantarflex -> dorsiflex clearance -> strike toe-up
 if u<0.35: th=TOEOFF_PITCH+(D(-8)-TOEOFF_PITCH)*smooth(u/0.35)
 elif u<0.75: th=D(-8)+(D(6)-D(-8))*smooth((u-0.35)/0.40)
 else: th=D(6)+(STRIKE_PITCH-D(6))*smooth((u-0.75)/0.25)
 toe_th=min(max(th*0.35,D(-12)),D(10))
 if u<0.2: toe_th=D(2)+(toe_th-D(2))*smooth(u/0.2)
 return (y,z),th,toe_th,"swing"
def align_q(restW,rest_dir,des_dir):
 a=rest_dir/np.linalg.norm(rest_dir); b=des_dir/np.linalg.norm(des_dir)
 ax=np.cross(a,b); s=np.linalg.norm(ax); c=float(a@b)
 if s<1e-8: return restW
 return R.from_rotvec(ax/s*math.acos(min(max(c,-1),1)))*restW
def solve_frame(ph_global,mode,tsec):
 """returns local_q dict, hips local translation, desired world pos dict"""
 desW={}; desP={}
 if mode=="walk":
  ph=ph_global
  hips_pos=np.array([-0.014*math.sin(2*math.pi*ph),
                     1.035-0.014*math.cos(4*math.pi*ph),-0.039])
  hips_delta=Rz(D(-3.5)*math.sin(2*math.pi*ph))*Ry(D(-4)*math.cos(2*math.pi*ph))
  chest_yaw=D(6)*math.cos(2*math.pi*ph); lean=D(-5)
  arm_swing=D(26)*math.cos(2*math.pi*ph)
 else:
  w=2*math.pi*tsec/4.0
  hips_pos=np.array([0.008*math.sin(w),1.045+0.002*math.sin(2*w),-0.039])
  hips_delta=Rz(D(0.8)*math.sin(w))*Ry(D(1.0)*math.sin(w+1.0))
  chest_yaw=D(1.0)*math.sin(w+1.0); lean=D(-2)+D(1.2)*math.sin(2*w)
  arm_swing=D(1.5)*math.sin(w)
 # desired world orientations: delta * base world (upper body), IK (legs)
 deltas={}
 deltas["Hips"]=hips_delta
 deltas["Spine"]=Ry(chest_yaw*0.25)*Rx(lean*0.3)
 deltas["Spine1"]=Ry(chest_yaw*0.35)*Rx(lean*0.35)
 deltas["Spine2"]=Ry(chest_yaw*0.4)*Rx(lean*0.35)
 deltas["Neck"]=Ry(-chest_yaw*0.5)*Rx(-lean*0.6)
 deltas["Head"]=Ry(-chest_yaw*0.5)*Rx(-lean*0.4)
 for side,sgn in (("Left",-1),("Right",1)):
  if mode=="walk":
   swing=arm_swing*(-sgn) if side=="Left" else arm_swing  # L arm back when L leg fwd
   # left leg fwd at ph0, left arm back: swing_L=-26cos, swing_R=+26cos
   swing=D(-26)*math.cos(2*math.pi*ph) if side=="Left" else D(26)*math.cos(2*math.pi*ph)
   elbow=D(14)+D(7)*math.cos(2*math.pi*ph)*(1 if side=="Right" else -1)
   abd=D(5)+D(1.5)*math.sin(2*math.pi*ph)  # outward delta on top of base 8deg
  else:
   swing=D(2)*math.sin(2*math.pi*tsec/4.0)*(1 if side=="Right" else -1)
   elbow=D(12); abd=D(4)
  deltas[side+"Shoulder"]=Ry(chest_yaw*0.3)
  deltas[side+"Arm"]=Rz(abd*sgn)*Rx(swing)  # FIXED sign: outward (was -sgn = inward vice-grip)
  deltas[side+"ForeArm"]=Rz(abd*0.5*sgn)*Rx(swing+elbow)
  deltas[side+"Hand"]=Rx(swing+elbow*0.7)
 # walk the tree
 for i in rig.order:
  nm=names[i]; p=rig.par.get(i)
  if nm=="Character":
   desW[i]=rig.rest_q[i]; desP[i]=np.zeros(3); continue
  if nm=="Hips":
   desW[i]=deltas["Hips"]*baseW[i]; desP[i]=hips_pos; continue
  if nm in deltas:
   desW[i]=deltas[nm]*baseW[i]
   desP[i]=desP[p]+desW[p].apply(rig.rest_t[i]*rig.rest_s[p]); continue
  if nm.endswith(("UpLeg","Leg","Foot","ToeBase")) and not nm.startswith("cape"):
   continue  # solved below per leg
  # fingers, jaw, cape bones, helpers: base local under desired parent
  desW[i]=desW[p]*base_local[i]
  desP[i]=desP[p]+desW[p].apply(rig.rest_t[i]*rig.rest_s[p])
 # legs IK
 for side,sgn,ph_off in (("Left",-1,0.0),("Right",1,0.5)):
  up,leg,foot,toe=(idx[side+x] for x in ("UpLeg","Leg","Foot","ToeBase"))
  hip_p=desP[idx["Hips"]]+desW[idx["Hips"]].apply(rig.rest_t[up]*rig.rest_s[idx["Hips"]])
  desP[up]=hip_p
  if mode=="walk":
   ph=(ph_global+ph_off)%1.0
   (ay,az),pitch,toe_pitch,contact=foot_traj(ph)
   ax=sgn*(ANKLE_X+(0.012 if contact=="swing" else 0.0))
   ankle=np.array([ax,ay,az]); toeout=TOEOUT*(-sgn)
  else:
   ankle=np.array([sgn*0.160,ANKLE_H,-0.020]); pitch=0.0; toe_pitch=0.0; toeout=D(8)*(-sgn)
  v=ankle-hip_p; dist=min(np.linalg.norm(v),L1+L2-0.004)
  dirv=v/np.linalg.norm(v); ankle=hip_p+dirv*dist
  a=(L1*L1-L2*L2+dist*dist)/(2*dist); h=math.sqrt(max(L1*L1-a*a,0))
  pole=np.array([sgn*0.12,0,-1.0]); pole=pole-dirv*(pole@dirv); pole/=np.linalg.norm(pole)
  knee=hip_p+dirv*a+pole*h
  desP[leg]=knee; desP[foot]=ankle
  desW[up]=align_q(rig.restW_q[up],rig.restW_p[leg]-rig.restW_p[up],knee-hip_p)
  desW[leg]=align_q(rig.restW_q[leg],rig.restW_p[foot]-rig.restW_p[leg],ankle-knee)
  desW[foot]=Ry(toeout)*Rx(pitch)*rig.restW_q[foot]
  desP[toe]=ankle+desW[foot].apply(rig.rest_t[toe])
  desW[toe]=Ry(toeout)*Rx(toe_pitch)*rig.restW_q[toe]
 # locals
 local_q={}
 for i in rig.order:
  p=rig.par.get(i)
  local_q[i]=desW[i] if p is None else desW[p].inv()*desW[i]
 # hips local translation: parent Character world
 cp=rig.par[idx["Hips"]]
 hips_local=desW[cp].inv().apply(desP[idx["Hips"]]-desP[cp])
 return local_q,hips_local,desP,desW
# ---- bake clips ----
_,walk_chan=rig.clip_chan("walk_default_r7")
def bake(name,mode,dur,fps,src_chan,src_dur):
 n=int(round(dur*fps))+1; times=np.arange(n)/fps
 rot={i:[] for i in rig.order}; hips_t=[]; cape_t={i:[] for i in rig.order if names[i].startswith("cape_")}
 weights=[]
 wnode=141
 for k in range(n):
  t=times[k]; ph=(t/dur)%1.0
  local_q,hl,_,_=solve_frame(ph,mode,t)
  for i in rig.order:
   q=local_q[i].as_quat()
   if rot[i] and np.dot(q,rot[i][-1])<0: q=-q
   rot[i].append(q)
  hips_t.append(hl)
  st=ph*src_dur
  for i in cape_t:
   cape_t[i].append(rig.sample(src_chan,i,"translation",st,rig.rest_t[i]))
   q=rig.sample(src_chan,i,"rotation",st,rig.rest_q[i].as_quat())
   if np.dot(q,rot[i][-1])<0: q=-q
   rot[i][-1]=q
  w=rig.sample(src_chan,wnode,"weights",st,None)
  weights.append(w)
 return times,rot,np.array(hips_t),cape_t,(np.array(weights) if weights[0] is not None else None)
clips={}
clips["walk_default_masc"]=bake("walk_default_masc","walk",T,120,walk_chan,1.1)
clips["idle_default_masc"]=bake("idle_default_masc","idle",4.0,30,idle_chan,4.0)
# ---- write GLB ----
def add_accessor(arr,typ):
 arr=np.asarray(arr,dtype="<f4")
 while len(BIN)%4: BIN.append(0)
 g["bufferViews"].append({"buffer":0,"byteOffset":len(BIN),"byteLength":arr.nbytes})
 BIN.extend(arr.tobytes())
 g["accessors"].append({"bufferView":len(g["bufferViews"])-1,"componentType":5126,
  "count":len(arr),"type":typ,"max":[float(x) for x in arr.max(0)],"min":[float(x) for x in arr.min(0)]})
 return len(g["accessors"])-1
joint_set=set(g["skins"][0]["joints"])
meta={"walk_default_masc":{"cj_speed_mps":SPEED,"frames":int(T*120)+1,"fps":120,"loop":True,
  "source":"PARAMETRIC masculine gait rebuild (labelled): no usable male walk clip in held Tekken banks (all named walk clips 0x64, exe sampler not held); replaces CMU 02_01-derived walk_default_ik",
  "gait":{"cycle_s":T,"stance_frac":S,"ankle_x_m":ANKLE_X,"hip_sway_pp_m":0.028,"pelvis_roll_pp_deg":7,
          "arm_swing_pp_deg":52,"frontfix":"abduction sign corrected outward Dec19 14:58 owner vice-grip verdict; ua abd target ~13deg","floor_tracking":"heel strike->flat->heel rise/toe-off, planted pivot at ground speed"}},
 "idle_default_masc":{"cj_speed_mps":0.0,"frames":121,"fps":30,"loop":True,
  "source":"PARAMETRIC masculine idle (labelled): wide stance, feet flat planted, arms down; replaces idle_default_ik (sole pitch +41deg heel-standing)"}}
for name,(times,rot,hips_t,cape_t,weights) in clips.items():
 anim={"name":name,"samplers":[],"channels":[],"extras":meta[name]}
 t_acc=add_accessor(times.reshape(-1,1),"SCALAR")
 def chan(node,path,vals,typ):
  anim["samplers"].append({"input":t_acc,"output":add_accessor(np.array(vals),typ),"interpolation":"LINEAR"})
  anim["channels"].append({"sampler":len(anim["samplers"])-1,"target":{"node":node,"path":path}})
 for i in rig.order:
  if i in joint_set: chan(i,"rotation",rot[i],"VEC4")
 chan(idx["Hips"],"translation",hips_t,"VEC3")
 for i,vals in cape_t.items(): chan(i,"translation",vals,"VEC3")
 if weights is not None:
  w=weights.reshape(len(times),-1)
  anim["samplers"].append({"input":t_acc,"output":add_accessor(w.reshape(-1,1),"SCALAR"),"interpolation":"LINEAR"})
  anim["channels"].append({"sampler":len(anim["samplers"])-1,"target":{"node":141,"path":"weights"}})
 g["animations"].append(anim)
# repoint aliases, keep old ik clips under their names, campy untouched
by={a["name"]:a for a in g["animations"]}
for alias,src in [("walk","walk_default_masc"),("idle","idle_default_masc")]:
 a=by[alias]; s=by[src]
 a["samplers"]=copy.deepcopy(s["samplers"]); a["channels"]=copy.deepcopy(s["channels"])
 a["extras"]=copy.deepcopy(s["extras"])
g["buffers"][0]["byteLength"]=len(BIN)
js=json.dumps(g,separators=(",",":")).encode(); js+=b" "*((4-len(js)%4)%4)
BIN+=b"\0"*((4-len(BIN)%4)%4)
total=12+8+len(js)+8+len(BIN)
with open(OUT,"wb") as f:
 f.write(struct.pack("<III",0x46546C67,2,total)); f.write(struct.pack("<II",len(js),0x4E4F534A)); f.write(js)
 f.write(struct.pack("<II",len(BIN),0x004E4942)); f.write(BIN)
print("WROTE",OUT,total,hashlib.sha256(open(OUT,'rb').read()).hexdigest())
print("clips",[a["name"] for a in g["animations"]][-6:])
