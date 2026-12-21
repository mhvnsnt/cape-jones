import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-measure-rig-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/measured-pipeline-dec20"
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
files=["README.md","measure_rig.py","proof_build.py","make_proof.py","land.py",
 "measurements/measurements.json","proof/gate-measured.json","proof/landmark-validity-audit.json"]
files+=sorted(glob.glob("proof/*sheet.jpg"))+sorted(glob.glob("proof/*.mp4"))
files+=sorted(glob.glob("corrected/*/*.png"))+sorted(glob.glob("overlays/*/*.jpg"))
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
- INDUSTRY MEASURED RIG PIPELINE (owner Dec20 20:08 CST): rigs measured/computed, never guessed/eyeballed. Whole-figure reference per direction (Harmony 360 turnaround, peg hierarchy, permanent pivots at anatomical joints); landmarks computed DWPose RTMW-x-l 133pt (rtmlib) every direction, MediaPipe Heavy alternate; Grease Pencil overlays computed separate+combined (skeleton=landmark bones, full=ink+shadow masks+medial-axis silhouette); canonical normalization similarity-only height1400/baseline1460; view-aware gate limb-segment normalized lengths agree across 8 dirs, widths foreshorten in side by design; landmarks outside silhouette/visibility<0.3 rejected never pivots; root at ground, IK legs/arms, mesh weights sum1 smooth joint gradient. Pipeline+measurements+corrected dirs: production/universal-rig-8dir/measured-pipeline-dec20/ NOT APPROVED pending verdict.
- CAPE EYES LAW (owner Dec20 20:11 CST): Cape pupils only sometimes for expression/universe-language beats; default 90% white eyes Batman/Robin mask style, solid white, no pupils/irises; pupil variant expression swap only, never default face.
"""
for attempt in range(4):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENTS.md","INDUSTRY MEASURED RIG PIPELINE",LAW),
  ("AGENT_COMMS.md","measured-pipeline-dec20","\n- Measured rig pipeline Dec20 20:08 CST: DWPose 133pt landmarks + computed GP skeleton/full/combined overlays + similarity normalization + view-aware bone gate, BROTHERMAN+Cape Jones 8 dirs each, forearm worst deviation ~20% named, Cape 3Q-front foot landmarks rejected (cape occlusion). CAPE EYES: 90% white Batman/Robin default, pupils sometimes expression/universe-language only. Path production/universal-rig-8dir/measured-pipeline-dec20/ NOT APPROVED pending verdict.\n"),
  ("WHERE-IS-EVERYTHING.md","measured-pipeline-dec20","\n- Industry measured rig pipeline (DWPose landmarks, computed GP overlays, corrected normalized 8-dir BROTHERMAN+Cape, gate, Cape white-eyes law): `production/universal-rig-8dir/measured-pipeline-dec20/`\n"),
  ("docs/INDUSTRY-MEASURED-RIG-PIPELINE.md","Industry measured rig pipeline","# Industry measured rig pipeline\n"+open("README.md").read())]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="# Verbatim Dec20 20:08-20:11 CST measured rig pipeline + Cape eyes\n\nOwner 20:08: research top industry standard computing/measuring placement on concepts every angle, rigs perfectly set to measurements, no manual work, no AI shots in dark; grease pencil overlays linework/shadows/skeleton on concepts; build all-angle rigs using overlays+industry standard; wire repo, push merge main; stop falling beneath standard, no policing repeats.\nOwner 20:11: Cape pupils sometimes expression/universe language, 90% white eyes Batman Robin.\n\nBuild: DWPose RTMW-x-l 133pt computed landmarks all 16 dirs, computed GP skeleton/full(ink+shadow+medial-axis)/combined overlays, similarity-only canonical normalization, view-aware bone consistency gate (BROTHERMAN forearm worst 20.2%, torso 3.5-5.8%), landmark validity audit (Cape 3Q-front feet rejected), corrected dirs+turntables, law in AGENTS.md+docs, NOT APPROVED pending verdict.\n"
 vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-18-dec20-2008.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-18b-dec20-2008.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="Industry measured rig pipeline: DWPose 133pt computed landmarks + computed GP overlays + similarity normalization + view-aware gate BROTHERMAN/Cape 8-dir, Cape 90% white eyes law, NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:
  print("LANDED",newcommit["sha"]); break
 print("ref race retry",r.stderr[:200]); time.sleep(5)
else: raise SystemExit("landing failed")
# read-back verify
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"])
print("readback",chk["sha"],chk["size"])
