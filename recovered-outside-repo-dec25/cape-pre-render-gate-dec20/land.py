import subprocess, json, base64, os, time, glob
os.chdir(os.path.expanduser("~/workspace/cape-pre-render-gate-dec20"))
REPO = "mhvnsnt/cape-jones"
BASE = "production/universal-rig-8dir/pre-render-gate-dec20"
def gh(args, inp=None):
    for i in range(6):
        r = subprocess.run(["gh", "api"] + args, input=inp, capture_output=True, text=True)
        if not r.returncode:
            return json.loads(r.stdout) if r.stdout.strip() else {}
        print('retry', i, r.stderr[:200], flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])
def blob(data):
    if isinstance(data, str): data = data.encode()
    return gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
              json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}))["sha"]

# gate must PASS good, FAIL bad, before landing anything
for d, want in [("fixtures/good-brotherman-v8", 0), ("fixtures/bad-spherical-fla", 1),
                ("fixtures/bad-nopupils", 1), ("fixtures/bad-no-manifest", 1)]:
    r = subprocess.run(["python3", "tools/pre_render_gate.py", d], capture_output=True, text=True)
    assert r.returncode == want, (d, r.stdout)
    print(d, "exit", r.returncode, "as required")

head = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]

mapping = {
    "tools/pre_render_gate.py": "tools/rig/pre_render_gate.py",
    "tools/precommit_gate.py": "tools/rig/precommit_gate.py",
    "docs/repeated-rules-registry.json": "docs/repeated-rules-registry.json",
    "docs/PRE-RENDER-GATE-LAW.md": "docs/PRE-RENDER-GATE-LAW.md",
    "README.md": f"{BASE}/README.md",
    "proof/proof-sheet.jpg": f"{BASE}/proof/proof-sheet.jpg",
    "proof/gate-good-v8.json": f"{BASE}/proof/gate-good-v8.json",
    "proof/gate-bad-spherical.json": f"{BASE}/proof/gate-bad-spherical.json",
    "proof/gate-bad-nopupils.json": f"{BASE}/proof/gate-bad-nopupils.json",
    "fixtures/bad-spherical-fla/build-manifest.json": f"{BASE}/fixtures/bad-spherical-fla/build-manifest.json",
    "fixtures/bad-spherical-fla/extract_fla.py": f"{BASE}/fixtures/bad-spherical-fla/extract_fla.py",
    "fixtures/bad-nopupils/build_rig.py": f"{BASE}/fixtures/bad-nopupils/build_rig.py",
    "fixtures/good-brotherman-v8/build-manifest.json": f"{BASE}/fixtures/good-brotherman-v8/build-manifest.json",
}
for f in sorted(glob.glob("fixtures/good-brotherman-v8/pieces/*.png") +
                glob.glob("fixtures/good-brotherman-v8/proof/*.jpg") +
                glob.glob("fixtures/good-brotherman-v8/gp/*.jpg")):
    mapping[f] = f"{BASE}/{f}"

from concurrent.futures import ThreadPoolExecutor
def up(item):
    f, path = item
    return {"path": path, "mode": "100644", "type": "blob", "sha": blob(open(f, "rb").read())}
with ThreadPoolExecutor(8) as ex:
    tree = list(ex.map(up, mapping.items()))

def fetch(path):
    try:
        cur = gh([f"repos/{REPO}/contents/{path}?ref={head}"])
        return base64.b64decode(cur["content"]).decode()
    except SystemExit:
        return ""
def append_doc(path, marker, text):
    content = fetch(path)
    if marker in content: return
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob(content + text)})

# updated pre-commit: existing gates + pre-render gate
hook = fetch(".githooks/pre-commit")
if "precommit_gate" not in hook:
    hook += ("# Pre-render gate (owner Dec20 23:15): every repeated rule blocks builder before render.\n"
             "python3 tools/rig/precommit_gate.py || exit 1\n")
    tree.append({"path": ".githooks/pre-commit", "mode": "100755", "type": "blob", "sha": blob(hook)})

append_doc("AGENTS.md", "PRE-RENDER GATE LAW (owner Dec 20 2026 23:15",
    "\n- PRE-RENDER GATE LAW (owner Dec 20 2026 23:15 CST, permanent, all repos): every rule owner has repeated is in docs/repeated-rules-registry.json with an executable check in tools/rig/pre_render_gate.py. Builder calls assert_gate(build_dir) FIRST, before rendering a single frame/showing proof/landing. Fail-closed: missing build-manifest.json/declaration/measurement = FAIL, no render. Checks: banned builder methods (procedural/segmentation-partition/band-triangle cuts/painted/pupil-fill/runtime mirror/quaternion/crop window/head-only turn), piece source declared generated/approved, border alpha 0 + margin, joint socket overlap >=150px (partition tiles zero overlap), duplicate parts/whole-figure base, hand anatomy/scale/wrist/elbow/head-seated measurements, z-order arms-front/cape-top, identity (Cape white eyes no pupils default, girls default attire, Pantera design exact, BROTHERMAN tank/tape/bandana), spherical 40 cells complete, dual GP overlays skeleton inside body, eye-check/zoom/contact proof. Pre-commit .githooks/pre-commit runs it on staged builders/build dirs. Waiver only shortcut-waiver.txt owner verbatim 'shortcut' + date. Law docs/PRE-RENDER-GATE-LAW.md. New repeated rule = registry + check + PASS/FAIL fixture same session. Never make owner repeat a rule again.\n")
append_doc("AGENT_COMMS.md", "PRE-RENDER GATE LAW Dec20 23:15",
    "\n- PRE-RENDER GATE LAW Dec20 23:15 CST: registry docs/repeated-rules-registry.json (33 repeated rules) + gate tools/rig/pre_render_gate.py assert_gate() before render, fail-closed manifest, pre-commit tools/rig/precommit_gate.py. Proven PASS approved BROTHERMAN v8 fixture, FAIL spherical-FLA segmentation (25 named failures)/no-pupils pupil-fill/no-manifest. Landed production/universal-rig-8dir/pre-render-gate-dec20/ NOT APPROVED pending verdict. Every builder starts with assert_gate; FAIL never shown.\n")
append_doc("WHERE-IS-EVERYTHING.md", "pre-render-gate-dec20",
    "\n- PRE-RENDER GATE (every repeated rule blocks builder before render): law `docs/PRE-RENDER-GATE-LAW.md`, registry `docs/repeated-rules-registry.json`, gate `tools/rig/pre_render_gate.py`, fixtures/proof `production/universal-rig-8dir/pre-render-gate-dec20/` Dec 20 2026.\n")

verbatim = """# Verbatim log Dec 20 2026 23:15 CST (pre-render gate law)

Owner (2026-12-20 23:15:09 CST): "Why does it happen and how do we stop that from happening permanently"
Owner (2026-12-20 23:15:26 CST): "How do we get the builder method gated before the render for everything that I've made rules for and everything that you've made me repeat a million times?"
Owner (2026-12-20 23:15:38 CST): "How can you go ahead and do that right now so we never have any problems from any of that stuff again"

Agent visible replies: gate must block proof before showing; registry every
rule, executable gate per rule, pre-commit and pre-render fail closed,
waiver only owner verbatim shortcut. Implemented same session:
docs/repeated-rules-registry.json + tools/rig/pre_render_gate.py
assert_gate() before render + pre-commit, proven PASS approved v8 /
FAIL segmentation, pupil-fill, no-manifest fixtures.
"""
tree.append({"path": "docs/verbatim-log/cape-jones-pre-render-gate-dec20-2315.md",
             "mode": "100644", "type": "blob", "sha": blob(verbatim)})

new_tree = gh(["-X", "POST", f"repos/{REPO}/git/trees", "--input", "-"],
              json.dumps({"base_tree": base_tree, "tree": tree}))["sha"]
commit = gh(["-X", "POST", f"repos/{REPO}/git/commits", "--input", "-"],
            json.dumps({"message": "Pre-render gate law: repeated-rules registry + fail-closed gate before render + pre-commit, proven PASS v8 / FAIL segmentation+pupil-fill (owner Dec20 23:15)",
                        "tree": new_tree, "parents": [head]}))["sha"]
gh(["-X", "PATCH", f"repos/{REPO}/git/refs/heads/main", "--input", "-"],
   json.dumps({"sha": commit, "force": False}))
print("LANDED", commit, len(tree), "files, parent", head)
# read-back verify
rb = gh([f"repos/{REPO}/contents/tools/rig/pre_render_gate.py?ref={commit}"])
assert rb["sha"]
reg = json.loads(base64.b64decode(gh([f"repos/{REPO}/contents/docs/repeated-rules-registry.json?ref={commit}"])["content"]))
print("READBACK gate blob", rb["sha"][:12], "registry rules", len(reg["rules"]))
