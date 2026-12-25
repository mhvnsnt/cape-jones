import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-universal-8dir-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/universal-8dir"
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
gate=json.load(open("proof/gate-8dir.json")); assert gate["pass"]
files=["README.md","registry.json","build_8dir.py","proof/gate-8dir.json","proof/brotherman-8dir-sheet.jpg","proof/zoom-8dir.jpg","grease-pencil/brotherman-8dir-overlays.jpg","renders/brotherman-8dir-turntable-proof.mp4"]
files+=sorted(glob.glob("pieces/directions/*.png"))+sorted(glob.glob("sheets/*.webp"))+sorted(glob.glob("pieces-raw/*/*.png"))+sorted(glob.glob("pieces-raw/*/meta.json"))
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
for attempt in range(4):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENT_COMMS.md","universal-8dir Dec20 19:25","""
- BROTHERMAN universal-8dir Dec20 19:25 CST: owner approved side v8 "perfect perfect", ordered 8 directions one universal rig (front v16 approved, 3Q front R, side R v8 approved, 3Q back R, back, 3Q back L, side L, 3Q front L) Gumball/Foster standard for BROTHERMAN/Cape Jones/all cast. Mirror = VERTICAL axis baked, near/far swap, no runtime negative scale, chest text readable. Generated FLA 3Q/back sheets assembled measured, GP dual overlays, both feet every direction, white tape flush, gate border0 PASS. New dirs NOT APPROVED pending verdict. Path production/2d-parking-lot/brotherman-fla/universal-8dir/
"""),
  ("WHERE-IS-EVERYTHING.md","brotherman-fla/universal-8dir","""
- BROTHERMAN universal 8-direction rig (front v16 APPROVED, side R v8 APPROVED perfect, 3Q/back generated FLA, left dirs baked vertical-axis mirrors, GP overlays, turntable proof, gate PASS): `production/2d-parking-lot/brotherman-fla/universal-8dir/` proof `renders/brotherman-8dir-turntable-proof.mp4` new dirs NOT APPROVED pending verdict Dec 20 2026.
"""),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","universal-8dir 8-direction","""
- BROTHERMAN universal-8dir 8-direction rig: front v16 APPROVED, side-right v8 APPROVED perfect Dec20 19:25 CST; 3Q-front-right/3Q-back-right/back generated FLA + baked vertical-axis mirrors (side-left from v8) NOT APPROVED pending owner verdict. Mirror rule vertical axis baked, near/far swap, text readable, no runtime negative scale.
"""),
  ("AGENTS.md","UNIVERSAL 8-DIRECTION RIG LAW (owner Dec 20 2026 19:25","""
- UNIVERSAL 8-DIRECTION RIG LAW (owner Dec 20 2026 19:25 CST, all characters): every character rig is ONE universal rig with 8 directions — front, 3Q-front-right, side-right, 3Q-back-right, back, 3Q-back-left, side-left, 3Q-front-left — Gumball/Foster's standard, industry mapping/targeting, automatic computing, dual Grease Pencil overlays (skeleton + full linework separate + combined), measured landmark fit accurate first time. Other-side facing = flip across VERTICAL axis BAKED into pieces (never inverted/upside-down, never runtime negative-X scale); near/far limbs swap and hand anatomy is re-eye-checked after mirroring (near hand becomes other hand, back-of-fist surface law still applies); chest text/logos restored readable, never reversed. Both feet drawn correct every direction. Generated FLA pieces only, no procedural/shortcut pieces, clean alpha border 0, no square crop/window. Approved directions never regress; new directions enter NOT APPROVED pending verdict. BROTHERMAN front v16 + side-right v8 APPROVED perfect are the reference standard.
""")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="""# Verbatim log part Dec 20 2026 19:25 CST (BROTHERMAN side v8 approved, universal 8 directions)

Owner (2026-12-20 19:25:27 CST, replying to BROTHERMAN side v8 back fist proof):
"Okay perfect perfect. And so now we need to get this same rig but facing the other direction you know so would that mean flipped or mirrored or inverted on which axis to get it facing the other direction so if we wanted to see the other side and then we get a back rig and then we build it the all of them onto one universal rig for Brother man where we have his approved front rig, his approved both side facing rigs build approved three quarter rigs for back and front facing and for facing both directions pretty much all what is that eight directions. That's eight directions and get all eight directions built onto one rig just how Gumball and motherfucking Foster's home and everything does do this for him and for Cape Jones and for all the other ones using industry standard stuff mapping and targeting. Automatic and computing stuff and grease pencil stuff so we do it accurately the first time. And so I don't have to waste too many turns and tokens and then push this because it's approved."

Answer/build: mirror across VERTICAL axis baked; BROTHERMAN 8 directions built (front v16 approved, side-right v8 approved, generated 3Q/back, baked mirrors), new dirs NOT APPROVED pending verdict; Cape Jones/cast lane same system.
"""
 vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-16-dec20-1925.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-16b-dec20-1925.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="BROTHERMAN universal 8-direction rig: side v8 APPROVED perfect, front v16 approved, generated FLA 3Q/back, baked vertical-axis mirrors, GP overlays, both feet, gate PASS, new dirs NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 try:
  gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False})); break
 except SystemExit:
  print("main moved, retry keep-both"); continue
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
cur=gh([f"repos/{REPO}/contents/{BASE}/proof/gate-8dir.json?ref={chk}"])
remote=json.loads(base64.b64decode(cur["content"]))
print("LANDED",chk,"remote gate pass",remote["pass"],"files",len(mapping))
