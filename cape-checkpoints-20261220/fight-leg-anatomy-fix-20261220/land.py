import sys,json,base64,urllib.request,urllib.error,hashlib,os
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/cape-jones"; BR="fight-v7-leg-anatomy-fix-20261220"
def req(method,path,data=None):
    r=urllib.request.Request("https://api.github.com"+path,method=method,
        data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
    r.add_header("User-Agent","Muse-GitHub-Api"); r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github-api",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.urlopen(r,timeout=120) as resp:
            b=resp.read(); return resp.status,json.loads(b) if b else {}
    except urllib.error.HTTPError as e:
        return e.code,json.loads(e.read().decode() or "{}")
st,main=req("GET",f"/repos/{REPO}/git/ref/heads/main"); sha=main["object"]["sha"]; print("main",sha)
st,r=req("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BR}","sha":sha}); print("branch",st,r.get("ref",r))
files=[("production/pantera-show/fight-v7-leg-anatomy-fix-20261220/cape-jones-vs-pantera-fight-v7-leg-anatomy-fix-20261220.mp4",
        "/home/hatch/workspace/fight-leg-anatomy-fix-20261220/cape-jones-vs-pantera-fight-v7-leg-anatomy-fixed-20261220.mp4"),
       ("production/pantera-show/fight-v7-leg-anatomy-fix-20261220/build_fight_v7b.py",
        "/home/hatch/workspace/fight-leg-anatomy-fix-20261220/build_fight_v7b.py"),
       ("production/pantera-show/fight-v7-leg-anatomy-fix-20261220/LEG-ANATOMY-DIAGNOSIS-20261220.md",
        "/home/hatch/workspace/fight-leg-anatomy-fix-20261220/LEG-ANATOMY-DIAGNOSIS-20261220.md")]
for path,local in files:
    data=open(local,"rb").read()
    st,r=req("PUT",f"/repos/{REPO}/contents/{path}",{"message":f"Fight v7 leg anatomy fix: {os.path.basename(path)}",
        "content":base64.b64encode(data).decode(),"branch":BR})
    print(path,st,r.get("content",{}).get("sha"),len(data))
st,pr=req("POST",f"/repos/{REPO}/pulls",{"title":"Fight v7 leg anatomy: only shin/foot flip, thigh untouched",
 "head":BR,"base":"main","body":"Hip/thigh correct untouched; only shin/foot flipped at knee, toe toward Pantera matching knee, foot flat grounded. Exact original movements/hand order, beckon open palm up. Anatomy research every turn/no-regress rule in diagnosis doc + home AGENTS.md. 0 deletions."})
print("PR",st,pr.get("number"),pr.get("html_url"))
num=pr["number"]
import time; time.sleep(5)
st,m=req("PUT",f"/repos/{REPO}/pulls/{num}/merge",{"merge_method":"merge"})
print("merge",st,m)
for path,local in files:
    st,r=req("GET",f"/repos/{REPO}/contents/{path}?ref=main")
    print("verify",path,st,r.get("size"),os.path.getsize(local),r.get("sha"))
