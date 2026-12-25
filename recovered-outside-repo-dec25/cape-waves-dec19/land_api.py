#!/usr/bin/env python3
"""Land files to cape-jones main via git-data API. Usage: land_api.py msg.txt map.json
map.json: {"repo/path": "local/path", ...}  No secrets in repo."""
import subprocess,json,base64,urllib.request,concurrent.futures,time,sys,pathlib
REPO="mhvnsnt/cape-jones"
token=subprocess.check_output(["gh","auth","token"],text=True).strip()
def api(m,p,data=None):
 for a in range(6):
  try:
   r=urllib.request.Request(f"https://api.github.com/repos/{REPO}/{p}",method=m,
    data=json.dumps(data).encode() if data is not None else None,
    headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","Content-Type":"application/json"})
   with urllib.request.urlopen(r,timeout=180) as x: return json.load(x)
  except Exception as e:
   if a==5: raise
   print("retry",m,p,a,e,flush=True);time.sleep(3*(a+1))
msg=pathlib.Path(sys.argv[1]).read_text(); fmap=json.loads(pathlib.Path(sys.argv[2]).read_text())
entries={}
def blob(item):
 rp,lp=item; data=pathlib.Path(lp).read_bytes()
 b=api("POST","git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 entries[rp]={"path":rp,"mode":"100755" if lp.endswith((".py",".sh",".c")) else "100644","type":"blob","sha":b["sha"]}
 print("blob",rp,len(data),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: list(ex.map(blob,fmap.items()))
for attempt in range(6):
 main=api("GET","git/ref/heads/main"); base=main["object"]["sha"]
 bc=api("GET",f"git/commits/{base}")
 tree=api("POST","git/trees",{"base_tree":bc["tree"]["sha"],"tree":list(entries.values())})
 commit=api("POST","git/commits",{"message":msg,"tree":tree["sha"],"parents":[base]})
 try:
  api("PATCH","git/refs/heads/main",{"sha":commit["sha"],"force":False})
  print("LANDED",commit["sha"][:10],"base",base[:10],"files",len(entries)); break
 except Exception as e: print("ref moved retry",attempt,e,flush=True)
else: raise SystemExit("land failed")
