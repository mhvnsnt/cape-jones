import subprocess,json,base64,os
os.chdir(os.path.expanduser('~/workspace/cape-scene-afrobeatz-intro-v3-dec20'))
REPO="mhvnsnt/cape-jones"; BASE="production/scenes/afrobeatz-intro-v3"
def gh(a,inp=None):
 import time
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["brotherman-introduces-afrobeatz-v3.mp4","proof-contact-sheet.jpg","build_scene.py",
 "mux.py","land.py","README.md","timeline.json","gate-nocrop.json",
 "voice/line1_brotherman.wav","voice/line2_brotherman.wav","voice/line3_brotherman.wav"]
from concurrent.futures import ThreadPoolExecutor
def up(f):
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(f,'rb').read()).decode(),"encoding":"base64"}))
 print(f,flush=True); return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":b["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"]); c=base64.b64decode(reg["content"]).decode()
c+=("\n- Scene BROTHERMAN introduces AfroBeatz v3 NO-CROP remake (Dec 20 2026): owner 00:47 crop window around clean-alpha characters banned from start, 00:48 AfroBeatz v4 clean, BROTHERMAN v14 crop window removed, never crop rig/anything unless owner says. Both full-canvas alpha oversized layers, border-alpha-0 gate gate-nocrop.json, scene frame only bounds. Supersedes v2 crop-window scene. NOT APPROVED pending owner verdict. Path production/scenes/afrobeatz-intro-v3/\n")
b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
for docpath,note in [("docs/UNIVERSAL-RIG-GATE.md","\n## No crop window in scenes (owner Dec 20 00:47-00:48 CST)\nClean-alpha characters never get a crop/clip window in rig or scene render. Render oversized full-canvas alpha, composite with scene frame as only bounds, gate every distinct layer border alpha = 0 before showing/landing. Never crop a rig or anything unless owner says so. AfroBeatz v4 clean (owner); BROTHERMAN v14 crop window removed in afrobeatz-intro-v3.\n"),
("AGENTS.md","\n- NO CROP WINDOW (owner Dec 20 00:47-00:48 CST): never crop/clip a rig or anything unless owner says so. Clean-alpha characters render full-canvas alpha in every scene, border-alpha-0 gate, scene frame only bounds.\n")]:
 try:
  d=gh([f"repos/{REPO}/contents/{docpath}"]); dc=base64.b64decode(d["content"]).decode()
  if "NO CROP WINDOW" not in dc and "No crop window in scenes" not in dc: dc+=note
 except SystemExit: dc="# AGENTS\n"+note
 db=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(dc.encode()).decode(),"encoding":"base64"}))
 tree.append({"path":docpath,"mode":"100644","type":"blob","sha":db["sha"]})
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":b["sha"]})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Scene v3 NO CROP WINDOW: BROTHERMAN v14 full-canvas alpha introduces AfroBeatz v4 clean, border-alpha-0 gate, never crop unless owner says, NOT APPROVED pending verdict","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("ORIGIN_MAIN",chk,"MATCH",chk==nc["sha"])
lst=gh([f"repos/{REPO}/contents/{BASE}"])
print("FILES",[x["name"] for x in lst])
