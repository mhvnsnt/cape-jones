import subprocess,json,base64,pathlib
SRC=pathlib.Path.home()/"workspace/cape-jones-ep01-roughcut"; REPO="mhvnsnt/cape-jones"
def api(method,path,data=None):
 cmd=["gh","api","-X",method,path]
 inp=None
 if data is not None: cmd+=["--input","-"]; inp=json.dumps(data)
 r=subprocess.run(cmd,input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(f"{method} {path}\n{r.stderr[:500]}")
 return json.loads(r.stdout) if r.stdout.strip() else {}
head=api("GET",f"repos/{REPO}/git/ref/heads/main")["object"]["sha"]; print("parent",head,flush=True)
base_tree=api("GET",f"repos/{REPO}/git/commits/{head}")["tree"]["sha"]
files=[(SRC/f"takes/CJEP01-S0{i}_flow_take1.mp4",f"production/ep01-2d/takes/CJEP01-S0{i}_flow_take1.mp4") for i in range(1,5)]
for n in ["CJEP01_PURPLE_LOT_roughcut_v1_silent.mp4","CJEP01_PURPLE_LOT_cut_v2_tight_sfx.mp4","ROUGH_CUT_V1_REPORT.md","POST_PRODUCTION_AUTHORING_PLAN.md","PRIOR_CUTS_COMPARISON.md","MANIFEST_SHA256.txt"]:
 files.append((SRC/n,f"production/ep01-2d/{n}"))
for n in ["roughcut_contact.png","cut_v2_contact.png"]:
 files.append((SRC/f"frames/{n}",f"production/ep01-2d/frames/{n}"))
tree=[]
for src,dest in files:
 blob=api("POST",f"repos/{REPO}/git/blobs",{"content":base64.b64encode(src.read_bytes()).decode(),"encoding":"base64"})["sha"]
 tree.append({"path":dest,"mode":"100644","type":"blob","sha":blob}); print(dest,blob,flush=True)
new_tree=api("POST",f"repos/{REPO}/git/trees",{"base_tree":base_tree,"tree":tree})["sha"]
msg="Cape Jones Ep1 PURPLE LOT: Flow takes + v1 rough cut + v2 tight cut (15s, SFX kept, AI voice removed)\n\nOwner verdict 2026-12-16: Flow S01-S04 better, likeness close, piece together, tighten pace, pupils momentary at end. Prior Nov/Dec cuts in PRIOR_CUTS_COMPARISON.md; post authoring plan landed."
commit=api("POST",f"repos/{REPO}/git/commits",{"message":msg,"tree":new_tree,"parents":[head]})["sha"]; print("commit",commit,flush=True)
api("PATCH",f"repos/{REPO}/git/refs/heads/main",{"sha":commit,"force":False})
v=api("GET",f"repos/{REPO}/git/ref/heads/main")["object"]["sha"]; print("origin/main",v); assert v==commit
