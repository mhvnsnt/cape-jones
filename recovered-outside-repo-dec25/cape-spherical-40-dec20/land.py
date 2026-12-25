import subprocess,json,base64,os,time,glob,sys
ROOT=os.path.expanduser("~/workspace/cape-spherical-40-dec20"); os.chdir(ROOT)
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/spherical-40-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
files=[]
for pat in ["README.md","VERBATIM.md","gate.json","*/manifest.json","*/proof/*.jpg","*/proof/*.mp4","*/cells/*.png"]:
 for f in glob.glob(pat):
  if f not in files and os.path.getsize(f)<20_000_000: files.append(f)
files=sorted(set(files))
print("files",len(files),sum(os.path.getsize(f) for f in files),flush=True)
if "--dry" in sys.argv: raise SystemExit
from concurrent.futures import ThreadPoolExecutor
def up(f): return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
def fetch(path,head):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
 if r.returncode: return ""
 return base64.b64decode(json.loads(r.stdout)["content"]).decode()
for attempt in range(4):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENT_COMMS.md","spherical-40-dec20","\n- Spherical 40 cells/character Dec20 20:49 CST (32 pitch angles added: top-down/high/low/bottom-up x8 + level): Cape Jones/BROTHERMAN/Velvet/AfroBeatz/Jerome/Pantera-2D 40/40, Roxie/Sable 1/40 generation blocked again on modest-wording retry (missing labeled, no fakes), total 242/320. Labeled layman cells 01-40, sheets+videos+gate in production/universal-rig-8dir/spherical-40-dec20/ NOT APPROVED pending verdict.\n"),
  ("WHERE-IS-EVERYTHING.md","spherical-40-dec20","\n- Spherical 40-cell cast packs (8 yaw x 5 pitch, 242/320): `production/universal-rig-8dir/spherical-40-dec20/`\n")]:
  content=fetch(path,head)
  if content and marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim=open("VERBATIM.md").read()
 vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-21-dec20-2049.md"
 if fetch(vpath,head): vpath=vpath.replace("part-21","part-21b")
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="Spherical 40 cells per character: 32 pitch angles added, 6 cast 40/40, Roxie/Sable 1/40 blocked labeled, 242/320, NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode: print("LANDED",newcommit["sha"],flush=True); break
 print("ref race",r.stderr[:200],flush=True); time.sleep(5)
else: raise SystemExit("landing failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/gate.json?ref=main"]); print("readback gate",chk["sha"],chk["size"])
treechk=gh([f"repos/{REPO}/git/trees/main?recursive=1"])
n=sum(1 for e in treechk.get("tree",[]) if e["path"].startswith(BASE+"/"))
print("readback files under base:",n,"truncated:",treechk.get("truncated"))
