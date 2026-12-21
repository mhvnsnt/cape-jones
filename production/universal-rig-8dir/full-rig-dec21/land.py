#!/usr/bin/env python3
import base64, hashlib, json, pathlib, subprocess, urllib.request
HERE=pathlib.Path(__file__).parent; REPO="mhvnsnt/cape-jones"
TOKEN=subprocess.check_output(["gh","auth","token"],text=True).strip()
def api(m,p,b=None):
    r=urllib.request.Request(f"https://api.github.com/repos/{REPO}/{p}",method=m,
        data=json.dumps(b).encode() if b else None,
        headers={"Authorization":f"Bearer {TOKEN}","Accept":"application/vnd.github+json","Content-Type":"application/json"})
    with urllib.request.urlopen(r) as x: return json.load(x)
def blob(d): return api("POST","git/blobs",{"content":base64.b64encode(d).decode(),"encoding":"base64"})["sha"]
DST="production/universal-rig-8dir/full-rig-dec21"
files={}
for name in ["README.md","research-videos-tools.md","giga-reverse-engineering.md","character-rig-inventory.md","character-rig-inventory.json","full-rig-manifest.json"]:
    files[f"{DST}/{name}"]=(HERE/name).read_bytes()
files[f"{DST}/proof/all-characters-dial-level-row.jpg"]=(HERE/"proof/all-characters-dial-level-row.jpg").read_bytes()
files[f"{DST}/land.py"]=pathlib.Path(__file__).read_bytes()
files[f"{DST}/SHA256.txt"]="".join(f"{hashlib.sha256(d).hexdigest()}  {p}  {len(d)} bytes\n" for p,d in sorted(files.items())).encode()
PING="""
## FULL RIG ALL CHARACTERS + GIGA REVERSE ENGINEERING (Dec 21 15:06 CST owner order)
Pack `production/universal-rig-8dir/full-rig-dec21/`: research-videos-tools.md
(native Animate Graphic Symbol pose banks + Frame Picker, flop opposite side,
no auto-360 dial, turning = drawing substitution; Harmony/Tahoma/GP rebuild
equivalents, FFDec SWF only; sourced/inferred labeled), giga-reverse-engineering.md
(measured internals, study-only), character inventory, full-rig-manifest
(8 characters 320/320 cells 5,108 labeled pieces), dial proof sheet all
characters level row eye-checked. Defects named: Roxie/Sable default 39/40 owed,
per-piece offset registry owed, clean-FLA pack landing rate windows.
NOT APPROVED pending owner verdict.
"""
files["docs/verbatim-log/cape-jones-full-rig-dec21-1506.md"]=("# Verbatim log Dec21 15:06 CST\nOwner: why stop working/silent; full rig all characters; research videos Foster's/Gumball rigs pulled up turning rotating activating, figure tool pull in, open actual Giga rigs closer reverse engineer, make ours industry standard, no shortcuts lazy.\nLanded production/universal-rig-8dir/full-rig-dec21/.\n").encode()
for name in ["AGENT_COMMS.md","WHERE-IS-EVERYTHING.md","AGENT-PING.md"]:
    try:
        cur=api("GET",f"contents/{name}?ref=main"); text=base64.b64decode(cur["content"]).decode()
    except Exception: text=f"# {name}\n"
    if "FULL RIG ALL CHARACTERS + GIGA" not in text: files[name]=(text.rstrip()+"\n"+PING).encode()
for attempt in range(3):
    head=api("GET","git/ref/heads/main")["object"]["sha"]
    base=api("GET",f"git/commits/{head}")["tree"]["sha"]
    tree=[{"path":p,"mode":"100644","type":"blob","sha":blob(d)} for p,d in files.items()]
    nt=api("POST","git/trees",{"base_tree":base,"tree":tree})["sha"]
    commit=api("POST","git/commits",{"message":"Full rig all characters: Animate pose-bank tool research, Giga reverse engineering, 320-cell dial proof, inventory","tree":nt,"parents":[head]})["sha"]
    try:
        api("PATCH","git/refs/heads/main",{"sha":commit,"force":False})
        print("landed",commit,"files",len(files)); break
    except Exception as e: print("retry",attempt,type(e).__name__)
else: raise SystemExit("landing failed")
for p in [f"{DST}/README.md",f"{DST}/full-rig-manifest.json",f"{DST}/proof/all-characters-dial-level-row.jpg"]:
    g=api("GET",f"contents/{p}?ref=main"); print("readback",p,g["size"],g["sha"][:12])
print("main head",api("GET","git/ref/heads/main")["object"]["sha"])
