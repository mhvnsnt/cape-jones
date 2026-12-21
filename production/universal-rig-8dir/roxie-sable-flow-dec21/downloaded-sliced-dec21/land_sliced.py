import subprocess, json, base64, os, time, hashlib, glob
os.chdir(os.path.expanduser("~/workspace/cape-flow-roxie-sable-dec21"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/roxie-sable-flow-dec21/downloaded-sliced-dec21"
def gh(args, inp=None):
    for i in range(6):
        r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
        if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
        print("retry",i,r.stderr[:200],flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
def blob(p):
    return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
      json.dumps({"content":base64.b64encode(open(p,'rb').read()).decode(),"encoding":"base64"}))["sha"]
files=(["REPORT-FLOW-SLICED-GATE-DEC21.md","flow-prompts-v2.json","gate-flow-actual.json","slice_actual.py",
        "proof/flow-sliced-gate-fail-proof.jpg","proof/roxie-flow-actual-25.jpg","proof/sable-flow-actual-25.jpg",
        "proof/downloads-contact.jpg","land_sliced.py"]
       +sorted(glob.glob("sheets-inbox/*/*.jpg"))+sorted(glob.glob("cells-flow-actual/*/*.png")))
print(len(files),"files",sum(os.path.getsize(f) for f in files),"bytes",flush=True)
tree=[]
for f in files:
    tree.append({"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(f)})
    print("blob",f,flush=True)
def fetch(path,head):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
    if r.returncode: return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()
verbatim="""# Verbatim Dec21 15:46-16:11 CST Flow sheets Roxie Sable
Owner 15:46 CST: I think it's using Google VO Flow and so that means we need
to use a Google VO Flow that doesn't have those restrictions because that's
what you use to make your avatar stuff and all that with. I'm pretty sure
like the most recent versions of Google VO or Flow or whatever their highest
image generation and video generation models are.
Parent task 16:11 CST: Flow sheets downloaded slice gate FLA land Roxie
Sable 40 proof.
Result: 4 sheets downloaded, 25+25 sliced alpha-pass, canonical 40 GATE FAIL
(photoreal style, wrong outfits, front-hemisphere A, single-pitch B, labels,
low res), FLA blocked by gate, reference only NOT APPROVED, default 1/40
each, v2 row prompts ready. Report in roxie-sable-flow-dec21/
downloaded-sliced-dec21/REPORT-FLOW-SLICED-GATE-DEC21.md
"""
for attempt in range(5):
    head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    t=list(tree)
    for path,marker,text in [
      ("AGENT_COMMS.md","downloaded-sliced-dec21",
       "\n- Flow Roxie/Sable sheets DOWNLOADED Dec21 16:02-16:10 CST, sliced 25+25 alpha-pass, canonical 40 GATE FAIL (photoreal, wrong outfits, front-hemisphere A, single-pitch B), FLA blocked, reference only NOT APPROVED, default still 1/40 each: `production/universal-rig-8dir/roxie-sable-flow-dec21/downloaded-sliced-dec21/REPORT-FLOW-SLICED-GATE-DEC21.md` v2 row prompts ready for Flow regeneration.\n"),
      ("WHERE-IS-EVERYTHING.md","downloaded-sliced-dec21",
       "\n- Roxie/Sable Flow downloaded sheets sliced+gate FAIL+report+v2 prompts: `production/universal-rig-8dir/roxie-sable-flow-dec21/downloaded-sliced-dec21/`\n")]:
        cur=fetch(path,head)
        if marker not in cur:
            t.append({"path":path,"mode":"100644","type":"blob","sha":blob_bytes(cur+text) if False else gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode((cur+text).encode()).decode(),"encoding":"base64"}))["sha"]})
    t.append({"path":"docs/verbatim-log/cape-jones-flow-sliced-dec21-1611.md","mode":"100644","type":"blob",
      "sha":gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(verbatim.encode()).decode(),"encoding":"base64"}))["sha"]})
    new_tree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
      json.dumps({"base_tree":base_tree,"tree":t}))["sha"]
    commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
      json.dumps({"message":"Flow Roxie/Sable sheets downloaded sliced 25+25 alpha-pass, canonical 40 GATE FAIL photoreal wrong outfit angles, FLA blocked, reference only NOT APPROVED Dec21","tree":new_tree,"parents":[head]}))["sha"]
    r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
      input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
    if not r.returncode:
        print("LANDED",commit); break
    print("ref retry",r.stderr[:200]); time.sleep(3)
else:
    raise SystemExit("ref update failed")
# read-back: report + gate + one cell size/sha via contents API
for f in ["REPORT-FLOW-SLICED-GATE-DEC21.md","gate-flow-actual.json"]:
    got=fetch(f"{BASE}/{f}",commit)
    print("READBACK",f,len(got.encode()),"match",got==open(f).read())
r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{BASE}/cells-flow-actual/roxie?ref={commit}","--jq","length"],capture_output=True,text=True)
print("READBACK roxie cells",r.stdout.strip(),r.stderr[:200])
r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{BASE}/cells-flow-actual/sable?ref={commit}","--jq","length"],capture_output=True,text=True)
print("READBACK sable cells",r.stdout.strip(),r.stderr[:200])
print("sha256 report",hashlib.sha256(open("REPORT-FLOW-SLICED-GATE-DEC21.md",'rb').read()).hexdigest())
