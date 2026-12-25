import subprocess, json, base64, os, time
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/angles-clean-v2"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
  json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-side-torso-clean.json")); assert gate["pass"]
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["README.md","build_clean.py","pieces/meta.json","pieces/side/torso.png",
 "proof/gate-side-torso-clean.json","proof/side-torso-clean-before-after.jpg",
 "proof/side-torso-clean-piece.jpg","proof/side-fla-pieces-sheet.jpg",
 "renders/brotherman-side-torso-clean-proof.mp4"]
from concurrent.futures import ThreadPoolExecutor
def up(f):
 data=open(f,"rb").read(); print(f,len(data),flush=True)
 return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(data)}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
def append_doc(path,marker,text):
 try:
  cur=gh([f"repos/{REPO}/contents/{path}?ref={head}"])
  content=base64.b64decode(cur["content"]).decode()
 except SystemExit: content=""
 if marker in content: return
 tree.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
append_doc("AGENT_COMMS.md","side torso clean Dec20 16:47",
 "\n- BROTHERMAN side torso clean Dec20 16:47 CST: owner caught second set of arms down his side in side angle. Replaced side torso FLA piece with complete tank torso arms removed (back strap/chest exact, occluded side panel painted own teal, ink armhole, trap above seam), far arm pairs with near in side poses, gate skin-below-armhole 0 / border 0 / rest IoU 0.9903. Landed angles-clean-v2 pieces/side/torso.png + proof/renders side-torso-clean. NOT APPROVED pending verdict. Honest hole: side pelvis cap hole at hip next fix. Approved v16 front unchanged.\n")
append_doc("docs/RIG-APPROVAL-STATUS-DEC20.md","side torso clean replacement",
 "\n- BROTHERMAN side torso clean replacement (angles-clean-v2, arms removed, no second arm down side, gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 16:47 CST.\n")
newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
 json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
 json.dumps({"message":"BROTHERMAN side torso clean FLA arms removed no second arm down side NOT APPROVED pending verdict","tree":newtree["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
 json.dumps({"sha":newcommit["sha"],"force":False}))
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
# verify torso blob on main matches local
loc=subprocess.run(["git","hash-object","pieces/side/torso.png"],capture_output=True,text=True).stdout.strip()
rem=gh([f"repos/{REPO}/contents/{BASE}/pieces/side/torso.png?ref={chk}"])["sha"]
print("LANDED",newcommit["sha"],"files",len(tree),"parent",head,
 "readback_match",chk==newcommit["sha"],"torso_blob_match",loc==rem)
