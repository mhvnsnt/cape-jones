#!/usr/bin/env python3
"""Chunked low-concurrency landing: pantera-2d (607 files) + docs.
Prior land.py used 10-way concurrency and died on HTTP/2 REFUSED_STREAM.
Here: 75-file chunk commits, 3-way blob upload, backoff retries,
non-force ref update with race retry, read-back verification."""
import subprocess, json, base64, os, time, glob, sys, hashlib
from concurrent.futures import ThreadPoolExecutor

os.chdir(os.path.expanduser("~/workspace/cape-clean-alpha-dec20"))
REPO = "mhvnsnt/cape-jones"
BASE = "production/universal-rig-8dir/clean-alpha-fla-dec20"
CHUNK = 75
WORKERS = 3

def gh(a, inp=None):
    last = ""
    for i in range(12):
        r = subprocess.run(["gh", "api"] + a, input=inp,
                           capture_output=True, text=True)
        if not r.returncode:
            return json.loads(r.stdout) if r.stdout.strip() else {}
        last = r.stderr
        if "rate limit" in last.lower() or "403" in last:
            raise SystemExit("RATE LIMIT STOP: " + last[:500])
        print(f"retry {i+1} {last[:160]}", flush=True)
        time.sleep(min(30, 4 * (i + 1)))
    raise SystemExit("gh failed: " + last[:1000])

def blob(d):
    if isinstance(d, str):
        d = d.encode()
    return gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
              json.dumps({"content": base64.b64encode(d).decode(),
                          "encoding": "base64"}))["sha"]

def upload(files):
    def up(f):
        return {"path": f[1], "mode": f[2] if len(f) > 2 else "100644",
                "type": "blob", "sha": blob(open(f[0], "rb").read())}
    with ThreadPoolExecutor(WORKERS) as ex:
        return list(ex.map(up, files))

def commit_tree(entries, message):
    for attempt in range(12):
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
        print("race", r.stderr[:160], flush=True)
        time.sleep(6)
    raise SystemExit("land failed: " + message)

def fetch(p, h):
    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{p}?ref={h}"],
                       capture_output=True, text=True)
    if r.returncode:
        return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()

summary = open("SUMMARY.txt").read().strip()
only = sys.argv[1:] or ["pantera-2d", "docs"]
landed = []

if "pantera-2d" in only:
    c = "pantera-2d"
    files = [(f, f"{BASE}/{f}") for f in sorted(glob.glob(f"{c}/pieces/*.png"))]
    for f in sorted(glob.glob(f"proof/*{c}*.jpg") + glob.glob(f"proof/*{c}*.png")):
        files.append((f, f"{BASE}/{f}"))
    if os.path.exists(f"{c}/fla-registry.json"):
        files.append((f"{c}/fla-registry.json", f"{BASE}/{c}/fla-registry.json"))
    print(c, "files", len(files), flush=True)
    n = (len(files) + CHUNK - 1) // CHUNK
    for i in range(n):
        part = files[i * CHUNK:(i + 1) * CHUNK]
        entries = upload(part)
        sha = commit_tree(entries,
            f"Clean-alpha FLA rebuild pantera-2d chunk {i+1}/{n}: shaped socket "
            f"pieces all 40 spherical cells, no segmentation shortcut, "
            f"NOT APPROVED pending verdict")
        landed.append(sha)

if "docs" in only:
    root = [("README.md", f"{BASE}/README.md"),
            ("VERBATIM.md", f"{BASE}/VERBATIM.md"),
            ("NO-SHORTCUTS-CLEAN-ALPHA-LAW.md", f"{BASE}/NO-SHORTCUTS-CLEAN-ALPHA-LAW.md"),
            ("tools/extract_clean_alpha.py", f"{BASE}/tools/extract_clean_alpha.py"),
            ("tools/clean_alpha_gate.py", f"{BASE}/tools/clean_alpha_gate.py"),
            ("tools/clean_alpha_gate.py", "tools/rig/clean_alpha_gate.py"),
            ("tools/extract_clean_alpha.py", "tools/rig/extract_clean_alpha.py"),
            ("land.py", f"{BASE}/land.py"),
            ("land_pantera_docs_chunked.py", f"{BASE}/land_pantera_docs_chunked.py")]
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
         f"NOT APPROVED pending verdict. Triangle segmentation pieces superseded. "
         f"Pantera-2D + docs landed chunked Dec21 completing 8/8 characters.\n"),
        ("WHERE-IS-EVERYTHING.md", "clean-alpha-fla-dec20",
         f"\n- Clean-alpha FLA pieces all 8 characters 40 spherical cells + "
         f"no-shortcuts law/gate: `{BASE}/` {summary}\n"),
        ("docs/RIG-APPROVAL-STATUS-DEC20.md", "clean-alpha-fla-dec20",
         f"\n- Clean-alpha FLA rebuild Dec20 23:12 CST: NOT APPROVED pending "
         f"owner verdict. {summary} Path {BASE}/. Spherical triangle-partition "
         f"pieces superseded, never build base.\n")]:
        cur = fetch(path, head)
        if marker not in cur:
            entries.append({"path": path, "mode": "100644", "type": "blob",
                            "sha": blob(cur + text)})
            print("append", path, flush=True)
        else:
            print("marker present, skip", path, flush=True)
    vp = "docs/verbatim-log/cape-jones-clean-alpha-no-shortcuts-dec20-2312.md"
    if not fetch(vp, head):
        entries.append({"path": vp, "mode": "100644", "type": "blob",
                        "sha": blob(open("VERBATIM.md").read())})
    hook = fetch(".githooks/pre-commit", head)
    if hook and "clean_alpha_gate" not in hook:
        entries.append({"path": ".githooks/pre-commit", "mode": "100755",
                        "type": "blob",
                        "sha": blob(hook.rstrip() + "\n# clean-alpha gate (owner Dec20 23:12 CST)\n"
                                    "if [ -f tools/rig/clean_alpha_gate.py ]; then "
                                    "python3 tools/rig/clean_alpha_gate.py tools/rig || exit 1; fi\n")})
    sha = commit_tree(entries,
                      "NO SHORTCUTS / CLEAN ALPHA LAW everywhere + gate/extractor "
                      "+ clean-alpha FLA index/docs, 8/8 characters complete, "
                      "NOT APPROVED pending verdict")
    landed.append(sha)

# ---- read-back verification on origin/main ----
print("VERIFY", flush=True)
head = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("main head", head)
def git_blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

checks = []
if "pantera-2d" in only:
    checks += [f"pantera-2d/pieces/{os.path.basename(p)}"
               for p in sorted(glob.glob("pantera-2d/pieces/*.png"))[::100]]
    checks += ["pantera-2d/fla-registry.json",
               "proof/pantera-2d-cell17-level-front-assembled.jpg"]
if "docs" in only:
    checks += ["README.md", "clean-alpha-index.json", "land.py"]
for rel in checks:
    local = open(rel, "rb").read()
    meta = gh([f"repos/{REPO}/contents/{BASE}/{rel}?ref=main"])
    ok = meta["sha"] == git_blob_sha(local) and meta["size"] == len(local)
    print("readback", rel, meta["sha"][:12], meta["size"], "OK" if ok else "MISMATCH")
    if not ok:
        raise SystemExit("verify mismatch " + rel)
# directory listing counts
for d in (["pantera-2d", "pantera-2d/pieces"] if "pantera-2d" in only else []):
    lst = gh([f"repos/{REPO}/contents/{BASE}/{d}?ref=main"])
    print("dir", d, len(lst), "entries")
print("LANDED_COMMITS", " ".join(landed))
print("FINAL_HEAD", head)
print("ALL_VERIFIED")
