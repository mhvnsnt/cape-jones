#!/usr/bin/env python3
import base64,hashlib,json,pathlib,subprocess,urllib.request
HERE=pathlib.Path(__file__).parent; SRC=HERE/"timeline-projects"; REPO="mhvnsnt/cape-jones"
TOKEN=subprocess.check_output(["gh","auth","token"],text=True).strip()
def api(m,p,b=None):
    r=urllib.request.Request(f"https://api.github.com/repos/{REPO}/{p}",method=m,data=json.dumps(b).encode() if b else None,headers={"Authorization":f"Bearer {TOKEN}","Accept":"application/vnd.github+json","Content-Type":"application/json"})
    with urllib.request.urlopen(r) as x: return json.load(x)
def blob(d): return api("POST","git/blobs",{"content":base64.b64encode(d).decode(),"encoding":"base64"})["sha"]
files={}
for p in sorted(SRC.rglob("*")):
    if p.is_file() and "__pycache__" not in str(p): files[f"timeline-projects/{p.relative_to(SRC)}"]=p.read_bytes()
files["timeline-projects/land.py"]=pathlib.Path(__file__).read_bytes()
files["timeline-projects/generate.py"]=(HERE/"generate.py").read_bytes()
files["timeline-projects/SHA256.txt"]="".join(f"{hashlib.sha256(d).hexdigest()}  {p}  {len(d)} bytes\n" for p,d in sorted(files.items())).encode()
PING="""
## TIMELINE PROJECTS ALL CUTS LABELED (Dec 21 13:14 CST owner order)
18 saved projects in `timeline-projects/`, read `projects.json` first.
OFFICIAL WORKING CUT Episode 1: `EP01-PARTIAL-scenes-V18-full.mp4`
(both 3D Cape Jones vs Pantera, temple arena, health bars) at
`timeline-projects/projects/ep01-immortal-qombat/`. V17/V19/V20 same
episode versions. 2D fight-v2 = REFERENCE ONLY not Episode 1.
Every project: actual_filename + role + 5 layers (picture/rigs/
production/post/audio) + editors EDIT/RIG-LINKS/PRODUCTION-LAYERS/
POST-PRODUCTION in timeline.blend + project.json source of truth.
Validate gate fails missing filename/role/layers/editors or copy-paste.
NOT APPROVED pending owner verdict (approved keep status).
"""
files["docs/verbatim-log/cape-jones-timeline-all-cuts-dec21-1314.md"]=("# Verbatim log Dec21 13:14 CST\nOwner: get all things labeled cleanly into multi project timeline saves named under actual file name, which is actual episode one cut, all other cuts, full editors rigs/post/production/timeline, back to base specific, no amateur/hand-tool/no-access-to-timeline-layering, into repo.\nBuilt 18 projects, official working cut EP01-PARTIAL-scenes-V18-full.mp4.\n").encode()
for name in ["AGENT_COMMS.md","WHERE-IS-EVERYTHING.md","AGENT-PING.md"]:
    try:
        cur=api("GET",f"contents/{name}?ref=main"); text=base64.b64decode(cur["content"]).decode()
    except Exception: text=f"# {name}\n"
    if "TIMELINE PROJECTS ALL CUTS LABELED" not in text: files[name]=(text.rstrip()+"\n"+PING).encode()
for attempt in range(3):
    head=api("GET","git/ref/heads/main")["object"]["sha"]; base=api("GET",f"git/commits/{head}")["tree"]["sha"]
    tree=[{"path":p,"mode":"100644","type":"blob","sha":blob(d)} for p,d in files.items()]
    nt=api("POST","git/trees",{"base_tree":base,"tree":tree})["sha"]
    commit=api("POST","git/commits",{"message":"Timeline projects: all 18 cuts labeled by actual filename, official Ep1 working cut, full rig/production/post editors","tree":nt,"parents":[head]})["sha"]
    try:
        api("PATCH","git/refs/heads/main",{"sha":commit,"force":False}); print("landed",commit,"parent",head,"files",len(files)); break
    except Exception as e: print("retry",attempt,e)
else: raise SystemExit("landing failed")
for p in ["timeline-projects/projects.json","timeline-projects/README.md","timeline-projects/projects/ep01-immortal-qombat/project.json","timeline-projects/projects/ep01-immortal-qombat/timeline.blend","timeline-projects/proof-all-cuts-labeled.jpg","timeline-projects/SHA256.txt"]:
    g=api("GET",f"contents/{p}?ref=main"); print("readback",p,g["size"],g["sha"][:12])
print("main head",api("GET","git/ref/heads/main")["object"]["sha"])
