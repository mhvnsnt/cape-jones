#!/usr/bin/env python3
"""Land workspace files to mhvnsnt/cape-jones main via gh API tree/commit.
Usage: gh_land.py "commit msg" file1 [file2...]  (paths relative to rig root)
Maps to production/orbit-rig-v3/<path>. One batched commit. — Muse Cape"""
import subprocess, json, base64, sys, os
ROOT="/home/hatch/workspace/cape-jones-rig/"
REPO="mhvnsnt/cape-jones"; PREFIX="production/orbit-rig-v3/"
msg=sys.argv[1]; files=sys.argv[2:]
def gh(args, inp=None):
    r=subprocess.run(["gh","api"]+args, input=inp, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"gh fail {args}: {r.stderr[:500]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
tree=[]
for f in files:
    p=ROOT+f; assert os.path.exists(p), f
    blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],
            json.dumps({"content":base64.b64encode(open(p,'rb').read()).decode(),"encoding":"base64"}))
    tree.append({"path":PREFIX+f,"mode":"100644","type":"blob","sha":blob["sha"]})
    print("blob",f,blob["sha"][:8])
new_tree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],
            json.dumps({"base_tree":base_tree,"tree":tree}))["sha"]
commit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],
          json.dumps({"message":msg,"tree":new_tree,"parents":[head]}))["sha"]
gh([f"repos/{REPO}/git/refs/heads/main","-X","PATCH","--input","-"],
   json.dumps({"sha":commit}))
print("LANDED",commit,"files",len(files))
