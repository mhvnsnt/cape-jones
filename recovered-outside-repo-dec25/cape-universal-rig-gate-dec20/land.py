import subprocess,json,base64,glob
REPO="mhvnsnt/cape-jones"
def gh(a,inp=None):
 import time
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=[("universal_rig_gate.py","tools/rig/universal_rig_gate.py"),
("UNIVERSAL-RIG-GATE.md","docs/UNIVERSAL-RIG-GATE.md"),
("audit-dec20.json","docs/universal-rig-gate/audit-dec20.json"),
("cast.json","docs/universal-rig-gate/cast.json")]
files+=[(f,f"docs/universal-rig-gate/{f}") for f in sorted(glob.glob("placement-registries/*.json"))]
files+=[(f,f"docs/universal-rig-gate/{f}") for f in sorted(glob.glob("grease-pencil/*/*"))]
from concurrent.futures import ThreadPoolExecutor
def up(pair):
 f,dest=pair
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(f,'rb').read()).decode(),"encoding":"base64"}))
 print(dest,flush=True); return {"path":dest,"mode":"100644","type":"blob","sha":b["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Universal golden rig gate all characters clean alpha computed face placement audit Dec20","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
h2=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("VERIFY",h2,h2==nc["sha"])
