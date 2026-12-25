import subprocess,json,base64,os,time,glob,sys
ROOT=os.path.expanduser("~/workspace/cape-pantera-attires-dec20"); os.chdir(ROOT)
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/pantera-attires-dec20"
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
for pat in ["README.md","proof/*.jpg","proof/*.mp4","proof/*.json","attires/*/*.png","zoom/panther-decal-clean.png","zoom/pantera-wordmark.png","zoom/p2-bronze-tribal.png","fix_classic.py","build_attires.py","finish.py"]:
 for f in glob.glob(pat):
  if f not in files and os.path.getsize(f)<20_000_000: files.append(f)
files=sorted(set(files)); print("files",len(files),sum(os.path.getsize(f) for f in files),flush=True)
for f in files: print(f,os.path.getsize(f))
if "--dry" in sys.argv: raise SystemExit
from concurrent.futures import ThreadPoolExecutor
def up(f): return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
def fetch(path,head):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
 if r.returncode: return ""
 return base64.b64decode(json.loads(r.stdout)["content"]).decode()
LAW="""
- PANTERA PANTS DESIGN EXACT + WESTERN HEART ATTIRES (owner Dec20 20:49 CST): side-of-pants design is a black leaping panther with red claw scratches on purple tights (King_PantsLower_D, canonical rect x176 y34 w186 h390, both thighs mirrored), never a black splotch; trunks red PANTERA / ANGER OF BEAST. Other cast 8-dir APPROVED Dec20 20:49; Pantera fixed classic + all 6 Western Heart attire 8-angle sheets (Leo man, Leopard King, Classic purple, Snow Leopard blue, Crimson Rage, T7 P2 bronze) in production/universal-rig-8dir/pantera-attires-dec20/ NOT APPROVED pending verdict. Cyborg PANTXRA-88 + Tekken3 retro owed exact (concept/backlog only, never faked). 3D Pantera remains show default.
"""
for attempt in range(4):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENTS.md","PANTERA PANTS DESIGN EXACT",LAW),
  ("AGENT_COMMS.md","pantera-attires-dec20","\n- Pantera pants exact + Western Heart attires Dec20 20:49 CST: black leaping panther red-scratch thigh design (not splotch) fixed all 8 dirs classic purple + PANTERA wordmark; all 6 WH attire 8-angle sheets (Leo man/Leopard King/Classic/Snow Leopard/Crimson Rage/T7 P2 bronze), design zoom proof, gate. Path production/universal-rig-8dir/pantera-attires-dec20/ NOT APPROVED pending verdict; other cast 8-dir APPROVED. Cyborg/Tekken3 owed exact.\n"),
  ("WHERE-IS-EVERYTHING.md","pantera-attires-dec20","\n- Pantera exact pants design + all Western Heart attire 8-angle sheets: `production/universal-rig-8dir/pantera-attires-dec20/`\n")]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 # approval status file if exists
 for cand in ["docs/RIG-APPROVAL-STATUS-DEC20.md"]:
  content=fetch(cand,head)
  if content and "pantera-attires-dec20" not in content:
   t.append({"path":cand,"mode":"100644","type":"blob","sha":blob(content+"\n- Pantera classic fixed (exact panther thigh design) + 6 Western Heart attire 8-angle sheets Dec20 20:49: NOT APPROVED pending verdict (production/universal-rig-8dir/pantera-attires-dec20/). Other cast 8-dir packs APPROVED Dec20 20:49 CST.\n")})
 verbatim=open("VERBATIM.md").read()
 vpath="docs/verbatim-log/cape-jones-pantera-attires-dec20-2049.md"
 if fetch(vpath,head): vpath=vpath.replace("2049","2049b")
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="Pantera exact black-panther red-scratch pants design fixed 8-dir classic + all 6 Western Heart attire 8-angle sheets, NOT APPROVED pending verdict, other cast 8-dir approved"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode: print("LANDED",newcommit["sha"]); break
 print("ref race",r.stderr[:200]); time.sleep(5)
else: raise SystemExit("landing failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"]); print("readback README",chk["sha"],chk["size"])
chk2=gh([f"repos/{REPO}/contents/{BASE}/proof/design-zoom-sheet.jpg?ref=main"]); print("readback design sheet",chk2["sha"],chk2["size"])
