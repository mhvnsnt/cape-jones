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
files={
 "tiktok-dances-20261220/cape-jones-tiktok-dance-V2-SAVED-20261220.mp4":f"{base}/cape-jones-tiktok-dance-V2-SAVED-20261220.mp4",
 "tiktok-dances-20261220/cape-jones-tiktok-dance-V3-mocap-smooth-20261220.mp4":f"{base}/cape-jones-tiktok-dance-V3-mocap-smooth-20261220.mp4",
 "tiktok-dances-20261220/build-tiktok-dance-V3-mocap-smooth-20261220.py":f"{base}/work/build_v2_smooth.py",
 "tiktok-dances-20261220/MOCAP-CLEAN-SMOOTH-STANDARD-20261220.md":f"{base}/work/MOCAP-CLEAN-SMOOTH-STANDARD-20261220.md",
 "tiktok-dances-20261220/mocap-rig-angles-smooth-20261220.json":f"{base}/work/mocap-rig-angles-smooth-20261220.json",
}
st,main=req("GET","/git/ref/heads/main"); print("main",st,main["object"]["sha"][:8],flush=True)
branch="tiktok-dance-v3-mocap-smooth-20261220"
st,r=req("POST","/git/refs",{"ref":f"refs/heads/{branch}","sha":main["object"]["sha"]}); print("branch",st,flush=True)
for path,local in files.items():
    data=open(local,"rb").read()
    st,ex=req("GET",f"/contents/{path}?ref={branch}")
    body={"message":f"TikTok dance V3 mocap smooth: {os.path.basename(path)}","branch":branch,
          "content":base64.b64encode(data).decode()}
    if st==200: body["sha"]=ex["sha"]
    st,r=req("PUT",f"/contents/{path}",body); print(path,st,len(data),flush=True)
    if st not in (200,201): sys.exit(1)
st,pr=req("POST","/pulls",{"title":"TikTok dance V2 saved + V3 clean smooth mocap standard","head":branch,"base":"main",
 "body":"Mars 2026-12-20 16:50 CST V2 a lot better but arms jumpy/shaky/glitchy mocap; 16:53 save V2, cleaner smoother is V3, standard for mocap dances. Visibility repair + One Euro landmarks + unit-vector angle smoothing + Savitzky-Golay, on approved rig gap0, face/torso layering kept, layered background, no burn-in/crop, V1/V2 untouched."})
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
