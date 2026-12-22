import subprocess, json, base64, os, time, glob
os.chdir(os.path.expanduser("~/workspace/cape-roxie-flow-ref-dec21"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/roxie-flow-ref-dec21"
def gh(args, inp=None):
    for i in range(3):
        r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
        if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
        print("retry",i,r.stderr[:300],flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
def blob_bytes(b):
    return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
      json.dumps({"content":base64.b64encode(b).decode(),"encoding":"base64"}))["sha"]
def blob(p): return blob_bytes(open(p,'rb').read())
files=(["REPORT-ROXIE-FLOW-REF-ROWS-DEC21.md","gate.json","build_roxie.py","land.py",
        "proof/roxie-flow-ref-rows-proof.jpg"]
       +sorted(glob.glob("rows/*"))+sorted(glob.glob("cells/*")))
print(len(files),"files",sum(os.path.getsize(f) for f in files),"bytes",flush=True)
tree=[{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(f)} for f in files]
def fetch(path,head):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
    if r.returncode: return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()
verbatim="""# Verbatim Dec21 23:00-23:09 CST Roxie/Sable likeness + Flow pilot
Owner 23:00 CST: Roxie/Sable still getting away from likenesses, how made closer
like approved 40-panel full rotational sheets.
Owner 23:02 CST: save likeness, cut of outfits, how hair sits, art style,
nothing changes other than cleaner concept, like Velvet/Cape Jones/BROTHERMAN,
same for rest of characters.
Owner 23:09 CST: double in-between angles to 160 each character, more FPS,
rigs realistic every angle, Gumball/Foster's level turn/move arm full 360
like real 3D space even 2D.
Result Dec21 night: Flow reference-attached Roxie level row PASS eye-check,
sliced 5 clean-alpha level cells gate PASS; +60/+30/-30 identity pass pitch
fail near-level reference only; Roxie -60 + Sable all rows ungenerated, Flow
usage limit, no safety block. NOT APPROVED pending owner verdict.
Report: production/universal-rig-8dir/roxie-flow-ref-dec21/REPORT-ROXIE-FLOW-REF-ROWS-DEC21.md
"""
for attempt in range(5):
    head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    t=list(tree)
    for path,marker,text in [
      ("AGENT_COMMS.md","roxie-flow-ref-dec21",
       "\n- Roxie Flow reference-attached rows Dec21 night: LEVEL row eye-check PASS likeness/outfit/hair/style, sliced 5 clean-alpha level cells (front/3q-front/side/3q-back/back) border0 gate PASS; +60/+30/-30 identity pass pitch FAIL near-level reference only, not pitch cells; Roxie -60 + Sable all rows ungenerated, Flow usage limit, no safety block. NOT APPROVED pending verdict: `production/universal-rig-8dir/roxie-flow-ref-dec21/`\n"),
      ("WHERE-IS-EVERYTHING.md","roxie-flow-ref-dec21",
       "\n- Roxie default Flow reference-attached rows + level cells + proof: `production/universal-rig-8dir/roxie-flow-ref-dec21/`\n")]:
        cur=fetch(path,head)
        if marker not in cur:
            t.append({"path":path,"mode":"100644","type":"blob","sha":blob_bytes((cur+text).encode())})
    t.append({"path":"docs/verbatim-log/cape-jones-roxie-flow-ref-dec21-2300.md","mode":"100644","type":"blob","sha":blob_bytes(verbatim.encode())})
    new_tree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
      json.dumps({"base_tree":base_tree,"tree":t}))["sha"]
    commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
      json.dumps({"message":"Roxie Flow reference-attached rows Dec21: level PASS 5 clean-alpha cells gate PASS, pitch rows identity-pass pitch-fail reference, NOT APPROVED","tree":new_tree,"parents":[head]}))["sha"]
    r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
      input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
    if not r.returncode:
        print("LANDED",commit); break
    print("ref retry",r.stderr[:300]); time.sleep(3)
else:
    raise SystemExit("ref update failed")
# read-back verify
for p in [f"{BASE}/REPORT-ROXIE-FLOW-REF-ROWS-DEC21.md",f"{BASE}/cells/roxie-default-level-01-front.png",f"{BASE}/proof/roxie-flow-ref-rows-proof.jpg","AGENT_COMMS.md"]:
    d=gh([f"repos/{REPO}/contents/{p}?ref=main"])
    print("VERIFY",p,d.get("size"),d.get("sha","")[:12])
