#!/usr/bin/env python3
"""Chunked, resumable landing of clean-FLA-Giga pack on cape-jones main.

Replaces all-or-nothing land.py (5,450 blob POSTs > one 5,000/hr rate window,
progress lost on rate limit). This version commits per character (~680 files
each), records each verified commit in landed-chunks.json, and skips chunks
already recorded or already present on origin/main. Safe to rerun each rate
window. NOT APPROVED pending owner verdict.

Usage: python3 land_chunked.py [char ...]   # default: all remaining + docs
"""
import subprocess, json, base64, os, time, glob, sys
from concurrent.futures import ThreadPoolExecutor

os.chdir(os.path.expanduser("~/workspace/cape-clean-fla-giga-dec20"))
REPO = "mhvnsnt/cape-jones"
BASE = "production/universal-rig-8dir/clean-fla-giga-dec20"
CHARS = ["cape-jones", "brotherman", "velvet", "roxie", "sable",
         "afrobeatz", "jerome", "pantera-2d"]
STATE = "landed-chunks.json"
state = json.load(open(STATE)) if os.path.exists(STATE) else {}

def gh(a, inp=None):
    for i in range(8):
        r = subprocess.run(["gh", "api"] + a, input=inp,
                           capture_output=True, text=True)
        if not r.returncode:
            return json.loads(r.stdout) if r.stdout.strip() else {}
        print("retry", r.stderr[:200], flush=True); time.sleep(6)
    raise SystemExit(r.stderr[:1000])

def blob(d):
    if isinstance(d, str): d = d.encode()
    return gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
              json.dumps({"content": base64.b64encode(d).decode(),
                          "encoding": "base64"}))["sha"]

def upload(files):
    def up(f):
        return {"path": f"{BASE}/{f}", "mode": "100644", "type": "blob",
                "sha": blob(open(f, "rb").read())}
    with ThreadPoolExecutor(10) as ex:
        return list(ex.map(up, files))

def commit_tree(entries, message):
    for attempt in range(10):
        head = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
        bt = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
        nt = gh(["-X", "POST", f"repos/{REPO}/git/trees", "--input", "-"],
                json.dumps({"base_tree": bt, "tree": entries}))
        nc = gh(["-X", "POST", f"repos/{REPO}/git/commits", "--input", "-"],
                json.dumps({"message": message, "tree": nt["sha"],
                            "parents": [head]}))
        r = subprocess.run(["gh", "api", "-X", "PATCH",
                            f"repos/{REPO}/git/refs/heads/main", "--input", "-"],
                           input=json.dumps({"sha": nc["sha"], "force": False}),
                           capture_output=True, text=True)
        if not r.returncode:
            print("LANDED", nc["sha"], message, flush=True)
            return nc["sha"]
        print("race", r.stderr[:160], flush=True); time.sleep(6)
    raise SystemExit("land failed: " + message)

def exists(path):
    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{path}?ref=main"],
                       capture_output=True, text=True)
    return not r.returncode

def fetch(p):
    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{p}?ref=main"],
                       capture_output=True, text=True)
    return base64.b64decode(json.loads(r.stdout)["content"]).decode() \
        if not r.returncode else ""

def save_state():
    json.dump(state, open(STATE, "w"), indent=1)

only = sys.argv[1:] or CHARS + ["docs"]
for c in CHARS:
    if c not in only:
        continue
    if c in state:
        print(c, "already landed", state[c], flush=True); continue
    if exists(f"{BASE}/pieces/{c}"):
        print(c, "already on origin/main, recording as present", flush=True)
        state[c] = "present-on-main"; save_state(); continue
    files = sorted(glob.glob(f"pieces/{c}/*/*.png")) + \
        sorted(glob.glob(f"gp-overlays/{c}/*.jpg"))
    print(c, "files", len(files), flush=True)
    sha = commit_tree(upload(files),
                      f"Clean FLA Giga {c}: labeled socket pieces all 40 "
                      f"spherical cells + GP overlays, NOT APPROVED pending verdict")
    state[c] = sha; save_state()

if "docs" in only and "docs" not in state:
    root = ["README.md", "registry.json", "build_clean_fla.py",
            "make_proof.py", "land.py", "land_chunked.py",
            "study/GIGA-STUDY-FINDINGS.md"] + sorted(glob.glob("proof/*.jpg"))
    entries = upload([f for f in root if os.path.exists(f)])
    summary = ("320/320 cells, 5108 labeled socket FLA pieces, GP color "
               "overlay per cell, coverage >=0.9975, border alpha 0. Giga "
               "study: Gumball PDFs not rig manuals (comp guide only), "
               "Foster's FLA naming taxonomy five drawn views/joint "
               "segmentation/hand-mouth libraries, Chowder locked pattern, "
               "Smiling Friends not held. Roxie/Sable default attire cells owed.")
    for path, marker, text in [
        ("AGENTS.md", "CLEAN FLA GIGA DEC20 2333",
         f"\n- CLEAN FLA GIGA DEC20 2333 (owner Dec20 23:33 CST): clean FLA "
         f"pieces all 40 spherical angles every character labeled/scaled "
         f"canonical1400, GP color overlays, rounded socket pieces underlap "
         f"z-order, NO triangle segmentation/band/square/procedural, Giga "
         f"study-only method (Foster's five drawn views/joint segmentation/"
         f"libraries, Gumball comp rules). {summary} Path {BASE}/ NOT "
         f"APPROVED pending verdict.\n"),
        ("AGENT_COMMS.md", "clean-fla-giga-dec20",
         f"\n- Clean FLA Giga Dec20 23:33 CST: {summary} Path {BASE}/ NOT APPROVED.\n"),
        ("WHERE-IS-EVERYTHING.md", "clean-fla-giga-dec20",
         f"\n- Clean FLA all angles + Giga study: `{BASE}/` {summary}\n"),
        ("AGENT-PING.md", "clean-fla-giga-dec20 landed",
         f"\n- clean-fla-giga-dec20 landed: {summary} Path {BASE}/ "
         f"NOT APPROVED pending owner verdict.\n")]:
        cur = fetch(path)
        if marker not in cur:
            entries.append({"path": path, "mode": "100644", "type": "blob",
                            "sha": blob(cur + text)})
    sha = commit_tree(entries,
                      "Clean FLA Giga docs/registry/proof/Giga study + "
                      "AGENTS/COMMS/WHERE/PING, NOT APPROVED pending verdict")
    state["docs"] = sha; save_state()
    chk = gh([f"repos/{REPO}/contents/{BASE}/registry.json?ref=main"])
    print("readback registry", chk["sha"], chk["size"])
print("STATE", json.dumps(state))
print("REMAINING", [c for c in CHARS + ["docs"] if c not in state])
