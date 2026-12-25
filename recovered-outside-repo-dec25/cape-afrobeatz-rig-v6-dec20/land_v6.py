import subprocess,json,base64,glob,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
REPO="mhvnsnt/cape-jones"; BASE="production/characters/afrobeatz/rig-v6"
def gh(a,inp=None):
 import time
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True); time.sleep(6)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["rig6.py","video_v6.py","README.md","HAND-STANDARD.md","proof/poses-v6.jpg","proof/pose-idle.jpg",
"proof/pose-idle_nochain.jpg","proof/zoom-hands-v6.jpg","proof/zoom-chain-blade-v6.jpg","proof/zoom-arms-v6.jpg",
"proof/zoom-face-v6.jpg","proof/zoom-face-combos-v6.jpg","proof/zoom-wrists-v6.jpg",
"proof/pieces-magenta-v6.jpg","proof/gate-v6.json","renders/afrobeatz-rig-v6-proof.mp4"]+sorted(glob.glob("grease-pencil/*"))+sorted(glob.glob("pieces/*.png"))
from concurrent.futures import ThreadPoolExecutor
def up(f):
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(f,'rb').read()).decode(),"encoding":"base64"}))
 print(f,flush=True); return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":b["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
# approval registry + universal gate hand section
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"]); c=base64.b64decode(reg["content"]).decode()
c+="\n- AfroBeatz face rigging form v5: APPROVED PERFECT Dec 20 2026 01:25 CST owner (face perfect, placement saved exact). AfroBeatz rig v6: NOT APPROVED candidate pending verdict (hands canonical length/rotation/limits universal standard, full chain+long blade restored present every frame, face unchanged). Path production/characters/afrobeatz/rig-v6/\n"
b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":b["sha"]})
try:
 ug=gh([f"repos/{REPO}/contents/docs/UNIVERSAL-RIG-GATE.md"]); u=base64.b64decode(ug["content"]).decode()
 if "HAND/JOINT STANDARD" not in u:
  u+="\n\n## HAND/JOINT STANDARD (owner Dec 20 2026 01:25 CST, all characters)\n"+open("HAND-STANDARD.md").read()
  b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(u.encode()).decode(),"encoding":"base64"}))
  tree.append({"path":"docs/UNIVERSAL-RIG-GATE.md","mode":"100644","type":"blob","sha":b["sha"]})
except SystemExit as e: print('universal gate doc skip',e)
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"AfroBeatz rig v6 candidate hands canonical length rotation limits universal standard full chain blade restored face v5 approved exact gate PASS","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
h2=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("VERIFY head",h2,"match",h2==nc["sha"])
