import subprocess, json, base64, os, glob
REPO="mhvnsnt/cape-jones"; BASE="production/2d-parking-lot/brotherman-fla/full-gp-v7"
def gh(args, inp=None):
    r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr[:2000])
    return json.loads(r.stdout) if r.stdout.strip() else {}
head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
commit=gh([f"repos/{REPO}/git/commits/{head}"]); base_tree=commit["tree"]["sha"]
files=["rig7.py","gate_v7.py","proof_v7.py","extract_fla.py","README-v7.md",
"proof/poses-v7.jpg","proof/zoom-trap-v7.jpg","proof/fla-pieces-v7.jpg","proof/gate-v7.json",
"renders/brotherman-full-gp-rig-v7-proof.mp4"]+sorted(glob.glob("pieces/fla/*.png"))+sorted(glob.glob("sheets/*.webp"))
tree=[]
for f in files:
    data=open(f,"rb").read()
    blob=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
        json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
    tree.append({"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob["sha"]})
    print(f,len(data))
# approval registry append
reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"])
content=base64.b64decode(reg["content"]).decode()
content+=("\n- BROTHERMAN full-GP rig v7 (mesh-skinned trapezius + expanded FLA "
"hands/mouths/eyes/heads): NOT APPROVED pending owner verdict, Dec 19 2026 18:42 CST order. "
"Path production/2d-parking-lot/brotherman-fla/full-gp-v7/\n")
blob=gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
    json.dumps({"content":base64.b64encode(content.encode()).decode(),"encoding":"base64"}))
tree.append({"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":blob["sha"]})
newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
    json.dumps({"base_tree":base_tree,"tree":tree}))
newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
    json.dumps({"message":"BROTHERMAN v7 mesh-skinned trapezius + expanded FLA pieces","tree":newtree["sha"],"parents":[head]}))
gh(["-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
    json.dumps({"sha":newcommit["sha"],"force":False}))
print("LANDED",newcommit["sha"],"files",len(tree))
