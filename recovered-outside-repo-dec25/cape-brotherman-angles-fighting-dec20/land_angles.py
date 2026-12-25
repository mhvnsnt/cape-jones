import subprocess, json, base64, glob, os, time
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-angles-fighting-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/angles-fighting"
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
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["README.md","build_angles.py","moveset-registry.json","pieces/meta.json",
 "proof/angles-rest-sheet.jpg","proof/fighting-poses-sheet.jpg","proof/contact-sheet.jpg",
 "proof/gate-angles.json","renders/brotherman-angles-hogan-moves-vs-pantera-king-proof.mp4"] \
 +sorted(glob.glob("pieces/*/*.png"))+sorted(glob.glob("grease-pencil/*.jpg")) \
 +sorted(glob.glob("proof/*-fla-pieces-sheet.jpg"))
files=[f for f in files if os.path.exists(f) and "_figure-canonical" not in f]
from concurrent.futures import ThreadPoolExecutor
def up(f):
    data=open(f,"rb").read(); print(f,len(data),flush=True)
    return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(data)}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
# append-only docs from fetched head (no clobber)
def append_doc(path, marker, text):
    try:
        cur=gh([f"repos/{REPO}/contents/{path}?ref={head}"])
        content=base64.b64decode(cur["content"]).decode()
    except SystemExit:
        content=""
    if marker in content: return
    tree.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
append_doc("AGENT_COMMS.md","angles-fighting Dec20 14:48",
 "\n- BROTHERMAN angles-fighting Dec20 14:48 CST: side/3-4/back/fighting FLA angle pack + Hogan moveset proof vs Pantera King bank landed production/2d-parking-lot/brotherman-fla/angles-fighting/ NOT APPROVED pending verdict. Approved v16 front unchanged. Source-exact paired 2K26/Endorphin + exact King clips owed, none claimed pulled. Pick up from WHERE-IS-EVERYTHING.md, no new-direction drafts.\n")
append_doc("AGENTS.md","ANGLE RIG + MOVESET LAW",
 "\n- ANGLE RIG + MOVESET LAW (owner Dec 20 2026 14:48 CST): every character gets side/three-quarter/back/fighting angles, fighting FLA pieces all angles shaped/fitted/scaled to golden standard with dual Grease Pencil overlays (skeleton + full linework separate and combined), canonical scale locked, clean alpha border 0, no crop window. 2D rigs perform 3D animations (Endorphin/WWE 2K26/Tekken) retargeted source-exact paired attacker+receiver, facing/contact mapped from files, physics variance on top. BROTHERMAN = Hulk Hogan moveset in 2D, Pantera = King Tekken moves. Industry-standard top-level exporters/extractors/importers only, broken tools banned. Never make owner repeat this.\n")
append_doc("WHERE-IS-EVERYTHING.md","angles-fighting",
 "\n- BROTHERMAN angle/fighting FLA pack (side/3-4/back, Hogan moves proof vs Pantera King): `production/2d-parking-lot/brotherman-fla/angles-fighting/` NOT APPROVED pending verdict Dec 20 2026.\n")
append_doc("docs/RIG-APPROVAL-STATUS-DEC20.md","angles-fighting pack",
 "\n- BROTHERMAN angles-fighting pack (side/threequarter/back/fighting FLA, canonical 1200px, dual overlays, Hogan moves proof): NOT APPROVED pending owner verdict Dec 20 2026 14:48 CST. Path production/2d-parking-lot/brotherman-fla/angles-fighting/. Approved v16 front remains default.\n")
newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
    json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
    json.dumps({"message":"BROTHERMAN side three-quarter back fighting angle FLA pack Hogan moveset proof vs Pantera King NOT APPROVED pending verdict","tree":newtree["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
    json.dumps({"sha":newcommit["sha"],"force":False}))
print("LANDED",newcommit["sha"],"files",len(tree),"parent",head)
