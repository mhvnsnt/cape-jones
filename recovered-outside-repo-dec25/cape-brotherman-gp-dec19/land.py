import base64,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
REPO="mhvnsnt/cape-jones";ROOT=os.path.expanduser("~/workspace/cape-brotherman-gp-dec19")
B="production/2d-parking-lot/brotherman-fla";files={}
def add(r,l):files[r]=l
for f in os.listdir(f"{ROOT}/sheets"):
 if f.startswith(("turnaround-","fla-exploded")):add(f"{B}/sheets/{f}",f"{ROOT}/sheets/{f}")
for f in os.listdir(f"{ROOT}/grease-pencil"):add(f"{B}/grease-pencil/{f}",f"{ROOT}/grease-pencil/{f}")
for f in ["rig2.py","gate.py","render_video.py","build.py","README.md"]:add(f"{B}/{f}",f"{ROOT}/{f}")
add(f"{B}/proof/poses-v2.jpg",f"{ROOT}/proof/poses-v2.jpg")
add(f"{B}/proof/gate-output-v2.txt",f"{ROOT}/proof/gate-output.txt")
add(f"{B}/renders/brotherman-gp-placement-anatomy-proof.mp4",f"{ROOT}/renders/brotherman-gp-placement-anatomy-proof.mp4")
add("AGENTS.md","/tmp/repo-agents.md")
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
 commit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],json.dumps({"message":"BROTHERMAN Grease Pencil placement + universal feet/knees anatomy + pivots-never-on-FLA-pieces gate (owner Dec 19 14:36-14:38 CST) NOT APPROVED pending verdict","tree":tree["sha"],"parents":[head]}))
 try:
  gh([f"repos/{REPO}/git/refs/heads/main","-X","PATCH","--input","-"],json.dumps({"sha":commit["sha"],"force":False}));break
 except Exception as e:
  print("retry",e)
now=gh([f"repos/{REPO}/branches/main"])["commit"]["sha"]
print("landed",commit["sha"],"origin/main",now,"files",len(files))
