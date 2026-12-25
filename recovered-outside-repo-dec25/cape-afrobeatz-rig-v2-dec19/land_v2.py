import subprocess,json,base64,glob
REPO="mhvnsnt/cape-jones"; BASE="production/characters/afrobeatz/rig-v2"
def gh(a,inp=None):
 import time
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["build_v2.py","rig2.py","README.md","proof/poses-v2.jpg","proof/pose-idle.jpg","proof/pose-idle_nochain.jpg","proof/gate-v2.json","renders/afrobeatz-rig-v2-proof.mp4"]+sorted(glob.glob("grease-pencil/*"))+sorted(glob.glob("pieces/*.png"))
from concurrent.futures import ThreadPoolExecutor
def up(f):
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(f,'rb').read()).decode(),"encoding":"base64"}))
 print(f,flush=True); return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":b["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"]); c=base64.b64decode(reg["content"]).decode()
c+=("\n- AfroBeatz rig v1: SUPERSEDED Dec 19 2026 22:19 CST owner ('thrown together trash rig', no overlay/Grease Pencil BROTHERMAN method; facial expressions good keep exact). "
"Rig v2 BROTHERMAN GP method dual overlays skeleton+full landmarks contour-cut body canonical swaps chain continuity gate PASS: NOT APPROVED pending verdict, build base replacing v1. "
"Path production/characters/afrobeatz/rig-v2/\n")
b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":b["sha"]})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"AfroBeatz rig v2 BROTHERMAN GP method expressions exact supersede v1 gate PASS","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
