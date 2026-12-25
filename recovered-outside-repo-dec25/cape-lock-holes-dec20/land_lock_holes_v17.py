#!/usr/bin/env python3
"""Land lock-hole close on cape-jones main via git-data API (established).
BROTHERMAN v17 candidate (approved v16 + socket, NOT APPROVED; approved
v16 untouched), Jerome v3 sensed gate fields (art unchanged), pre-commit
hook fixed (afrobeatz proof/ path + jerome/v17 gates), docs/CI-RIG-GATE.md
blocker doc, approval registry append. Workflow yml attempted separately
(connector route); if refused, CI stays documented NOT ACTIVE."""
import subprocess, json, base64, glob, os, sys, time
REPO = "mhvnsnt/cape-jones"
BM = os.path.expanduser("~/workspace/cape-brotherman-gp-v17-dec20")
JR = os.path.expanduser("~/workspace/cape-jerome-rig-v3-dec20")
LH = os.path.expanduser("~/workspace/cape-lock-holes-dec20")
def gh(args, inp=None):
    for i in range(6):
        r = subprocess.run(["gh", "api"] + args, input=inp, capture_output=True, text=True)
        if not r.returncode:
            return json.loads(r.stdout) if r.stdout.strip() else {}
        print('retry', i, r.stderr[:200], flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
# gate proof before landing
gate = json.load(open(f"{BM}/proof/gate-v17.json"))
assert gate['pass'] and gate['border_alpha_max'] == 0
assert all(v['junction_bg'] == 0 and v['dense_junction_bg'] == 0
           for v in gate['wrist_attachment'].values())
head = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("base head", head, flush=True)
pairs = []
BMB = "production/2d-parking-lot/brotherman-fla/full-gp-v17"
for f in ["rig17.py", "build_v17.py", "README-v17.md", "pieces/meta.json",
          "proof/poses-v17.jpg", "proof/zoom-wrists-junction-v17.jpg",
          "proof/gate-v17.json", "renders/brotherman-full-gp-rig-v17-proof.mp4"]:
    pairs.append((f"{BM}/{f}", f"{BMB}/{f}"))
for f in sorted(glob.glob(f"{BM}/pieces/*.png")) + sorted(glob.glob(f"{BM}/pieces/fla/*.png")):
    pairs.append((f, f"{BMB}/pieces/{os.path.relpath(f, BM + '/pieces')}"))
JRB = "production/characters/jerome/rig-v3"
for f in ["proof/gate-v3-nocrop.json", "sense_gate_v3.py"]:
    pairs.append((f"{JR}/{f}", f"{JRB}/{f}"))
pairs.append((f"{LH}/CI-RIG-GATE.md", "docs/CI-RIG-GATE.md"))
from concurrent.futures import ThreadPoolExecutor
def up(pair):
    src, dst = pair; data = open(src, "rb").read()
    blob = gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
        json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}))
    print(dst, len(data), flush=True)
    return {"path": dst, "mode": "100644", "type": "blob", "sha": blob["sha"]}
with ThreadPoolExecutor(8) as ex:
    tree = list(ex.map(up, pairs))
hook = ("#!/bin/sh\n"
 "# Permanent lock (owner Dec20 10:15): wrist flush / hand scale / no crop.\n"
 "# Enable once: git config core.hooksPath .githooks\n"
 "python3 tools/rig/permanent_lock_gate.py \\\n"
 "  production/characters/afrobeatz/rig-v7/proof/gate-v7.json \\\n"
 "  production/characters/jerome/rig-v3/proof/gate-v3-nocrop.json \\\n"
 "  production/2d-parking-lot/brotherman-fla/full-gp-v17/proof/gate-v17.json || exit 1\n")
blob = gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
    json.dumps({"content": base64.b64encode(hook.encode()).decode(), "encoding": "base64"}))
tree.append({"path": ".githooks/pre-commit", "mode": "100755", "type": "blob", "sha": blob["sha"]})
reg = gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"])
content = base64.b64decode(reg["content"]).decode()
add = ("\n- BROTHERMAN full-GP rig v17 lock-hole close candidate (approved v16 base + wrist "
 "underlap socket, junction bg 0 all poses incl expr_shout/expr_angry/point_both_R/trap_stress/head_turn, "
 "no-crop 1440x1600, face/straps/triangle/pieces/point hand unchanged): NOT APPROVED pending owner "
 "verdict Dec 20 2026; approved v16 stays default. Path production/2d-parking-lot/brotherman-fla/full-gp-v17/\n"
 "- Jerome rig v3 sensed hand/wrist gate fields (art unchanged, junction 0, overlap 52, deviation 0%): "
 "NOT APPROVED pending owner verdict, concept sheet pending. Path production/characters/jerome/rig-v3/\n"
 "- CI rig-gate NOT ACTIVE Dec 20: workflow-scope blocker documented docs/CI-RIG-GATE.md; "
 "pre-commit gate active (afrobeatz v7 + jerome v3 + brotherman v17). Never claim CI active until "
 ".github/workflows/rig-gate.yml lands and a run passes.\n")
if "full-gp-v17" not in content:
    content += add
blob = gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
    json.dumps({"content": base64.b64encode(content.encode()).decode(), "encoding": "base64"}))
tree.append({"path": "docs/APPROVAL-REGISTRY.md", "mode": "100644", "type": "blob", "sha": blob["sha"]})
newtree = gh(["-X", "POST", f"repos/{REPO}/git/trees", "--input", "-"],
    json.dumps({"base_tree": base_tree, "tree": tree}))
msg = ("Cape lock holes close: BROTHERMAN v17 candidate junction bg 0 strict + no-crop NOT APPROVED "
       "(approved v16 untouched), Jerome v3 sensed gate fields art unchanged, pre-commit gates fixed, "
       "CI workflow-scope blocker documented docs/CI-RIG-GATE.md (CI NOT active)")
newcommit = gh(["-X", "POST", f"repos/{REPO}/git/commits", "--input", "-"],
    json.dumps({"message": msg, "tree": newtree["sha"], "parents": [head]}))
gh(["-X", "PATCH", f"repos/{REPO}/git/refs/heads/main", "--input", "-"],
    json.dumps({"sha": newcommit["sha"], "force": False}))
print("LANDED", newcommit["sha"], "files", len(tree), flush=True)
h2 = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
print("VERIFY head match", h2 == newcommit["sha"], h2, flush=True)
