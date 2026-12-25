import subprocess,json,base64,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO="mhvnsnt/cape-jones";BASE="production/characters/jerome/rig-v4-mouth-fix"
def gh(a,inp=None):
 import time
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True);time.sleep(6)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["README.md","build_mouth_fix.py","mouth-registry.json","pieces/mouth_grill_centered.png",
 "proof/before-after-talk-face.jpg","proof/before-after-laugh-face.jpg","proof/before-after-raise-face.jpg",
 "proof/poses-v4-mouth-fix.jpg","proof/gate-v4-mouth-fix.json","renders/jerome-rig-v4-mouth-fix-proof.mp4"]
from concurrent.futures import ThreadPoolExecutor
def up(pair):
 src,dst=pair;b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(src,'rb').read()).decode(),"encoding":"base64"}))
 print(dst,flush=True);return {"path":dst,"mode":"100644","type":"blob","sha":b["sha"]}
pairs=[(f,f"{BASE}/{f}") for f in files]
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,pairs))
adds=[("docs/APPROVAL-REGISTRY.md","\n- Jerome rig v3 DISAPPROVED mouth placement only, everything else good (owner Dec21 23:06 CST: mouth floating too much to side/off face, center with computing+zoom, teeth showing). Jerome rig v4 mouth fix: computed face center x294.0, native mouth center (294.0,253.5), teeth-anchored swap, max center error 0.40px, gate PASS, NOT APPROVED pending verdict. Path production/characters/jerome/rig-v4-mouth-fix/\n"),
 ("AGENT_COMMS.md","\n- [Dec21 23:06 CST verdict] Jerome rig v3 DISAPPROVED mouth placement only/everything else good. v4 mouth fix landed production/characters/jerome/rig-v4-mouth-fix/ computed center (294.0,253.5), teeth-anchored, error 0.40px, NOT APPROVED pending owner verdict.\n"),
 ("WHERE-IS-EVERYTHING.md","\n- Jerome rig v4 mouth fix (NOT APPROVED): production/characters/jerome/rig-v4-mouth-fix/ README, mouth-registry.json, before/after face proof, renders/jerome-rig-v4-mouth-fix-proof.mp4. v3 DISAPPROVED mouth placement only Dec21 23:06 CST.\n"),
 ("docs/verbatim-log/cape-jones-jerome-mouth-dec21.md","# Jerome mouth verdict Dec21 2026\n\nOwner 23:06 CST: \"Okay the mouth isn't placed accurately and use computing and zoom in to place it correctly it's floating a little bit too much to the side and off his face it needs to be centered better. Um when you change the mouth to where when it the teeth is showing and then show it to me again so this one's disapproved show me the fixed version. Everything else was good though.\"\n")]
for path,add in adds:
 if path.startswith("docs/verbatim"):
  c=add
 else:
  reg=gh([f"repos/{REPO}/contents/{path}"]);c=base64.b64decode(reg["content"]).decode()
  if add.strip() not in c: c+=add
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
 tree.append({"path":path,"mode":"100644","type":"blob","sha":b["sha"]})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Jerome rig v4 mouth-placement fix computed center teeth-anchored gate PASS, v3 DISAPPROVED mouth only, NOT APPROVED","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
h2=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"];print("VERIFY head match",h2==nc["sha"],h2)
for p in [f"{BASE}/README.md",f"{BASE}/renders/jerome-rig-v4-mouth-fix-proof.mp4","docs/APPROVAL-REGISTRY.md"]:
 r=gh([f"repos/{REPO}/contents/{p}?ref=main"]);print("READBACK",p,r["sha"],r["size"])
