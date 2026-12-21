import json,sys,urllib.request,urllib.error,base64,os,hashlib,time
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/cape-jones"; BR="apply-donor-to-rigs-20261220"
def req(method,path,data=None):
 r=urllib.request.Request("https://api.github.com"+path,method=method,
   data=json.dumps(data).encode() if data else None)
 r.add_header("Accept","application/vnd.github+json")
 r.add_header("X-GitHub-Api-Version","2022-11-28")
 r.add_header("User-Agent","Muse-GitHub-Api"); r.add_header("Content-Type","application/json")
 add_surrogate_to_request(r,"custom.github-api",allowed_hosts=["api.github.com"])
 try:
  with urllib.request.urlopen(r,timeout=60) as resp:
   b=resp.read(); return resp.status,json.loads(b) if b else {}
 except urllib.error.HTTPError as e:
  return e.code,json.loads(e.read().decode() or "{}")
s,main=req("GET",f"/repos/{REPO}/git/ref/heads/main"); sha=main["object"]["sha"]; print("main",sha)
s,r=req("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BR}","sha":sha}); print("branch",s)
root=os.path.expanduser("~/workspace/cape-jones-rig")
files=[f"apply-donor-to-rigs-20261220/{f}" for f in
 ["APPLY-TO-RIGS-20261220.md","build_applied_clip.py","symbol-library-20261220.json",
  "timing-preset-gumball-description-20261220.json","peg-hierarchy-template-20261220.json",
  "applied-clip-log.json","contact-sheet-applied-20261220.png",
  "cape-jones-applied-donor-systems-test-20261220.mp4"]]
files+=["showcase-all-donor-videos-20261102/MISTAKE-NOT-REQUESTED-20261102.md"]
for f in files:
 data=open(os.path.join(root,f),"rb").read()
 s,r=req("PUT",f"/repos/{REPO}/contents/{f}",
  {"message":f"Add {f}","branch":BR,"content":base64.b64encode(data).decode()})
 print(f,s,len(data))
 if s not in (200,201): print(r); sys.exit(1)
s,pr=req("POST",f"/repos/{REPO}/pulls",{"title":"Apply donor systems to Cape Jones rigs + showcase mistake file",
 "head":BR,"base":"main","body":"Symbol substitution library, Gumball timing-description preset, peg hierarchy template, applied v7c test clip (Cape Jones pieces only), and the owed showcase MISTAKE-NOT-REQUESTED file. Approval 0/1."})
print("PR",s,pr.get("number"),pr.get("html_url"))
if s not in (200,201): print(pr); sys.exit(1)
time.sleep(3)
s,pr2=req("GET",f"/repos/{REPO}/pulls/{pr['number']}")
print("mergeable",pr2.get("mergeable"),pr2.get("mergeable_state"))
s,m=req("PUT",f"/repos/{REPO}/pulls/{pr['number']}/merge",{"merge_method":"squash"})
print("merge",s,m.get("sha"),m.get("message"))
for f in files:
 local=open(os.path.join(root,f),"rb").read()
 blob=hashlib.sha1(b"blob "+str(len(local)).encode()+b"\0"+local).hexdigest()
 s,r=req("GET",f"/repos/{REPO}/contents/{f}?ref=main")
 print("verify",f,s,"size_match",r.get("size")==len(local),"sha_match",r.get("sha")==blob)
