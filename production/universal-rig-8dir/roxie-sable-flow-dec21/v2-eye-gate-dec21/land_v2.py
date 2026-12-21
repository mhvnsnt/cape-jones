import subprocess, json, base64, os, time, hashlib, glob
os.chdir(os.path.expanduser("~/workspace/cape-flow-roxie-sable-dec21"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/roxie-sable-flow-dec21/v2-eye-gate-dec21"
def gh(args, inp=None):
    for i in range(3):
        r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
        if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
        print("retry",i,r.stderr[:200],flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
def blob_bytes(b):
    return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],
      json.dumps({"content":base64.b64encode(b).decode(),"encoding":"base64"}))["sha"]
def blob(p): return blob_bytes(open(p,'rb').read())
files=(["REPORT-FLOW-V2-EYE-GATE-DEC21.md","gate-flow-v2.json","build_v2.py",
        "proof/flow-v2-eye-gate-fail-proof.jpg","land_v2.py"]
       +sorted(glob.glob("sheets-v2/*"))+sorted(glob.glob("cells-v2/*/*.png")))
print(len(files),"files",sum(os.path.getsize(f) for f in files),"bytes",flush=True)
tree=[{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(f)} for f in files]
def fetch(path,head):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
    if r.returncode: return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()
verbatim="""# Verbatim Dec21 16:47 CST Flow/Gemini v2 Roxie Sable
Owner 16:47 CST: Okay yeah there are two photo realistic and the outfits are
wrong they need to stick closer to the likeness I don't know what you did to
do the sheets earlier the correct ones for the other characters they got
approved. We need to do it that way but through this so it doesn't change
the outfits or doesn't block the generation..
Owner 16:47 CST: Also Google Gemini Neon might also do it. Or whatever it's
called the most recent model they're using with Google Gemini.
Parent task 17:04 CST: Flow Gemini v2 sheets eye gate slice land proof.
Result: 5 v2 sheets downloaded 16:40-16:53 CST sliced reference Roxie 40 /
Sable 25 cells, EYE GATE FAIL (Roxie eyes visible, halter+shorts; Sable
shorts+garter bob; angles/pitch not spec; panels/floor grid; 1344x756),
FLA blocked, reference only NOT APPROVED, default still 1/40 each.
Report: production/universal-rig-8dir/roxie-sable-flow-dec21/v2-eye-gate-dec21/REPORT-FLOW-V2-EYE-GATE-DEC21.md
"""
for attempt in range(5):
    head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    t=list(tree)
    for path,marker,text in [
      ("AGENT_COMMS.md","v2-eye-gate-dec21",
       "\n- Flow/Gemini v2 Roxie/Sable sheets Dec21 16:40-16:53 CST sliced reference 40+25, EYE GATE FAIL (Roxie eyes visible halter+shorts, Sable shorts+garter bob, angles/pitch not spec), FLA blocked, reference only NOT APPROVED, default still 1/40 each: `production/universal-rig-8dir/roxie-sable-flow-dec21/v2-eye-gate-dec21/REPORT-FLOW-V2-EYE-GATE-DEC21.md` Next browser: approved front+Velvet chart attached as references, 5-fig pitch rows, eye-check row 1 first.\n"),
      ("WHERE-IS-EVERYTHING.md","v2-eye-gate-dec21",
       "\n- Roxie/Sable Flow/Gemini v2 sheets sliced+eye gate FAIL+report: `production/universal-rig-8dir/roxie-sable-flow-dec21/v2-eye-gate-dec21/`\n")]:
        cur=fetch(path,head)
        if marker not in cur:
            t.append({"path":path,"mode":"100644","type":"blob","sha":blob_bytes((cur+text).encode())})
    t.append({"path":"docs/verbatim-log/cape-jones-flow-v2-dec21-1704.md","mode":"100644","type":"blob","sha":blob_bytes(verbatim.encode())})
    new_tree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
      json.dumps({"base_tree":base_tree,"tree":t}))["sha"]
    commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
      json.dumps({"message":"Flow/Gemini v2 Roxie/Sable sheets sliced reference 40+25, EYE GATE FAIL likeness outfit angles, FLA blocked, reference only NOT APPROVED Dec21","tree":new_tree,"parents":[head]}))["sha"]
    r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
      input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
    if not r.returncode:
        print("LANDED",commit); break
    print("ref retry",r.stderr[:200]); time.sleep(3)
else:
    raise SystemExit("ref update failed")
for f in ["REPORT-FLOW-V2-EYE-GATE-DEC21.md","gate-flow-v2.json"]:
    got=fetch(f"{BASE}/{f}",commit)
    print("READBACK",f,len(got.encode()),"match",got==open(f).read())
for char in ("roxie","sable"):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{BASE}/cells-v2/{char}?ref={commit}","--jq","length"],capture_output=True,text=True)
    print("READBACK",char,"cells",r.stdout.strip(),r.stderr[:200])
print("sha256 report",hashlib.sha256(open("REPORT-FLOW-V2-EYE-GATE-DEC21.md",'rb').read()).hexdigest())
