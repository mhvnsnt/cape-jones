import subprocess,json,base64,glob,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO="mhvnsnt/cape-jones"; BASE="production/characters/afrobeatz/rig-v3"
def gh(a,inp=None):
 import time
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["build_v3.py","rig3.py","video_v3.py","README.md","proof/poses-v3.jpg","proof/pose-idle.jpg",
"proof/pose-idle_nochain.jpg","proof/zoom-arms-v3.jpg","proof/zoom-face-v3.jpg",
"proof/pieces-magenta-v3.jpg","proof/gate-v3.json","renders/afrobeatz-rig-v3-proof.mp4"]+sorted(glob.glob("grease-pencil/*"))+sorted(glob.glob("pieces/*.png"))
from concurrent.futures import ThreadPoolExecutor
def up(f):
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(f,'rb').read()).decode(),"encoding":"base64"}))
 print(f,flush=True); return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":b["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"]); c=base64.b64decode(reg["content"]).decode()
c+=("\n- AfroBeatz rig v2: SUPERSEDED Dec 19 2026 22:44 CST owner (amateur hand-tooled, alphas not clean, "
"white spaces behind arms, stiff no bones/joints; expressions covering nose). "
"Rig v3 flood-matte clean alpha white fringe 0, FK shoulder-elbow-wrist fluid, feature-only expressions "
"nose ROI diff <=1 all swaps, chain continuity, gate PASS: NOT APPROVED pending verdict, build base replacing v2. "
"Path production/characters/afrobeatz/rig-v3/\n")
b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":b["sha"]})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"AfroBeatz rig v3 clean alpha FK fluid nose-safe expressions supersede v2 gate PASS","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
# verify origin/main
h2=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("VERIFY head",h2,"match",h2==nc["sha"])
