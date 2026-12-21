import subprocess, json, base64, os, time
os.chdir(os.path.expanduser("~/workspace/cape-generation-answer-dec21"))
REPO="mhvnsnt/cape-jones"; BASE="docs/generation-model-answer-dec21"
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
files=["GENERATION-MODEL-AND-ART-STYLE-ANSWER-DEC21.md","land.py"]
tree=[{"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())} for f in files]
def fetch(path,head):
    r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{path}?ref={head}"],capture_output=True,text=True)
    if r.returncode: return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()
verbatim="""# Verbatim Dec21 15:23 CST generation model / art style questions

Owner: generation was blocked again. What model and what generative thing
are you using to try and generate those things for them, which one have we
been using for the images that we have, and how would you explain the art
style? Not that you'll need to explain the art style unless you've been
explaining the art style every time we make new characters or new generated
images. Answer all those questions so I know what to do moving forward to
get these blocked generations unblocked on a service that will do the
generations.

Answer: built-in Muse image tool, model name/weights undisclosed, no same-
weights service exists; style+identity restated every call because the model
sees only prompt+references+size; ranked routes in
docs/generation-model-answer-dec21/. Roxie/Sable default still 1/40 each,
NOT APPROVED pending owner verdict/route choice.
"""
for attempt in range(5):
    head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    t=list(tree)
    for path,marker,text in [
      ("AGENT_COMMS.md","generation-model-answer-dec21",
       "\n- Generation model/art-style answer Dec21 15:23 CST: built-in Muse image tool, weights undisclosed, no same-weights service; style restated every call; ranked routes (ComfyUI FLUX klein on Kaggle / owner sheets / GP hand-author). Docs docs/generation-model-answer-dec21/ NOT APPROVED pending verdict.\n"),
      ("WHERE-IS-EVERYTHING.md","generation-model-answer-dec21",
       "\n- Generation model + art style answer: `docs/generation-model-answer-dec21/GENERATION-MODEL-AND-ART-STYLE-ANSWER-DEC21.md`\n")]:
        cur=fetch(path,head)
        if marker not in cur:
            t.append({"path":path,"mode":"100644","type":"blob","sha":blob(cur+text)})
    t.append({"path":"docs/verbatim-log/cape-jones-generation-answer-dec21-1523.md","mode":"100644","type":"blob","sha":blob(verbatim)})
    new_tree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],
      json.dumps({"base_tree":base_tree,"tree":t}))["sha"]
    commit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],
      json.dumps({"message":"Generation model and art style answer Dec21 15:23, Roxie/Sable routes, NOT APPROVED pending verdict","tree":new_tree,"parents":[head]}))["sha"]
    r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],
      input=json.dumps({"sha":commit,"force":False}),capture_output=True,text=True)
    if not r.returncode:
        print("LANDED",commit); break
    print("ref retry",r.stderr[:200]); time.sleep(3)
else:
    raise SystemExit("ref update failed")
# read-back verify
got=fetch(f"{BASE}/GENERATION-MODEL-AND-ART-STYLE-ANSWER-DEC21.md",commit)
print("READBACK bytes",len(got.encode()),"match",got==open(files[0]).read())
