import subprocess,json,base64,glob,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO="mhvnsnt/cape-jones"; BASE="production/characters/afrobeatz/rig-v5"
def gh(a,inp=None):
 import time
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["build_v4.py","rig5.py","video_v5.py","README.md","proof/poses-v5.jpg","proof/pose-idle.jpg",
"proof/pose-idle_nochain.jpg","proof/zoom-arms-v5.jpg","proof/zoom-face-v5.jpg","proof/zoom-face-combos-v5.jpg","proof/zoom-wrists-v5.jpg",
"proof/pieces-magenta-v5.jpg","proof/gate-v5.json","renders/afrobeatz-rig-v5-proof.mp4"]+sorted(glob.glob("grease-pencil/*"))+sorted(glob.glob("pieces/*.png"))
from concurrent.futures import ThreadPoolExecutor
def up(f):
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(f,'rb').read()).decode(),"encoding":"base64"}))
 print(f,flush=True); return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":b["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"]); c=base64.b64decode(reg["content"]).decode()
c+="\n- AfroBeatz rig v5: APPROVED clean form Dec 20 2026 00:49-00:50 CST owner (v4 approved, eyes lower 1-3 units cover white underneath, mouth white corners wider scale/target). Eyes anchor 685->687 measured native eye-white covered 1.0; mouth widths shout56/o44/grin58/rest56, baked white corner crescents removed from mouth pieces. Rig v4 SUPERSEDED eyes too high. Gate PASS. Path production/characters/afrobeatz/rig-v5/\n"
b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":b["sha"]})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"AfroBeatz rig v5 APPROVED eyes lowered mouth wider white corners removed supersede v4 gate PASS","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
# verify origin/main
h2=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("VERIFY head",h2,"match",h2==nc["sha"])
