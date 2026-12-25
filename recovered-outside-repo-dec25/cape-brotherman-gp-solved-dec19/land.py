import base64,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
REPO="mhvnsnt/cape-jones";ROOT=os.path.expanduser("~/workspace/cape-brotherman-gp-solved-dec19")
B="production/2d-parking-lot/brotherman-fla";files={}
def add(r,l):files[r]=l
for f in ["rig3.py","gate.py","render_proof.py","README-v3.md"]:add(f"{B}/{f}",f"{ROOT}/{f}")
for f in os.listdir(f"{ROOT}/pieces"):add(f"{B}/pieces/{f}",f"{ROOT}/pieces/{f}")
for f in ["proof/overlay-vs-rig-v3.jpg","proof/poses-v3.jpg","proof/zoom-idle-v3.jpg","proof/gate-output-v3.txt","renders/brotherman-gp-solved-rig-v3-proof.mp4"]:
 add(f"{B}/{f}",f"{ROOT}/{f}")
def gh(a,inp=None):
 r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
 if r.returncode:raise RuntimeError(r.stderr[:500])
 return json.loads(r.stdout) if r.stdout.strip() else {}
def blob(it):
 p,l=it;return p,gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode(open(l,"rb").read()).decode(),"encoding":"base64"}))["sha"]
for attempt in range(3):
 head=gh([f"repos/{REPO}/branches/main"])["commit"]["sha"]
 base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 with ThreadPoolExecutor(4) as ex:blobs=dict(ex.map(blob,files.items()))
 tree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],json.dumps({"base_tree":base,"tree":[{"path":p,"mode":"100644","type":"blob","sha":s} for p,s in blobs.items()]}))
 commit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],json.dumps({"message":"BROTHERMAN rig v3 assembly solved from Grease Pencil landmarks, landmark/endpoint gate 0.00px (owner Dec 19 14:57 CST) NOT APPROVED pending verdict","tree":tree["sha"],"parents":[head]}))
 try:
  gh([f"repos/{REPO}/git/refs/heads/main","-X","PATCH","--input","-"],json.dumps({"sha":commit["sha"],"force":False}));break
 except Exception as e:print("retry",e)
now=gh([f"repos/{REPO}/branches/main"])["commit"]["sha"]
print("landed",commit["sha"],"origin/main",now,"files",len(files))
