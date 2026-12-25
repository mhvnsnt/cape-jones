import subprocess, json, base64, sys, hashlib
SRC='/home/hatch/workspace/cape-storage-sweep-dec20/STORAGE-SWEEP-AUDIT-2026-12-20-2109.md'
DEST='docs/STORAGE-SWEEP-AUDIT-2026-12-20-2109.md'
def gh(args, inp=None):
    r=subprocess.run(["gh","api"]+args, input=inp, capture_output=True, text=True)
    if r.returncode!=0: raise RuntimeError(r.stderr[:800])
    return json.loads(r.stdout) if r.stdout.strip() else {}
content=open(SRC,'rb').read()
blob=gh(["repos/mhvnsnt/cape-jones/git/blobs","-X","POST","--input","-"],
        json.dumps({"content":base64.b64encode(content).decode(),"encoding":"base64"}))
for attempt in range(8):
    head=gh(["repos/mhvnsnt/cape-jones/branches/main"])["commit"]["sha"]
    tree=gh(["repos/mhvnsnt/cape-jones/git/trees","-X","POST","--input","-"],
        json.dumps({"base_tree":head,"tree":[{"path":DEST,"mode":"100644","type":"blob","sha":blob["sha"]}]}))
    commit=gh(["repos/mhvnsnt/cape-jones/git/commits","-X","POST","--input","-"],
        json.dumps({"message":"Storage sweep audit Dec20 21:09: runner had died, bounded sweep restarted and logging, dirty clones kept

Owner Dec20 21:09 CST asked whether local storage is cleared into repos as work proceeds. Audit: disk 104G/150G 69%, 2m runner had died (last log 20:21 CST, workspace-wide find starved the cycle); sweep bounded to regenerable caches, runner restarted verified logging 03:27Z, thresholds unchanged. Ten Dec20 Bannon clones all dirty/untracked, none swept; measurement venv/cache and active Cape staging kept; Wish untouched. Rule: land main, verify origin/main, then sweep verified local copy; never unverified/active/unique."tree":tree["sha"],"parents":[head]}))
    try:
        gh(["repos/mhvnsnt/cape-jones/git/refs/heads/main","-X","PATCH","--input","-"],
           json.dumps({"sha":commit["sha"],"force":False}))
        landed=commit["sha"]; break
    except RuntimeError as e:
        print("retry",attempt,str(e)[:200])
else:
    print("FAILED"); sys.exit(1)
# read back exact bytes from main
meta=gh([f"repos/mhvnsnt/cape-jones/contents/{DEST}?ref=main"])
raw=base64.b64decode(meta["content"])
assert raw==content, (len(raw),len(content))
print("LANDED",landed,"parent",head,"path",DEST,"bytes",len(content),"sha256",hashlib.sha256(content).hexdigest(),"blob",meta["sha"])
