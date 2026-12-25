import subprocess,json,base64,glob
REPO="mhvnsnt/cape-jones"; BASE="production/characters/jerome/rig-v2"
def gh(a,inp=None):
 import time
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["rig2.py","finish.py","README.md","pieces/meta.json","proof/poses-v2.jpg","proof/idle-v2.jpg","proof/zoom-arms-v2.jpg","proof/gate-v2.json","renders/jerome-rig-v2-proof.mp4","grease-pencil/gp-skeleton.png","grease-pencil/gp-full-linework.png","grease-pencil/gp-combined.png","grease-pencil/landmarks.json"]+sorted(glob.glob("pieces/*.png"))
from concurrent.futures import ThreadPoolExecutor
def up(f):
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(f,'rb').read()).decode(),"encoding":"base64"}))
 print(f,flush=True); return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":b["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"]); c=base64.b64decode(reg["content"]).decode()
c+=("\n- Jerome rig v1: SUPERSEDED owner Dec 20 00:02 CST (arms clipped, hand-tooled cropping). Rig v2 (16 clean-alpha pieces whole-figure flood mask partitioned at joints, full arms, dual GP overlays, gate PASS border 0 arm clip 0 IoU 0.9792): NOT APPROVED pending verdict. Path production/characters/jerome/rig-v2/\n")
b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":b["sha"]})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Jerome rig v2 clean-alpha full arms no clipping gate PASS NOT APPROVED, v1 SUPERSEDED","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
