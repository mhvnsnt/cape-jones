#!/usr/bin/env python3
import base64, hashlib, json, pathlib, subprocess, urllib.request
HERE = pathlib.Path(__file__).parent; REPO = "mhvnsnt/cape-jones"
TOKEN = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
def api(m, p, b=None):
    r = urllib.request.Request(f"https://api.github.com/repos/{REPO}/{p}", method=m,
        data=json.dumps(b).encode() if b else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"})
    with urllib.request.urlopen(r) as x: return json.load(x)
def blob(d): return api("POST", "git/blobs", {"content": base64.b64encode(d).decode(), "encoding": "base64"})["sha"]
files = {}
def add(src, dst): files[dst] = pathlib.Path(src).read_bytes()
add(HERE/"REPORT-SOURCE-RIGS-SETTINGS-DEC21.md", "docs/source-rig-room-dec21/REPORT-SOURCE-RIGS-SETTINGS-DEC21.md")
add(HERE/"SWEEP-INVENTORY-DEC21.md", "docs/source-rig-room-dec21/SWEEP-INVENTORY-DEC21.md")
add(HERE/"rig-360-manifest.json", "studio/rig-room/rig-360-manifest.json")
add(HERE/"build_blender_rig_room.py", "studio/rig-room/build_blender_rig_room.py")
add(HERE/"cape-rig-room-dec21.blend", "studio/rig-room/cape-rig-room-dec21.blend")
add(HERE/"proof/source-rig-room-proof.jpg", "studio/rig-room/proof/source-rig-room-proof.jpg")
files["docs/source-rig-room-dec21/land.py"] = pathlib.Path(__file__).read_bytes()
files["docs/source-rig-room-dec21/SHA256.txt"] = "".join(
    f"{hashlib.sha256(d).hexdigest()}  {p}  {len(d)} bytes\n" for p, d in sorted(files.items())).encode()
PING = """
## SOURCE RIGS + SETTINGS FROM PICTURES (Dec 21 13:56 CST owner order)
Report `docs/source-rig-room-dec21/REPORT-SOURCE-RIGS-SETTINGS-DEC21.md`: what opens
FLA/XFL/SWF/AI/PSD/AEP/BLEND/TNZ assembled (Animate+FFDec free, Blender GP,
Tahoma2D levels/Xsheet), 360 turn = drawing substitution dial, swap banks
eyes/mouth/hands/outfit/headcomp, room from pictures = plate stack + camera
projection + shadow catcher + comp lighting recipe. Built `studio/rig-room/`:
rig-360-manifest.json, build_blender_rig_room.py, cape-rig-room-dec21.blend
(RIG_360/SWAP_BANKS/ROOM_PLATES/LIGHTING, reopen-verified), proof sheet.
Sweep inventory `docs/source-rig-room-dec21/SWEEP-INVENTORY-DEC21.md`.
NOT APPROVED pending owner verdict.
"""
files["docs/verbatim-log/cape-jones-source-rig-room-dec21-1356.md"] = (
    "# Verbatim log Dec21 13:56-13:57 CST\nOwner: Blender/Grease Pencil/Tahoma2D ways to look at Foster's/Gumball/Smiling Friends rigs straight from source, parts put together, swappable eyes/mouths/hands, turn 360 2D in 3D space, settings files layering real room lighting from pictures, bring information, study, find rigs/settings, build ours like theirs. Then: push merge repo all work conversations computer nothing hostage home hidden.\nLanded docs/source-rig-room-dec21/ + studio/rig-room/.\n").encode()
for name in ["AGENT_COMMS.md", "WHERE-IS-EVERYTHING.md", "AGENT-PING.md"]:
    try:
        cur = api("GET", f"contents/{name}?ref=main"); text = base64.b64decode(cur["content"]).decode()
    except Exception: text = f"# {name}\n"
    if "SOURCE RIGS + SETTINGS FROM PICTURES" not in text: files[name] = (text.rstrip() + "\n" + PING).encode()
for attempt in range(3):
    head = api("GET", "git/ref/heads/main")["object"]["sha"]
    base = api("GET", f"git/commits/{head}")["tree"]["sha"]
    tree = [{"path": p, "mode": "100644", "type": "blob", "sha": blob(d)} for p, d in files.items()]
    nt = api("POST", "git/trees", {"base_tree": base, "tree": tree})["sha"]
    commit = api("POST", "git/commits", {"message": "Source rigs/settings study: FLA/GP/Tahoma doors, 360 dial, room-from-pictures, Blender rig-room built, sweep inventory", "tree": nt, "parents": [head]})["sha"]
    try:
        api("PATCH", "git/refs/heads/main", {"sha": commit, "force": False})
        print("landed", commit, "parent", head, "files", len(files)); break
    except Exception as e: print("retry", attempt, type(e).__name__)
else: raise SystemExit("landing failed")
for p in ["docs/source-rig-room-dec21/REPORT-SOURCE-RIGS-SETTINGS-DEC21.md", "studio/rig-room/rig-360-manifest.json", "studio/rig-room/cape-rig-room-dec21.blend"]:
    g = api("GET", f"contents/{p}?ref=main"); print("readback", p, g["size"], g["sha"][:12])
print("main head", api("GET", "git/ref/heads/main")["object"]["sha"])
