import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-universal-8dir-v2-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/universal-8dir-v2"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  if '404' in r.stderr or '422' in r.stderr: raise SystemExit(r.stderr[:500])
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-8dir-v2.json")); assert gate["pass"]
files=["README.md","build_v2.py","land_v2.py","proof/gate-8dir-v2.json",
 "proof/brotherman-8dir-v2-sheet.jpg","proof/zoom-8dir-v2.jpg",
 "grease-pencil/brotherman-8dir-v2-gp-sheet.jpg","renders/brotherman-8dir-v2-turntable.mp4",
 "pieces/meta.json"]
files+=sorted(glob.glob("pieces/directions/*.png"))+sorted(glob.glob("references/*.webp"))
files+=sorted(glob.glob("pieces/0*/*.png"))
mapping={f:f"{BASE}/{f}" for f in files}
from concurrent.futures import ThreadPoolExecutor
def up(item):
 f,path=item; data=open(f,"rb").read()
 return {"path":path,"mode":"100644","type":"blob","sha":blob(data)}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,mapping.items()))
print("blobs",len(tree),flush=True)
def fetch(path,head):
 try:
  cur=gh([f"repos/{REPO}/contents/{path}?ref={head}"]); return base64.b64decode(cur["content"]).decode()
 except SystemExit: return ""
for attempt in range(4):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENT_COMMS.md","universal-8dir-v2 Dec20 19:41","""
- BROTHERMAN universal-8dir-v2 CORRECTED Dec20 19:41 CST: owner rejected v1 as slop/guessing (3Q-front sliced/pointy tank, detached arm notch, near-profile head, proportion drift; 3Q-back giant near arm; back crown ring; mirrors inherited). v1 SUPERSEDED. v2 whole-figure method: clean existing 3Q-front + back whole figures eye-checked standalone and used; missing 3Q-back generated ONE whole figure identity-locked from approved front/side, eye-checked before cutting; front v16 + side-right v8 APPROVED unchanged; left dirs baked vertical-axis mirrors, 3Q-front-left text readable; anatomical segmentation pieces, dual GP overlays GUIDE, canonical height/baseline all 8 deviation 0%, junction coverage 100%, border0 gate PASS. New dirs NOT APPROVED pending verdict. Path production/2d-parking-lot/brotherman-fla/universal-8dir-v2/
"""),
  ("WHERE-IS-EVERYTHING.md","brotherman-fla/universal-8dir-v2","""
- BROTHERMAN 8-direction rig v2 CORRECTED (whole-figure refs, v1 superseded, front v16 + side R v8 APPROVED unchanged, new dirs NOT APPROVED pending verdict Dec20 19:41): `production/2d-parking-lot/brotherman-fla/universal-8dir-v2/` proof `proof/brotherman-8dir-v2-sheet.jpg` + `renders/brotherman-8dir-v2-turntable.mp4`.
"""),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","universal-8dir-v2 8-direction","""
- BROTHERMAN universal-8dir-v2 8-direction rig (Dec20 19:41 CST): v1 REJECTED by owner as slop, SUPERSEDED. Front v16 APPROVED, side-right v8 APPROVED perfect, both unchanged; 3Q-front-right/back clean existing whole figures, 3Q-back-right generated whole-figure reference, left dirs baked vertical-axis mirrors (text readable) — all new dirs NOT APPROVED pending owner verdict.
""")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="""# Verbatim log part Dec 20 2026 19:41 CST (BROTHERMAN 8-direction v1 rejected, rebuild v2)

Owner (2026-12-20 19:41 CST, on BROTHERMAN universal 8-direction rig v1 proof): rejected it as slop/guessing — 3Q-front torso sliced/pointy tank, detached arm notch, head near-profile, proportions drift; 3Q-back near arm giant; back bald crown ring; mirrors inherit defects. Ordered rebuild correctly at v16 level: clean existing references at each angle first; else whole-figure reference per missing angle identity-locked from approved front+side, eye-checked standalone before cutting, regenerate if wrong; dual Grease Pencil overlays; exploded FLA pieces from approved references, clean shaped alpha, measured landmarks, canonical height/baseline, arms-front layer law, hand anatomy eye-checked; mirrors baked vertical-axis, text readable; gate JSON; proof sheet + zoom + turntable + GP sheet eye-checked, fix/regenerate internally, do not ship slop. No shortcuts.

Build answer: v2 landed production/2d-parking-lot/brotherman-fla/universal-8dir-v2/ — clean existing 3Q-front/back whole figures, generated whole-figure 3Q-back eye-checked, front v16/side v8 approved unchanged, baked mirrors text readable, segmentation pieces, GP overlays, gate PASS; new dirs NOT APPROVED pending verdict; v1 superseded.
"""
 vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-17-dec20-1941.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-17b-dec20-1941.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="BROTHERMAN 8-direction rig v2 CORRECTED whole-figure method: v1 rejected/superseded, front v16 + side v8 APPROVED unchanged, clean existing 3Q-front/back, generated whole-figure 3Q-back eye-checked, baked mirrors text readable, GP overlays, gate PASS, new dirs NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 try:
  gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False})); break
 except SystemExit:
  print("main moved, retry keep-both"); continue
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
cur=gh([f"repos/{REPO}/contents/{BASE}/proof/gate-8dir-v2.json?ref={chk}"])
remote=json.loads(base64.b64decode(cur["content"]))
print("LANDED",chk,"remote gate pass",remote["pass"],"files",len(mapping))
