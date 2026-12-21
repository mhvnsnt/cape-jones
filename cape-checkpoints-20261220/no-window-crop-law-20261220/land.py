#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request, urllib.error, pathlib
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/cape-jones"; BR="law/no-window-crop-20261220"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect refused")
def call(method,path,data=None):
    req=urllib.request.Request("https://api.github.com"+path, method=method,
        data=json.dumps(data).encode() if data is not None else None)
    req.add_header("Accept","application/vnd.github+json"); req.add_header("X-GitHub-Api-Version","2022-11-28"); req.add_header("User-Agent","Muse-GitHub-Api")
    if data is not None: req.add_header("Content-Type","application/json")
    add_surrogate_to_request(req,"custom.github-api",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=60) as r:
            b=r.read(); return json.loads(b) if b else {}
    except urllib.error.HTTPError as e:
        print(method,path,e.code,e.read().decode(errors="replace")[:500]); raise
def get_file(path,ref="main"):
    d=call("GET",f"/repos/{REPO}/contents/{path}?ref={ref}")
    return base64.b64decode(d["content"]).decode(), d["sha"], d["size"]
law=pathlib.Path(__file__).with_name("NO-WINDOW-CROP-LAW-20261220.md").read_text()
append="\n\n## NO WINDOW CROP LAW (Mars, 2026-12-20 15:49 CST, standing forever)\nPantera all6 no-crop clip APPROVED. Never put a window crop / square-crop window around ANY model ever, in any scene or anything — we already have clean alphas, use the clean alpha, full model in scene, no invisible window cropping body parts. Eye-check edges before showing. See NO-WINDOW-CROP-LAW-20261220.md.\n"
main=call("GET",f"/repos/{REPO}/git/ref/heads/main")["object"]["sha"]
print("main",main)
try: call("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BR}","sha":main}); print("branch created")
except Exception: print("branch may exist")
files={}
for path in ["LAWS.md","AGENTS.md","NO-SQUARE-CROP-RULE-20261220.md"]:
    txt,sha,size=get_file(path)
    if "NO WINDOW CROP LAW" in txt and "15:49" in txt: print(path,"already"); continue
    files[path]=txt.rstrip()+append
files["NO-WINDOW-CROP-LAW-20261220.md"]=law
for path,content in files.items():
    # existing sha on branch if any
    sha=None
    try: _,sha,_=get_file(path,BR)
    except Exception: pass
    body={"message":f"Law: no window crop ever, Pantera all6 approved ({path})","content":base64.b64encode(content.encode()).decode(),"branch":BR}
    if sha: body["sha"]=sha
    r=call("PUT",f"/repos/{REPO}/contents/{path}",body); print("put",path,r["content"]["sha"],r["content"]["size"])
pr=call("POST",f"/repos/{REPO}/pulls",{"title":"NO WINDOW CROP LAW — Pantera all6 approved, never crop any model","head":BR,"base":"main","body":"Mars 2026-12-20 15:49 CST approved Pantera all6 no-crop. Never window/square crop any model ever, clean alphas exist. Law doc + LAWS.md + AGENTS.md + NO-SQUARE-CROP rule. 0 deletions."})
print("PR",pr["number"],pr["html_url"],pr["mergeable_state"])
import time
for i in range(10):
    p=call("GET",f"/repos/{REPO}/pulls/{pr['number']}"); print("state",p["mergeable"],p["mergeable_state"])
    if p["mergeable"] is not None: break
    time.sleep(3)
m=call("PUT",f"/repos/{REPO}/pulls/{pr['number']}/merge",{"merge_method":"merge"})
print("merged",m)
for path,content in files.items():
    txt,sha,size=get_file(path,"main")
    ok = txt==content
    print("verify",path,size,sha,"match",ok,hashlib.sha256(txt.encode()).hexdigest()[:12])
