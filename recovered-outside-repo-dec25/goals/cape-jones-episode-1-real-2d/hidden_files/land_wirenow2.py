#!/usr/bin/env python3
"""Land xxxsl-wirenow2 pack to mhvnsnt/XXXSL-assets main in 3 prepared batches.
Git Data API, resumable via state json. No workflow files. Zero deletions."""
import urllib.request, urllib.error, json, re, pathlib, base64, time, sys

HOME = pathlib.Path.home()
STATE = HOME/"workspace/goals/cape-jones-episode-1-real-2d/hidden_files/wirenow2-land-state.json"
BASE_DIR = HOME/"workspace/xxxsl-wirenow2-dec21"
PACK = BASE_DIR/"pack"
REPO = "mhvnsnt/XXXSL-assets"
BASE_SHA = "be32887d2aa151670917a945d342983207c1349f"

hosts = (HOME/".config/gh/hosts.yml").read_text()
TOK = re.search(r"oauth_token:\s*(\S+)", hosts).group(1)

def api(method, path, payload=None, tries=6):
    data = json.dumps(payload).encode() if payload is not None else None
    for i in range(tries):
        req = urllib.request.Request("https://api.github.com"+path, data=data, method=method,
            headers={"Accept":"application/vnd.github+json","Authorization":"Bearer "+TOK,
                     "User-Agent":"repo-auto-land","Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:500]
            print(f"HTTP {e.code} {method} {path}: {body}", flush=True)
            if e.code in (401,403,404,409,422) and i >= 1:
                raise
        except Exception as e:
            print(f"ERR {type(e).__name__} {method} {path}: {str(e)[:200]} (try {i+1})", flush=True)
        time.sleep(min(60, 5*(2**i)))
    raise RuntimeError(f"failed {method} {path}")

state = json.loads(STATE.read_text()) if STATE.exists() else {"blobs":{}, "commits":{}}
def save():
    STATE.write_text(json.dumps(state, indent=1))

# verify main still at expected (base or our last commit)
ref = api("GET", f"/repos/{REPO}/git/ref/heads/main")
head = ref["object"]["sha"]
print("main head", head, flush=True)
expected = state.get("head", BASE_SHA)
if head != expected:
    print(f"ABORT: main moved: head={head} expected={expected}", flush=True)
    sys.exit(2)

for batch in ["b1","b2","b3"]:
    if batch in state["commits"]:
        print(batch, "already committed", state["commits"][batch], flush=True)
        continue
    paths = [x.decode() for x in (BASE_DIR/f"{batch}.paths").read_bytes().split(b"\x00") if x]
    tree_entries = []
    for rel in paths:
        if rel not in state["blobs"]:
            content = (PACK/rel).read_bytes()
            blob = api("POST", f"/repos/{REPO}/git/blobs",
                       {"content": base64.b64encode(content).decode(), "encoding": "base64"})
            state["blobs"][rel] = blob["sha"]
            save()
            print(f"blob {rel} {len(content)}B -> {blob['sha'][:12]}", flush=True)
        tree_entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": state["blobs"][rel]})
    parent = state.get("head", BASE_SHA)
    parent_commit = api("GET", f"/repos/{REPO}/git/commits/{parent}")
    tree = api("POST", f"/repos/{REPO}/git/trees",
               {"base_tree": parent_commit["tree"]["sha"], "tree": tree_entries})
    msg = (f"XXXSL wire-now 2 ({batch}/3): creation Alive/GreyClayGate blocking, ragdoll-KO 27/27, "
           f"ERC apply, shell-fit pilot, throw measured; fielded=false, zero deletions\n\n"
           f"Pack reports/xxxsl-wirenow2-dec21/ (manifest sha256 verified, GLB chunks reassemble exact). "
           f"Board ~45% / models ~4% unchanged, quiet-window proof owed.")
    commit = api("POST", f"/repos/{REPO}/git/commits",
                 {"message": msg, "tree": tree["sha"], "parents": [parent]})
    # re-check head before updating ref (non-force)
    ref = api("GET", f"/repos/{REPO}/git/ref/heads/main")
    if ref["object"]["sha"] != parent:
        print(f"ABORT before ref update {batch}: main={ref['object']['sha']} parent={parent}", flush=True)
        sys.exit(3)
    api("PATCH", f"/repos/{REPO}/git/refs/heads/main", {"sha": commit["sha"], "force": False})
    state["commits"][batch] = commit["sha"]
    state["head"] = commit["sha"]
    save()
    print(f"{batch} LANDED {commit['sha']}", flush=True)

# read-back verify
ref = api("GET", f"/repos/{REPO}/git/ref/heads/main")
print("final main", ref["object"]["sha"], flush=True)
for rel in ["reports/xxxsl-wirenow2-dec21/REPORT.md",
            "reports/xxxsl-wirenow2-dec21/MANIFEST.sha256",
            "reports/xxxsl-wirenow2-dec21/binary-chunks/laneD-shellfit__chelsea_tights_fitted_selene_candidate.glb.part02.b64",
            "AGENT_COMMS.md"]:
    d = api("GET", f"/repos/{REPO}/contents/{rel}?ref=main")
    print("verify", rel, d.get("sha","")[:12], d.get("size"), flush=True)
print("DONE", flush=True)
