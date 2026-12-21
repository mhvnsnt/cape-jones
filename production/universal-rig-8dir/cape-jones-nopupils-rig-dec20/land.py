import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-jones-nopupils-rig-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/cape-jones-nopupils-rig-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True)
  if '404' in r.stderr: raise RuntimeError('404')
  time.sleep(5)
 raise RuntimeError(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
files=["README.md","build_rig.py","land.py","rig-pivots.json","proof/gate-nopupils-rig.json",
 "proof/cape-jones-nopupils-rig-walk-fight-8dir.mp4","proof/contact-walk-8dir-nopupils.jpg",
 "proof/zoom-eyes-pupils-vs-nopupils.jpg"]
files+=sorted(glob.glob("directions-nopupils/*.png"))+sorted(glob.glob("pieces-nopupils/*/*.png"))
files+=sorted(glob.glob("pupils-approved/*"))
mapping={f:f"{BASE}/{f}" for f in files}
from concurrent.futures import ThreadPoolExecutor
def up(item):
 f,path=item; return {"path":path,"mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(4) as ex: tree=list(ex.map(up,mapping.items()))
print("blobs",len(tree),flush=True)
def fetch(path,head):
 try:
  cur=gh([f"repos/{REPO}/contents/{path}?ref={head}"])
  return base64.b64decode(cur["content"]).decode()
 except Exception: return ""
LAW="""
- CAPE PUPILS APPROVED / NO-PUPILS DEFAULT RIG (owner Dec20 20:23 CST): measured Cape Jones turntable APPROVED PERFECT as WITH-PUPILS version (expression/universe-language variant only, saved pupils-approved/). Default rig face NO PUPILS, 90% white Batman/Robin mask eyes. Articulated FK 8-direction rig (sensed prox/dist pivots, arms-front z, cape top back dirs, whole-body direction swaps, idle/walk/fight every direction): production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/ no-pupils NOT APPROVED pending verdict. Honest: approved turntable was whole-figure directions, articulation built after; band-slice joint caps + forearm canonical rebuild still owed.
"""
for attempt in range(4):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENTS.md","CAPE PUPILS APPROVED",LAW),
  ("AGENT_COMMS.md","cape-jones-nopupils-rig-dec20","\n- Cape pupils/no-pupils rig Dec20 20:23 CST: measured turntable APPROVED PERFECT as with-pupils expression version; no-pupils default (90% white eyes) articulated FK 8-dir idle/walk/fight proof built+landed production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/ NOT APPROVED pending verdict.\n"),
  ("WHERE-IS-EVERYTHING.md","cape-jones-nopupils-rig-dec20","\n- Cape Jones pupils APPROVED + no-pupils default articulated 8-dir rig (walk/fight proof, pivots, pieces): `production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/`\n"),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","cape-jones-nopupils-rig-dec20","\n- Cape Jones measured turntable WITH PUPILS: APPROVED PERFECT owner Dec20 20:23 CST (expression variant). No-pupils articulated 8-dir rig: NOT APPROVED pending verdict. Path production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/\n")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="# Verbatim Dec20 20:23 CST Cape pupils approved, no-pupils rig\n\nOwner 20:23: Perfect. Is this an actual rig? Can it move and fight and walk around from every angle, save this as the with pupils version, make one without pupils and show me that.\n\nAnswer/build: approved measured turntable was whole-figure directions; articulated FK 8-dir rig built from pieces, sensed pivots, idle/walk/fight punch-kick every direction, pupils version saved APPROVED PERFECT expression variant, no-pupils default 90% white eyes NOT APPROVED pending verdict. Landed production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/\n"
 vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-19-dec20-2023.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-19b-dec20-2023.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="Cape Jones pupils version APPROVED PERFECT saved + no-pupils default articulated FK 8-dir rig idle/walk/fight every direction, NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:
  print("LANDED",newcommit["sha"]); break
 print("ref race",r.stderr[:200]); time.sleep(5)
else: raise SystemExit("landing failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"])
print("readback",chk["sha"],chk["size"])
chk2=gh([f"repos/{REPO}/contents/{BASE}/proof/cape-jones-nopupils-rig-walk-fight-8dir.mp4?ref=main"])
print("video readback",chk2["sha"],chk2["size"])
