import json,sys,urllib.request,urllib.error,base64,os,hashlib,time
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/cape-jones"; BR="sunset-punch-improved-rigs-cards-20261220"
def req(method,path,data=None,timeout=180):
 r=urllib.request.Request("https://api.github.com"+path,method=method,
   data=json.dumps(data).encode() if data else None)
 r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
 r.add_header("User-Agent","Muse-GitHub-Api"); r.add_header("Content-Type","application/json")
 add_surrogate_to_request(r,"custom.github-api",allowed_hosts=["api.github.com"])
 try:
  with urllib.request.urlopen(r,timeout=timeout) as resp:
   b=resp.read(); return resp.status,json.loads(b) if b else {}
 except urllib.error.HTTPError as e:
  return e.code,json.loads(e.read().decode() or "{}")
 except Exception as e:
  return 0,{"message":str(e)}
s,main=req("GET",f"/repos/{REPO}/git/ref/heads/main"); sha=main["object"]["sha"]; print("main",sha,flush=True)
s,r=req("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BR}","sha":sha}); print("branch",s,r.get("message",""),flush=True)
root=os.path.expanduser("~/workspace/cape-jones-rig")
base="sunset-punch-improved-20261220"
names=["README-20261220.md","INVENTORY-WHAT-WE-HAVE-20261220.md","build_improved.py",
 "run_until_done.sh","sunset-punch-improved-per-shot-log-20261220.csv",
 "sunset-punch-improved-log-20261220.json",
 "sunset-punch-improved-cards-contact-20261220.jpg","verify-frames-20261220.jpg",
 "sunset-punch-improved-rigs-20261220.mp4"]
names+=[f"cards/CJ-{i:02d}-improved-card-20261220.jpg" for i in range(1,31)]
files=[f"{base}/{f}" for f in names]
for f in files:
 data=open(os.path.join(root,f),"rb").read()
 for attempt in range(3):
  s,r=req("PUT",f"/repos/{REPO}/contents/{f}",{"message":f"Add {f}","branch":BR,"content":base64.b64encode(data).decode()})
  print(f,s,len(data),flush=True)
  if s in (200,201,422): break
  time.sleep(10)
 if s not in (200,201,422): print(r); sys.exit(1)
s,pr=req("POST",f"/repos/{REPO}/pulls",{"title":"Sunset Punch improved rigs cut + improved cards CJ01-CJ30",
 "head":BR,"base":"main","body":"Motorcycle Version 1 v4 perfected top rig standard (clean mouth, exact-mask blink, two eyes) on v7c front rig, 24 poses/sec (CJ-03 22.33 impact lock), legs/shins above cape, arm snap, camera/effects restored, 30 improved cards, plain inventory. 1280x720 90s 2160f. Approval 0/1, originals untouched, donor structure/timing only."})
print("PR",s,pr.get("number"),pr.get("html_url"),flush=True)
if s not in (200,201): print(pr); sys.exit(1)
for _ in range(6):
 time.sleep(5)
 s,pr2=req("GET",f"/repos/{REPO}/pulls/{pr['number']}")
 print("mergeable",pr2.get("mergeable"),pr2.get("mergeable_state"),flush=True)
 if pr2.get("mergeable") is not None: break
s,m=req("PUT",f"/repos/{REPO}/pulls/{pr['number']}/merge",{"merge_method":"squash"})
print("merge",s,m.get("sha"),m.get("message"),flush=True)
if s!=200: sys.exit(2)
ok=0
for f in files:
 local=open(os.path.join(root,f),"rb").read()
 blob=hashlib.sha1(b"blob "+str(len(local)).encode()+b"\0"+local).hexdigest()
 s,r=req("GET",f"/repos/{REPO}/contents/{f}?ref=main")
 good=(s==200 and r.get("size")==len(local) and r.get("sha")==blob); ok+=good
 print("verify",f,s,good,flush=True)
print(f"VERIFIED {ok}/{len(files)} PR {pr['number']} merge {m.get('sha')}")
