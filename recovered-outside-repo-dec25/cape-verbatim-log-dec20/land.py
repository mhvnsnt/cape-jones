#!/usr/bin/env python3
"""Land verbatim-log files on cape-jones main via git-data API, batched,
non-force, retry on concurrent main move. Token via gh, never printed."""
import base64, json, subprocess, sys, urllib.error, urllib.request
from pathlib import Path

REPO = "mhvnsnt/cape-jones"
HERE = Path(__file__).parent
TOKEN = subprocess.check_output(["gh", "auth", "token"], text=True).strip()

def api(method, path, body=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/{path}", method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {TOKEN}",
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def raw(path):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/contents/{path}?ref=main",
        headers={"Authorization": f"Bearer {TOKEN}",
                 "Accept": "application/vnd.github.raw"})
    with urllib.request.urlopen(req) as r:
        return r.read().decode()

AGENTS_BLOCK = """
- VERBATIM LOG LAW (owner Dec 20 13:13 CST, every turn, permanent): document everything the owner says and everything the agent says verbatim into the repo, everything past and future, every turn. Same session: owner exact words + agent exact visible reply appended word-for-word to docs/verbatim-log/<chat-slug>.md via tools/verbatim_log.py append, checked with tools/verbatim_log.py check, landed on main batched with the turn's work. Summary/paraphrase is NOT verbatim. Only redaction: secret VALUES -> [REDACTED-SECRET], no passwords/credentials in repos ever. Backfill from chat record only, never reconstructed from memory. Full law: docs/verbatim-log/README.md.
"""
COMMS_BLOCK = """
## 2026-12-20 13:13 CST - PING ALL AGENTS: VERBATIM LOG LAW, every turn
Owner: document everything he says and everything agents say verbatim
into the repo, everything past and future, every turn. Log file per chat
in docs/verbatim-log/, append+check via tools/verbatim_log.py, land on
main same session batched with the turn's work. Summary is not verbatim.
Only secret values redacted. Full law docs/verbatim-log/README.md.
Backfill of "Cape Jones spawn games and repos" chat landed with this ping.
"""
WHERE_BLOCK = """
## Verbatim log (owner law Dec 20 13:13 CST, every turn)
- `docs/verbatim-log/README.md`: law + mechanism. `tools/verbatim_log.py`:
  append exact owner/agent turn + check gate (chars/sha256/secret scan).
- Backfill: `docs/verbatim-log/cape-jones-spawn-games-and-repos-part-*.md`
  (chat 2026-12-14..20, user+assistant visible text from chat record).
  New turns append to `docs/verbatim-log/cape-jones-spawn-games-and-repos.md`.
"""

def build_files():
    files = {}
    out = HERE / "out"
    for p in sorted(out.rglob("*")):
        if p.is_file():
            files[str(p.relative_to(out))] = p.read_bytes()
    for part in sorted((HERE / "parts").glob("part-*.md")):
        # part-1-seq0-450.md -> docs/verbatim-log/cape-jones-spawn-games-and-repos-part-1-seq0-450.md
        files[f"docs/verbatim-log/cape-jones-spawn-games-and-repos-{part.name}"] = part.read_bytes()
    for path, block in [("AGENTS.md", AGENTS_BLOCK),
                        ("AGENT_COMMS.md", COMMS_BLOCK),
                        ("WHERE-IS-EVERYTHING.md", WHERE_BLOCK)]:
        cur = raw(path)
        if "VERBATIM LOG LAW" not in cur and "Verbatim log (owner law" not in cur:
            cur = cur.rstrip("\n") + "\n" + block
        files[path] = cur.encode()
    return files

def main():
    files = build_files()
    print("files:", {k: len(v) for k, v in files.items()})
    for attempt in range(5):
        head = api("GET", "branches/main")["commit"]["sha"]
        tree_sha = api("GET", f"git/commits/{head}")["tree"]["sha"]
        entries = []
        for path, data in files.items():
            blob = api("POST", "git/blobs", {
                "content": base64.b64encode(data).decode(),
                "encoding": "base64"})
            entries.append({"path": path, "mode": "100644",
                            "type": "blob", "sha": blob["sha"]})
        tree = api("POST", "git/trees",
                   {"base_tree": tree_sha, "tree": entries})
        commit = api("POST", "git/commits", {
            "message": "Verbatim log law + mechanism + chat backfill "
                       "(owner Dec 20 13:13 CST, every turn)",
            "tree": tree["sha"], "parents": [head]})
        try:
            api("PATCH", "git/refs/heads/main",
                {"sha": commit["sha"], "force": False})
        except urllib.error.HTTPError as e:
            print(f"attempt {attempt} ref update {e.code}, retrying")
            files = build_files()
            continue
        print("LANDED", commit["sha"], "parent", head)
        return 0
    print("FAIL could not land after retries")
    return 1

if __name__ == "__main__":
    sys.exit(main())
