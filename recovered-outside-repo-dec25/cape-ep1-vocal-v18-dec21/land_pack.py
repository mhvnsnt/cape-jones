#!/usr/bin/env python3
"""Land EP01 vocal V18 pack + agent pings to cape-jones main, one commit."""
import base64, json, pathlib, subprocess, urllib.request

HERE = pathlib.Path(__file__).parent
REPO = "mhvnsnt/cape-jones"
TOKEN = subprocess.check_output(["gh", "auth", "token"], text=True).strip()

def api(method, path, body=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/{path}",
        method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {TOKEN}",
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def blob(data: bytes):
    return api("POST", "git/blobs",
               {"content": base64.b64encode(data).decode(),
                "encoding": "base64"})["sha"]

PING = """
## EP01 VOCAL + V18 — SAME PAGE PING (Dec 21 02:09 CST)
Owner vocal DID land: Dec 20 master + raw chunked in
`production/ep01-immortal-qombat/owner-vocal-dec20/` (a3200608eef7).
Default Cape Jones voice master (Space Ghost/Batman chain, NOT
internal monologue, sha256 f5a01669...03cbb, 107.84s) + attach
script + cue README now in
`production/ep01-immortal-qombat/owner-vocal-v18-dec21/`.
Cue: title card fade 27.0s = vocal t=0, no trim/re-time, duck 0.35.
V17 landed `landing-v17/` (125s, no VO, beats removed).
V18 landed `landing-v18/` (134.88s, VO attached at 27s using
Dec 20 master sha 25cee50e, sha256 file 1727162d...e3d3 verified
read-back + reassembled Dec 21). For V19/V20 swap in the default
voice master from owner-vocal-v18-dec21. Wrong 69s assembly proof
superseded. NOT APPROVED pending owner verdict.
"""

files = {
    "production/ep01-immortal-qombat/owner-vocal-v18-dec21/README-VOCAL-IS-HERE-V17-V18.md":
        (HERE / "README-VOCAL-IS-HERE-V17-V18.md").read_bytes(),
    "production/ep01-immortal-qombat/owner-vocal-v18-dec21/attach_vocal.py":
        (HERE / "attach_vocal.py").read_bytes(),
    "production/ep01-immortal-qombat/owner-vocal-v18-dec21/EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.mp3":
        (HERE / "EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.mp3").read_bytes(),
    "production/ep01-immortal-qombat/owner-vocal-v18-dec21/proof/v18-title-card-25-27-29-35s.jpg":
        (HERE / "proof/v18-title-card-25-27-29-35s.jpg").read_bytes(),
    "production/ep01-immortal-qombat/owner-vocal-v18-dec21/proof/watch-check.txt":
        (HERE / "proof/watch-check.txt").read_bytes(),
}
for name in ["AGENT_COMMS.md", "WHERE-IS-EVERYTHING.md", "AGENT-PING.md"]:
    try:
        cur = api("GET", f"contents/{name}?ref=main")
        text = base64.b64decode(cur["content"]).decode()
    except Exception:
        text = f"# {name}\n"
    if "owner-vocal-v18-dec21" not in text:
        files[name] = (text.rstrip() + "\n" + PING).encode()

for attempt in range(3):
    ref = api("GET", "git/ref/heads/main")
    head = ref["object"]["sha"]
    base_tree = api("GET", f"git/commits/{head}")["tree"]["sha"]
    tree = [{"path": p, "mode": "100644", "type": "blob", "sha": blob(d)}
            for p, d in files.items()]
    new_tree = api("POST", "git/trees",
                   {"base_tree": base_tree, "tree": tree})["sha"]
    commit = api("POST", "git/commits", {
        "message": "EP01 vocal V18 pack: default voice master + 27s attach + agent ping (V18 VO verified)",
        "tree": new_tree, "parents": [head]})["sha"]
    try:
        api("PATCH", "git/refs/heads/main",
            {"sha": commit, "force": False})
        print("landed", commit)
        break
    except Exception as e:
        print("retry", attempt, e)
else:
    raise SystemExit("landing failed after retries")
