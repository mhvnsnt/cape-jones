import subprocess,json,base64,os,time,hashlib,glob
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-side-measured-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/angles-measured-v4"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-side-measured.json")); assert gate["pass"]
mapping={"README.md":f"{BASE}/README.md","build_side_measured.py":f"{BASE}/build_side_measured.py",
"proof/gate-side-measured.json":f"{BASE}/proof/gate-side-measured.json",
"proof/side-measured-poses.jpg":f"{BASE}/proof/side-measured-poses.jpg",
"proof/zoom-joints-measured.jpg":f"{BASE}/proof/zoom-joints-measured.jpg",
"proof/side-measured-pieces.jpg":f"{BASE}/proof/side-measured-pieces.jpg",
"grease-pencil/side-measured-overlays.jpg":f"{BASE}/grease-pencil/side-measured-overlays.jpg",
"grease-pencil/side-skeleton-overlay.jpg":f"{BASE}/grease-pencil/side-skeleton-overlay.jpg",
"grease-pencil/side-full-overlay.jpg":f"{BASE}/grease-pencil/side-full-overlay.jpg",
"grease-pencil/side-combined-overlay.jpg":f"{BASE}/grease-pencil/side-combined-overlay.jpg",
"renders/brotherman-side-measured-proof.mp4":f"{BASE}/renders/brotherman-side-measured-proof.mp4"}
for f in sorted(glob.glob("pieces/side/*.png")): mapping[f]=f"{BASE}/pieces/side/{os.path.basename(f)}"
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
  ("AGENT_COMMS.md","angles-measured-v4 Dec20 18:10","\n- BROTHERMAN side angles-measured-v4 Dec20 18:10 CST: owner caught elbow bending BACKWARDS (v3 flex +125, positive=backward in FK sign), arms/wrists not flush/scaled, head floating, GP skeleton dots wrong. V4 measured rebuild: similarity-fit generated FLA pieces sensed prox/distal landmarks to measured skeleton, elbow flexion NEGATIVE forward gated -145..+10, wrist pivot sensed tape centre hand under tape, head pivot neck base seated strap de-duplicated, dual GP overlays skeleton+full separate+combined, zoom joint gate PASS border alpha 0 junction coverage >=0.979. NOT APPROVED pending verdict, v3 superseded, approved v16 front unchanged. Honest: generated tape art weak colour-corrected white, fresh exploded sheet retry owed (image gen busy), figure thinner than source, front/3q/back owe same audit. Path production/2d-parking-lot/brotherman-fla/angles-measured-v4/\n"),
  ("WHERE-IS-EVERYTHING.md","angles-measured-v4","\n- BROTHERMAN side MEASURED rig v4 (elbow forward gated, flush joints, head seated, GP overlays, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-measured-v4/` proof `renders/brotherman-side-measured-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V3 generated side superseded.\n"),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","angles-measured-v4 side measured","\n- BROTHERMAN angles-measured-v4 side measured rig (similarity-fit generated FLA, elbow forward gated, head seated, GP dual overlays, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 18:10 CST. Angles-generated-v3 superseded (elbow backwards). Approved v16 front remains default.\n"),
  ("AGENTS.md","ELBOW SIGN + MEASURED LANDMARK LAW (owner Dec 20 2026 18:10","\n- ELBOW SIGN + MEASURED LANDMARK LAW (owner Dec 20 2026 18:10 CST, all rigs/angles): never guess placement. Every piece similarity-fit sensed proximal/distal landmarks to measured skeleton joints (v15/v16 front method every angle), wrist pivot sensed tape/wrist centre hand under tape, head pivot neck base seated into torso, dual Grease Pencil overlays skeleton+full linework separate+combined measured on source concept, zoom-in joint proof + junction coverage/overlap gate + joint limits asserted before showing. FK sign documented per rig: BROTHERMAN side positive=backward, elbow flexion NEGATIVE forward gated -145..+10, backwards elbow fails build. Bbox-centring pieces into old canvases is banned guessing. Never make owner repeat this.\n")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="# Verbatim log part Dec 20 2026 18:10 CST (BROTHERMAN side measured)\n\nOwner (2026-12-20 18:10:02 CST, replying to BROTHERMAN side generated FLA proof):\n\"Okay you have the joint where he's bending his forearm where the elbow would be you're bending it the wrong direction you're bending it backwards. And you don't have his arms um cleanly flush onto there. You're doing a lot of things wrong you're just throwing things together it's not clean and flush it's not looking like um the source concept you're not using the grease pencil rigs you're not using the um. Methods we built through all the high high um high number of Vs that we built like V15 and forward and all the on all the front rigs for brother man you're not doing it the same way for all the side rigs and all his concepts and all that stuff. You gotta get this all done cleanly and put together cleanly from every angle and stop just throwing things together with guesses. You need to compute and zoom in and measure on every part on every limb because right now you're just doing you're throwing the arms on there and the wrists on there very not clean, very not scaled right not put cleanly to the joints and it looks really it just looks really bad and same with his head the his top like where his head is connected onto his shoulders. And onto his torso it's like floating. It's really bad you gotta fix all that stuff man I don't want to have to explain all this stuff every time bro you're doing stuff so wrong.\"\n"
 t.append({"path":"docs/verbatim-log/cape-jones-spawn-games-and-repos-part-11-dec20-1810.md","mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="BROTHERMAN side rig v4 measured: elbow forward gated, similarity-fit sensed landmarks flush joints, head seated, GP dual overlays, zoom gate PASS NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 try:
  gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False})); break
 except SystemExit:
  print("main moved, retry keep-both"); continue
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
cur=gh([f"repos/{REPO}/contents/{BASE}/proof/gate-side-measured.json?ref={chk}"])
remote=json.loads(base64.b64decode(cur["content"]))
print("LANDED",newcommit["sha"],"files",len(t),"readback_match",chk==newcommit["sha"],"gate_pass_remote",remote["pass"])
