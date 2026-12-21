import json,sys,urllib.request,urllib.error,base64,os,hashlib,time
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/cape-jones"; BR="applied-dance-clean-mouth-v2-v3-20261220"
def req(method,path,data=None):
 r=urllib.request.Request("https://api.github.com"+path,method=method,
   data=json.dumps(data).encode() if data else None)
 r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
 r.add_header("User-Agent","Muse-GitHub-Api"); r.add_header("Content-Type","application/json")
 add_surrogate_to_request(r,"custom.github-api",allowed_hosts=["api.github.com"])
 try:
  with urllib.request.urlopen(r,timeout=60) as resp:
   b=resp.read(); return resp.status,json.loads(b) if b else {}
 except urllib.error.HTTPError as e:
  return e.code,json.loads(e.read().decode() or "{}")
s,main=req("GET",f"/repos/{REPO}/git/ref/heads/main"); sha=main["object"]["sha"]; print("main",sha)
s,r=req("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BR}","sha":sha}); print("branch",s,r.get("message",""))
root=os.path.expanduser("~/workspace/cape-jones-rig")
names=["CAPE-JONES-APPLIED-DANCE-V1-LOCKED.md","clean_mouths.py","build_v2_v3.py",
 "timing-preset-gumball-description-20261220.json","peg-hierarchy-template-20261220.json",
 "applied-clip-log-v2.json","applied-clip-log-v3.json",
 "contact-sheet-v2-20261220.png","contact-sheet-v3-20261220.png",
 "mouth-zoom-v2-20261220.png","mouth-zoom-v3-20261220.png","mouths-clean-inspect.png",
 "cape-jones-applied-dance-v1-clean-mouth-v2-20261220.mp4",
 "cape-jones-applied-dance-v1-clean-mouth-v3-20261220.mp4"]
names+=[f"mouths-clean/Mouth_{n}_Clean.png" for n in ["Closed","Smile","Open","Teeth","Shout"]]
files=[f"apply-donor-to-rigs-v2-20261220/{f}" for f in names]
for f in files:
 data=open(os.path.join(root,f),"rb").read()
 s,r=req("PUT",f"/repos/{REPO}/contents/{f}",{"message":f"Add {f}","branch":BR,"content":base64.b64encode(data).decode()})
 print(f,s,len(data))
 if s not in (200,201): print(r); sys.exit(1)
s,pr=req("POST",f"/repos/{REPO}/pulls",{"title":"Cape Jones Applied Dance v1 locked, clean mouth v2 + eye/cape v3",
 "head":BR,"base":"main","body":"Same locked dance movement, mouth black oval removed (clean mouth cutouts, no outline rule). v3 adds eye substitution/blink + cape noodle stretch. Cape Jones pieces only, donor structure/timing only. Approval 0/1."})
print("PR",s,pr.get("number"),pr.get("html_url"))
if s not in (200,201): print(pr); sys.exit(1)
time.sleep(3)
s,pr2=req("GET",f"/repos/{REPO}/pulls/{pr['number']}"); print("mergeable",pr2.get("mergeable"),pr2.get("mergeable_state"))
s,m=req("PUT",f"/repos/{REPO}/pulls/{pr['number']}/merge",{"merge_method":"squash"})
print("merge",s,m.get("sha"),m.get("message"))
ok=0
for f in files:
 local=open(os.path.join(root,f),"rb").read()
 blob=hashlib.sha1(b"blob "+str(len(local)).encode()+b"\0"+local).hexdigest()
 s,r=req("GET",f"/repos/{REPO}/contents/{f}?ref=main")
 good=(s==200 and r.get("size")==len(local) and r.get("sha")==blob); ok+=good
 print("verify",f,s,good)
print(f"VERIFIED {ok}/{len(files)}")
