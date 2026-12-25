import subprocess, json, base64, os
REPO="mhvnsnt/cape-jones"; ROOT=os.path.expanduser("~/workspace/cape-ep1-timeline-audit-dec21")
def gh(args,inp=None):
    r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr[:600])
    return json.loads(r.stdout) if r.stdout.strip() else {}
def get(path):
    return base64.b64decode(gh([f"repos/{REPO}/contents/{path}?ref=main"])["content"])
entries=[]
def add(path,data):
    if isinstance(data,str): data=data.encode()
    blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
    entries.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]}); print(path,len(data))
add("production/ep01-immortal-qombat/timeline-audit-dec21/README.md",open(f"{ROOT}/README.md","rb").read())
add("production/ep01-immortal-qombat/timeline-audit-dec21/proof/v18-fight-contact.jpg",open(f"{ROOT}/proof/v18-fight-contact.jpg","rb").read())
old=get("production/ep01-immortal-qombat/fight-upgrade-dec21/README.md").decode()
corr=("> CORRECTION Dec 21 09:49 CST (owner): the BEFORE cut (both 3D, arena,\n"
"> health bars) IS Episode 1. The AFTER cut (2D Jones vs Pantera, fight-v2)\n"
"> is NOT part of Episode 1 — move reference only, never episode base.\n"
"> See ../timeline-audit-dec21/README.md.\n\n")
if "CORRECTION Dec 21 09:49" not in old:
    add("production/ep01-immortal-qombat/fight-upgrade-dec21/README.md",corr+old)
comms=get("AGENT_COMMS.md").decode()
note=("\n## Dec 21 09:49 CST — EP01 cut correction + timeline audit\n"
"Owner: BEFORE cut (both 3D arena health bars) IS Ep1; AFTER 2D Jones vs Pantera is NOT Ep1, move reference only. "
"Timeline = Blender headless 3D renders + Python 2D builders + ffmpeg assembly; no .blend/NLE timeline in repo. "
"v18/v19/v20 landing folders hold chunked mp4 only — builders must land. "
"Audit: production/ep01-immortal-qombat/timeline-audit-dec21/README.md\n")
if "EP01 cut correction" not in comms:
    add("AGENT_COMMS.md",comms+note)
ref=gh([f"repos/{REPO}/git/ref/heads/main"]); head=ref["object"]["sha"]
tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],json.dumps({"base_tree":tree,"tree":entries}))
commit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],json.dumps({"message":"EP01 timeline audit Dec21: both-3D arena cut is Ep1, 2D fight-v2 not episode, builders owed","tree":newtree["sha"],"parents":[head]}))
gh([f"repos/{REPO}/git/refs/heads/main","-X","PATCH","--input","-"],json.dumps({"sha":commit["sha"],"force":False}))
print("LANDED",commit["sha"])
chk=gh(["repos/"+REPO+"/contents/production/ep01-immortal-qombat/timeline-audit-dec21/README.md?ref=main"])
print("READBACK",chk["sha"][:12],chk["size"])
