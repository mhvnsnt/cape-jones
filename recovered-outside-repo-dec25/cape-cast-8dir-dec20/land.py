import subprocess,json,base64,os,time,glob,sys
ROOT=os.path.expanduser("~/workspace/cape-cast-8dir-dec20"); os.chdir(ROOT)
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/cast-8dir-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
# collect deliverables: sheets, turntables, manifests, gates, readmes, overlays jpg, direction pngs (cap size)
files=[]
for pat in ["README.md","*/README.md","*/*/README.md","**/proof/*.jpg","**/proof/*.mp4","**/proof/*.json","**/*.json","**/overlays/**/*.jpg","**/directions/*.png","**/gp/**/*.jpg"]:
 for f in glob.glob(pat,recursive=True):
  if f not in files and os.path.getsize(f)<20_000_000 and "media-generation" not in f: files.append(f)
files=sorted(set(files))
print("files",len(files),sum(os.path.getsize(f) for f in files))
if "--dry" in sys.argv: raise SystemExit
from concurrent.futures import ThreadPoolExecutor
def up(f): return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
def fetch(path,head):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
 if r.returncode: return ""
 return base64.b64decode(json.loads(r.stdout)["content"]).decode()
LAW="""
- CAST 8-DIRECTION RIGS (owner Dec20 20:32 CST): all angles for all characters built measured like Cape Jones/BROTHERMAN (whole-figure references identity-locked, DWPose landmarks, dual GP color overlays skeleton+full separate+combined, canonical height/baseline, baked vertical-axis mirrors, clean alpha border 0, no square crop, arms-front top layer, dorsal back-of-fist anatomy). Sable/Roxie/Velvet/Jerome/AfroBeatz packs + Pantera 2D attire rig pack in production/universal-rig-8dir/cast-8dir-dec20/ NOT APPROVED pending verdict. Pantera show default remains 3D (Gumball style); 2D Pantera is occasional fun swap only, 2D is 2D / 3D is 3D never flattened.
"""
for attempt in range(4):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENTS.md","CAST 8-DIRECTION RIGS",LAW),
  ("AGENT_COMMS.md","cast-8dir-dec20","\n- Cast 8-direction rigs Dec20 20:32 CST: Sable/Roxie/Velvet/Jerome/AfroBeatz measured 8-dir packs + Pantera 2D attire rig (3D remains show default), GP color overlays, turntables, manifests, gates. Path production/universal-rig-8dir/cast-8dir-dec20/ NOT APPROVED pending verdict.\n"),
  ("WHERE-IS-EVERYTHING.md","cast-8dir-dec20","\n- Cast 8-direction rig packs (Sable/Roxie/Velvet/Jerome/AfroBeatz/Pantera-2D): `production/universal-rig-8dir/cast-8dir-dec20/`\n")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim=open("VERBATIM.md").read() if os.path.exists("VERBATIM.md") else ""
 if verbatim:
  vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-20-dec20-2032.md"
  if fetch(vpath,head): vpath=vpath.replace("part-20","part-20b")
  t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="Cast 8-direction measured rig packs Sable/Roxie/Velvet/Jerome/AfroBeatz + Pantera 2D attire rig, GP color overlays turntables gates, NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode: print("LANDED",newcommit["sha"]); break
 print("ref race",r.stderr[:200]); time.sleep(5)
else: raise SystemExit("landing failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"]); print("readback",chk["sha"],chk["size"])
