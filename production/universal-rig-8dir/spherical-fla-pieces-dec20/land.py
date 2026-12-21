import subprocess,json,base64,os,time,glob,sys
os.chdir(os.path.expanduser("~/workspace/cape-spherical-fla-dec20"))
REPO="mhvnsnt/cape-jones";BASE="production/universal-rig-8dir/spherical-fla-pieces-dec20"
def gh(a,inp=None):
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode:return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",r.stderr[:150],flush=True);time.sleep(6)
 raise SystemExit(r.stderr[:1000])
def blob(d):
 if isinstance(d,str):d=d.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(d).decode(),"encoding":"base64"}))["sha"]
files=["README.md","VERBATIM.md","extract_fla.py","land.py","spherical-fla-index.json"]
for c in ["brotherman","cape-jones","velvet","roxie","sable","afrobeatz","jerome","pantera-2d"]:
 files+=sorted(glob.glob(f"{c}/pieces/*.png"))+sorted(glob.glob(f"{c}/proof/*.jpg")+glob.glob(f"{c}/proof/*.png"))+sorted(glob.glob(f"{c}/proof/*.mp4"))
 if os.path.exists(f"{c}/fla-registry.json"):files.append(f"{c}/fla-registry.json")
files=[f for f in files if os.path.exists(f)]
print("files",len(files),flush=True)
from concurrent.futures import ThreadPoolExecutor
def up(f):return{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(10) as ex:tree=list(ex.map(up,files))
print("blobs",len(tree),flush=True)
def fetch(p,h):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{p}?ref={h}"],capture_output=True,text=True)
 return base64.b64decode(json.loads(r.stdout)["content"]).decode() if not r.returncode else ""
summary=open("SUMMARY.txt").read().strip()
for attempt in range(8):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 bt=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"];t=list(tree)
 for path,marker,text in [
  ("AGENTS.md","SPHERICAL FLA PIECES ALL CHARACTERS",f"\n- SPHERICAL FLA PIECES ALL CHARACTERS (owner Dec20 20:50 CST): separate clean-alpha FLA pieces 15 parts/cell from all 40 spherical cells (8 yaw x 5 pitch) every character, DWPose+bone-distance anatomical shaped segmentation, underlap/pivots/z arms-front/exact reassembly gate/border0, no bands/square/procedural, Giga study-only method. {summary} Path production/universal-rig-8dir/spherical-fla-pieces-dec20/ NOT APPROVED pending verdict.\n"),
  ("AGENT_COMMS.md","spherical-fla-pieces-dec20",f"\n- Spherical FLA pieces Dec20 20:50 CST: {summary} Path production/universal-rig-8dir/spherical-fla-pieces-dec20/ NOT APPROVED.\n"),
  ("WHERE-IS-EVERYTHING.md","spherical-fla-pieces-dec20",f"\n- Spherical FLA pieces all characters 40 cells x15 parts clean alpha: `production/universal-rig-8dir/spherical-fla-pieces-dec20/` {summary}\n")]:
  c=fetch(path,head)
  if marker not in c:t.append({"path":path,"mode":"100644","type":"blob","sha":blob(c+text)})
 vp="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-21-dec20-2050.md"
 if fetch(vp,head):vp="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-21b-dec20-2050.md"
 t.append({"path":vp,"mode":"100644","type":"blob","sha":blob(open("VERBATIM.md").read())})
 nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":bt,"tree":t}))
 nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Spherical FLA pieces all characters 40 cells x15 clean-alpha parts + registries/proof, NOT APPROVED pending verdict","tree":nt["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":nc["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:print("LANDED",nc["sha"]);break
 print("race",r.stderr[:150]);time.sleep(6)
else:raise SystemExit("land failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/spherical-fla-index.json?ref=main"]);print("readback",chk["sha"],chk["size"])
