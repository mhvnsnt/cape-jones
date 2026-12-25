import subprocess,json,base64,os
LANE=os.path.expanduser('~/workspace/cape-jerome-voice-dec20/stage/production/characters/jerome/voice')
REPO="mhvnsnt/cape-jones"; BASE="production/characters/jerome/voice"
def gh(a,inp=None):
 import time
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  print('retry',a,r.stderr[:160],flush=True); time.sleep(6)
 raise SystemExit(r.stderr[:1500])
def blob(data):
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
  json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files=["README.md","voices.json","chain.sh","render_jerome.py","jerome-voice-v1-sample.mp3","jerome-voice-v1-sample-scene.mp4"]
items=[(f"{BASE}/{f}",open(f"{LANE}/{f}",'rb').read()) for f in files]
from concurrent.futures import ThreadPoolExecutor
def up(it): print(it[0],flush=True); return {"path":it[0],"mode":"100644","type":"blob","sha":blob(it[1])}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,items))
# registry entry append-only idempotent
docpath="docs/APPROVAL-REGISTRY.md"; marker="jerome-voice-v1"
tr=gh([f"repos/{REPO}/git/trees/{head}?recursive=1"])["tree"]
sha=[x["sha"] for x in tr if x["path"]==docpath][0]
d=gh([f"repos/{REPO}/git/blobs/{sha}"]); dc=base64.b64decode(d["content"]).decode()
if marker not in dc:
 dc+=("\n- Scene Jerome meets AfroBeatz v1 (Dec 20 2026): BROTHERMAN introduces, purple lot, "
  "Jerome v3 no-crop wrist standard silent cool pose react/laugh text no invented voice owner voice pending, "
  "BROTHERMAN v15 (no v16 landed) locked funny voice exact lines, AfroBeatz v7 face v5 exact chain+blade every frame "
  "draft owner vocal mix v3 snippet Pop Smoke/RZA rejected, no crop window border alpha 0 gate, exact subtitles no em dash, "
  "title card name only. NOT APPROVED pending owner verdict. Path production/characters/jerome/voice/\n")
tree.append({"path":docpath,"mode":"100644","type":"blob","sha":blob(dc.encode())})
nt=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base,"tree":tree}))
nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Jerome character voice v1: original inspired style, Kokoro am_liam chain, weights in-repo no re-download, sample scene, NOT APPROVED pending ear verdict","tree":nt["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],json.dumps({"sha":nc["sha"],"force":False}))
print("LANDED",nc["sha"],len(tree))
chk=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("ORIGIN_MAIN",chk,"MATCH",chk==nc["sha"])
