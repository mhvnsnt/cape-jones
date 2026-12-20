import subprocess,json,base64,os
LANE=os.path.expanduser('~/workspace/cape-scene-afrobeatz-intro-v5-dec20')
LOCK=os.path.expanduser('~/workspace/cape-permanent-lock-dec20')
REPO="mhvnsnt/cape-jones"; BASE="production/scenes/afrobeatz-intro-v5"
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
 ["brotherman-introduces-afrobeatz-v5.mp4","proof-contact-sheet.jpg","proof-point-frame.jpg","build_scene.py","run_parallel2.py","composite_parallel.py",
  "mux.py","land_v5.py","README.md","timeline.json","gate-nocrop.json","gate-lock.json",
  "voice/line1_brotherman.wav","voice/line2_brotherman.wav","voice/line3_brotherman.wav"]]
from concurrent.futures import ThreadPoolExecutor
def up(it): print(it[0],flush=True); return {"path":it[0],"mode":"100755" if it[0].endswith("pre-commit") else "100644","type":"blob","sha":blob(it[1])}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,items))
# append-only docs, idempotent markers
for docpath,marker,note in [
 ("docs/APPROVAL-REGISTRY.md","afrobeatz-intro-v5 point",
  "\n- Scene BROTHERMAN introduces AfroBeatz v5 (Dec 20 2026 12:07 CST): intro v4 APPROVED test clip 12:06; point baby hand fixed BROTHERMAN v16 scale parity 1.306 cuff cropped wrist flush gate all hand types/poses PASS; context rule no random response lines to unsaid things. Supersedes intro v4 point hand. NOT APPROVED pending owner verdict v5. Path production/scenes/afrobeatz-intro-v5/\n"),]:
 tr=gh([f"repos/{REPO}/git/trees/{head}?recursive=1"])["tree"]
 sha=[x["sha"] for x in tr if x["path"]==docpath][0]
 d=gh([f"repos/{REPO}/git/blobs/{sha}"]); dc=base64.b64decode(d["content"]).decode()
 if marker not in dc: dc+=note
 tree.append({"path":docpath,"mode":"100644","type":"blob","sha":blob(dc.encode())})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Intro v5 BROTHERMAN v16 point hand baby-hand fix scale parity wrist flush, intro v4 approved test clip, NOT APPROVED pending verdict v5","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("ORIGIN_MAIN",chk,"MATCH",chk==nc["sha"])
