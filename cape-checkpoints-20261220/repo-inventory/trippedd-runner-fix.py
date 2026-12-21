#!/usr/bin/env python3
import base64, json, sys, time, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/TRIPPEDD-Production-studios-"
BRANCH="fix-runner-ubuntu-latest-20261220"
PATH=".github/workflows/no-deletion-guard.yml"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect refused")
def call(method,path,payload=None):
    req=urllib.request.Request("https://api.github.com"+path,
        data=json.dumps(payload).encode() if payload is not None else None, method=method)
    req.add_header("Accept","application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version","2022-11-28")
    req.add_header("User-Agent","Muse-GitHub-Api")
    if payload is not None: req.add_header("Content-Type","application/json")
    add_surrogate_to_request(req,"custom.github-api",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=60) as r:
            b=r.read(); return r.status, json.loads(b.decode()) if b else {}
    except urllib.error.HTTPError as e:
        b=e.read().decode("utf-8","replace")
        try: return e.code, json.loads(b)
        except Exception: return e.code, {"raw":b}

s,d=call("GET",f"/repos/{REPO}/branches/main"); main=d["commit"]["sha"]; print("main",s,main,flush=True)
s,d=call("GET",f"/repos/{REPO}/contents/{PATH}?ref=main")
txt=base64.b64decode(d["content"]).decode(); print("workflow",s,d["sha"],d["size"],flush=True)
assert "runs-on: [self-hosted, trippedd]" in txt, "expected self-hosted line not found"
new=txt.replace("runs-on: [self-hosted, trippedd]","runs-on: ubuntu-latest")
s,d=call("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BRANCH}","sha":main})
print("branch",s,d.get("ref") or d.get("message"),flush=True)
# get sha on branch (same as main)
s,d=call("GET",f"/repos/{REPO}/contents/{PATH}?ref={BRANCH}"); fsha=d["sha"]
s,d=call("PUT",f"/repos/{REPO}/contents/{PATH}",{
 "message":"Fix runner: no-deletion-guard self-hosted -> ubuntu-latest (0 registered runners, Mars 2026-12-20)",
 "content":base64.b64encode(new.encode()).decode(),"branch":BRANCH,"sha":fsha})
print("put",s,d.get("content",{}).get("sha"),d.get("content",{}).get("size"),d.get("message"),flush=True)
if s not in (200,201): sys.exit(1)
head=d["commit"]["sha"]; print("head",head,flush=True)
s,d=call("POST",f"/repos/{REPO}/pulls",{"title":"Fix runner: switch no-deletion-guard to ubuntu-latest",
 "head":BRANCH,"base":"main",
 "body":"Mars 2026-12-20: workflow was runs-on [self-hosted, trippedd] with 0 registered runners, so the check queued forever. Switch to ubuntu-latest. One line changed, no files deleted."})
print("PR",s,d.get("number"),d.get("html_url"),d.get("message"),flush=True)
if s not in (200,201):
    s2,d2=call("GET",f"/repos/{REPO}/pulls?state=open&head=mhvnsnt:{BRANCH}")
    print("existing",s2,[(p["number"],p["html_url"]) for p in d2] if isinstance(d2,list) else d2,flush=True)
    if not (isinstance(d2,list) and d2): sys.exit(1)
    d=d2[0]
pr=d["number"]
s,files=call("GET",f"/repos/{REPO}/pulls/{pr}/files")
print("files",s,[(f["filename"],f["status"],f["additions"],f["deletions"]) for f in files],flush=True)
# poll check runs on head
for i in range(30):
    s,d=call("GET",f"/repos/{REPO}/commits/{head}/check-runs")
    runs=d.get("check_runs",[]) if isinstance(d,dict) else []
    print("checks",i,[(r["name"],r["status"],r["conclusion"]) for r in runs],flush=True)
    if runs and all(r["status"]=="completed" for r in runs):
        if all(r["conclusion"] in ("success","neutral","skipped") for r in runs):
            break
        print("CHECK FAILED - not merging",flush=True); sys.exit(2)
    time.sleep(10)
else:
    print("CHECK TIMEOUT - not merging",flush=True); sys.exit(3)
s,d=call("PUT",f"/repos/{REPO}/pulls/{pr}/merge",{"merge_method":"merge"})
print("merge",s,d.get("merged"),d.get("sha"),d.get("message"),flush=True)
s,d=call("GET",f"/repos/{REPO}/contents/{PATH}?ref=main")
txt2=base64.b64decode(d["content"]).decode()
print("verify main workflow",s,d["sha"],d["size"],"ubuntu-latest" in txt2,"self-hosted" in txt2,flush=True)
s,d=call("GET",f"/repos/{REPO}/branches/main"); print("new main",s,d["commit"]["sha"],flush=True)
s,d=call("GET",f"/repos/{REPO}/contents/AGENT-PING.md?ref=main"); print("AGENT-PING main",s,d.get("sha"),d.get("size"),flush=True)
