import subprocess, json, base64, glob, os, time
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/angles-clean-v2"
def gh(args, inp=None):
    for i in range(6):
        r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
        if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
        print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
def blob(data):
    if isinstance(data,str): data=data.encode()
    return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
        json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
gate=json.load(open("proof/gate-angles-clean.json"))
assert gate["pass"], "gate FAIL, not landing"
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["README.md","build_clean.py","moveset-registry.json","pieces/meta.json",
 "proof/angles-rest-sheet.jpg","proof/fighting-poses-sheet.jpg","proof/contact-sheet.jpg",
 "proof/gate-angles-clean.json","renders/brotherman-angles-clean-hogan-vs-pantera-king-proof.mp4"] \
 +sorted(glob.glob("pieces/*/*.png"))+sorted(glob.glob("grease-pencil/*.jpg")) \
 +sorted(glob.glob("proof/*-fla-pieces-sheet.jpg"))
files=[f for f in files if os.path.exists(f) and "_figure-canonical" not in f]
from concurrent.futures import ThreadPoolExecutor
def up(f):
    data=open(f,"rb").read(); print(f,len(data),flush=True)
    return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(data)}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
def append_doc(path, marker, text):
    try:
        cur=gh([f"repos/{REPO}/contents/{path}?ref={head}"])
        content=base64.b64decode(cur["content"]).decode()
    except SystemExit:
        content=""
    if marker in content: return
    tree.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
append_doc("AGENT_COMMS.md","angles-clean-v2 Dec20 15:32",
 "\n- BROTHERMAN angles-clean-v2 Dec20 15:32 CST: owner caught v1 angle pack square-crop duplicate cropped arms (rectangular band pieces put static arm art in torso/pelvis). Rebuilt exclusive anatomical bone-capsule segmentation, shaped cuts, socket caps own-pixel fill, gate overlap 0 / torso+pelvis arm px 0. Landed production/2d-parking-lot/brotherman-fla/angles-clean-v2/ NOT APPROVED pending verdict, v1 angles-fighting SUPERSEDED. Approved v16 front unchanged.\n")
append_doc("AGENTS.md","NO RECTANGLE-BAND PIECES LAW",
 "\n- NO RECTANGLE-BAND PIECES LAW (owner Dec 20 2026 15:32 CST): FLA pieces are never rectangular polygon bands intersected with figure alpha; that puts static cropped limb art inside torso/pelvis and rotating the limb leaves duplicate cropped arms at every angle. Pieces are exclusive anatomical segmentation (every pixel exactly one piece, bone-capsule signed distance from measured joints), shaped cuts along joint bisectors, ball-socket caps filled from own pixels never copied neighbour art, gate asserts base overlap 0 and torso/pelvis contain 0 limb pixels, arms-up no-stubs proof every angle. Industry standard only, no lazy amateur shortcuts, never make owner repeat this.\n")
append_doc("WHERE-IS-EVERYTHING.md","angles-clean-v2",
 "\n- BROTHERMAN angle/fighting FLA pack v2 CLEAN (exclusive segmentation, no duplicate cropped arms, supersedes angles-fighting v1): `production/2d-parking-lot/brotherman-fla/angles-clean-v2/` NOT APPROVED pending verdict Dec 20 2026.\n")
append_doc("docs/RIG-APPROVAL-STATUS-DEC20.md","angles-clean-v2 pack",
 "\n- BROTHERMAN angles-clean-v2 pack (side/threequarter/back/fighting FLA, exclusive anatomical segmentation, socket caps, gate PASS): NOT APPROVED pending owner verdict Dec 20 2026 15:32 CST. Path production/2d-parking-lot/brotherman-fla/angles-clean-v2/. v1 angles-fighting SUPERSEDED (square-crop duplicate arms). Approved v16 front remains default.\n")
newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
    json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
    json.dumps({"message":"BROTHERMAN angle FLA pack v2 clean exclusive segmentation no duplicate cropped arms NOT APPROVED pending verdict","tree":newtree["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
    json.dumps({"sha":newcommit["sha"],"force":False}))
# verify read-back
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("LANDED",newcommit["sha"],"files",len(tree),"parent",head,"readback_match",chk==newcommit["sha"])
