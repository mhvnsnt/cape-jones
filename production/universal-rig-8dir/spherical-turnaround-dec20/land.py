import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-spherical-rig-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/spherical-turnaround-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  if '404' in r.stderr: raise SystemExit(r.stderr[:500])
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
files=["README.md","build.py","land.py","spherical-rig-registry.json"]+sorted(glob.glob("proof/*.jpg"))+sorted(glob.glob("sheets/*.webp"))
mapping={f:f"{BASE}/{f}" for f in files}
from concurrent.futures import ThreadPoolExecutor
def up(item):
 f,path=item; return {"path":path,"mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,mapping.items()))
print("blobs",len(tree),flush=True)
def fetch(path,head):
 try:
  cur=gh([f"repos/{REPO}/contents/{path}?ref={head}"]); return base64.b64decode(cur["content"]).decode()
 except SystemExit: return ""
LAW="""
- FULL SPHERICAL TURNAROUND TOP RIG STANDARD (owner Dec20 20:35 CST): every 2D character rig = 8 yaw x 5 pitch (+60 top-down,+30 high,0 level,-30 low,-60 bottom-up) = 40 cells, master dial (yaw,pitch) swaps WHOLE body+head+shoulders+cape together (head-only on static front body FAILS, skeleton outside/shifted FAILS), head chart 8x5 look up/down, expression/hand/outfit substitution libraries ride every cell, per cell whole-figure reference eye-checked + DWPose landmarks + GP color skeleton/full/combined + similarity normalization + clean alpha border0 no square crop/white holes, generated FLA only no procedural/shortcuts. Gumball/Foster's/Smiling Friends method = drawing-substitution puppet + peg hierarchy + deformers + master controller; no Giga/official production files held, never claim held. Standard+registry+proof: production/universal-rig-8dir/spherical-turnaround-dec20/ + docs/SPHERICAL-TURNAROUND-RIG-STANDARD.md NOT APPROVED pending verdict.
"""
for attempt in range(5):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENTS.md","FULL SPHERICAL TURNAROUND TOP RIG STANDARD",LAW),
  ("AGENT_COMMS.md","spherical-turnaround-dec20","\n- Spherical turnaround Dec20 20:35 CST: 8 yaw x 5 pitch=40 cells/character top rig standard, master dial whole body+head+shoulders+cape, GP color overlays, generated pitch sheets BROTHERMAN (bandana defect named) + Cape (cape top, white eyes), cast pitch rows owed, no Giga/official files held. Path production/universal-rig-8dir/spherical-turnaround-dec20/ NOT APPROVED pending verdict.\n"),
  ("WHERE-IS-EVERYTHING.md","spherical-turnaround-dec20","\n- Full spherical turnaround rig standard (40-cell grid, registry, pitch sheets+GP color BROTHERMAN/Cape): `production/universal-rig-8dir/spherical-turnaround-dec20/`\n"),
  ("docs/SPHERICAL-TURNAROUND-RIG-STANDARD.md","Full spherical turnaround","# Spherical turnaround rig standard\n"+open("README.md").read())]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="# Verbatim Dec20 20:35 CST spherical turnaround\n\nOwner: full spherical turnaround of 2D rigs to feel like 3D characters, grease pencil overlays and generative art of all angles for all characters, full rigs spatially 2D characters in 3D space like Gumball/Foster's/Smiling Friends; look in Giga files/repo/official commercial show files at their rigs, explain how done, pull top industry standard, wire repo, top standard going forward.\n\nBuild: honest no Giga/official files held; public Harmony/Flash substitution-puppet method explained; 8x5=40 cell standard+registry+gate landed, generated pitch sheets BROTHERMAN (bandana missing defect) + Cape Jones (cape top layer, white eyes) + GP color overlays + chart, cast pitch rows owed, NOT APPROVED pending verdict.\n"
 vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-19-dec20-2035.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-19b-dec20-2035.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="Full spherical turnaround top rig standard: 8 yaw x 5 pitch 40 cells, master dial whole body, GP color, generated pitch sheets BROTHERMAN/Cape, registry+gate, NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:
  print("LANDED",newcommit["sha"]); break
 print("ref race retry",r.stderr[:200]); time.sleep(5)
else: raise SystemExit("landing failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"])
print("readback",chk["sha"],chk["size"])
