import subprocess, json, base64, os, time, hashlib
os.chdir(os.path.expanduser("~/workspace/cape-flow-roxie-sable-dec21"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/roxie-sable-flow-dec21"
def gh(args, inp=None):
    for i in range(6):
        r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
        if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
        print("retry",i,r.stderr[:200],flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
def blob(data):
    if isinstance(data,str): data=data.encode()
    return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
      json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
files=["README.md","batch-plan.json","flow-prompts.json","slice_gate.py","proof/flow-batch-proof.jpg","land.py"]
tree=[{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())} for f in files]
def fetch(path,head):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
    if r.returncode: return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()
verbatim="""# Verbatim Dec21 15:46-15:52 CST Google Flow Roxie Sheet A
Owner: I think it's using Google VO Flow and so that means we need to use
a Google VO Flow that doesn't have those restrictions because that's what
you use to make your avatar stuff and all that with. I'm pretty sure like
the most recent versions of Google VO or Flow or whatever their highest
image generation and video generation models are.
Parent report 15:52 CST: Flow Roxie Sheet A passed Nano Banana 3 project;
batch remaining sheets, reference, slice, gate, FLA, land.
State: Sheet A passed in Flow project, result file not yet on machine,
download + Roxie B/Sable A/Sable B are browser route. Slice/gate pipeline
ready+tested in production/universal-rig-8dir/roxie-sable-flow-dec21/.
Roxie/Sable default still 1/40 each on disk, NOT APPROVED pending verdict.
"""
for attempt in range(5):
    head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    t=list(tree)
    for path,marker,text in [
      ("AGENT_COMMS.md","roxie-sable-flow-dec21",
       "\n- Flow Roxie Sheet A PASSED Nano Banana 3 project Dec21 15:52 CST (parent report); result download + Roxie B/Sable A/Sable B browser batch owed, slice/gate/FLA pipeline ready+tested production/universal-rig-8dir/roxie-sable-flow-dec21/. Default still 1/40 each on disk, NOT APPROVED pending verdict.\n"),
      ("WHERE-IS-EVERYTHING.md","roxie-sable-flow-dec21",
       "\n- Roxie/Sable Flow default40 batch+slice/gate: `production/universal-rig-8dir/roxie-sable-flow-dec21/README.md`\n")]:
        cur=fetch(path,head)
        if marker not in cur:
            t.append({"path":path,"mode":"100644","type":"blob","sha":blob(cur+text)})
    t.append({"path":"docs/verbatim-log/cape-jones-flow-roxie-sheetA-dec21-1552.md","mode":"100644","type":"blob","sha":blob(verbatim)})
    new_tree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
      json.dumps({"base_tree":base_tree,"tree":t}))["sha"]
    commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
      json.dumps({"message":"Flow Roxie Sheet A passed Nano Banana 3 Dec21 15:52, remaining batch plan + slice/gate pipeline, NOT APPROVED pending verdict","tree":new_tree,"parents":[head]}))["sha"]
    r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
      input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
    if not r.returncode:
        print("LANDED",commit); break
    print("ref retry",r.stderr[:200]); time.sleep(3)
else:
    raise SystemExit("ref update failed")
got=fetch(f"{BASE}/GOOGLE-FLOW-ROUTE-DEC21.md",commit)
print("READBACK bytes",len(got.encode()),"match",got==open(files[0]).read())
print("sha256",hashlib.sha256(open(files[0],'rb').read()).hexdigest())
