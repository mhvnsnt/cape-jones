import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-spherical-labels-dec20"))
REPO="mhvnsnt/cape-jones";BASE="production/universal-rig-8dir/spherical-40-labels-dec20"
def gh(a,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode:return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",r.stderr[:150],flush=True);time.sleep(5)
 raise SystemExit(r.stderr[:1000])
def blob(d):
 if isinstance(d,str):d=d.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(d).decode(),"encoding":"base64"}))["sha"]
files=["README.md","VERBATIM.md","build.py","land.py","spherical-40-cell-labels.json"]+sorted(glob.glob("characters/*.json"))+sorted(glob.glob("proof/*.jpg"))
from concurrent.futures import ThreadPoolExecutor
def up(f):return{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(8) as ex:tree=list(ex.map(up,files))
print("blobs",len(tree),flush=True)
def fetch(p,h):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{p}?ref={h}"],capture_output=True,text=True)
 return base64.b64decode(json.loads(r.stdout)["content"]).decode() if not r.returncode else ""
for attempt in range(6):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 bt=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"];t=list(tree)
 for path,marker,text in [
  ("AGENTS.md","40 LABELED SPHERICAL CELLS","\n- 40 LABELED SPHERICAL CELLS PER CHARACTER RIG (owner Dec20 20:45 CST): layman names verbatim in production/universal-rig-8dir/spherical-40-labels-dec20/README.md; every character manifest characters/<slug>-spherical-rig.json labels all 40 cells '<Character> cell NN: <name>' slot <slug>/NN-<pitch>-<yaw> (Cape/BROTHERMAN/Sable/Roxie/Velvet/Jerome/AfroBeatz/Pantera-2D, 320 slots, status honest level/pitch). GIGA CORRECTION: cn-gigaleak-gumball + cn-gigaleak-fosters-home private study repos DO exist (material in Releases, S2/Frankie .fla rigs per handoffs, study-only technique never art/names/logos into production); earlier no-Giga claim wrong, never repeat. NOT APPROVED pending verdict.\n"),
  ("AGENT_COMMS.md","spherical-40-labels-dec20","\n- Spherical 40 labels Dec20 20:45 CST: layman cell names verbatim + 320 labeled slots 8 character rigs + chart; Giga correction gumball/fosters-home private study repos exist material in Releases study-only. Path production/universal-rig-8dir/spherical-40-labels-dec20/ NOT APPROVED.\n"),
  ("WHERE-IS-EVERYTHING.md","spherical-40-labels-dec20","\n- Spherical 40 labeled cells per character (names verbatim, 320 slots, chart, Giga study correction): `production/universal-rig-8dir/spherical-40-labels-dec20/`\n")]:
  c=fetch(path,head)
  if marker not in c:t.append({"path":path,"mode":"100644","type":"blob","sha":blob(c+text)})
 vp="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-20-dec20-2045.md"
 if fetch(vp,head):vp="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-20b-dec20-2045.md"
 t.append({"path":vp,"mode":"100644","type":"blob","sha":blob(open("VERBATIM.md").read())})
 nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":bt,"tree":t}))
 nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Spherical 40 labeled cells per character rig verbatim + 320 slots + chart + Giga study correction, NOT APPROVED pending verdict","tree":nt["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":nc["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:print("LANDED",nc["sha"]);break
 print("race",r.stderr[:150]);time.sleep(5)
else:raise SystemExit("land failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/spherical-40-cell-labels.json?ref=main"]);print("readback",chk["sha"],chk["size"])
