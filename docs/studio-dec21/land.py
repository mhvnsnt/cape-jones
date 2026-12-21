#!/usr/bin/env python3
import base64,hashlib,json,pathlib,subprocess,urllib.request
HERE=pathlib.Path(__file__).parent; REPO="mhvnsnt/cape-jones"
TOKEN=subprocess.check_output(["gh","auth","token"],text=True).strip()
def api(m,p,b=None):
    r=urllib.request.Request(f"https://api.github.com/repos/{REPO}/{p}",method=m,data=json.dumps(b).encode() if b else None,headers={"Authorization":f"Bearer {TOKEN}","Accept":"application/vnd.github+json","Content-Type":"application/json"})
    with urllib.request.urlopen(r) as x: return json.load(x)
def blob(d): return api("POST","git/blobs",{"content":base64.b64encode(d).decode(),"encoding":"base64"})["sha"]
files={}
def add(src,dst): files[dst]=pathlib.Path(src).read_bytes()
add(HERE/"STUDIO-LIST-AND-BUILD-DEC21.md","docs/studio-dec21/STUDIO-LIST-AND-BUILD-DEC21.md")
g=pathlib.Path.home()/"workspace/cape-studio-giga-actual-dec21/findings"
for n in ["GIGA-ACTUAL-RIG-BG-INTERNALS-DEC21.md","structural.json","foster-ole.json","foster-taxonomy.json"]:
    add(g/n,f"docs/studio-dec21/{n}")
add(pathlib.Path.home()/"workspace/cape-studio-internet-dec21/RESEARCH-ADDITIONS.md","docs/studio-dec21/RESEARCH-ADDITIONS.md")
for p in sorted((HERE/"studio").rglob("*")):
    if p.is_file(): add(p,"studio/"+str(p.relative_to(HERE/"studio")))
files["docs/studio-dec21/land.py"]=pathlib.Path(__file__).read_bytes()
files["docs/studio-dec21/SHA256.txt"]="".join(f"{hashlib.sha256(d).hexdigest()}  {p}  {len(d)} bytes\n" for p,d in sorted(files.items())).encode()
PING="""
## STUDIO SYSTEM + ACTUAL GIGA INTERNALS (Dec 21 13:43 CST owner order)
Actual rigs/backgrounds parsed: Gumball stock puppet + 2 scene FLAs + Foster's
OLE rig, measured numbers in `docs/studio-dec21/GIGA-ACTUAL-RIG-BG-INTERNALS-DEC21.md`
(almost no tweens, 100% graphic pose banks, 15-layer sandwich puppet, joint-origin
pivots, scene rack, single-plate BG, label-indexed banks). Internet gaps filled
`docs/studio-dec21/RESEARCH-ADDITIONS.md`. Combined list
`docs/studio-dec21/STUDIO-LIST-AND-BUILD-DEC21.md`.
Built `studio/` at repo root: library/ stock index 28 entries (17 APPROVED),
episodes/ep01-immortal-qombat/ layout pack v018 for official V18 both-3D cut,
tools/studio_naming_gate.py PASS studio / FAIL fixture, STUDIO-PIPELINE.md.
Study-only, references only, no media copied. NOT APPROVED pending owner verdict.
"""
files["docs/verbatim-log/cape-jones-studio-dec21-1343.md"]=("# Verbatim log Dec21 13:43 CST\nOwner: do all that stuff, look at Giga leak files, actual rigs, actual backgrounds, production/network files, exactly how rigs/backgrounds made, tell me study stuff, research other list items, add to list, start building our stuff like their production grade studio systems/mechanics.\nLanded docs/studio-dec21/ + studio/.\n").encode()
for name in ["AGENT_COMMS.md","WHERE-IS-EVERYTHING.md","AGENT-PING.md"]:
    try:
        cur=api("GET",f"contents/{name}?ref=main"); text=base64.b64decode(cur["content"]).decode()
    except Exception: text=f"# {name}\n"
    if "STUDIO SYSTEM + ACTUAL GIGA" not in text: files[name]=(text.rstrip()+"\n"+PING).encode()
for attempt in range(3):
    head=api("GET","git/ref/heads/main")["object"]["sha"]; base=api("GET",f"git/commits/{head}")["tree"]["sha"]
    tree=[{"path":p,"mode":"100644","type":"blob","sha":blob(d)} for p,d in files.items()]
    nt=api("POST","git/trees",{"base_tree":base,"tree":tree})["sha"]
    commit=api("POST","git/commits",{"message":"Studio system: actual Giga rig/BG internals study, research additions, library/episodes/naming gate built","tree":nt,"parents":[head]})["sha"]
    try:
        api("PATCH","git/refs/heads/main",{"sha":commit,"force":False}); print("landed",commit,"parent",head,"files",len(files)); break
    except Exception as e: print("retry",attempt,type(e).__name__)
else: raise SystemExit("landing failed")
for p in ["docs/studio-dec21/STUDIO-LIST-AND-BUILD-DEC21.md","studio/library/library-index.json","studio/STUDIO-PIPELINE.md","studio/tools/studio_naming_gate.py"]:
    g2=api("GET",f"contents/{p}?ref=main"); print("readback",p,g2["size"],g2["sha"][:12])
print("main head",api("GET","git/ref/heads/main")["object"]["sha"])
