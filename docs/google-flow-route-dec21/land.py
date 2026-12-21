import subprocess, json, base64, os, time, hashlib
os.chdir(os.path.expanduser("~/workspace/cape-flow-route-dec21"))
REPO="mhvnsnt/cape-jones"; BASE="docs/google-flow-route-dec21"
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
files=["GOOGLE-FLOW-ROUTE-DEC21.md","flow-prompts.json","proof/flow-route-proof.jpg","land.py"]
tree=[{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())} for f in files]
def fetch(path,head):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
    if r.returncode: return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()
verbatim="""# Verbatim Dec21 15:46 CST Google Flow model question

Owner: I think it's using Google VO Flow and so that means we need to use
a Google VO Flow that doesn't have those restrictions because that's what
you use to make your avatar stuff and all that with. I'm pretty sure like
the most recent versions of Google VO or Flow or whatever their highest
image generation and video generation models are.

Answer: correction, sheets/avatar here are Muse Image (Meta), not Google.
Flow top image Nano Banana 3 (0 credits, daily cap), top video Omni Flash
1.2, baseline Veo 3.1 Lite, Nano Banana Pro Ultra-only retiring Dec 22
2026. No unrestricted Flow; Google filter is different and untested for
Roxie/Sable sheets. Route + prompts docs/google-flow-route-dec21/.
Roxie/Sable default still 1/40 each, NOT APPROVED pending verdict.
"""
for attempt in range(5):
    head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    t=list(tree)
    for path,marker,text in [
      ("AGENT_COMMS.md","google-flow-route-dec21",
       "\n- Google Flow route Dec21 15:46 CST: correction sheets/avatar are Muse Image (Meta) not Google; Flow top image Nano Banana 3 0 credits daily cap, top video Omni Flash 1.2, Veo 3.1 Lite baseline, Pro Ultra-only retires Dec22. No unrestricted Flow, Google filter untested for Roxie/Sable. Route+prompts docs/google-flow-route-dec21/ NOT APPROVED pending verdict, browser execution parent route.\n"),
      ("WHERE-IS-EVERYTHING.md","google-flow-route-dec21",
       "\n- Google Flow route Roxie/Sable: `docs/google-flow-route-dec21/GOOGLE-FLOW-ROUTE-DEC21.md` + `flow-prompts.json`\n")]:
        cur=fetch(path,head)
        if marker not in cur:
            t.append({"path":path,"mode":"100644","type":"blob","sha":blob(cur+text)})
    t.append({"path":"docs/verbatim-log/cape-jones-google-flow-route-dec21-1546.md","mode":"100644","type":"blob","sha":blob(verbatim)})
    new_tree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
      json.dumps({"base_tree":base_tree,"tree":t}))["sha"]
    commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
      json.dumps({"message":"Google Flow route Dec21 15:46, Muse Image correction, Nano Banana 3 Roxie/Sable prompts, NOT APPROVED pending verdict","tree":new_tree,"parents":[head]}))["sha"]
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
