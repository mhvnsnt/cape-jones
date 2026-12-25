#!/usr/bin/env python3
"""Land timeline-projects/ (multi-project timeline editor) to cape-jones main."""
import base64, hashlib, json, pathlib, subprocess, urllib.request

HERE = pathlib.Path(__file__).parent
SRC = HERE / "timeline-projects"
REPO = "mhvnsnt/cape-jones"
TOKEN = subprocess.check_output(["gh", "auth", "token"]).decode().strip()

def api(method, path, body=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/{path}", method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Authorization": f"Bearer {TOKEN}",
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def blob(data):
    return api("POST", "git/blobs",
               {"content": base64.b64encode(data).decode(),
                "encoding": "base64"})["sha"]

files = {}
for p in sorted(SRC.rglob("*")):
    if p.is_file():
        files[f"timeline-projects/{p.relative_to(SRC)}"] = p.read_bytes()
files["timeline-projects/land.py"] = pathlib.Path(__file__).read_bytes()
sha_lines = "".join(
    f"{hashlib.sha256(d).hexdigest()}  {p}  {len(d)} bytes\n"
    for p, d in sorted(files.items()))
files["timeline-projects/SHA256.txt"] = sha_lines.encode()

PING = """
## TIMELINE PROJECTS LANDED (Dec 21 11:11 CST owner order)
Multiple saved timeline projects, CapCut/FL style, now live at repo root:
`timeline-projects/` — read `timeline-projects/projects.json` first.
- 4 saved projects: `ep01-immortal-qombat` (both-3D episode, working),
  `ep01-v19-working` (save-as copy, draft), `cold-open-pensive-window`
  (approved base), `brotherman-introduces-afrobeatz` (approved).
- Each project: `project.json` (source of truth: name/strips/markers/
  rig references) + `timeline.blend` (EDIT scene VSE timeline +
  RIG-LINKS scene) + README.
- `tools/timeline_projects.py`: list / info / new / save-as / validate /
  build. Validate gate fails channel overlaps and any strip/rig without
  a repo_path reference — media and rigs are referenced, never
  copy-pasted or hand-tooled into a project.
- Any agent: pick the named project, edit project.json, validate, build,
  land. Do not mix projects; save-as for a new version.
NOT APPROVED pending owner verdict (approved projects keep their status).
"""

VERBATIM = """# Verbatim log — timeline projects (Dec 21, 2026)

Owner Dec 21 11:11:20 CST (Cape Jones spawn games and repos chat):
"Alright now what you gotta do is you gotta put it in the repo and
make it so there can be multiple projects saved in the timeline um
kind of like how you save projects on like CapCut or FL Studio and
then you open them and then you can edit them and then you can name
them and save them and then you know have them there in the repo in
the timeline editor. so that any agent can go and work on any of the
saved projects so y'all aren't getting them all mixed up anymore and
so y'all can all edit the full timeline edit the full rigs edit
everything without having to um be doing like um hand tooling and
goddamn uh copy paste over shit."

Built: timeline-projects/ at cape-jones root, 4 saved projects,
registry + CLI (list/new/save-as/validate/build), rigs/media by
repo-path reference only.
"""
files["docs/verbatim-log/cape-jones-timeline-projects-dec21-1111.md"] = VERBATIM.encode()

for name in ["AGENT_COMMS.md", "WHERE-IS-EVERYTHING.md", "AGENT-PING.md"]:
    try:
        cur = api("GET", f"contents/{name}?ref=main")
        text = base64.b64decode(cur["content"]).decode()
    except Exception:
        text = f"# {name}\n"
    if "TIMELINE PROJECTS LANDED" not in text:
        files[name] = (text.rstrip() + "\n" + PING).encode()

for attempt in range(3):
    head = api("GET", "git/ref/heads/main")["object"]["sha"]
    base_tree = api("GET", f"git/commits/{head}")["tree"]["sha"]
    tree = [{"path": p, "mode": "100644", "type": "blob", "sha": blob(d)}
            for p, d in files.items()]
    new_tree = api("POST", "git/trees",
                   {"base_tree": base_tree, "tree": tree})["sha"]
    commit = api("POST", "git/commits", {
        "message": "Timeline projects: multi-project CapCut/FL-style saved timelines, registry+CLI+validate gate, 4 projects, rigs by reference",
        "tree": new_tree, "parents": [head]})["sha"]
    try:
        api("PATCH", "git/refs/heads/main", {"sha": commit, "force": False})
        print("landed", commit, "parent", head)
        break
    except Exception as e:
        print("retry", attempt, e)
else:
    raise SystemExit("landing failed")

for p in ["timeline-projects/projects.json", "timeline-projects/README.md",
          "timeline-projects/tools/timeline_projects.py",
          "timeline-projects/projects/ep01-immortal-qombat/timeline.blend",
          "timeline-projects/projects/ep01-v19-working/project.json",
          "timeline-projects/SHA256.txt"]:
    got = api("GET", f"contents/{p}?ref=main")
    print("readback", p, got["size"], got["sha"][:12])
print("main head now", api("GET", "git/ref/heads/main")["object"]["sha"])
