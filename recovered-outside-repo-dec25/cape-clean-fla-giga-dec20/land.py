import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-clean-fla-giga-dec20"))
REPO="mhvnsnt/cape-jones";BASE="production/universal-rig-8dir/clean-fla-giga-dec20"
def gh(a,inp=None):
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode:return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",r.stderr[:150],flush=True);time.sleep(6)
 raise SystemExit(r.stderr[:1000])
def blob(d):
 if isinstance(d,str):d=d.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(d).decode(),"encoding":"base64"}))["sha"]
files=["README.md","registry.json","build_clean_fla.py","make_proof.py","land.py",
 "study/GIGA-STUDY-FINDINGS.md"]
files+=sorted(glob.glob("proof/*.jpg"))+sorted(glob.glob("gp-overlays/*/*.jpg"))+sorted(glob.glob("pieces/*/*/*.png"))
files=[f for f in files if os.path.exists(f)]
print("files",len(files),flush=True)
from concurrent.futures import ThreadPoolExecutor
def up(f):return{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(12) as ex:tree=list(ex.map(up,files))
print("blobs",len(tree),flush=True)
def fetch(p,h):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{p}?ref={h}"],capture_output=True,text=True)
 return base64.b64decode(json.loads(r.stdout)["content"]).decode() if not r.returncode else ""
summary="320/320 cells, 5108 labeled socket FLA pieces, GP color overlay per cell, coverage >=0.9975, border alpha 0. Giga study: Gumball PDFs not rig manuals (comp guide only), Foster's FLA naming taxonomy five drawn views/joint segmentation/hand-mouth libraries, Chowder locked pattern, Smiling Friends not held. Roxie/Sable default attire cells owed."
for attempt in range(8):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 bt=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"];t=list(tree)
 for path,marker,text in [
  ("AGENTS.md","CLEAN FLA GIGA DEC20 2333",f"\n- CLEAN FLA GIGA DEC20 2333 (owner Dec20 23:33 CST): clean FLA pieces all 40 spherical angles every character labeled/scaled canonical1400, GP color overlays, rounded socket pieces underlap z-order, NO triangle segmentation/band/square/procedural, Giga study-only method (Foster's five drawn views/joint segmentation/libraries, Gumball comp rules). {summary} Path {BASE}/ NOT APPROVED pending verdict.\n"),
  ("AGENT_COMMS.md","clean-fla-giga-dec20",f"\n- Clean FLA Giga Dec20 23:33 CST: {summary} Path {BASE}/ NOT APPROVED.\n"),
  ("WHERE-IS-EVERYTHING.md","clean-fla-giga-dec20",f"\n- Clean FLA all angles + Giga study: `{BASE}/` {summary}\n")]:
  c=fetch(path,head)
  if marker not in c:t.append({"path":path,"mode":"100644","type":"blob","sha":blob(c+text)})
 nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":bt,"tree":t}))
 nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Clean FLA pieces all 40 angles all characters labeled/scaled + GP overlays + Giga study findings, NOT APPROVED pending verdict","tree":nt["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":nc["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:print("LANDED",nc["sha"]);break
 print("race",r.stderr[:150]);time.sleep(6)
else:raise SystemExit("land failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/registry.json?ref=main"]);print("readback registry",chk["sha"],chk["size"])
chk2=gh([f"repos/{REPO}/contents/{BASE}/study/GIGA-STUDY-FINDINGS.md?ref=main"]);print("readback study",chk2["sha"],chk2["size"])
