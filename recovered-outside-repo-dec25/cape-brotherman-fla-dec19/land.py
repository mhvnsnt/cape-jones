import base64,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
REPO="mhvnsnt/cape-jones"; ROOT=os.path.expanduser("~/workspace/cape-brotherman-fla-dec19")
B="production/2d-parking-lot/brotherman-fla"; files={}
def add(r,l): files[r]=l
for f in ["fla-exploded-front.webp","turnaround-all-angles.webp","fla-front-1024.png"]:
    add(f"{B}/sheets/{f}",f"{ROOT}/sheets/{f}")
for f in sorted(os.listdir(ROOT+"/pieces")): add(f"{B}/pieces/{f}",f"{ROOT}/pieces/{f}")
for f in ["rig.py","render_video.py","build_pieces.py","gate.py","rig.json","README.md"]:
    add(f"{B}/{f}",f"{ROOT}/{f}")
for f in ["contact-sheet.jpg","zoom-flex.jpg","poses-sheet.jpg","gate-output.txt"]:
    add(f"{B}/proof/{f}",f"{ROOT}/proof/{f}")
add(f"{B}/renders/brotherman-fla-rig-proof.mp4",f"{ROOT}/renders/brotherman-fla-rig-proof.mp4")
add("docs/APPROVAL-REGISTRY.md","/tmp/registry.md")
def gh(args,inp=None):
    r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
    if r.returncode: raise RuntimeError(r.stderr[:400])
    return json.loads(r.stdout) if r.stdout.strip() else {}
def blob(item):
    p,l=item; c=base64.b64encode(open(l,"rb").read()).decode()
    return p,gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":c,"encoding":"base64"}))["sha"]
head=gh([f"repos/{REPO}/branches/main"])["commit"]["sha"]
base=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("base",head,"files",len(files))
with ThreadPoolExecutor(4) as ex: blobs=dict(ex.map(blob,files.items()))
tree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],json.dumps({"base_tree":base,"tree":[{"path":p,"mode":"100644","type":"blob","sha":s} for p,s in blobs.items()]}))
commit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],json.dumps({"message":"BROTHERMAN clean FLA exploded-sheet rig v1 NOT APPROVED pending verdict (owner Dec 19 14:03 CST: no concept-art square crops, Gumball-level FLA pieces all angles)","tree":tree["sha"],"parents":[head]}))
gh([f"repos/{REPO}/git/refs/heads/main","-X","PATCH","--input","-"],json.dumps({"sha":commit["sha"],"force":False}))
now=gh([f"repos/{REPO}/branches/main"])["commit"]["sha"]
print("landed",commit["sha"],"origin/main",now,"match",now==commit["sha"])
