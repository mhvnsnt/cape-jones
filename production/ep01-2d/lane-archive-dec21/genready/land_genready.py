import subprocess,pathlib,os,shutil,hashlib,json
base=pathlib.Path.home()/"workspace/cape-jones-ep1-genready"
stage=base/"stage"
if stage.exists(): shutil.rmtree(stage)
stage.mkdir()
ENV={**os.environ,"GIT_AUTHOR_NAME":"Muse (mhvnsnt agent)","GIT_AUTHOR_EMAIL":"mhvnsnt@users.noreply.github.com","GIT_COMMITTER_NAME":"Muse (mhvnsnt agent)","GIT_COMMITTER_EMAIL":"mhvnsnt@users.noreply.github.com","GIT_TERMINAL_PROMPT":"0"}
def run(*a,inp=None):
 r=subprocess.run(a,cwd=stage,env=ENV,input=inp,capture_output=True)
 if r.returncode: raise RuntimeError(f"{a}\n{r.stdout.decode()}\n{r.stderr.decode()}")
 return r.stdout.decode().strip()
run("git","init","-q"); run("git","remote","add","origin","https://github.com/mhvnsnt/cape-jones.git")
run("git","config","extensions.partialclone","origin")
run("git","fetch","-q","--depth=1","--filter=blob:none","origin","main")
head=run("git","rev-parse","FETCH_HEAD"); run("git","read-tree","FETCH_HEAD")
files=[]
for p in sorted((base/"frames").glob("*.png")): files.append((p,f"production/ep01-2d/frames/{p.name}"))
files.append((base/"FLOW_GENERATION_READY.md","production/ep01-2d/FLOW_GENERATION_READY.md"))
files.append((base/"cape-jones-ep01-purple-lot-animated-proof.mp4","production/ep01-2d/proof/cape-jones-ep01-purple-lot-animated-proof.mp4"))
files.append((base/"contact-proof.jpg","production/ep01-2d/proof/contact-proof.jpg"))
files.append((base/"build_anim.py","production/ep01-2d/proof/build_anim.py"))
files.append((base/"make_frames.py","production/ep01-2d/proof/make_frames.py"))
manifest={dest:hashlib.sha256(src.read_bytes()).hexdigest() for src,dest in files}
mp=base/"GENREADY_MANIFEST.json"; mp.write_text(json.dumps(manifest,indent=1))
files.append((mp,"production/ep01-2d/GENREADY_MANIFEST.json"))
for src,dest in files:
 blob=run("git","hash-object","-w","--stdin",inp=src.read_bytes())
 run("git","update-index","--add","--cacheinfo",f"100644,{blob},{dest}")
tree=run("git","write-tree")
msg="Cape Jones Ep1 2D: generation-ready frames, Flow prompts, animated proof\n\nUser go 2026-12-16. Board stills exported 1280x720, board-05 graded sodium-orange start (cowl violet, suit white), exact Flow Frames/Ingredients settings + prompts for 4 free Veo 3.1 Lite drafts (40cr, \$0). Local motion-compensated animated proof from boards+inbetweens, hard cuts, no slideshow. Zero paid spend, Higgsfield untouched."
commit=run("git","commit-tree",tree,"-p",head,"-m",msg)
run("git","push","origin",f"{commit}:refs/heads/main")
v=run("git","ls-remote","origin","refs/heads/main").split()[0]
assert v==commit
print("HEAD",head); print("COMMIT",commit); print("FILES",len(files))
shutil.rmtree(stage)
