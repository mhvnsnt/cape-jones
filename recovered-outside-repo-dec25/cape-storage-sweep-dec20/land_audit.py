import subprocess, json, base64, sys, hashlib
SRC='/home/hatch/workspace/cape-storage-sweep-dec20/STORAGE-SWEEP-AUDIT-2026-12-20-1619.md'
DEST='docs/STORAGE-SWEEP-AUDIT-2026-12-20-1619.md'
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
        json.dumps({"message":"Storage sweep audit Dec20 16:19: 2m runners verified, 13 remote-verified clean clones swept, Lucia/Wish/active kept\n\nOwner Dec 20 16:19 CST: everything into repos, clear storage, sweep every 2 minutes, land verified on main, sweep verified only, never unverified, Wish inventory-only. Hook disk-watch-2m poll 120s and local disk-sweep.sh logging every 120s verified; disk-offload-sweep 15m and repo-auto-land-merge 30m runs in progress. Deleted 13 clean no-ignored inactive clones after exact HEAD commits verified on remotes via GitHub API, net about 530MB freed while lanes wrote, disk 68% to 67%. Lucia_V1.1.rar kept because source chunks not verified on XXXSL-assets main; Wish untouched; dirty/active staging kept.",
                    "tree":tree["sha"],"parents":[head]}))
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
