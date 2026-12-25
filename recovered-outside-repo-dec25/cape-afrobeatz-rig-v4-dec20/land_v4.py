import subprocess,json,base64,glob,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO="mhvnsnt/cape-jones"; BASE="production/characters/afrobeatz/rig-v4"
def gh(a,inp=None):
 import time
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["build_v4.py","rig4.py","video_v4.py","README.md","proof/poses-v4.jpg","proof/pose-idle.jpg",
"proof/pose-idle_nochain.jpg","proof/zoom-arms-v4.jpg","proof/zoom-face-v4.jpg","proof/zoom-face-combos-v4.jpg","proof/zoom-wrists-v4.jpg",
"proof/pieces-magenta-v4.jpg","proof/gate-v4.json","renders/afrobeatz-rig-v4-proof.mp4"]+sorted(glob.glob("grease-pencil/*"))+sorted(glob.glob("pieces/*.png"))
from concurrent.futures import ThreadPoolExecutor
def up(f):
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(f,'rb').read()).decode(),"encoding":"base64"}))
 print(f,flush=True); return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":b["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"]); c=base64.b64decode(reg["content"]).decode()
c+=("\n- AfroBeatz rig v3: SUPERSEDED Dec 20 2026 00:01 CST owner (eyes/mouth not covering native brows/eyes/mouth cleanly, arm/wrist alphas not clean). Rig v4 computed face placement over diffusion-inpainted clean face base, GP overlay zoom in/out, arm/wrist alpha cleanup + proximal hand anchors, gate PASS: NOT APPROVED pending verdict, build base replacing v3. Path production/characters/afrobeatz/rig-v4/\n")
b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":b["sha"]})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"AfroBeatz rig v4 computed face placement clean base arm wrist alpha supersede v3 gate PASS","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
# verify origin/main
h2=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("VERIFY head",h2,"match",h2==nc["sha"])
