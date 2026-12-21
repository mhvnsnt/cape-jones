#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request, urllib.error, pathlib, time
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/cape-jones"; BR="fix/no-crop-brotherman-dance-20261220"
HERE=pathlib.Path(__file__).parent
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect refused")
def call(method,path,data=None):
    req=urllib.request.Request("https://api.github.com"+path, method=method,
        data=json.dumps(data).encode() if data is not None else None)
    req.add_header("Accept","application/vnd.github+json"); req.add_header("X-GitHub-Api-Version","2022-11-28"); req.add_header("User-Agent","Muse-GitHub-Api")
    if data is not None: req.add_header("Content-Type","application/json")
    add_surrogate_to_request(req,"custom.github-api",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=120) as r:
            b=r.read(); return json.loads(b) if b else {}
    except urllib.error.HTTPError as e:
        print(method,path,e.code,e.read().decode(errors="replace")[:500]); raise
def get_raw(path,ref="main"):
    d=call("GET",f"/repos/{REPO}/contents/{path}?ref={ref}")
    return base64.b64decode(d["content"]), d["sha"], d["size"]
append="\n\n## NO SQUARE CROP — STRENGTHENED (Mars, 2026-12-20 17:01 CST, all agents, permanent)\nSquare crop windows around clean rigs/FLAs cropping hands/arms out to the side: BANNED permanently. Oversized canvas, trim empty alpha only, no fixed character crop box, placement/scale/ghost/camera drift never push limbs past frame edge — shrink whole character instead. Mandatory gate: alpha bbox >=24px inside edges every frame + eye-check hands at widest reach (check_no_crop_gate.py). See NO-CROP-GATE-STRENGTHENED-20261220.md.\n"
main=call("GET",f"/repos/{REPO}/git/ref/heads/main")["object"]["sha"]; print("main",main)
try: call("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BR}","sha":main}); print("branch created")
except Exception: print("branch may exist")
files={}
for path in ["LAWS.md","AGENTS.md"]:
    raw,sha,size=get_raw(path); txt=raw.decode()
    if "17:01 CST, all agents" in txt: print(path,"already"); continue
    files[path]=(txt.rstrip()+append).encode()
for name in ["NO-CROP-GATE-STRENGTHENED-20261220.md","check_no_crop_gate.py","build_no_crop.py",
             "cape-brotherman-mocap-gumball-no-crop-fixed-20261220.mp4"]:
    files[f"brotherman-no-crop-fix-20261220/{name}"]=(HERE/name).read_bytes()
files["check_no_crop_gate.py"]=(HERE/"check_no_crop_gate.py").read_bytes()
files["NO-CROP-GATE-STRENGTHENED-20261220.md"]=(HERE/"NO-CROP-GATE-STRENGTHENED-20261220.md").read_bytes()
for path,content in files.items():
    sha=None
    try: _,sha,_=get_raw(path,BR)
    except Exception: pass
    body={"message":f"No-crop gate + BROTHERMAN dance fixed, full hands ({path})","content":base64.b64encode(content).decode(),"branch":BR}
    if sha: body["sha"]=sha
    r=call("PUT",f"/repos/{REPO}/contents/{path}",body); print("put",path,r["content"]["size"],r["content"]["sha"][:12])
try:
    pr=call("POST",f"/repos/{REPO}/pulls",{"title":"NO SQUARE CROP permanent gate + BROTHERMAN/Cape dance full hands, Cape far foot fixed","head":BR,"base":"main","body":"Mars 2026-12-20 17:01/17:03 CST. Strengthened no-crop law in LAWS.md/AGENTS.md/root gate script; fixed dance clip full hands no square crop limbs, BROTHERMAN as-is, Cape last-2s far shin/foot turned other way. 0 deletions."})
    print("PR",pr["number"],pr["html_url"])
except Exception as e:
    prs=call("GET",f"/repos/{REPO}/pulls?head=mhvnsnt:{BR}&state=open"); pr=prs[0]; print("PR existing",pr["number"],pr["html_url"])
for i in range(15):
    p=call("GET",f"/repos/{REPO}/pulls/{pr['number']}"); print("state",p["mergeable"],p["mergeable_state"])
    if p["mergeable"] is not None: break
    time.sleep(3)
m=call("PUT",f"/repos/{REPO}/pulls/{pr['number']}/merge",{"merge_method":"merge"}); print("merged",m)
ok=0
for path,content in files.items():
    raw,sha,size=get_raw(path,"main"); match=raw==content; ok+=match
    print("verify",path,size,sha[:12],"match",match,hashlib.sha256(raw).hexdigest()[:12])
print(f"VERIFIED {ok}/{len(files)}")
