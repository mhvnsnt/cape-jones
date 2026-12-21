import os,subprocess,pathlib
SRC=pathlib.Path.home()/"workspace/cape-jones-ep01-roughcut"; stage=pathlib.Path("/tmp/cj-hist")
ENV={**os.environ,"GIT_AUTHOR_NAME":"Muse (mhvnsnt agent)","GIT_AUTHOR_EMAIL":"mhvnsnt@users.noreply.github.com","GIT_COMMITTER_NAME":"Muse (mhvnsnt agent)","GIT_COMMITTER_EMAIL":"mhvnsnt@users.noreply.github.com","GIT_TERMINAL_PROMPT":"0"}
def run(*a):
 r=subprocess.run(a,cwd=stage,env=ENV,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(f"{a}\n{r.stdout}\n{r.stderr}")
 return r.stdout.strip()
run("git","fetch","-q","origin","main"); head=run("git","rev-parse","origin/main"); print("parent",head,flush=True)
run("git","read-tree","origin/main")
files=[(SRC/f"takes/CJEP01-S0{i}_flow_take1.mp4",f"production/ep01-2d/takes/CJEP01-S0{i}_flow_take1.mp4") for i in range(1,5)]
for n in ["CJEP01_PURPLE_LOT_roughcut_v1_silent.mp4","CJEP01_PURPLE_LOT_cut_v2_tight_sfx.mp4","ROUGH_CUT_V1_REPORT.md","POST_PRODUCTION_AUTHORING_PLAN.md","PRIOR_CUTS_COMPARISON.md","MANIFEST_SHA256.txt"]:
 files.append((SRC/n,f"production/ep01-2d/{n}"))
for n in ["roughcut_contact.png","cut_v2_contact.png"]:
 files.append((SRC/f"frames/{n}",f"production/ep01-2d/frames/{n}"))
for src,dest in files:
 blob=run("git","hash-object","-w",str(src)); run("git","update-index","--add","--cacheinfo",f"100644,{blob},{dest}"); print(dest,flush=True)
tree=run("git","write-tree")
msg="Cape Jones Ep1 PURPLE LOT: Flow takes + v1 rough cut + v2 tight cut (15s, SFX kept, AI voice removed)\n\nOwner verdict 2026-12-16: Flow S01-S04 better, likeness close, piece together, tighten pace, pupils momentary at end. Prior Nov/Dec cuts identified in PRIOR_CUTS_COMPARISON.md; post authoring plan landed."
commit=run("git","commit-tree",tree,"-p",head,"-m",msg); print("commit",commit,flush=True)
print(run("git","push","origin",f"{commit}:refs/heads/main"),flush=True)
v=run("git","ls-remote","origin","refs/heads/main").split()[0]; print("origin/main",v); assert v==commit
