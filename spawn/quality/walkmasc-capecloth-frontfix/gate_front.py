import sys, math, json, numpy as np
sys.path.insert(0,"/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA")
from glb_lib import load,Rig,acc
path=sys.argv[1]
g,B=load(path); r=Rig(g,B); idx=r.idx
def stats(clip):
 _,ch=r.clip_chan(clip); dur=max(v[0][-1] for v in ch.values()); rows=[]
 for k in range(97):
  Wq,Wp=r.fk(ch,dur*k/96); P=lambda n:Wp[idx[n]]; row={}
  for nm,a,b in [("shoulder","LeftArm","RightArm"),("elbow","LeftForeArm","RightForeArm"),("wrist","LeftHand","RightHand")]:
   row[nm+"_w"]=abs(P(a)[0]-P(b)[0])
  for s in ["Left","Right"]:
   ua=P(s+"ForeArm")-P(s+"Arm"); fa=P(s+"Hand")-P(s+"ForeArm"); out=1 if P(s+"Arm")[0]>0 else -1
   row[s+"_ua_abd"]=math.degrees(math.atan2(out*ua[0],-ua[1]))
   row[s+"_fa_abd"]=math.degrees(math.atan2(out*fa[0],-fa[1]))
   row[s+"_elbow_out"]=out*(P(s+"ForeArm")[0]-P(s+"Arm")[0])
   row[s+"_wrist_out"]=out*(P(s+"Hand")[0]-P(s+"Arm")[0])
  rows.append(row)
 return {k:{"mean":round(float(np.mean([x[k] for x in rows])),3),"min":round(float(np.min([x[k] for x in rows])),3),"max":round(float(np.max([x[k] for x in rows])),3)} for k in rows[0]}
out={c:stats(c) for c in ["walk_default_r7","idle_default_r7","walk_default_masc","idle_default_masc","walk","idle"]}
for c,s in out.items(): print(c, "elbow_w",s["elbow_w"],"wrist_w",s["wrist_w"],"ua_abd L/R",s["Left_ua_abd"]["mean"],s["Right_ua_abd"]["mean"],"min",min(s["Left_ua_abd"]["min"],s["Right_ua_abd"]["min"]))
# gate vs r7 source widths (owner-approved direction: never narrower than r7 front silhouette joints)
checks=[]
for new,ref in [("walk_default_masc","walk_default_r7"),("idle_default_masc","idle_default_r7")]:
 for k in ["shoulder_w","elbow_w","wrist_w"]:
  ratio=out[new][k]["mean"]/out[ref][k]["mean"]; checks.append((f"{new}/{ref} {k} ratio",round(ratio,3),ratio>=0.98))
 for s in ["Left","Right"]:
  checks.append((f"{new} {s} ua_abd mean>=10",out[new][s+"_ua_abd"]["mean"],out[new][s+"_ua_abd"]["mean"]>=10))
  checks.append((f"{new} {s} ua_abd min>=5 (never adducted inward)",out[new][s+"_ua_abd"]["min"],out[new][s+"_ua_abd"]["min"]>=5))
  checks.append((f"{new} {s} elbow_out mean>=0.035",out[new][s+"_elbow_out"]["mean"],out[new][s+"_elbow_out"]["mean"]>=0.035))
for n,v,ok in checks: print("PASS" if ok else "FAIL",n,v)
print("GATE", "PASS" if all(c[2] for c in checks) else "FAIL")
json.dump({"stats":out,"checks":[{"name":n,"value":v,"pass":bool(ok)} for n,v,ok in checks],"gate":bool(all(c[2] for c in checks))},open("/home/hatch/workspace/cape-walk-frontfix-dec19/gate_front.json","w"),indent=1)
