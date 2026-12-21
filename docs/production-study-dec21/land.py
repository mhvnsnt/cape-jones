#!/usr/bin/env python3
import base64,hashlib,json,pathlib,subprocess,urllib.request
HERE=pathlib.Path(__file__).parent; REPO="mhvnsnt/cape-jones"
TOKEN=subprocess.check_output(["gh","auth","token"],text=True).strip()
def api(m,p,b=None):
    r=urllib.request.Request(f"https://api.github.com/repos/{REPO}/{p}",method=m,data=json.dumps(b).encode() if b else None,headers={"Authorization":f"Bearer {TOKEN}","Accept":"application/vnd.github+json","Content-Type":"application/json"})
    with urllib.request.urlopen(r) as x: return json.load(x)
def blob(d): return api("POST","git/blobs",{"content":base64.b64encode(d).decode(),"encoding":"base64"})["sha"]
files={}
for src,dst in [(HERE/"report/PRODUCTION-STUDY-GUMBALL-FOSTERS-SMILING-FRIENDS.md","docs/production-study-dec21/PRODUCTION-STUDY-GUMBALL-FOSTERS-SMILING-FRIENDS.md"),
(HERE/"report/production-study-proof.jpg","docs/production-study-dec21/production-study-proof.jpg"),
(HERE/"giga/s2-listing.txt","docs/production-study-dec21/gumball-s2-rigs-listing.txt")]:
    files[dst]=src.read_bytes()
files["docs/production-study-dec21/land.py"]=pathlib.Path(__file__).read_bytes()
files["docs/production-study-dec21/SHA256.txt"]="".join(f"{hashlib.sha256(d).hexdigest()}  {p}  {len(d)} bytes\n" for p,d in sorted(files.items())).encode()
PING="""
## PRODUCTION STUDY GUMBALL/FOSTER'S/SMILING FRIENDS (Dec 21 13:27 CST owner order)
Full list landed `docs/production-study-dec21/PRODUCTION-STUDY-GUMBALL-FOSTERS-SMILING-FRIENDS.md`.
All three: Flash/Animate symbol core, not Harmony. Rig=library (drawn views,
joint parts, comps, numbered hand/mouth/pose libraries), stock vs scene hard
split, naming carries episode/scene/stage/version, voice/timing lock before
boards/animation, layout pack = contract, backgrounds = department + plate/
card library sourced at breakdown, final color before animation, AE comp gate
(exposure halfway, ambient tint, hard rim, ambient shadows), reuse indexed.
Missing parts filled: Gumball S2 rigs zip 132 files listing + puppet/scene FLA
internal structure studied (names/structure only, study-only, local swept);
gap-fill manifest variant discipline. Still unstudied: 43.52GB full pull,
Foster's other releases/FLA geometry, Smiling Friends no material held
(internet only). NOT APPROVED pending owner verdict.
"""
files["docs/verbatim-log/cape-jones-production-study-dec21-1327.md"]=("# Verbatim log Dec21 13:27 CST\nOwner: did you finish research into production files/code, how they organize/store rigs/storyboards/backgrounds, Gumball/Foster's/Smiling Friends, Giga repos and internet, bring back the list. Follow-up: study last night repo documented missing parts now.\nReport landed docs/production-study-dec21/.\n").encode()
for name in ["AGENT_COMMS.md","WHERE-IS-EVERYTHING.md","AGENT-PING.md"]:
    try:
        cur=api("GET",f"contents/{name}?ref=main"); text=base64.b64decode(cur["content"]).decode()
    except Exception: text=f"# {name}\n"
    if "PRODUCTION STUDY GUMBALL" not in text: files[name]=(text.rstrip()+"\n"+PING).encode()
for attempt in range(3):
    head=api("GET","git/ref/heads/main")["object"]["sha"]; base=api("GET",f"git/commits/{head}")["tree"]["sha"]
    tree=[{"path":p,"mode":"100644","type":"blob","sha":blob(d)} for p,d in files.items()]
    nt=api("POST","git/trees",{"base_tree":base,"tree":tree})["sha"]
    commit=api("POST","git/commits",{"message":"Production study: Gumball/Foster's/Smiling Friends organization, rigs/boards/backgrounds, Giga missing parts filled","tree":nt,"parents":[head]})["sha"]
    try:
        api("PATCH","git/refs/heads/main",{"sha":commit,"force":False}); print("landed",commit,"parent",head,"files",len(files)); break
    except Exception as e: print("retry",attempt,type(e).__name__)
else: raise SystemExit("landing failed")
for p in ["docs/production-study-dec21/PRODUCTION-STUDY-GUMBALL-FOSTERS-SMILING-FRIENDS.md","docs/production-study-dec21/production-study-proof.jpg","docs/production-study-dec21/SHA256.txt"]:
    g=api("GET",f"contents/{p}?ref=main"); print("readback",p,g["size"],g["sha"][:12])
print("main head",api("GET","git/ref/heads/main")["object"]["sha"])
