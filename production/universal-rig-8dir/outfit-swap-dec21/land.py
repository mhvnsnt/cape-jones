#!/usr/bin/env python3
import base64, hashlib, json, pathlib, subprocess, urllib.request
HERE = pathlib.Path(__file__).parent; REPO = "mhvnsnt/cape-jones"
TOKEN = subprocess.check_output(["gh", "auth", "token"]).decode().strip()
def api(m, p, b=None):
    r = urllib.request.Request(f"https://api.github.com/repos/{REPO}/{p}", method=m,
        data=json.dumps(b).encode() if b else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(r) as x: return json.load(x)
def blob(d): return api("POST", "git/blobs",
    {"content": base64.b64encode(d).decode(), "encoding": "base64"})["sha"]
DST = "production/universal-rig-8dir/outfit-swap-dec21"
files = {}
for p in sorted(HERE.rglob("*")):
    if not p.is_file(): continue
    rel = p.relative_to(HERE).as_posix()
    if "/pieces/" in rel: continue  # duplicate copies of held source packs; manifest references paths
    if rel.startswith("__pycache__"): continue
    files[f"{DST}/{rel}"] = p.read_bytes()
files[f"{DST}/SHA256.txt"] = "".join(
    f"{hashlib.sha256(d).hexdigest()}  {p}  {len(d)} bytes\n"
    for p, d in sorted(files.items())).encode()
PING = """
## OUTFIT SWAP + APPROVAL QUEUE + DIAGONAL 160 (Dec 21 23:04-23:09 CST owner orders)
Pack `production/universal-rig-8dir/outfit-swap-dec21/`: 8-character inventory
(AfroBeatz done APPROVED rig v7 40/40 default; Jerome chart APPROVED Dec21
23:06 CST chart only, sheet/rig/voice v3 pending, grill only in close-up;
only Roxie/Sable default 39/40 owed each, cast default 242/320), outfit-swap
research (same master rig, outfit part banks per touched slot, sourced/
inferred labeled), Roxie/Sable/Velvet other-outfit sheets+manifest+gate
(defects labeled, catsuit swap-only), 34-item approval queue top versions
only, diagonal 80 + 160 specs (32 yaw x5 pitch=160/char, 1280 slots, 960
owed, smoother turn steps not FPS). NOT APPROVED pending owner verdict
except Jerome chart.
"""
files["docs/verbatim-log/cape-jones-outfit-swap-dec21-2304.md"] = (
    "# Verbatim log Dec21 23:04-23:09 CST\n"
    "Owner 23:04: AfroBeatz done like Cape/BROTHERMAN? Jerome? who needs sheets? "
    "Roxie/Sable other outfits sheets FLA cutouts clean alphas; research how "
    "Gumball/Foster rig changes clothes same rig or different rigs, no guessing.\n"
    "Owner 23:05: show Jerome 40, grill visibility, all waiting approval.\n"
    "Owner 23:06: Jerome chart 'Yeah I approve that'; diagonal directions all "
    "around 360 all characters 20/40 more.\n"
    "Owner 23:09: double again in-between to 160/character, more FPS/realistic, "
    "full rigs turn/move arms full 360 2D in 3D space.\n"
    "Landed production/universal-rig-8dir/outfit-swap-dec21/.\n").encode()
for name in ["AGENT_COMMS.md", "WHERE-IS-EVERYTHING.md", "AGENT-PING.md"]:
    try:
        cur = api("GET", f"contents/{name}?ref=main")
        text = base64.b64decode(cur["content"]).decode()
    except Exception:
        text = f"# {name}\n"
    if "OUTFIT SWAP + APPROVAL QUEUE + DIAGONAL 160" not in text:
        files[name] = (text.rstrip() + "\n" + PING).encode()
print("files", len(files), "bytes", sum(len(d) for d in files.values()))
for attempt in range(3):
    head = api("GET", "git/ref/heads/main")["object"]["sha"]
    base = api("GET", f"git/commits/{head}")["tree"]["sha"]
    tree = [{"path": p, "mode": "100644", "type": "blob", "sha": blob(d)}
            for p, d in files.items()]
    nt = api("POST", "git/trees", {"base_tree": base, "tree": tree})["sha"]
    commit = api("POST", "git/commits",
        {"message": "Outfit swap mechanics, character 40 inventory, approval queue, Jerome grill, diagonal 160 spec",
         "tree": nt, "parents": [head]})["sha"]
    try:
        api("PATCH", "git/refs/heads/main", {"sha": commit, "force": False})
        print("landed", commit); break
    except Exception as e:
        print("retry", attempt, type(e).__name__)
else:
    raise SystemExit("landing failed")
for p in [f"{DST}/README.md", f"{DST}/approval/APPROVAL-QUEUE-DEC21.md",
          f"{DST}/outfits/proof/outfit-swap-proof.jpg",
          f"{DST}/diagonal160/diagonal160-slots.json"]:
    g = api("GET", f"contents/{p}?ref=main")
    print("readback", p, g["size"], g["sha"][:12])
print("main head", api("GET", "git/ref/heads/main")["object"]["sha"])
