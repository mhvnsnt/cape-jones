#!/usr/bin/env python3
"""Land golden BROTHERMAN rebuild + golden rig gate to cape-jones main
via GitHub git-data API (concurrent blobs, base_tree, non-force ref)."""
import base64, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

REPO = "mhvnsnt/cape-jones"
ROOT = os.path.expanduser("~/workspace/cape-brotherman-golden-dec19")
V3 = os.path.join(ROOT, "v3")
FETCH = "/tmp/repo-fetch"
B = "production/2d-parking-lot/brotherman-v3"

files = {}
def add(repo_path, local):
    files[repo_path] = local

for f in sorted(os.listdir(os.path.join(V3, "parts"))):
    add(f"{B}/parts/{f}", os.path.join(V3, "parts", f))
for f in ["UpperArmL_flex.png","UpperArmR_flex.png","ForearmL_flex.png","ForearmR_flex.png",
          "HandL_open.png","HandR_open.png","HandL_grab.png","HandR_grab.png",
          "HandL_point.png","Head_fullhair.png","Head_bandana.png"]:
    add(f"{B}/swaps/{f}", os.path.join(V3, "swaps", f))
for f in ["rig_v3.json","make_golden_swaps.py","golden_gate.py","pad_pieces_golden.py",
          "heal_legacy_golden.py","render_golden_proof.py"]:
    add(f"{B}/{f}", os.path.join(V3, f))
add(f"{B}/proof/golden-gate-output.txt", os.path.join(V3, "proof/golden-gate-output.txt"))
add(f"{B}/proof/golden-flex-laugh-grab-sheet.jpg", os.path.join(V3, "proof/golden-flex-laugh-grab-sheet.jpg"))
add(f"{B}/renders/brotherman-golden-flex-laugh-grab.mp4", os.path.join(V3, "renders/brotherman-golden-flex-laugh-grab.mp4"))
add("tools/rig/golden_rig_gate.py", os.path.join(ROOT, "golden_rig_gate.py"))
add("docs/GOLDEN-RIG-GATE.md", os.path.join(ROOT, "GOLDEN-RIG-GATE.md"))
add("AGENTS.md", os.path.join(FETCH, "AGENTS.md"))
add("docs/RIG-STANDARD.md", os.path.join(FETCH, "docs/RIG-STANDARD.md"))
add("docs/APPROVAL-REGISTRY.md", os.path.join(FETCH, "docs/APPROVAL-REGISTRY.md"))
add("tools/README.md", os.path.join(FETCH, "tools/README.md"))
add(".github/workflows/golden-rig-gate.yml", os.path.join(FETCH, ".github/workflows/golden-rig-gate.yml"))

def gh(args, inp=None):
    r = subprocess.run(["gh", "api"] + args, input=inp, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"gh {args}: {r.stderr[:500]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}

def blob(item):
    path, local = item
    content = base64.b64encode(open(local, "rb").read()).decode()
    out = gh([f"repos/{REPO}/git/blobs", "-X", "POST", "--input", "-"],
             json.dumps({"content": content, "encoding": "base64"}))
    return path, out["sha"]

def main():
    head = gh([f"repos/{REPO}/branches/main"])["commit"]["sha"]
    base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    print("base", head, "files", len(files))
    with ThreadPoolExecutor(3) as ex:
        blobs = dict(ex.map(blob, files.items()))
    tree = gh([f"repos/{REPO}/git/trees", "-X", "POST", "--input", "-"], json.dumps({
        "base_tree": base_tree,
        "tree": [{"path": p, "mode": "100644", "type": "blob", "sha": s} for p, s in blobs.items()]}))
    commit = gh([f"repos/{REPO}/git/commits", "-X", "POST", "--input", "-"], json.dumps({
        "message": "BROTHERMAN golden flex/open/grab rebuild + permanent GOLDEN RIG GATE (owner law Dec 19 12:53 CST: no square crops, no visible stretch, never regress beneath golden)",
        "tree": tree["sha"], "parents": [head]}))
    gh([f"repos/{REPO}/git/refs/heads/main", "-X", "PATCH", "--input", "-"],
       json.dumps({"sha": commit["sha"], "force": False}))
    print("landed", commit["sha"])
    # verify
    now = gh([f"repos/{REPO}/branches/main"])["commit"]["sha"]
    print("origin/main", now, "match", now == commit["sha"])
    for p in ["docs/GOLDEN-RIG-GATE.md", "tools/rig/golden_rig_gate.py",
              f"{B}/golden_gate.py", f"{B}/renders/brotherman-golden-flex-laugh-grab.mp4"]:
        c = gh([f"repos/{REPO}/contents/{p}?ref=main"])
        print(p, c["size"], c["sha"][:12])

if __name__ == "__main__":
    main()
