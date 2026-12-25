import subprocess,json,base64,time
REPO="mhvnsnt/cape-jones"
BASE="production/universal-rig-8dir/pantera-attires-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
def fetch(path,head):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
 if r.returncode: return ""
 return base64.b64decode(json.loads(r.stdout)["content"]).decode()

APPROVAL="""
## APPROVED PERFECT — owner Dec 20 22:51 CST
Owner replying to the design-zoom + classic-fixed sheet presentation: "Perfect."
The exact Pantera pants side design (black leaping panther, snarling fangs/yellow
eye, red claw-scratch marks at all four paws, long curling tail on purple
tights, both thighs mirrored) and the classic-purple fixed 8-direction sheet
are APPROVED PERFECT and locked as the design standard — never a black splotch,
never regress. 3D Pantera remains show default; 2D is occasional-fun swap.
Other Western Heart attire sheets in this pack keep their prior status unless
owner approves them separately.
"""
VERBATIM="""# Verbatim — Pantera design approval (Dec 20, 2026)

Owner replying to presentation "Design zoom, Classic fixed sheet"
[Sun 2026-12-20 22:51:17 CST]:

> Perfect.

Recorded: exact Pantera pants side design + classic-purple fixed 8-direction
sheet APPROVED PERFECT, locked design standard. Path:
production/universal-rig-8dir/pantera-attires-dec20/
"""

for attempt in range(4):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=[]
 # README: update status + append approval
 readme=fetch(f"{BASE}/README.md",head)
 if "APPROVED PERFECT — owner Dec 20 22:51" not in readme:
  readme=readme.replace(
   "Pantera fixed pack + attire sheets NOT APPROVED pending owner verdict.",
   "Pantera exact pants design + classic-purple fixed 8-dir sheet APPROVED PERFECT by owner Dec 20 22:51 CST (\"Perfect.\"). Other attire sheets keep prior status.")
  readme=readme.rstrip()+"\n"+APPROVAL
  t.append({"path":f"{BASE}/README.md","mode":"100644","type":"blob","sha":blob(readme)})
 for path,marker,text in [
  ("AGENTS.md","PANTERA DESIGN APPROVED PERFECT Dec20 22:51",
   "\n- PANTERA DESIGN APPROVED PERFECT Dec20 22:51 CST: owner \"Perfect.\" on design-zoom + classic-fixed sheet. Exact black leaping panther / red claw-scratch thigh design + classic-purple fixed 8-dir locked standard, never splotch, never regress. production/universal-rig-8dir/pantera-attires-dec20/ 3D Pantera show default, 2D fun swap.\n"),
  ("AGENT_COMMS.md","Pantera design APPROVED PERFECT Dec20 22:51",
   "\n- Pantera design APPROVED PERFECT Dec20 22:51 CST: owner \"Perfect.\" Exact panther thigh design + classic-purple fixed 8-dir locked; other attire sheets prior status. production/universal-rig-8dir/pantera-attires-dec20/\n"),
  ("docs/RIG-APPROVAL-STATUS-DEC20.md","Pantera design APPROVED PERFECT Dec20 22:51",
   "\n- Pantera exact pants design + classic-purple fixed 8-dir: APPROVED PERFECT Dec20 22:51 CST owner \"Perfect.\" (production/universal-rig-8dir/pantera-attires-dec20/). Locked, never splotch/regress.\n")]:
  content=fetch(path,head)
  if content and marker not in content:
   t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content.rstrip()+"\n"+text)})
 vpath="docs/verbatim-log/cape-jones-pantera-design-approval-dec20-2251.md"
 if not fetch(vpath,head):
  t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(VERBATIM)})
 if not t:
  print("already landed",head); break
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="Pantera exact pants design + classic-purple fixed 8-dir APPROVED PERFECT owner Dec20 22:51 CST, locked standard"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode: print("LANDED",newcommit["sha"]); break
 print("ref race",r.stderr[:200]); time.sleep(5)
else: raise SystemExit("landing failed")

# read-back verify
for p in [f"{BASE}/README.md","docs/verbatim-log/cape-jones-pantera-design-approval-dec20-2251.md"]:
 d=gh([f"repos/{REPO}/contents/{p}?ref=main"])
 txt=base64.b64decode(d["content"]).decode()
 print("readback",p,d["sha"],d["size"],"APPROVED PERFECT" in txt or "Perfect" in txt)
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("main head",head)
