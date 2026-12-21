import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-spherical-all-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/spherical-all-characters-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
files=["README.md","land.py","leads/README.md","dancers/README.md","cast2/README.md","leads/gate.json","leads/registry/master-dial-registry.json","dancers/master-dial-registry.json"]
files+=sorted(glob.glob("cast2/*/proof/gate.json"))+sorted(glob.glob("dancers/*/proof/gate.json"))
files+=sorted(glob.glob("leads/proof/*.jpg"))+sorted(glob.glob("leads/proof/*.mp4"))
files+=sorted(glob.glob("dancers/proof/*.mp4"))+sorted(glob.glob("dancers/*/proof/*chart*.jpg"))+sorted(glob.glob("dancers/*/proof/*sheet*.jpg"))
files+=sorted(glob.glob("cast2/*/proof/*.jpg"))+sorted(glob.glob("cast2/*/proof/*.mp4"))
files=[f for f in files if os.path.exists(f)]
print(files)
from concurrent.futures import ThreadPoolExecutor
def up(f): return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
print("blobs",len(tree),flush=True)
def fetch(path,head):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
 if r.returncode: return ""
 return base64.b64decode(json.loads(r.stdout)["content"]).decode()
for attempt in range(5):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENT_COMMS.md","spherical-all-characters-dec20","\n- Spherical ALL characters Dec20 20:40 CST: 40/40 BROTHERMAN/Cape/Velvet/AfroBeatz/Jerome/Pantera-2D, Roxie+Sable 1/40 (39 missing generation blocked, labeled never faked, owner re-order), FLA/expression/hand/pose libraries + master dial registries + GP charts + videos, defects named lane READMEs. Path production/universal-rig-8dir/spherical-all-characters-dec20/ NOT APPROVED pending verdict.\n"),
  ("WHERE-IS-EVERYTHING.md","spherical-all-characters-dec20","\n- Full spherical all characters (40-cell counts/gates/charts/videos/registries): `production/universal-rig-8dir/spherical-all-characters-dec20/`\n")]:
  c=fetch(path,head)
  if marker not in c: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(c+text)})
 verbatim="# Verbatim Dec20 20:40 CST spherical all characters\n\nOwner: full spherical turnaround made for all characters, FLA pieces multiple angles/poses, facial expressions, look directions mix-match, scroll swaps expressions/hands perfectly scaled industry Gumball/Foster's/Smiling Friends/Gigaleak rig standard, complete character no hand-tooling. Addendum: pitch rows every turned angle three-quarter/sides not front/back only; verify all 40 cells each character count proof.\n\nBuild: 40/40 BROTHERMAN/Cape Jones/Velvet/AfroBeatz/Jerome/Pantera-2D explicit gates; Roxie/Sable 1/40 generation blocked 39 missing labeled; libraries/registries/GP/videos landed, defects named, NOT APPROVED.\n"
 vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-20-dec20-2040.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-20b-dec20-2040.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="Full spherical all characters: 40/40 BROTHERMAN/Cape/Velvet/AfroBeatz/Jerome/Pantera-2D, Roxie/Sable 1/40 missing labeled, FLA/expression/hand libraries, master dial registries, GP charts, videos, NOT APPROVED"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode: print("LANDED",newcommit["sha"]); break
 print("race",r.stderr[:200]); time.sleep(5)
else: raise SystemExit("landing failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"]); print("readback",chk["sha"],chk["size"])
