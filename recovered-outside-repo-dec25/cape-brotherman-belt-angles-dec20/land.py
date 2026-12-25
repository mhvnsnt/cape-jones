import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-belt-angles-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/belt-angles-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-belt-angles.json"))
assert all(v.get("pass") for v in gate["gate_pass_key_poses"].values()), gate
files=["README.md","build_belt_angles.py","fix_sheet.py","extract.py",
"proof/gate-belt-angles.json","proof/belt-side-poses.jpg","proof/belt-front-zoom.jpg",
"proof/belt-zoom-joints.jpg","proof/eye-check-belt-pieces.jpg",
"proof/brotherman-all-angles-belt-fixed.jpg","proof/brotherman-other-direction-back.jpg",
"renders/brotherman-belt-side-fight-proof.mp4","renders/brotherman-all-angles-turntable.mp4"]
files+=sorted(glob.glob("pieces/*.png"))+sorted(glob.glob("sheets/*.webp"))
files+=sorted(glob.glob("builds/rest/pieces/*.png"))+["builds/rest/build-manifest.json"]
mapping={f:f"{BASE}/{f}" for f in files}
from concurrent.futures import ThreadPoolExecutor
def up(item):
 f,path=item; data=open(f,"rb").read(); print(path,len(data),flush=True)
 return {"path":path,"mode":"100644","type":"blob","sha":blob(data)}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,mapping.items()))
def fetch(path,head):
 try:
  cur=gh([f"repos/{REPO}/contents/{path}?ref={head}"]); return base64.b64decode(cur["content"]).decode()
 except SystemExit: return ""
for attempt in range(3):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENT_COMMS.md","belt-angles-dec20 Dec20 23:41","""
- BROTHERMAN belt-angles-dec20 Dec20 23:41 CST: owner caught championship belt front cropped at side. Root cause pelvis belt plate front x850 behind torso front x886 + square-cut belt sliver on torso bottom. Fresh generated FLA torso (clean hem no belt) + pelvis (FULL gold front plate proud of stomach) eye-checked before attach, pre-render gate PASS 5 key poses before render. Other direction side-left baked mirror belt full, back + all 8 angles sheet/turntable. NOT APPROVED pending verdict. Path production/2d-parking-lot/brotherman-fla/belt-angles-dec20/
"""),
  ("WHERE-IS-EVERYTHING.md","belt-angles-dec20","""
- BROTHERMAN belt front fix + other direction + back + all angles (full championship belt front plate side both directions, clean tank hem, gate PASS): `production/2d-parking-lot/brotherman-fla/belt-angles-dec20/` proof `renders/brotherman-all-angles-turntable.mp4` NOT APPROVED pending verdict Dec 20 2026.
"""),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","belt-angles-dec20 belt front","""
- BROTHERMAN belt-angles-dec20 belt front fix side rig + side-left other direction + back + 8 angles (generated FLA full belt front plate, clean hem, pre-render gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 23:41 CST. Approved v16 front / v8 side base unchanged.
"""),
  ("AGENTS.md","BELT FRONT FULL LAW (owner Dec 20 2026 23:41","""
- BELT FRONT FULL LAW (owner Dec 20 2026 23:41 CST, BROTHERMAN side rigs): championship belt front plate must sit clean and FULL at the side, proud of the stomach, never cropped behind the torso, never a square-cut belt sliver on the torso piece. Tank hem shaped clean above the belt; pelvis/belt layer over hem. Check belt front edge against torso front edge measured before showing; zoom belt proof every side rig. Same both directions (baked vertical mirror, near/far swap rechecked).
""")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="""# Verbatim log Dec 20 2026 23:41 CST (BROTHERMAN belt front, other direction, back, all angles)

Owner (2026-12-20 23:41:41 CST, replying to BROTHERMAN v8 gated fight proof):
"Okay I'm noticing you don't have like at the bottom of his stomach you have the top of his championship belt but it looks like his championship belt isn't sitting clean or it's kind of cropped off. Can you get that fixed? To where he has the full front of the championship belt and it's not like cropped off there when he's at the side. From the side and then can you show me him looking the other direction? Can you show me him from the back? Can you do the full rig from all the angles with no shortcuts taken the full gumball level um fosters home from imaginary friends level all that level rig that we've been building together."

Fix: generated FLA torso clean hem + pelvis full belt front plate proud of stomach, eye-checked before attach, pre-render gate PASS 5 poses, side-left other direction baked mirror, back and all 8 angles sheet/turntable. NOT APPROVED pending verdict.
"""
 vpath="docs/verbatim-log/cape-jones-belt-angles-dec20-2341.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-belt-angles-dec20-2341b.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="BROTHERMAN belt front full at side fix + other direction + back + all 8 angles: generated FLA clean hem/full championship plate proud of stomach, eye-checked, pre-render gate PASS NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 try:
  gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False})); break
 except SystemExit:
  print("main moved, retry keep-both"); continue
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
cur=gh([f"repos/{REPO}/contents/{BASE}/proof/gate-belt-angles.json?ref={chk}"])
remote=json.loads(base64.b64decode(cur["content"]))
assert all(v.get("pass") for v in remote["gate_pass_key_poses"].values())
import hashlib
hp=gh([f"repos/{REPO}/contents/{BASE}/pieces/pelvis.png?ref={chk}"])
local=hashlib.sha256(open("pieces/pelvis.png","rb").read()).hexdigest()
rem=hashlib.sha256(base64.b64decode(hp["content"])).hexdigest()
assert local==rem, (local,rem)
print("LANDED",chk,"files",len(mapping),"pelvis hash match",local[:12])
