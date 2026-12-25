import subprocess,json,base64,os,time
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20"))
REPO="mhvnsnt/cape-jones";BASE="production/2d-parking-lot/brotherman-fla/angles-clean-v2"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode:return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True);time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str):data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-side-lower-clean.json"));assert gate["pass"],"lower gate FAIL"
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["README.md","build_clean.py","make_lower_proof.py","pieces/meta.json",
 "pieces/side/pelvis.png","pieces/side/thigh_near.png","pieces/side/thigh_far.png",
 "pieces/side/forearm_near.png","pieces/side/forearm_far.png","pieces/side/hand_near.png","pieces/side/hand_far.png",
 "proof/side-lower-clean-before-after.jpg","proof/side-lower-clean-pieces.jpg","proof/side-lower-clean-zoom.jpg",
 "proof/gate-side-lower-clean.json","proof/side-fla-pieces-sheet.jpg","renders/brotherman-side-lower-clean-proof.mp4"]
from concurrent.futures import ThreadPoolExecutor
def up(f):
 data=open(f,"rb").read();print(f,len(data),flush=True)
 return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(data)}
with ThreadPoolExecutor(8) as ex:tree=list(ex.map(up,files))
def append_doc(path,marker,text):
 try:
  cur=gh([f"repos/{REPO}/contents/{path}?ref={head}"]);content=base64.b64decode(cur["content"]).decode()
 except SystemExit:content=""
 if marker in content:return
 tree.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
append_doc("AGENT_COMMS.md","side lower-body clean Dec20 16:58",
 "\n- BROTHERMAN side lower-body clean Dec20 16:58 CST: owner caught pants missing spots when arm moves (side pelvis cap-fill hole where rest hand occluded it, thigh hand-shaped hole, forearm/hand pants chunks). Complete clean FLA pelvis belt+pants / thigh tie-dye / forearm / hand pieces in angles-clean-v2 (clean_side_lower in build_clean.py, far clones inherit), holes 0, border alpha 0, skin px pelvis/thigh 0, pants px forearm/hand 0, gate proof/gate-side-lower-clean.json PASS. NOT APPROVED pending verdict. Approved v16 front unchanged. No square crop/invisible window, clean alpha Gumball standard.\n")
append_doc("WHERE-IS-EVERYTHING.md","side-lower-clean-proof",
 "\n- BROTHERMAN side lower-body clean FLA (pelvis/pants/thigh/forearm/hand complete, no pants hole when arm moves): `production/2d-parking-lot/brotherman-fla/angles-clean-v2/` proof `renders/brotherman-side-lower-clean-proof.mp4` NOT APPROVED pending verdict Dec 20 2026.\n")
append_doc("docs/RIG-APPROVAL-STATUS-DEC20.md","side lower-body clean completion",
 "\n- BROTHERMAN angles-clean-v2 side lower-body clean completion (pelvis/pants/thigh/forearm/hand complete clean FLA, gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 16:58 CST. Approved v16 front remains default.\n")
newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"BROTHERMAN side pelvis pants thigh forearm hand clean FLA no missing spots arm move NOT APPROVED pending verdict","tree":newtree["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False}))
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
# read-back pelvis blob
cur=gh([f"repos/{REPO}/contents/{BASE}/pieces/side/pelvis.png?ref={chk}"])
import hashlib
local=hashlib.sha256(open("pieces/side/pelvis.png","rb").read()).hexdigest()
remote=hashlib.sha256(base64.b64decode(cur["content"])).hexdigest()
print("LANDED",newcommit["sha"],"files",len(tree),"parent",head,"readback_match",chk==newcommit["sha"],"pelvis_hash_match",local==remote)
