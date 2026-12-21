import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-jones-attires-2d-dec20"))
REPO="mhvnsnt/cape-jones";BASE="production/universal-rig-8dir/cape-jones-attires-2d-dec20"
def gh(a,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode:return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",r.stderr[:150],flush=True);time.sleep(5)
 raise SystemExit(r.stderr[:1000])
def blob(d):
 if isinstance(d,str):d=d.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(d).decode(),"encoding":"base64"}))["sha"]
files=(["README.md","VERBATIM.md","build.py","land.py"]
 +sorted(glob.glob("attire1-tripo/cells/*.png"))+sorted(glob.glob("attire1-tripo/pieces/*/*.png"))
 +sorted(glob.glob("attire1-tripo/gp/*.jpg"))+["attire1-tripo/attire-swap-manifest.json",
 "attire2-female-reskin-staged/attire-swap-manifest.json",
 "attire2-female-reskin-staged/attire2_pieces_proof.png"]
 +sorted(glob.glob("proof/*"))+sorted(glob.glob("sheets/*.webp"))+sorted(glob.glob("refs/*")))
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
  ("AGENT_COMMS.md","cape-jones-attires-2d-dec20","\n- Cape attires 2D Dec20: inventory exact from files (western-heart cyborg-x ATTIRE-SLOTS + cape-jones attire2-pieces): Attire1 Cape Jones (Tripo) 2D FLA 40/40 cells layman-labeled, clean alpha, height1400/baseline1460, GP overlays, pieces+swap manifest; Attire2 female reskin STAGED blanks only not built 3D, 0/40 missing labeled. Path production/universal-rig-8dir/cape-jones-attires-2d-dec20/ NOT APPROVED pending verdict, pitch mild high/low named.\n"),
  ("WHERE-IS-EVERYTHING.md","cape-jones-attires-2d-dec20","\n- Cape Jones 3D attires made 2D FLA 40 cells (Attire1 Tripo 40/40, Attire2 staged 0/40): `production/universal-rig-8dir/cape-jones-attires-2d-dec20/`\n")]:
  c=fetch(path,head)
  if c and marker not in c:t.append({"path":path,"mode":"100644","type":"blob","sha":blob(c+text)})
 vp="docs/verbatim-log/cape-jones-attires-2d-dec20-2052.md"
 if fetch(vp,head):vp="docs/verbatim-log/cape-jones-attires-2d-dec20-2052b.md"
 t.append({"path":vp,"mode":"100644","type":"blob","sha":blob(open("VERBATIM.md").read())})
 nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":bt,"tree":t}))
 nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Cape Jones 3D attires to 2D FLA 40 cells: Attire1 Tripo 40/40, Attire2 staged blanks 0/40 honest, NOT APPROVED pending verdict","tree":nt["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":nc["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:print("LANDED",nc["sha"]);break
 print("race",r.stderr[:150]);time.sleep(5)
else:raise SystemExit("land failed")
for p in [f"{BASE}/attire1-tripo/attire-swap-manifest.json",f"{BASE}/proof/attire1-tripo-40cell-sheet.jpg",f"{BASE}/README.md"]:
 chk=gh([f"repos/{REPO}/contents/{p}?ref=main"]);print("readback",p,chk["sha"],chk["size"])
