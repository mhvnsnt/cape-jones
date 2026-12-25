import subprocess,json,base64,glob,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO="mhvnsnt/cape-jones";BASE="production/characters/jerome/rig-v3"
def gh(a,inp=None):
 import time
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True);time.sleep(6)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["rig2.py","render_nocrop.py","no_crop_window_gate.py","README.md","pieces/meta.json","proof/poses-v3-nocrop.jpg","proof/zoom-wrists-v3.jpg","proof/gate-v3-nocrop.json","renders/jerome-rig-v3-nocrop-proof.mp4","grease-pencil/gp-skeleton.png","grease-pencil/gp-full-linework.png","grease-pencil/gp-combined.png","grease-pencil/landmarks.json"]+sorted(glob.glob("pieces/*.png"))
from concurrent.futures import ThreadPoolExecutor
def up(pair):
 src,dst=pair;b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(src,'rb').read()).decode(),"encoding":"base64"}))
 print(dst,flush=True);return {"path":dst,"mode":"100644","type":"blob","sha":b["sha"]}
pairs=[(f,f"{BASE}/{f}") for f in files]+[("NO-CROP-WINDOW-LAW.md","docs/NO-CROP-WINDOW-LAW.md"),("no_crop_window_gate.py","tools/rig/no_crop_window_gate.py")]
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,pairs))
for path,add in [("docs/APPROVAL-REGISTRY.md","\n- Jerome rig v3 NO CROP WINDOW (owner Dec 20 10:14 CST: wrists good flush cleanest = wrist standard all characters; square/invisible crop window banned forever any character): v2 render SUPERSEDED (y=-70 paste crop), v3 full-canvas alpha border 0 min margin 316px 69 frames gate PASS, NOT APPROVED pending verdict. Path production/characters/jerome/rig-v3/ Law docs/NO-CROP-WINDOW-LAW.md gate tools/rig/no_crop_window_gate.py\n"),
 ("AGENTS.md","\n- NO CROP WINDOW LAW (owner Dec 20 10:14 CST, ~100th time): never square/invisible crop window, clip rect or character box around any clean-alpha character/rig ever unless owner says so; oversized full-canvas alpha, border 0 margin>=40 asserted every frame, whole layer fit scene. Gate tools/rig/no_crop_window_gate.py, law docs/NO-CROP-WINDOW-LAW.md. Jerome wrists = flush wrist standard all characters.\n")]:
 reg=gh([f"repos/{REPO}/contents/{path}"]);c=base64.b64decode(reg["content"]).decode()
 if add.strip() not in c: c+=add
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
 tree.append({"path":path,"mode":"100644","type":"blob","sha":b["sha"]})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Jerome rig v3 no crop window full-canvas gate PASS, Jerome wrist standard, no-crop law+gate all rigs, NOT APPROVED","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
# verify origin/main
h2=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"];print("VERIFY head match",h2==nc["sha"],h2)
