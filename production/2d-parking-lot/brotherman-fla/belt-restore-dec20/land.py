import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-belt-restore-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/belt-restore-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-belt-restore-both-sides.json"))
assert all(v.get("pass") for v in gate["gate_side_right"].values()) and all(v.get("pass") for v in gate["gate_side_left"].values()), gate
files=["README.md","build_belt_restore.py","land.py",
"proof/gate-belt-restore.json","proof/gate-belt-restore-both-sides.json",
"proof/belt-restore-both-sides.jpg","proof/belt-restore-both-sides-zoom.jpg",
"proof/belt-restore-side-right-poses.jpg","proof/belt-restore-zoom.jpg",
"renders/brotherman-belt-restore-side-right-proof.mp4",
"renders/brotherman-belt-restore-side-left-proof.mp4"]
files+=sorted(glob.glob("builds/rest/pieces/*.png"))+["builds/rest/build-manifest.json"]+sorted(glob.glob("builds-left/rest/pieces/*.png"))+["builds-left/rest/build-manifest.json"]
mapping={f:f"{BASE}/{f}" for f in files}
from concurrent.futures import ThreadPoolExecutor
def up(item):
 f,path=item; data=open(f,"rb").read(); print(path,len(data),flush=True)
 return {"path":path,"mode":"100644","type":"blob","sha":blob(data)}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,mapping.items()))
def fetch(path,head):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
 if r.returncode: return ""
 return base64.b64decode(json.loads(r.stdout)["content"]).decode()
for attempt in range(3):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENT_COMMS.md","belt-restore-dec20 Dec20 23:59","""
- BROTHERMAN belt-restore-dec20 Dec20 23:59 CST: owner caught championship belt front cropped at side. Root cause pelvis belt plate front x850 behind torso front x886 + square-cut belt sliver on torso bottom. Fresh generated FLA torso (clean hem no belt) + pelvis (FULL gold front plate proud of stomach) eye-checked before attach, pre-render gate PASS 5 key poses before render. Other direction side-left baked mirror belt full, back + all 8 angles sheet/turntable. NOT APPROVED pending verdict. Path production/2d-parking-lot/brotherman-fla/belt-restore-dec20/
"""),
  ("WHERE-IS-EVERYTHING.md","belt-restore-dec20","""
- BROTHERMAN belt front fix + other direction + back + all angles (full championship belt front plate side both directions, clean tank hem, gate PASS): `production/2d-parking-lot/brotherman-fla/belt-restore-dec20/` proof `renders/brotherman-all-angles-turntable.mp4` NOT APPROVED pending verdict Dec 20 2026.
"""),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","belt-restore-dec20 belt front","""
- BROTHERMAN belt-restore-dec20 belt front fix side rig + side-left other direction + back + 8 angles (generated FLA full belt front plate, clean hem, pre-render gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 23:41 CST. Approved v16 front / v8 side base unchanged.
"""),
  ("AGENTS.md","BELT RESTORE EXACT LAW (owner Dec 20 2026 23:59","""
- BELT RESTORE EXACT LAW (owner Dec 20 2026 23:59 CST, BROTHERMAN side rigs): championship belt front plate must sit clean and FULL at the side, proud of the stomach, never cropped behind the torso, never a square-cut belt sliver on the torso piece. Tank hem shaped clean above the belt; pelvis/belt layer over hem. Check belt front edge against torso front edge measured before showing; zoom belt proof every side rig. Same both directions (baked vertical mirror, near/far swap rechecked).
""")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="""# Verbatim log Dec 20 2026 23:59 CST (BROTHERMAN belt restore exact gated clean, both sides)

Owner (2026-12-20 23:59:33 CST, replying to BROTHERMAN all angles belt fixed):
"Alright good That's great. That's perfect. Actually it's not perfect. Why did you start doing it differently because now his rig looks different from the side than it looked before like his legs and hips and everything are different when all I did was ask you to change the belt now you made him look different from his side views like you made his butt and his legs all weird looking. Compared to the gate proven clean build uh four gate passes before render the one you just sent me between those two messages fix his side profile of his legs and everything below the belt just like that was because you didn't need to change that stuff to fix the belt."

Fix: gated clean v8 restored exact both sides, only pelvis z28->32 belt layer over tank hem, full front plate uncropped, pieces hash-identical, gate PASS 5+5. NOT APPROVED pending verdict.
"""
 vpath="docs/verbatim-log/cape-jones-belt-restore-dec20-2359.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-belt-restore-dec20-2359b.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="BROTHERMAN belt restore gated clean exact both sides: only pelvis layer over tank hem, full belt front uncropped, legs hips butt hash-identical unchanged, pre-render gate PASS 5+5 NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 try:
  gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False})); break
 except SystemExit:
  print("main moved, retry keep-both"); continue
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
cur=gh([f"repos/{REPO}/contents/{BASE}/proof/gate-belt-restore-both-sides.json?ref={chk}"])
remote=json.loads(base64.b64decode(cur["content"]))
assert all(v.get("pass") for v in remote["gate_side_right"].values()) and all(v.get("pass") for v in remote["gate_side_left"].values())
import hashlib
hp=gh([f"repos/{REPO}/contents/{BASE}/proof/belt-restore-both-sides.jpg?ref={chk}"])
local=hashlib.sha256(open("proof/belt-restore-both-sides.jpg","rb").read()).hexdigest()
rem=hashlib.sha256(base64.b64decode(hp["content"])).hexdigest()
assert local==rem, (local,rem)
print("LANDED",chk,"files",len(mapping),"both-sides sheet hash match",local[:12])
