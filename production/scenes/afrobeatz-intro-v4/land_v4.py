import subprocess,json,base64,os
LANE=os.path.expanduser('~/workspace/cape-scene-afrobeatz-intro-v4-dec20')
LOCK=os.path.expanduser('~/workspace/cape-permanent-lock-dec20')
REPO="mhvnsnt/cape-jones"; BASE="production/scenes/afrobeatz-intro-v4"
def gh(a,inp=None):
 import time
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',a,r.stderr[:160],flush=True); time.sleep(6)
 raise SystemExit(r.stderr[:1500])
def blob(data):
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
  json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
items=[(f"{BASE}/{f}",open(f"{LANE}/{f}",'rb').read()) for f in
 ["brotherman-introduces-afrobeatz-v4.mp4","proof-contact-sheet.jpg","build_scene.py",
  "mux.py","land_v4.py","README.md","timeline.json","gate-nocrop.json","gate-lock.json",
  "voice/line1_brotherman.wav","voice/line2_brotherman.wav","voice/line3_brotherman.wav"]]
items+=[("tools/rig/permanent_lock_gate.py",open(f"{LOCK}/permanent_lock_gate.py",'rb').read()),
 ("docs/rig-lock-registry.json",open(f"{LOCK}/rig-lock-registry.json",'rb').read()),
 ("docs/PERMANENT-LOCK-METHOD.md",open(f"{LOCK}/PERMANENT-LOCK-METHOD.md",'rb').read()),
 (f"{BASE}/rig-gate-workflow.yml",open(f"{LANE}/rig-gate-workflow.yml",'rb').read()),
 (".githooks/pre-commit",open(f"{LOCK}/githooks/pre-commit",'rb').read())]
from concurrent.futures import ThreadPoolExecutor
def up(it): print(it[0],flush=True); return {"path":it[0],"mode":"100755" if it[0].endswith("pre-commit") else "100644","type":"blob","sha":blob(it[1])}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,items))
# append-only docs, idempotent markers
for docpath,marker,note in [
 ("docs/APPROVAL-REGISTRY.md","afrobeatz-intro-v4",
  "\n- Scene BROTHERMAN introduces AfroBeatz v4 (Dec 20 2026 10:15 CST): baby hands/wrists not flush fixed, BROTHERMAN v15 wrist-centered + AfroBeatz v7 wrist-flush Jerome standard, no crop window, draft song voice kept, permanent lock gate/CI/precommit landed. Supersedes intro v3. NOT APPROVED pending owner verdict. Path production/scenes/afrobeatz-intro-v4/\n"),
 ("AGENTS.md","PERMANENT LOCK (owner Dec 20 10:15",
  "\n- PERMANENT LOCK (owner Dec 20 10:15 CST): never-repeat rules locked same session at law+registry+executable gate+CI+precommit (docs/PERMANENT-LOCK-METHOD.md). Locked: NO CROP WINDOW ever unless owner says; WRIST FLUSH Jerome standard (sensed forearm centroid pivot at cut end, overlap>=8, junction bg 0); HAND SCALE per-type canonical deviation <=3%, baby hands FAIL. Gate tools/rig/permanent_lock_gate.py must pass before showing/landing any rig/scene.\n"),
 ("docs/UNIVERSAL-RIG-GATE.md","Permanent lock gate (owner Dec 20 10:15",
  "\n## Permanent lock gate (owner Dec 20 10:15 CST)\ntools/rig/permanent_lock_gate.py + docs/rig-lock-registry.json + CI .github/workflows/rig-gate.yml + .githooks/pre-commit. Fails crop window (border alpha), wrist not flush (junction bg, overlap), hand scale deviation >3% (baby hands). Jerome wrist connection is the standard. Method docs/PERMANENT-LOCK-METHOD.md.\n")]:
 tr=gh([f"repos/{REPO}/git/trees/{head}?recursive=1"])["tree"]
 sha=[x["sha"] for x in tr if x["path"]==docpath][0]
 d=gh([f"repos/{REPO}/git/blobs/{sha}"]); dc=base64.b64decode(d["content"]).decode()
 if marker not in dc: dc+=note
 tree.append({"path":docpath,"mode":"100644","type":"blob","sha":blob(dc.encode())})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Intro v4 hands fixed Jerome wrist standard + PERMANENT LOCK gate/registry/CI/precommit: no crop, wrist flush, hand scale <=3%, NOT APPROVED pending verdict","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("ORIGIN_MAIN",chk,"MATCH",chk==nc["sha"])
