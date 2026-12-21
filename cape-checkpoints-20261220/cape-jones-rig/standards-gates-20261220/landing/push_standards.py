#!/usr/bin/env python3
"""Push-everything 2026-11-01: PR-only, additions only, verify size+SHA on main after merge.
Usage: python3 push.py <batch-key> <title>
Reads list file <key>.txt (repo-relative paths, one per line) from this script dir.
"""
import json, os, sys, time, base64, subprocess, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
OWNER="mhvnsnt"; REPO="cape-jones"
B="/home/hatch/workspace/cape-jones-rig"
WD=os.path.dirname(os.path.abspath(__file__))
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect refused")
def call(method, path, data=None):
    for attempt in range(4):
        req=urllib.request.Request("https://api.github.com"+path, method=method,
            data=json.dumps(data).encode() if data is not None else None)
        req.add_header("Accept","application/vnd.github+json"); req.add_header("X-GitHub-Api-Version","2022-11-28"); req.add_header("User-Agent","Muse-GitHub-Api")
        if data is not None: req.add_header("Content-Type","application/json")
        add_surrogate_to_request(req,"custom.github-api",allowed_hosts=["api.github.com"])
        try:
            with urllib.request.build_opener(NoRedirect()).open(req,timeout=120) as resp:
                b=resp.read().decode(); return json.loads(b) if b else {}
        except urllib.error.HTTPError as e:
            body=e.read().decode(errors="replace")
            if e.code==404: return None
            if e.code in (502,503,504,429) and attempt<3: time.sleep(20*(attempt+1)); continue
            print(json.dumps({"error":e.code,"body":body[:2000]})); sys.exit(1)
        except Exception:
            if attempt<3: time.sleep(20*(attempt+1)); continue
            raise
key=sys.argv[1]; title=sys.argv[2]
paths=[l.strip() for l in open(os.path.join(WD,key+".txt")) if l.strip() and not l.startswith("#")]
print(f"{key}: {len(paths)} paths", flush=True)
main=call("GET",f"/repos/{OWNER}/{REPO}/commits/main")["sha"]; print("base main:",main,flush=True)
pre={}
todo=[]
for p in paths:
    local=os.path.join(B,p)
    if not os.path.exists(local): print("MISSING LOCAL",p); sys.exit(1)
    blob=subprocess.check_output(["git","hash-object",local]).decode().strip()
    size=os.path.getsize(local)
    remote=call("GET",f"/repos/{OWNER}/{REPO}/contents/{p}?ref=main")
    ok=isinstance(remote,dict) and remote.get("sha")==blob and remote.get("size")==size
    pre[p]={"blob":blob,"size":size,"already":ok}
    if not ok: todo.append(p)
print(f"already on main: {len(paths)-len(todo)}, to upload: {len(todo)}",flush=True)
json.dump(pre,open(os.path.join(WD,f"precheck-{key}.json"),"w"),indent=1)
if not todo:
    print("NOTHING TO UPLOAD"); json.dump({"pr":None,"verified":pre},open(os.path.join(WD,f"result-{key}.json"),"w"),indent=1); sys.exit(0)
branch=f"feature/standards-gates-{key}-20261220"
r=call("POST",f"/repos/{OWNER}/{REPO}/git/refs",{"ref":f"refs/heads/{branch}","sha":main})
if r is None or "ref" not in str(r):
    branch=branch+"-retry"; call("POST",f"/repos/{OWNER}/{REPO}/git/refs",{"ref":f"refs/heads/{branch}","sha":main})
print("branch:",branch,flush=True)
log=[]
for i,p in enumerate(todo,1):
    local=os.path.join(B,p); data=base64.b64encode(open(local,'rb').read()).decode()
    payload={"message":f"Standards and gates {key}: land {p} (2026-12-20)","content":data,"branch":branch}
    cur=call("GET",f"/repos/{OWNER}/{REPO}/contents/{p}?ref={branch}")
    if isinstance(cur,dict) and cur.get("sha"): payload["sha"]=cur["sha"]
    resp=call("PUT",f"/repos/{OWNER}/{REPO}/contents/{p}",payload)
    sha=resp.get("content",{}).get("sha"); print(f"{i}/{len(todo)} {p} -> {sha}",flush=True); log.append({"path":p,"sha":sha,"size":os.path.getsize(local)})
pr=call("POST",f"/repos/{OWNER}/{REPO}/pulls",{"title":title,"head":branch,"base":"main","body":"Mars 2026-12-20 standards and gates, repo audit, refer-back index, showcase mistake note. Plain names. 0 deletions, no force-push. Verify size+SHA on main. Approval 0/1 landed."})
num=pr.get("number"); print("PR:",num,pr.get("html_url"),flush=True)
st={}
for _ in range(40):
    st=call("GET",f"/repos/{OWNER}/{REPO}/pulls/{num}")
    if st.get("mergeable") is not None and st.get("mergeable_state") not in ("unknown",None): break
    time.sleep(20)
print("mergeable:",st.get("mergeable"),"state:",st.get("mergeable_state"),flush=True)
runs=[]
for _ in range(30):
    checks=call("GET",f"/repos/{OWNER}/{REPO}/commits/{st['head']['sha']}/check-runs?per_page=100")
    runs=checks.get("check_runs",[])
    if not runs or all(x.get("status")=="completed" for x in runs): break
    time.sleep(20); st=call("GET",f"/repos/{OWNER}/{REPO}/pulls/{num}")
print("checks:",[(x.get("name"),x.get("status"),x.get("conclusion")) for x in runs],flush=True)
failed=[x for x in runs if x.get("conclusion") in ("failure","cancelled","timed_out")]
if not st.get("mergeable") or st.get("mergeable_state") not in ("clean","unstable") or failed:
    print("GATE BLOCKED — NOT MERGING",flush=True)
    json.dump({"pr":num,"branch":branch,"uploads":log,"gate":"blocked","mergeable":st.get("mergeable"),"state":st.get("mergeable_state"),"checks":runs},open(os.path.join(WD,f"result-{key}.json"),"w"),indent=1); sys.exit(2)
mg=call("PUT",f"/repos/{OWNER}/{REPO}/pulls/{num}/merge",{"merge_method":"squash"})
print("merge:",json.dumps(mg)[:400],flush=True); merge_sha=mg.get("sha"); time.sleep(5)
ver=[]
for p in paths:
    local=os.path.join(B,p); blob=subprocess.check_output(["git","hash-object",local]).decode().strip(); size=os.path.getsize(local)
    remote=call("GET",f"/repos/{OWNER}/{REPO}/contents/{p}?ref=main")
    ok=isinstance(remote,dict) and remote.get("sha")==blob and remote.get("size")==size
    ver.append({"path":p,"ok":ok,"size":size,"remote_size":remote.get("size") if isinstance(remote,dict) else None}); print("verify",p,"OK" if ok else "FAIL",flush=True)
n=sum(1 for v in ver if v["ok"]); print(f"VERIFIED {n}/{len(paths)}",flush=True)
json.dump({"pr":num,"url":pr.get("html_url"),"branch":branch,"merge_sha":merge_sha,"uploads":log,"verified":ver,"verified_count":n,"total":len(paths)},open(os.path.join(WD,f"result-{key}.json"),"w"),indent=1)
