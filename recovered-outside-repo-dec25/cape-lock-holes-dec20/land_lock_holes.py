import subprocess, json, base64, glob, os
REPO = "mhvnsnt/cape-jones"
BM = os.path.expanduser("~/workspace/cape-brotherman-gp-v15-dec20")
JR = os.path.expanduser("~/workspace/cape-jerome-rig-v3-dec20")
def gh(args, inp=None):
    import time
    for i in range(6):
        r = subprocess.run(["gh", "api"] + args, input=inp, capture_output=True, text=True)
        if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
        print('retry', i, r.stderr[:200], flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
head = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("base head", head)
pairs = []
BMB = "production/2d-parking-lot/brotherman-fla/full-gp-v16"
for f in ["rig16.py", "build_v16.py", "README-v16.md", "pieces/meta.json",
          "proof/poses-v16.jpg", "proof/zoom-wrists-junction-v16.jpg",
          "proof/gate-v16.json", "renders/brotherman-full-gp-rig-v16-proof.mp4"]:
    pairs.append((f"{BM}/{f}", f"{BMB}/{f}"))
for f in sorted(glob.glob(f"{BM}/pieces/*.png")) + sorted(glob.glob(f"{BM}/pieces/fla/*.png")):
    pairs.append((f, f"{BMB}/pieces/{os.path.relpath(f, BM + '/pieces')}"))
JRB = "production/characters/jerome/rig-v3"
for f in ["proof/gate-v3-nocrop.json", "sense_gate_v3.py", "README.md"]:
    pairs.append((f"{JR}/{f}", f"{JRB}/{f}"))
from concurrent.futures import ThreadPoolExecutor
def up(pair):
    src, dst = pair; data = open(src, "rb").read()
    blob = gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
        json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}))
    print(dst, len(data), flush=True)
    return {"path": dst, "mode": "100644", "type": "blob", "sha": blob["sha"]}
with ThreadPoolExecutor(8) as ex: tree = list(ex.map(up, pairs))
# pre-commit hook: fix afrobeatz gate path (proof/) + add jerome/v16 gates
hook = ("#!/bin/sh\n"
 "# Permanent lock (owner Dec20 10:15): wrist flush / hand scale / no crop.\n"
 "# Enable once: git config core.hooksPath .githooks\n"
 "python3 tools/rig/permanent_lock_gate.py \\\n"
 "  production/characters/afrobeatz/rig-v7/proof/gate-v7.json \\\n"
 "  production/characters/jerome/rig-v3/proof/gate-v3-nocrop.json \\\n"
 "  production/2d-parking-lot/brotherman-fla/full-gp-v16/proof/gate-v16.json || exit 1\n")
blob = gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
    json.dumps({"content": base64.b64encode(hook.encode()).decode(), "encoding": "base64"}))
tree.append({"path": ".githooks/pre-commit", "mode": "100755", "type": "blob", "sha": blob["sha"]})
# approval registry append
reg = gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"])
content = base64.b64decode(reg["content"]).decode()
add = ("\n- BROTHERMAN full-GP rig v16 lock-hole close (wrist underlap socket, junction bg "
 "trap_stress_R 1->0 head_turn_R 2->0, no-crop 1440x1600 canvas, face/straps/triangle/pieces "
 "unchanged): NOT APPROVED pending owner verdict Dec 20 2026. Path "
 "production/2d-parking-lot/brotherman-fla/full-gp-v16/\n"
 "- Jerome rig v3 sensed hand/wrist gate fields (art unchanged, junction 0, overlap 52, "
 "deviation 0%): NOT APPROVED pending owner verdict, concept sheet pending. "
 "Path production/characters/jerome/rig-v3/\n")
if "full-gp-v16" not in content: content += add
blob = gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
    json.dumps({"content": base64.b64encode(content.encode()).decode(), "encoding": "base64"}))
tree.append({"path": "docs/APPROVAL-REGISTRY.md", "mode": "100644", "type": "blob", "sha": blob["sha"]})
newtree = gh(["-X", "POST", f"repos/{REPO}/git/trees", "--input", "-"],
    json.dumps({"base_tree": base_tree, "tree": tree}))
newcommit = gh(["-X", "POST", f"repos/{REPO}/git/commits", "--input", "-"],
    json.dumps({"message": "Cape lock holes: BROTHERMAN v16 junction bg 0 + no-crop canvas NOT APPROVED, Jerome v3 sensed gate fields art unchanged, pre-commit gates fixed",
                "tree": newtree["sha"], "parents": [head]}))
gh(["-X", "PATCH", f"repos/{REPO}/git/refs/heads/main", "--input", "-"],
    json.dumps({"sha": newcommit["sha"], "force": False}))
print("LANDED", newcommit["sha"], "files", len(tree))
h2 = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("VERIFY head match", h2 == newcommit["sha"], h2)
