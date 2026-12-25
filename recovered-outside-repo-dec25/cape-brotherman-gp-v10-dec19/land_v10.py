import subprocess, json, base64, glob
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/full-gp-v10"
def gh(args, inp=None):
    import time
    for i in range(6):
        r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
        if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
        print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
commit=gh([f"repos/{REPO}/git/commits/{head}"]); base_tree=commit["tree"]["sha"]
files=["rig10.py","proof_gate_v10.py","fix_v10.py","heal_pieces.py","README-v10.md","pieces/meta.json",
"proof/poses-v10.jpg","proof/zoom-girdle-belt-chin-v10.jpg","proof/fix-v10-report.json","proof/gate-v10.json",
"renders/brotherman-full-gp-rig-v10-proof.mp4"]+sorted(glob.glob("pieces/*.png"))+sorted(glob.glob("pieces/fla/*.png"))
from concurrent.futures import ThreadPoolExecutor
def up(f):
    data=open(f,"rb").read()
    blob=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
        json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
    print(f,len(data),flush=True)
    return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob["sha"]}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"])
content=base64.b64decode(reg["content"]).decode()
content+=("\n- BROTHERMAN full-GP rig v10 girdle/pec-deltoid stretch belt black fill chin teal removed elbow stretch: 80-90% close approved direction, NOT APPROVED pending owner verdict Dec 19 2026 20:47 CST. Path production/2d-parking-lot/brotherman-fla/full-gp-v10/\n")
blob=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
    json.dumps({"content":base64.b64encode(content.encode()).decode(),"encoding":"base64"}))
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":blob["sha"]})
try:
    ag=gh([f"repos/{REPO}/contents/AGENTS.md"])
    acontent=base64.b64decode(ag["content"]).decode()
    if "NO SQUARE CROPS" not in acontent:
        acontent+=("\n- NO SQUARE CROPS / CLEAN ALPHA / SCALE LAW (owner Dec 19 2026 19:09-19:11 CST): "
        "FLA/rig pieces shaped clean alpha only, padded border alpha 0, no square crops, no straight "
        "partition cuts visible, no hand-tooled skin circle/pivot caps; tapered underlap hidden under "
        "overlap. Gate FAILS border-touching pieces before render, every rig, never regress beneath "
        "golden standard. Head/part scale canonical locked, scale only uniform perspective whole body "
        "documented; hand view pose-authored, hand under forearm/wrist tape.\n")
        blob=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
            json.dumps({"content":base64.b64encode(acontent.encode()).decode(),"encoding":"base64"}))
        tree.append({"path":"AGENTS.md","mode":"100644","type":"blob","sha":blob["sha"]})
except SystemExit as e:
    print("repo AGENTS.md skip",e)
newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
    json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
    json.dumps({"message":"BROTHERMAN v10 girdle pec-deltoid stretch belt black fill chin teal removed elbow stretch","tree":newtree["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
    json.dumps({"sha":newcommit["sha"],"force":False}))
print("LANDED",newcommit["sha"],"files",len(tree))
