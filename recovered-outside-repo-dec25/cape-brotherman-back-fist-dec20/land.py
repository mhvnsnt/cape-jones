import subprocess,json,base64,os,time,hashlib,glob
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-back-fist-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/angles-back-fist-v8"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-side-v8.json")); assert gate["pass"]
mapping={"README.md":f"{BASE}/README.md","build_v8.py":f"{BASE}/build_v8.py",
"proof/gate-side-v8.json":f"{BASE}/proof/gate-side-v8.json",
"proof/side-v8-poses.jpg":f"{BASE}/proof/side-v8-poses.jpg",
"proof/zoom-joints-v8.jpg":f"{BASE}/proof/zoom-joints-v8.jpg",
"proof/side-v8-pieces.jpg":f"{BASE}/proof/side-v8-pieces.jpg",
"grease-pencil/side-v8-overlays.jpg":f"{BASE}/grease-pencil/side-v8-overlays.jpg",
"proof/hand-near-piece-eye-check.jpg":f"{BASE}/proof/hand-near-piece-eye-check.jpg",
"grease-pencil/side-skeleton-overlay.jpg":f"{BASE}/grease-pencil/side-skeleton-overlay.jpg",
"grease-pencil/side-full-overlay.jpg":f"{BASE}/grease-pencil/side-full-overlay.jpg",
"grease-pencil/side-combined-overlay.jpg":f"{BASE}/grease-pencil/side-combined-overlay.jpg",
"renders/brotherman-side-v8-back-fist-proof.mp4":f"{BASE}/renders/brotherman-side-v8-back-fist-proof.mp4"}
for f in sorted(glob.glob("pieces/side/*.png")): mapping[f]=f"{BASE}/pieces/side/{os.path.basename(f)}"
for f in sorted(glob.glob("pieces-v8/side/*.png")): mapping[f]=f"{BASE}/pieces-v8/side/{os.path.basename(f)}"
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
  ("AGENT_COMMS.md","angles-back-fist-v8 Dec20 19:17","""
- BROTHERMAN side angles-back-fist-v8 Dec20 19:17 CST: owner caught v7 near hand STILL palm-side (inner palm + curled finger fronts = LEFT hand, thumb-top/pinky-bottom did not fix surface). V8 fresh generated DORSAL BACK of RIGHT fist eye-checked standalone BEFORE attach (proof/hand-near-piece-eye-check.jpg): tendon lines, knuckles index-top to pinky-bottom, NO palm, NO curled fingers, thumb hidden. Knees/tank/tape/layers kept, gate PASS. NOT APPROVED pending verdict, v7 superseded, approved v16 front unchanged. Path production/2d-parking-lot/brotherman-fla/angles-back-fist-v8/
"""),
  ("WHERE-IS-EVERYTHING.md","angles-back-fist-v8","""
- BROTHERMAN side BACK-OF-FIST rig v8 (near RIGHT dorsal back fist no palm/no curled fingers/thumb hidden, eye-checked before attach, near arm above head far beneath, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-back-fist-v8/` proof `renders/brotherman-side-v8-back-fist-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V7 superseded (palm-side left hand).
"""),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","angles-back-fist-v8 side back-fist","""
- BROTHERMAN angles-back-fist-v8 side back-fist rig (generated RIGHT dorsal back fist, no palm/curled fingers, thumb hidden, pinky bottom, eye-checked before attach, measured fit, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 19:17 CST. Angles-right-hand-v7 superseded (still palm-side left hand). Approved v16 front remains default.
"""),
  ("AGENTS.md","BACK-OF-FIST SURFACE LAW (owner Dec 20 2026 19:17","""
- BACK-OF-FIST SURFACE LAW (owner Dec 20 2026 19:17 CST, all side rigs, CORRECTS thumb-top-only check): near RIGHT hand in side view shows the DORSAL BACK of the fist to camera — smooth back of hand, tendon lines, knuckle bumps index-top to pinky-bottom. Inner palm or curled finger fronts facing camera = LEFT hand and FAILS, even if thumb is on top and pinky on bottom. Thumb hidden or along top, never underneath/bottom. EYE-CHECK THE HAND PIECE STANDALONE BEFORE ATTACHING IT, every time; never attach a piece you have not looked at. Zoom wrist proof must show back-of-hand surface, not palm. Never make owner repeat this.
""")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="""# Verbatim log part Dec 20 2026 19:17 CST (BROTHERMAN back-of-fist, no palm)

Owner (2026-12-20 19:17:00 CST, replying to BROTHERMAN side v7 right hand proof):
"Look bro you're really wasting my tokens and you're wasting time and you're wasting turns. What's so hard about generating a FLA piece of the back of his fist bro? You keep giving him a second left hand on his right hand. I keep telling you that are you not looking are you not looking at the piece you're choosing? Are you not looking at the piece you're attaching? Are you not looking at the FLA pieces we have available? Are you not generating? Do we have a FLA piece available? Answer every question I just asked you do not ignore none of my questions. And answer all of my questions."

Owner (2026-12-20 19:17:30 CST, replying to Zoom joints v7):
"The pinky is on the bottom and the thumb is on the top but that's still a palm a inside palm of a hand where you can see the fingers curled it's still a left hand. Why are you jumping me around in circles and playing dumb. It feels like you're playing dumb at this point.."

Fix: v8 dorsal back-of-right-fist piece generated and eye-checked standalone before attach, no palm, no curled finger fronts, thumb hidden, pinky bottom. NOT APPROVED pending verdict.
"""
 vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-15-dec20-1917.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-15b-dec20-1917.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="BROTHERMAN side rig v8 back-of-fist: RIGHT dorsal back fist no palm no curled fingers thumb hidden pinky bottom, piece eye-checked before attach, generated FLA measured fit, zoom gate PASS NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 try:
  gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False})); break
 except SystemExit:
  print("main moved, retry keep-both"); continue
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
cur=gh([f"repos/{REPO}/contents/{BASE}/proof/gate-side-v8.json?ref={chk}"])
remote=json.loads(base64.b64decode(cur["content"]))
import hashlib as _h
hp=gh([f"repos/{REPO}/contents/{BASE}/pieces/side/hand_near.png?ref={chk}"])
remote_hand=_h.sha256(base64.b64decode(hp["content"])).hexdigest()
local_hand=_h.sha256(open("pieces/side/hand_near.png","rb").read()).hexdigest()
print("LANDED",newcommit["sha"],"files",len(t),"readback_match",chk==newcommit["sha"],"gate_pass_remote",remote["pass"],"hand_hash_match",remote_hand==local_hand)
