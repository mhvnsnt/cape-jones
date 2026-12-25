#!/usr/bin/env python3
import base64, json, os, subprocess
REPO="mhvnsnt/cape-jones"; BASE="production/ep01-immortal-qombat/announcer-western-heart-dec21"
OUT=os.path.expanduser("~/workspace/cape-ep1-announcer-dec21")
def gh(args, inp=None):
    r=subprocess.run(["gh","api"]+args, input=inp, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[:500])
    return json.loads(r.stdout) if r.stdout.strip() else {}
files={}
for name in ["README.md","announcer-manifest.json","attach_mixed_announcer.py","build_pack.py"]:
    files[f"{BASE}/{name}"]=open(os.path.join(OUT,name),"rb").read()
proof=open(os.path.join(OUT,"proof/ep01-announcer-cue-wiring-proof-PREMIX.mp4"),"rb").read()
CH=8*1024*1024
for i in range(0,len(proof),CH):
    files[f"{BASE}/proof/ep01-announcer-cue-wiring-proof-PREMIX.mp4.part-{i//CH:02d}"]=proof[i:i+CH]
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
tree_sha=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
entries=[]
for path,data in files.items():
    b=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
         json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
    entries.append({"path":path,"mode":"100644","type":"blob","sha":b["sha"]})
    print("blob",path,len(data))
tree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],
        json.dumps({"base_tree":tree_sha,"tree":entries}))
msg=("EP01 announcer Western Heart coordination: 69 owner lines inventoried by event, "
     "cue map wired on Pantera fight segment 46-69s, PREMIX wiring proof, attach script "
     "for WH mixed bank swap at same cues NOT APPROVED pending verdict")
commit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],
          json.dumps({"message":msg,"tree":tree["sha"],"parents":[head]}))
gh([f"repos/{REPO}/git/refs/heads/main","-X","PATCH","--input","-"],
   json.dumps({"sha":commit["sha"],"force":False}))
print("landed",commit["sha"])
# read-back
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"])
print("readback",chk["path"],chk["size"])
