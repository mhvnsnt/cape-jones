import subprocess,json,base64,os,time,hashlib,glob
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-right-hand-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/angles-right-hand-v7"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-side-v7.json")); assert gate["pass"]
mapping={"README.md":f"{BASE}/README.md","build_v7.py":f"{BASE}/build_v7.py",
"proof/gate-side-v7.json":f"{BASE}/proof/gate-side-v7.json",
"proof/side-v7-poses.jpg":f"{BASE}/proof/side-v7-poses.jpg",
"proof/zoom-joints-v7.jpg":f"{BASE}/proof/zoom-joints-v7.jpg",
"proof/side-v7-pieces.jpg":f"{BASE}/proof/side-v7-pieces.jpg",
"grease-pencil/side-v7-overlays.jpg":f"{BASE}/grease-pencil/side-v7-overlays.jpg",
"grease-pencil/side-skeleton-overlay.jpg":f"{BASE}/grease-pencil/side-skeleton-overlay.jpg",
"grease-pencil/side-full-overlay.jpg":f"{BASE}/grease-pencil/side-full-overlay.jpg",
"grease-pencil/side-combined-overlay.jpg":f"{BASE}/grease-pencil/side-combined-overlay.jpg",
"renders/brotherman-side-v7-right-hand-proof.mp4":f"{BASE}/renders/brotherman-side-v7-right-hand-proof.mp4"}
for f in sorted(glob.glob("pieces/side/*.png")): mapping[f]=f"{BASE}/pieces/side/{os.path.basename(f)}"
for f in sorted(glob.glob("pieces-v7/side/*.png")): mapping[f]=f"{BASE}/pieces-v7/side/{os.path.basename(f)}"
for f in sorted(glob.glob("sheets/*.webp")): mapping[f]=f"{BASE}/sheets/{os.path.basename(f)}"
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
  ("AGENT_COMMS.md","angles-right-hand-v7 Dec20 18:55","""
- BROTHERMAN side angles-right-hand-v7 Dec20 18:55 CST: owner caught v6 near hand STILL left (thumb underneath/bottom) and head layer above near arm in arm_up. V7 fresh generated RIGHT back-of-fist thumb along TOP, pinky side BOTTOM, no thumb below; layer gated far LEFT arm z13-16 beneath head z60 beneath near RIGHT arm z64-66, hand under tape. Knees/tank/tape kept, gate PASS. NOT APPROVED pending verdict, v6 superseded, approved v16 front unchanged. Path production/2d-parking-lot/brotherman-fla/angles-right-hand-v7/
"""),
  ("WHERE-IS-EVERYTHING.md","angles-right-hand-v7","""
- BROTHERMAN side RIGHT-HAND rig v7 (near RIGHT back-of-fist thumb TOP pinky BOTTOM, far LEFT hand, near arm above head far arm beneath head, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-right-hand-v7/` proof `renders/brotherman-side-v7-right-hand-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V6 superseded (left hand thumb underneath, head over near arm).
"""),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","angles-right-hand-v7 side right-hand","""
- BROTHERMAN angles-right-hand-v7 side right-hand+layer rig (generated RIGHT back-of-fist thumb top pinky bottom, far left hand, near arm z64-66 above head z60 above far arm z13-16, measured fit, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 18:55 CST. Angles-knee-hand-v6 superseded (still left hand thumb underneath, head over near arm). Approved v16 front remains default.
"""),
  ("AGENTS.md","RIGHT HAND THUMB-TOP + ARM LAYER LAW (owner Dec 20 2026 18:55","""
- RIGHT HAND THUMB-TOP + ARM LAYER LAW (owner Dec 20 2026 18:55 CST, all side rigs, CORRECTS the 18:46 thumb-underneath wording which was wrong): side view near hand is his RIGHT hand, back of fist/hand to camera, THUMB ALONG THE TOP of the fist if visible, pinky side at the BOTTOM; thumb protruding underneath/bottom = LEFT hand, impossible, never show it. Far hand distinct LEFT hand, never two left hands/clones. Layer: near arm chain TOP layer above head/torso always (arms raised, near arm over head), far arm beneath head; head never on top layer over near arm. Knee/shin/boot attachment law from 18:46 stands. Zoom proof wrist + arm_up head/arm before showing. Never make owner repeat this.
""")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="""# Verbatim log part Dec 20 2026 18:55 CST (BROTHERMAN right hand thumb-top + arm layer)

Owner (2026-12-20 18:55:43 CST, replying to BROTHERMAN side v6 knee hand proof):
"Okay that's still a left hand and when he raises his arms above his head you have his head on the top layer above his arm. His arm is closer to us so it would be on the his arm that's closer to us would be on the top layer above his head his arm that's further away from us would be on the layer beneath his head. You see so you're still doing some things wrong and that fist is still a left hand fist. That's not a right hand fist. We need to not see his thumb. You keep showing his thumb. We need to not see his thumb."

Clarifications same turn: thumb if visible is on TOP of the fist, not the bottom; right near hand thumb inside/top, pinky end at bottom (thumb-underneath is impossible for the near right hand).
"""
 t.append({"path":"docs/verbatim-log/cape-jones-spawn-games-and-repos-part-14-dec20-1855.md","mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="BROTHERMAN side rig v7 right hand: RIGHT back-of-fist thumb TOP pinky BOTTOM no thumb underneath, near arm layer above head far arm beneath, generated FLA measured fit, zoom gate PASS NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 try:
  gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False})); break
 except SystemExit:
  print("main moved, retry keep-both"); continue
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
cur=gh([f"repos/{REPO}/contents/{BASE}/proof/gate-side-v7.json?ref={chk}"])
remote=json.loads(base64.b64decode(cur["content"]))
print("LANDED",newcommit["sha"],"files",len(t),"readback_match",chk==newcommit["sha"],"gate_pass_remote",remote["pass"])
