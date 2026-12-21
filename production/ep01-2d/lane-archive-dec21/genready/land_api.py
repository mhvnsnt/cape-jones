import subprocess,json,base64,pathlib,hashlib
base=pathlib.Path.home()/"workspace/cape-jones-ep1-genready"
def gh(*a,inp=None):
 r=subprocess.run(["gh","api",*a],input=inp,capture_output=True,text=True)
 if r.returncode: raise RuntimeError(r.stderr[:800])
 return json.loads(r.stdout) if r.stdout.strip() else {}
repo="repos/mhvnsnt/cape-jones"
head=gh(f"{repo}/git/ref/heads/main")["object"]["sha"]
base_tree=gh(f"{repo}/git/commits/{head}")["tree"]["sha"]
print("head",head,"tree",base_tree)
files=[]
for p in sorted((base/"frames").glob("*.png")): files.append((p,f"production/ep01-2d/frames/{p.name}"))
files += [(base/"FLOW_GENERATION_READY.md","production/ep01-2d/FLOW_GENERATION_READY.md"),
(base/"cape-jones-ep01-purple-lot-animated-proof.mp4","production/ep01-2d/proof/cape-jones-ep01-purple-lot-animated-proof.mp4"),
(base/"contact-proof.jpg","production/ep01-2d/proof/contact-proof.jpg"),
(base/"build_anim.py","production/ep01-2d/proof/build_anim.py"),
(base/"make_frames.py","production/ep01-2d/proof/make_frames.py")]
manifest={d:hashlib.sha256(s.read_bytes()).hexdigest() for s,d in files}
mp=base/"GENREADY_MANIFEST.json"; mp.write_text(json.dumps(manifest,indent=1))
files.append((mp,"production/ep01-2d/GENREADY_MANIFEST.json"))
tree=[]
for src,dest in files:
 blob=gh(f"{repo}/git/blobs","-X","POST","--input","-",inp=json.dumps({"content":base64.b64encode(src.read_bytes()).decode(),"encoding":"base64"}))
 tree.append({"path":dest,"mode":"100644","type":"blob","sha":blob["sha"]})
 print(dest,blob["sha"][:10])
new_tree=gh(f"{repo}/git/trees","-X","POST","--input","-",inp=json.dumps({"base_tree":base_tree,"tree":tree}))["sha"]
msg="Cape Jones Ep1 2D: generation-ready frames, Flow prompts, animated proof\n\nUser go 2026-12-16. Board stills 1280x720, board-05 graded sodium-orange start, exact Flow Frames/Ingredients settings + prompts for 4 free Veo drafts (40cr, 0 dollars). Local animated proof from boards+inbetweens, hard cuts, no slideshow. Zero paid spend."
commit=gh(f"{repo}/git/commits","-X","POST","--input","-",inp=json.dumps({"message":msg,"tree":new_tree,"parents":[head]}))["sha"]
gh(f"{repo}/git/refs/heads/main","-X","PATCH","--input","-",inp=json.dumps({"sha":commit,"force":False}))
verify=gh(f"{repo}/git/ref/heads/main")["object"]["sha"]
assert verify==commit, (verify,commit)
print("COMMIT",commit,"FILES",len(files),"VERIFIED origin/main")
