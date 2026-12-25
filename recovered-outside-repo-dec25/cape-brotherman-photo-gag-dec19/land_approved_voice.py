import subprocess, json, base64, hashlib, os
REPO="mhvnsnt/cape-jones"
BASE="production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me"
ROOT=os.path.expanduser("~/workspace/god-molecule-wave5/voice/kokoro")
HERE=os.path.dirname(os.path.abspath(__file__))
CHUNK=8*1024*1024
def gh(args,inp=None):
    r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr[:3000])
    return json.loads(r.stdout) if r.stdout.strip() else {}
def blob(data):
    return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
      json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
def sha(b): return hashlib.sha256(b).hexdigest()

manifest={"engine":"kokoro-82m-v1.0-int8-onnx","license":"Apache-2.0",
 "character":"BROTHERMAN","voice":"am_onyx","speed":0.92,
 "processing":"rubberband pitch 0.92, compressor, low shelf +3dB 180Hz, presence +2dB 3.2kHz, limiter 0.95",
 "status":"APPROVED LOCKED Dec 19 2026 22:16 CST owner: funny voice, save as his voice, never use a different voice unless owner says so",
 "scene_status":"APPROVED Dec 19 2026 22:16 CST, no change needed",
 "stored_once_source":"mhvnsnt/God-Molecule-Show-Studio voice/kokoro/ (whole files, each under 100MB)",
 "cape_jones_preservation":"binary chunks in voice/weights-chunks/, reassemble with voice/reassemble_weights.py, sha256 verified",
 "chunk_bytes":CHUNK,"files":[]}
entries=[]
for name in ["kokoro-v1.0.int8.onnx","voices-v1.0.bin"]:
    data=open(os.path.join(ROOT,name),"rb").read()
    finfo={"name":name,"bytes":len(data),"sha256":sha(data),"chunks":[]}
    for i in range(0,len(data),CHUNK):
        part=data[i:i+CHUNK]; cname=f"{name}.part{i//CHUNK:03d}"
        finfo["chunks"].append({"name":cname,"bytes":len(part),"sha256":sha(part)})
        entries.append((f"{BASE}/voice/weights-chunks/{cname}",part)); print(cname,len(part),flush=True)
    manifest["files"].append(finfo)

voices=json.load(open(os.path.join(HERE,"voice/voices.json")))
b=voices["characters"]["brotherman"]
b["status"]="APPROVED LOCKED Dec 19 2026 22:16 CST - this is BROTHERMAN's voice permanently, never use a different voice unless owner says so"
b["ab_alternates_candidate_only"]=[]
b["alternates_superseded_do_not_use"]=["am_fenrir 0.95","am_adam 0.95"]
b["owner_verdict"]="Dec 19 2026 22:16 CST: voice does not sound like Hulk Hogan, but it is funny; save it as his voice permanently, weights into repo in chunks if needed, never changes unless owner says so. Scene approved, no change needed."
voices["weights_manifest"]="voice/weights-manifest.json"
voices["weights_chunks"]="voice/weights-chunks/ (8MiB binary parts, sha256 in manifest)"
entries.append((f"{BASE}/voice/voices.json",json.dumps(voices,indent=2).encode()+b"\n"))
entries.append((f"{BASE}/voice/weights-manifest.json",json.dumps(manifest,indent=2).encode()+b"\n"))

reassemble='''#!/usr/bin/env python3
"""Reassemble BROTHERMAN approved Kokoro weights from chunks, sha256 verified."""
import hashlib, json, os, sys
here=os.path.dirname(os.path.abspath(__file__))
man=json.load(open(os.path.join(here,"weights-manifest.json")))
out=sys.argv[1] if len(sys.argv)>1 else os.path.join(here,"kokoro")
os.makedirs(out,exist_ok=True)
for f in man["files"]:
    data=b""
    for c in f["chunks"]:
        part=open(os.path.join(here,"weights-chunks",c["name"]),"rb").read()
        assert hashlib.sha256(part).hexdigest()==c["sha256"], c["name"]
        data+=part
    assert len(data)==f["bytes"] and hashlib.sha256(data).hexdigest()==f["sha256"], f["name"]
    open(os.path.join(out,f["name"]),"wb").write(data); print(f["name"],len(data),"OK")
'''
entries.append((f"{BASE}/voice/reassemble_weights.py",reassemble.encode()))

readme=open(os.path.join(HERE,"README.md")).read()
readme=readme.replace("Status NOT APPROVED pending owner ear pick. A/B alternates am_fenrir and\nam_adam lines kept in voice/.",
 "Status APPROVED LOCKED Dec 19 2026 22:16 CST. Owner: the voice does not\nsound like Hulk Hogan, but it is funny; save it as BROTHERMAN's voice\npermanently and never use a different voice unless he says so. Weights\npreserved in this repo as 8MiB binary chunks in voice/weights-chunks/\nwith sha256 manifest voice/weights-manifest.json and reassembler\nvoice/reassemble_weights.py (whole files also stored once in\nGod-Molecule-Show-Studio voice/kokoro/, each under 100MB). A/B alternates\nam_fenrir/am_adam are superseded, do not use.")
readme=readme.replace("Proof: brotherman-this-used-to-be-me.mp4,\nproof-contact-sheet.jpg. Status NOT APPROVED pending owner verdict.",
 "Proof: brotherman-this-used-to-be-me.mp4,\nproof-contact-sheet.jpg. Scene APPROVED Dec 19 2026 22:16 CST, owner:\nno change needed.")
entries.append((f"{BASE}/README.md",readme.encode()))
open(os.path.join(HERE,"README.md"),"w").write(readme)
json.dump(voices,open(os.path.join(HERE,"voice/voices.json"),"w"),indent=2)
json.dump(manifest,open(os.path.join(HERE,"voice/weights-manifest.json"),"w"),indent=2)
open(os.path.join(HERE,"voice/reassemble_weights.py"),"w").write(reassemble)

tree=[{"path":p,"mode":"100644","type":"blob","sha":blob(d)} for p,d in entries]
print("blobs",len(tree),flush=True)
for attempt in range(5):
    head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    reg=gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md?ref={head}"])
    content=base64.b64decode(reg["content"]).decode()
    old="- BROTHERMAN voice (Kokoro am_onyx promo, original 80s wrestler performance, not a real-person clone claim) + 'this used to be me' photo gag scene: NOT APPROVED pending owner ear pick and verdict, Dec 19 2026 19:07 CST order. Path production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/"
    new=("- BROTHERMAN voice (Kokoro am_onyx 0.92 promo processing) + 'this used to be me' photo gag scene: "
         "APPROVED Dec 19 2026 22:16 CST. Owner: voice does not sound like Hulk Hogan but is funny, save as his voice "
         "permanently, never use a different voice unless owner says so; scene approved, no change needed. Weights chunked "
         "8MiB in voice/weights-chunks/ with sha256 manifest + reassembler; whole files stored once God-Molecule-Show-Studio "
         "voice/kokoro/. Path production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/")
    content=content.replace(old,new) if old in content else content+"\n"+new+"\n"
    full=tree+[{"path":"docs/APPROVAL-REGISTRY.md","mode":"100644","type":"blob","sha":blob(content.encode())}]
    newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":full}))
    commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
      json.dumps({"message":"BROTHERMAN voice APPROVED LOCKED + scene approved, weights chunked with sha256 manifest",
                  "tree":newtree["sha"],"parents":[head]}))
    r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
      input=json.dumps({"sha":commit["sha"],"force":False}),capture_output=True,text=True)
    if r.returncode==0:
        print("LANDED",commit["sha"],"files",len(full)); break
    print("retry",attempt,r.stderr[:300],flush=True)
else: raise SystemExit("ref update failed")
