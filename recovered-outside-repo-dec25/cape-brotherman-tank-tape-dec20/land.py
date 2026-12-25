import subprocess,json,base64,os,time,hashlib,glob
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-tank-tape-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/angles-tank-tape-v5"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-side-v5.json")); assert gate["pass"]
mapping={"README.md":f"{BASE}/README.md","build_v5.py":f"{BASE}/build_v5.py",
"proof/gate-side-v5.json":f"{BASE}/proof/gate-side-v5.json",
"proof/side-v5-poses.jpg":f"{BASE}/proof/side-v5-poses.jpg",
"proof/zoom-joints-v5.jpg":f"{BASE}/proof/zoom-joints-v5.jpg",
"proof/side-v5-pieces.jpg":f"{BASE}/proof/side-v5-pieces.jpg",
"grease-pencil/side-v5-overlays.jpg":f"{BASE}/grease-pencil/side-v5-overlays.jpg",
"grease-pencil/side-skeleton-overlay.jpg":f"{BASE}/grease-pencil/side-skeleton-overlay.jpg",
"grease-pencil/side-full-overlay.jpg":f"{BASE}/grease-pencil/side-full-overlay.jpg",
"grease-pencil/side-combined-overlay.jpg":f"{BASE}/grease-pencil/side-combined-overlay.jpg",
"renders/brotherman-side-v5-tank-tape-proof.mp4":f"{BASE}/renders/brotherman-side-v5-tank-tape-proof.mp4"}
for f in sorted(glob.glob("pieces/side/*.png")): mapping[f]=f"{BASE}/pieces/side/{os.path.basename(f)}"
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
  ("AGENT_COMMS.md","angles-tank-tape-v5 Dec20 18:27","\n- BROTHERMAN side angles-tank-tape-v5 Dec20 18:27 CST: owner caught v4 tank top covering shoulder too much (full teal shell, no strap/armhole) and wrist tape removed/broken shard. V5 concept-exact: fresh generated exploded FLA sheet from turnaround, narrow tank strap over trap, deep armhole bare deltoid skin inside, skin side-torso in armhole, forearm wide WHITE tape band flush to fist, head from same sheet shaped along strap no square patch, similarity-fit measured landmarks, elbow forward gated, zoom gate PASS. NOT APPROVED pending verdict, v4 superseded, approved v16 front unchanged. Path production/2d-parking-lot/brotherman-fla/angles-tank-tape-v5/\n"),
  ("WHERE-IS-EVERYTHING.md","angles-tank-tape-v5","\n- BROTHERMAN side TANK+TAPE rig v5 (tank strap/armhole bare shoulder, white wrist tape flush, head seated, zoom gate PASS): `production/2d-parking-lot/brotherman-fla/angles-tank-tape-v5/` proof `renders/brotherman-side-v5-tank-tape-proof.mp4` NOT APPROVED pending verdict Dec 20 2026. V4 measured side superseded (tank covered shoulder, tape shard).\n"),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","angles-tank-tape-v5 side tank","\n- BROTHERMAN angles-tank-tape-v5 side tank+tape rig (generated FLA strap/armhole, white tape flush, measured landmarks, zoom gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 18:27 CST. Angles-measured-v4 superseded (tank covered shoulder, wrist tape broken). Approved v16 front remains default.\n"),
  ("AGENTS.md","CONCEPT DRESS LAW (owner Dec 20 2026 18:27","\n- CONCEPT DRESS LAW (owner Dec 20 2026 18:27 CST, all rigs): dress exactly as concept art, no creative extras, never treat concept features as defects. BROTHERMAN wears a TANK TOP: narrow strap over trapezius, deep armhole, bare deltoid/shoulder skin, never a full shirt shell covering the shoulder. White wrist tape band always present full width flush forearm-to-hand, never removed or shard. Check every piece against concept/turnaround before building and in zoom proof before showing. Never make owner repeat this.\n")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="""# Verbatim log part Dec 20 2026 18:27 CST (BROTHERMAN tank + tape)

Owner (2026-12-20 18:27:07 CST, replying to zoom joints measured):
"Okay so you did hit shirt wrong and you covered it up too much because he's wearing a tank top so you kind of got it wrong like you're doing a lot of things wrong and then where you have his wrists connecting to his his hand you took away the wrist tape for some reason and the connection still not there but the white where the wrist tape is is supposed to be there. You're like not understanding his concept and how he's supposed to be dressed you're you're looking at stuff as defects and you're changing the wrong stuff and you're making more defects so you gotta fix all that and you gotta look at the concept art and stuff for him and work from there and stop getting creative with the extra stuff."
"""
 t.append({"path":"docs/verbatim-log/cape-jones-spawn-games-and-repos-part-12-dec20-1827.md","mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="BROTHERMAN side rig v5 tank+tape: concept-exact tank strap/armhole bare shoulder, white wrist tape flush, generated FLA measured fit, zoom gate PASS NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 try:
  gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False})); break
 except SystemExit:
  print("main moved, retry keep-both"); continue
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
cur=gh([f"repos/{REPO}/contents/{BASE}/proof/gate-side-v5.json?ref={chk}"])
remote=json.loads(base64.b64decode(cur["content"]))
print("LANDED",newcommit["sha"],"files",len(t),"readback_match",chk==newcommit["sha"],"gate_pass_remote",remote["pass"])
