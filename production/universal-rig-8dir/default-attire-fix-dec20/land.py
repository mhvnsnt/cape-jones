import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-default-attire-fix-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/default-attire-fix-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
files=["README.md","land.py"]
for c in ["cape-jones","velvet","roxie","sable"]:
 files+=[f"{c}/README.md"]+sorted(glob.glob(f"{c}/proof/*"))
files+=sorted(glob.glob("cape-jones/cells/*.png"))+sorted(glob.glob("roxie/cells/*.png"))+sorted(glob.glob("sable/cells/*.png"))
files=[f for f in files if os.path.exists(f)]
print(len(files),files)
from concurrent.futures import ThreadPoolExecutor
def up(f): return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
def fetch(path,head):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
 if r.returncode: return ""
 return base64.b64decode(json.loads(r.stdout)["content"]).decode()
law="# Default attire + Cape white eyes law (owner Dec20 23:10 CST)\n\nCape Jones: solid white eyes like Batman/Robin Teen Titans, NO pupils unless owner says so; pupils only during a scene expression/universe-language beat (90% white default). Gate: pupil-dark pixels inside eye whites = 0, zoom eye-check every front-facing cell.\n\nVelvet/Roxie/Sable: 40 spherical angles wear DEFAULT attire exactly as original sheets (Velvet yellow cheetah one-piece only original clothing; Roxie orange tiger two-piece halter center ring side-tie bottoms gold pendant pink platforms bangs over eyes; Sable white snow-leopard exact thin straps + choker connector rings pink platforms). Catsuit/full body suit is separate swap only, never default, never substitute when default generation blocked. Chowder identity patterns exact, screen-space in scenes.\n"
verbatim="# Verbatim Dec20 23:10 CST default attire white eyes\n\nOwner: why still giving Cape Jones pupils, don't give him pupils unless I say to, only during a scene, all white eyes like Batman/Robin Teen Titans, stop making me repeat. Girls Roxy Sable Velvet default attires all angles, covered up too much, keep full body suit sheets separate, 40 angles exactly what they started with. Follow-up: Velvet only original clothing, Roxie Sable default too.\n\nBuild: Cape 40/40 white eyes pupil-dark 29->0; Velvet 40/40 original verified; Roxie 1/40 + Sable 1/40 default fronts, 39 each generation safety-blocked labeled missing, catsuit separate swap, NOT APPROVED.\n"
for attempt in range(5):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENT_COMMS.md","default-attire-fix-dec20","\n- Default attire + Cape white eyes Dec20 23:10 CST: Cape 40/40 solid white no pupils (pupil-dark 0), Velvet 40/40 original one-piece, Roxie/Sable default 1/40 each 39 generation-blocked missing labeled, catsuit separate swap only. Path production/universal-rig-8dir/default-attire-fix-dec20/ NOT APPROVED.\n"),
  ("WHERE-IS-EVERYTHING.md","default-attire-fix-dec20","\n- Default attire fix + Cape white eyes (charts/gates/cells): `production/universal-rig-8dir/default-attire-fix-dec20/`; law `docs/DEFAULT-ATTIRE-WHITE-EYES-LAW.md`\n"),
  ("AGENTS.md","DEFAULT ATTIRE + WHITE EYES LAW","\n- DEFAULT ATTIRE + WHITE EYES LAW (owner 2026-12-20 23:10 CST): Cape Jones solid white eyes, no pupils unless owner says/scene expression beat, gate pupil-dark=0. Velvet/Roxie/Sable 40 angles default attire exactly original sheets; catsuit/full body suit separate swap only, never default/substitute.\n")]:
  c=fetch(path,head)
  if marker not in c: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(c+text)})
 t.append({"path":"docs/DEFAULT-ATTIRE-WHITE-EYES-LAW.md","mode":"100644","type":"blob","sha":blob(law)})
 vpath="docs/verbatim-log/cape-jones-default-attire-dec20-2310.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-default-attire-dec20-2310b.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="Default attire + Cape white eyes: Cape 40/40 pupil-dark 0, Velvet 40/40 original, Roxie/Sable default 1/40 generation blocked missing labeled, catsuit separate, NOT APPROVED"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode: print("LANDED",newcommit["sha"]); break
 print("race",r.stderr[:200]); time.sleep(5)
else: raise SystemExit("landing failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"]); print("readback",chk["sha"],chk["size"])
