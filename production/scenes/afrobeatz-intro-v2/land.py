import subprocess,json,base64,os
os.chdir(os.path.expanduser('~/workspace/cape-scene-afrobeatz-intro-v2-dec20'))
REPO="mhvnsnt/cape-jones"; BASE="production/scenes/afrobeatz-intro-v2"
def gh(a,inp=None):
 import time
 for i in range(6):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',r.stderr[:160],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:1500])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["brotherman-introduces-afrobeatz-v2.mp4","proof-contact-sheet.jpg","build_scene.py",
 "mux.py","land.py","README.md","timeline.json",
 "voice/line1_brotherman.wav","voice/line2_brotherman.wav","voice/line3_brotherman.wav"]
from concurrent.futures import ThreadPoolExecutor
def up(f):
 b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(open(f,'rb').read()).decode(),"encoding":"base64"}))
 print(f,flush=True); return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":b["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"]); c=base64.b64decode(reg["content"]).decode()
c+=("\n- Scene BROTHERMAN introduces AfroBeatz v2 remake (Dec 20 2026): BROTHERMAN v14 rig "
"locked approved funny voice exact lines, AfroBeatz v4 fixed rig gate PASS katana chain ON "
"whole scene, owner vocal deep official candidate mix v4 snippet not AI voice, title card "
"name only, no em dash. Supersedes afrobeatz-intro v1 broken-rig scene. "
"NOT APPROVED pending owner verdict. Path production/scenes/afrobeatz-intro-v2/\n")
b=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(c.encode()).decode(),"encoding":"base64"}))
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":b["sha"]})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Scene remake: BROTHERMAN v14 introduces AfroBeatz v4 fixed rig, owner deep vocal, chain ON, NOT APPROVED pending verdict","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("ORIGIN_MAIN",chk,"MATCH",chk==nc["sha"])
lst=gh([f"repos/{REPO}/contents/{BASE}"])
print("FILES",[x["name"] for x in lst])
