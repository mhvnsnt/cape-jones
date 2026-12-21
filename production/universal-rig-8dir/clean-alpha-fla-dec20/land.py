#!/usr/bin/env python3
"""Land clean-alpha FLA rebuild + no-shortcuts law on cape-jones main.
Per-character commits (chunked trees), then law/gate/docs commit.
Verified read-back at end. No force, retry on race."""
import subprocess, json, base64, os, time, glob, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.expanduser("~/workspace/cape-clean-alpha-dec20"))
REPO = "mhvnsnt/cape-jones"
BASE = "production/universal-rig-8dir/clean-alpha-fla-dec20"
CHARS = ["brotherman", "cape-jones", "velvet", "roxie", "sable",
         "afrobeatz", "jerome", "pantera-2d"]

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
        return {"path": f[1], "mode": "100644", "type": "blob",
                "sha": blob(open(f[0], "rb").read())}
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

def fetch(p, h):
    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{p}?ref={h}"],
                       capture_output=True, text=True)
    return base64.b64decode(json.loads(r.stdout)["content"]).decode() \
        if not r.returncode else ""

summary = open("SUMMARY.txt").read().strip() if os.path.exists("SUMMARY.txt") else ""

only = sys.argv[1:] or CHARS + ["docs"]
for c in CHARS:
    if c not in only: continue
    files = []
    for f in sorted(glob.glob(f"{c}/pieces/*.png")):
        files.append((f, f"{BASE}/{f}"))
    for f in sorted(glob.glob(f"proof/*{c}*.jpg") + glob.glob(f"proof/*{c}*.png")
                    + glob.glob(f"{c}/proof/*")):
        if os.path.isfile(f):
            files.append((f, f"{BASE}/{f}"))
    if os.path.exists(f"{c}/fla-registry.json"):
        files.append((f"{c}/fla-registry.json", f"{BASE}/{c}/fla-registry.json"))
    print(c, "files", len(files), flush=True)
    # chunk commits of <=700 entries to keep tree payloads sane
    for i in range(0, len(files), 700):
        entries = upload(files[i:i+700])
        commit_tree(entries,
                    f"Clean-alpha FLA rebuild {c} chunk {i//700+1}: shaped socket "
                    f"pieces all 40 spherical cells, no segmentation shortcut, "
                    f"NOT APPROVED pending verdict")

if "docs" in only:
    root = [("README.md", f"{BASE}/README.md"),
            ("VERBATIM.md", f"{BASE}/VERBATIM.md"),
            ("NO-SHORTCUTS-CLEAN-ALPHA-LAW.md", f"{BASE}/NO-SHORTCUTS-CLEAN-ALPHA-LAW.md"),
            ("tools/extract_clean_alpha.py", f"{BASE}/tools/extract_clean_alpha.py"),
            ("tools/clean_alpha_gate.py", f"{BASE}/tools/clean_alpha_gate.py"),
            ("tools/clean_alpha_gate.py", "tools/rig/clean_alpha_gate.py"),
            ("tools/extract_clean_alpha.py", "tools/rig/extract_clean_alpha.py"),
            ("land.py", f"{BASE}/land.py")]
    if os.path.exists("clean-alpha-index.json"):
        root.append(("clean-alpha-index.json", f"{BASE}/clean-alpha-index.json"))
    entries = upload([(a, b) for a, b in root if os.path.exists(a)])
    head = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    law = open("NO-SHORTCUTS-CLEAN-ALPHA-LAW.md").read()
    for path, marker, text in [
        ("docs/NO-SHORTCUTS-LAW.md", "CLEAN ALPHA LAW (owner Dec 20 2026 23:12",
         "\n\n" + law),
        ("AGENTS.md", "NO SHORTCUTS / CLEAN ALPHA LAW (owner Dec20 23:12",
         f"\n- NO SHORTCUTS / CLEAN ALPHA LAW (owner Dec20 23:12 CST, emphatic): "
         f"shortcuts against the law unless owner says \"shortcut\" verbatim for "
         f"that specific shortcut. Clean shaped alphas only, industry "
         f"Foster's/Gumball/Smiling Friends/Giga method; banned segmentation/"
         f"Voronoi/triangle partition, bands/band slices, square crops, "
         f"procedural/painted/pill art, own-pixel caps, pupil fill, duplicate "
         f"whole-figure layers. Gate tools/rig/clean_alpha_gate.py + "
         f"no_shortcuts_gate.py PASS before showing/landing. Cape white eyes "
         f"default, pupils expression only. {summary} Path {BASE}/ NOT APPROVED "
         f"pending verdict; spherical-fla-pieces-dec20 triangle pieces superseded.\n"),
        ("AGENT_COMMS.md", "clean-alpha-fla-dec20",
         f"\n- Clean-alpha FLA rebuild + NO SHORTCUTS law Dec20 23:12 CST: "
         f"{summary} Path {BASE}/, gate tools/rig/clean_alpha_gate.py, "
         f"NOT APPROVED pending verdict. Triangle segmentation pieces superseded.\n"),
        ("WHERE-IS-EVERYTHING.md", "clean-alpha-fla-dec20",
         f"\n- Clean-alpha FLA pieces all characters 40 spherical cells + "
         f"no-shortcuts law/gate: `{BASE}/` {summary}\n"),
        ("docs/RIG-APPROVAL-STATUS-DEC20.md", "clean-alpha-fla-dec20",
         f"\n- Clean-alpha FLA rebuild Dec20 23:12 CST: NOT APPROVED pending "
         f"owner verdict. {summary} Path {BASE}/. Spherical triangle-partition "
         f"pieces superseded, never build base.\n")]:
        cur = fetch(path, head)
        if marker not in cur:
            entries.append({"path": path, "mode": "100644", "type": "blob",
                            "sha": blob(cur + text)})
    vp = "docs/verbatim-log/cape-jones-clean-alpha-no-shortcuts-dec20-2312.md"
    if not fetch(vp, head):
        entries.append({"path": vp, "mode": "100644", "type": "blob",
                        "sha": blob(open("VERBATIM.md").read())})
    # pre-commit hook: run clean-alpha gate when present
    hook = fetch(".githooks/pre-commit", head)
    if hook and "clean_alpha_gate" not in hook:
        entries.append({"path": ".githooks/pre-commit", "mode": "100755",
                        "type": "blob",
                        "sha": blob(hook.rstrip() + "\n# clean-alpha gate (owner Dec20 23:12 CST)\n"
                                    "if [ -f tools/rig/clean_alpha_gate.py ]; then "
                                    "python3 tools/rig/clean_alpha_gate.py tools/rig || exit 1; fi\n")})
    sha = commit_tree(entries,
                      "NO SHORTCUTS / CLEAN ALPHA LAW everywhere + gate/extractor "
                      "+ clean-alpha FLA index, NOT APPROVED pending verdict")
    chk = gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"])
    print("readback README", chk["sha"], chk["size"])
    chk = gh([f"repos/{REPO}/contents/tools/rig/clean_alpha_gate.py?ref=main"])
    print("readback gate", chk["sha"], chk["size"])
    print("FINAL", sha)
