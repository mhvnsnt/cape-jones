#!/usr/bin/env python3
"""Land EP01 V18 Blender timeline + builder to cape-jones main, one commit.

Owner Dec 21 10:51 CST: "Yes, land the EP01 timeline and builder into
cape-jones main".
"""
import base64, hashlib, json, pathlib, subprocess, urllib.request

HERE = pathlib.Path(__file__).parent
REPO = "mhvnsnt/cape-jones"
TOKEN = subprocess.check_output(["gh", "auth", "token"]).decode().strip()
BASE = "production/ep01-immortal-qombat/timeline-dec21"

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

PACK = ["EP01-V18-timeline.blend", "build_ep01_timeline.py",
        "README.md", "contact.jpg", "land.py"]
data = {name: (HERE / name).read_bytes() for name in PACK}
sha_lines = "".join(
    f"{hashlib.sha256(data[n]).hexdigest()}  {n}  {len(data[n])} bytes\n"
    for n in PACK)
blend_sha = hashlib.sha256(data["EP01-V18-timeline.blend"]).hexdigest()

README_ADD = f"""
## Landed Dec 21 2026 (owner yes 10:51 CST)

Repo home: `{BASE}/` on cape-jones main.
`EP01-V18-timeline.blend` sha256 `{blend_sha}`.
Hashes for every file: `SHA256.txt` in this folder.
Re-land / verify: `land.py` in this folder.

Media is referenced, not packed. Repo sources to relink from:
- Picture: `production/ep01-immortal-qombat/landing-v18/`
  (chunked parts, reassemble per its SHA256.txt)
- Echo vocal: `production/ep01-immortal-qombat/owner-vocal-echo-dec21/`
  single-file mp3, vocal t=0 at title-card fade 27.0s, dry to
  episode 2:02, echo to end.
`build_ep01_timeline.py` paths point at the local workspace copies;
edit PICTURE/ECHO/OUT at the top before rebuilding elsewhere.

NOT APPROVED pending owner verdict. This is the edit timeline for
the both-3D Episode 1 cut, not the 3D arena scene .blend (still owed,
with the v18/v19/v20 builders).
"""

PING = f"""
## EP01 TIMELINE + BUILDER LANDED (Dec 21 10:51 CST owner yes)
Openable Blender Video Sequencer timeline for Episode 1 is in the repo:
`{BASE}/`
- `EP01-V18-timeline.blend` (24fps, 1280x720, sha256 {blend_sha[:12]}...)
  Picture split at measured cuts 0 / 17.04 / 19.04 / 81.04 / 130.04 /
  134.88s: cold open house, mask close-up, purple room, BOTH-3D temple
  fight with health bars, IMMORTAL QOMBAT title. Echo vocal strip at
  27.0s (dry to 2:02, echo to end), V18 baked audio muted reference so
  nothing stacks. Markers: vocal in, fight in, echo in, title card.
- `build_ep01_timeline.py` rebuilds it; `contact.jpg` eye-check frames;
  `SHA256.txt` hashes; `land.py` re-lands/verifies.
- The 2D-rig Cape vs Pantera cut is NOT in here and is NOT Episode 1
  (owner correction Dec 21 09:49 CST). Before/both-3D cut is the episode.
- Media referenced not packed; relink from landing-v18/ and
  owner-vocal-echo-dec21/ (see README in the pack).
- Still owed: v18/v19/v20 builder scripts and the saved .blend of the
  3D arena fight scene itself. This timeline is the edit, not the scene.
NOT APPROVED pending owner verdict.
"""

VERBATIM = """# Verbatim log — EP01 timeline landing (Dec 21, 2026)

Owner Dec 21 09:49:56 CST (Cape Jones spawn games and repos chat):
"Alright so you gotta find and work on what's like what do you be
working on these episodes in FM FFF or FFM peg or something right.
Like are you doing this in Blender pretty much where do you access
the timeline for each of the cuts for the episode. Because the
before cut as you can see that was 3D and that's when you're
supposed to be working on and the after cut um is a all 2D cut.
which was not made for the episode that was just I don't know why
that was being made. I think that was just being made as a um thing
I know that kind of made it confusing but that 2D cut with Pantera
put in um against 2D rig Cape Jones is not part of episode one.
The before cut where they're both 3D in the 3D arena with the
health bars and stuff that's the episode we're working on not the
other thing."

Owner Dec 21 10:51:00 CST, answering the land-or-keep-local choice:
"Yes, land the EP01 timeline and builder into cape-jones main"

Landed findable in
production/ep01-immortal-qombat/timeline-dec21/ with agent pings.
"""

files = {f"{BASE}/{name}": data[name] for name in PACK}
files[f"{BASE}/README.md"] = (
    data["README.md"].decode().rstrip() + "\n" + README_ADD).encode()
files[f"{BASE}/SHA256.txt"] = sha_lines.encode()
files["docs/verbatim-log/cape-jones-ep01-timeline-dec21-1051.md"] = \
    VERBATIM.encode()

for name in ["AGENT_COMMS.md", "WHERE-IS-EVERYTHING.md", "AGENT-PING.md"]:
    try:
        cur = api("GET", f"contents/{name}?ref=main")
        text = base64.b64decode(cur["content"]).decode()
    except Exception:
        text = f"# {name}\n"
    if "timeline-dec21" not in text:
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
        "message": "EP01 timeline + builder landed: Blender VSE V18 both-3D cut, echo vocal at 27s, agent ping",
        "tree": new_tree, "parents": [head]})["sha"]
    try:
        api("PATCH", "git/refs/heads/main", {"sha": commit, "force": False})
        print("landed", commit, "parent", head)
        break
    except Exception as e:
        print("retry", attempt, e)
else:
    raise SystemExit("landing failed after retries")

# read-back verify on origin/main
for p in [f"{BASE}/EP01-V18-timeline.blend",
          f"{BASE}/build_ep01_timeline.py",
          f"{BASE}/README.md", f"{BASE}/SHA256.txt",
          f"{BASE}/contact.jpg"]:
    got = api("GET", f"contents/{p}?ref=main")
    print("readback", p, got["size"], got["sha"][:12])
print("main head now", api("GET", "git/ref/heads/main")["object"]["sha"])
