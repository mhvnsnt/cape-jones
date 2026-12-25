import subprocess,json,base64,os,time,hashlib,glob
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-knee-hand-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/angles-knee-hand-v6"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-side-v6.json")); assert gate["pass"]
mapping={"README.md":f"{BASE}/README.md","build_v6.py":f"{BASE}/build_v6.py",
"proof/gate-side-v6.json":f"{BASE}/proof/gate-side-v6.json",
"proof/side-v6-poses.jpg":f"{BASE}/proof/side-v6-poses.jpg",
"proof/zoom-joints-v6.jpg":f"{BASE}/proof/zoom-joints-v6.jpg",
"proof/side-v6-pieces.jpg":f"{BASE}/proof/side-v6-pieces.jpg",
"grease-pencil/side-v6-overlays.jpg":f"{BASE}/grease-pencil/side-v6-overlays.jpg",
"grease-pencil/side-skeleton-overlay.jpg":f"{BASE}/grease-pencil/side-skeleton-overlay.jpg",
"grease-pencil/side-full-overlay.jpg":f"{BASE}/grease-pencil/side-full-overlay.jpg",
"grease-pencil/side-combined-overlay.jpg":f"{BASE}/grease-pencil/side-combined-overlay.jpg",
"renders/brotherman-side-v6-knee-hand-proof.mp4":f"{BASE}/renders/brotherman-side-v6-knee-hand-proof.mp4"}
mapping["extract_v6.py"]=f"{BASE}/extract_v6.py"
for f in sorted(glob.glob("pieces/side/*.png")): mapping[f]=f"{BASE}/pieces/side/{os.path.basename(f)}"
for f in sorted(glob.glob("pieces-v6/side/*.png")): mapping[f]=f"{BASE}/pieces-v6/side/{os.path.basename(f)}"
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
  ("AGENT_COMMS.md","angles-knee-hand-v6 Dec20 18:46","""
- BROTHERMAN side angles-knee-hand-v6 Dec20 18:46 CST: owner caught v5 knees/shins not attached (disconnected shin fragment) and near hand left/palm fist = two left hands. V6 generated FLA complete leg thigh-knee-shin-cuff + boot, knee overlap both legs, generated RIGHT hand back-of-fist thumb underneath near only, far distinct LEFT hand, tank/tape kept, measured fit, zoom gate PASS knee/shin/boot/wrist coverage 1.0. NOT APPROVED pending verdict, v5 superseded, approved v16 front unchanged. Path production/2d-parking-lot/brotherman-fla/angles-knee-hand-v6/
"""),
  ("WHERE-IS-EVERYTHING.md","angles-knee-hand-v6","""
- BROTHERMAN side KNEE+HAND rig v6 (connected thigh-knee-shin both legs, near RIGHT back-of-fist thumb under, far LEFT hand, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-knee-hand-v6/` proof `renders/brotherman-side-v6-knee-hand-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V5 superseded (knee gap, two left hands).
"""),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","angles-knee-hand-v6 side knee","""
- BROTHERMAN angles-knee-hand-v6 side knee+hand rig (generated FLA connected leg both sides, near right back-of-fist, far left hand, measured fit, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 18:46 CST. Angles-tank-tape-v5 superseded (knee/shin disconnected, two left hands). Approved v16 front remains default.
"""),
  ("AGENTS.md","KNEE + HAND ANATOMY LAW (owner Dec 20 2026 18:46","""
- KNEE + HAND ANATOMY LAW (owner Dec 20 2026 18:46 CST, all side rigs): thigh-knee-shin-boot cleanly attached both legs every pose, overlap at knee and boot top, never disconnected shin fragment/gap. Side view near hand is his RIGHT hand: back of fist/hand to camera, thumb underneath/front, never palm/left hand; far hand is distinct LEFT hand, never two left hands or clones. Anatomy/perspective checked in zoom proof knee + wrist before showing. Never make owner repeat this.
""")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="""# Verbatim log part Dec 20 2026 18:46 CST (BROTHERMAN knees + right hand)

Owner (2026-12-20 18:46:08 CST, replying to BROTHERMAN side v5 tank tape proof):
"Okay now his knees need to be more attached cleanly to his knee and his shin. Um on both legs and um on the hand that's closest to us okay the hand that's furthest away from us right which would be his left hand. Because you know his right hand is the one that's near us. His right hand we need to see the back of his fist. So you need to understand that from perspective and from anatomy is that if he was standing on the side like this we would see the back of his fist. We need to see the back of his hand a closed I mean of his closed hand or the back of his open hand from this side angle not pretty much you're showing you you gave him two left hands. He needs a right hand you need to give him his right hand. And then it'll be fixed when you fix the legs and the hand."
"""
 t.append({"path":"docs/verbatim-log/cape-jones-spawn-games-and-repos-part-13-dec20-1846.md","mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="BROTHERMAN side rig v6 knee+hand: connected thigh-knee-shin both legs, near RIGHT back-of-fist thumb under, far LEFT hand, generated FLA measured fit, zoom gate PASS NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 try:
  gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False})); break
 except SystemExit:
  print("main moved, retry keep-both"); continue
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
cur=gh([f"repos/{REPO}/contents/{BASE}/proof/gate-side-v6.json?ref={chk}"])
remote=json.loads(base64.b64decode(cur["content"]))
print("LANDED",newcommit["sha"],"files",len(t),"readback_match",chk==newcommit["sha"],"gate_pass_remote",remote["pass"])
