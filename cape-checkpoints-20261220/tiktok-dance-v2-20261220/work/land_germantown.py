import sys,os,json,base64,urllib.request,hashlib
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/cape-jones"; API=f"https://api.github.com/repos/{REPO}"
def req(method,path,data=None):
    r=urllib.request.Request(API+path,method=method,
        data=json.dumps(data).encode() if data else None,
        headers={"Accept":"application/vnd.github+json","Content-Type":"application/json"})
    add_surrogate_to_request(r,"custom.github-api",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.urlopen(r) as resp: return resp.status,json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code,json.loads(e.read() or b"{}")
base=os.path.expanduser("~/workspace/tiktok-dance-v2-20261220")
d="germantown-molly-on-my-body-dance"
files={
 f"{d}/GERMANTOWN-MOLLY-ON-MY-BODY-DANCE-REGISTRY-20261220.md":f"{base}/GERMANTOWN-MOLLY-ON-MY-BODY-DANCE-REGISTRY-20261220.md",
 f"{d}/germantown-molly-on-my-body-dance-V1-20261220.mp4":f"{base}/cape-jones-tiktok-dance-V1-LOCKED-20261220.mp4",
 f"{d}/germantown-molly-on-my-body-dance-V2-20261220.mp4":f"{base}/cape-jones-tiktok-dance-V2-SAVED-20261220.mp4",
 f"{d}/germantown-molly-on-my-body-dance-V3-20261220.mp4":f"{base}/cape-jones-tiktok-dance-V3-SAVED-20261220.mp4",
 f"{d}/germantown-molly-on-my-body-dance-V4-20261220.mp4":f"{base}/cape-jones-tiktok-dance-V4-SAVED-20261220.mp4",
 f"{d}/germantown-molly-on-my-body-dance-V5-20261220.mp4":f"{base}/cape-jones-tiktok-dance-V5-mocap-20261220.mp4",
}
st,main=req("GET","/git/ref/heads/main"); print("main",st,main["object"]["sha"][:8],flush=True)
branch="germantown-molly-dance-registry-20261220"
st,r=req("POST","/git/refs",{"ref":f"refs/heads/{branch}","sha":main["object"]["sha"]}); print("branch",st,flush=True)
for path,local in files.items():
    data=open(local,"rb").read()
    st,ex=req("GET",f"/contents/{path}?ref={branch}")
    body={"message":f"Germantown Molly On My Body Dance registry: {os.path.basename(path)}","branch":branch,
          "content":base64.b64encode(data).decode()}
    if st==200: body["sha"]=ex["sha"]
    st,r=req("PUT",f"/contents/{path}",body); print(path,st,len(data),flush=True)
    if st not in (200,201): sys.exit(1)
st,pr=req("POST","/pulls",{"title":"Germantown Molly On My Body Dance V1-V5 registry","head":branch,"base":"main",
 "body":"Mars 2026-12-20 17:36 CST named Germantown Molly On My Body Dance (not German dance, avoid mixup), save V1-V5 versions repo registry."})
print("pr",st,pr.get("html_url"),flush=True)
if st not in (200,201): sys.exit(1)
st,m=req("PUT",f"/pulls/{pr['number']}/merge",{"merge_method":"merge"}); print("merge",st,m.get("sha"),flush=True)
if st!=200: sys.exit(1)
ok=0
for path,local in files.items():
    st,r=req("GET",f"/contents/{path}?ref=main")
    local_sha=hashlib.sha1(b"blob "+str(os.path.getsize(local)).encode()+b"\0"+open(local,"rb").read()).hexdigest()
    match=r.get("sha")==local_sha and r.get("size")==os.path.getsize(local); ok+=match
    print("verify",path,st,r.get("size"),os.path.getsize(local),"sha_match",match,flush=True)
print(f"verified {ok}/{len(files)}")
