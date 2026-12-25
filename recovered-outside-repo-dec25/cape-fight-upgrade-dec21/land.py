import subprocess, json, base64, os, hashlib
REPO="mhvnsnt/cape-jones"; BASE="production/ep01-immortal-qombat/fight-upgrade-dec21"
ROOT=os.path.expanduser("~/workspace/cape-fight-upgrade-dec21")
files=[("README.md","README.md"),("proof/fight-upgrade-contact.jpg","proof/fight-upgrade-contact.jpg"),("proof/fight-v2-contact.jpg","proof/fight-v2-contact.jpg")]
# chunk video 4MB
vid=open(f"{ROOT}/proof/fight-upgrade-proof.mp4","rb").read()
print("video",len(vid),hashlib.sha256(vid).hexdigest())
parts=[]
for i in range(0,len(vid),4_000_000):
    p=f"{ROOT}/proof/fight-upgrade-proof.mp4.part-{i//4_000_000:02d}"
    open(p,"wb").write(vid[i:i+4_000_000]); parts.append(p)
files+=[(p.split(ROOT+"/")[1],p.split(ROOT+"/")[1]) for p in parts]
def gh(args,inp=None):
    r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr[:500])
    return json.loads(r.stdout) if r.stdout.strip() else {}
ref=gh([f"repos/{REPO}/git/ref/heads/main"]); head=ref["object"]["sha"]
commit=gh([f"repos/{REPO}/git/commits/{head}"]); tree=commit["tree"]["sha"]
entries=[]
for src,dst in files:
    data=open(f"{ROOT}/{src}","rb").read()
    blob=gh([f"repos/{REPO}/git/blobs","-X","POST","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
    entries.append({"path":f"{BASE}/{dst}","mode":"100644","type":"blob","sha":blob["sha"]})
    print(dst,len(data),blob["sha"][:12])
newtree=gh([f"repos/{REPO}/git/trees","-X","POST","--input","-"],json.dumps({"base_tree":tree,"tree":entries}))
newcommit=gh([f"repos/{REPO}/git/commits","-X","POST","--input","-"],json.dumps({"message":"Fight upgrade Dec21: temple before/fight-v2 proof, echo vocal audit, moves registry","tree":newtree["sha"],"parents":[head]}))
gh([f"repos/{REPO}/git/refs/heads/main","-X","PATCH","--input","-"],json.dumps({"sha":newcommit["sha"],"force":False}))
print("LANDED",newcommit["sha"])
# readback
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"])
print("READBACK",chk["sha"][:12],chk["size"])
