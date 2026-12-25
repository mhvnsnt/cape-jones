import subprocess, json, base64, os, time, glob
os.chdir(os.path.expanduser("~/workspace/cape-brotherman-gated-fight-dec20"))
REPO = "mhvnsnt/cape-jones"
BASE = "production/universal-rig-8dir/brotherman-v8-gated-fight-dec20"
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

# gate must PASS every key pose from the staged dirs before landing
import sys
sys.path.insert(0, os.path.expanduser("~/workspace/cape-pre-render-gate-dec20/tools"))
from pre_render_gate import assert_gate
for k in ("guard", "jab", "guard2", "flex"):
    assert_gate(f"builds/{k}")

head = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
print("parent head", head)

files = ["README.md", "build_gated_fight.py",
         "proof/gated-fight-poses.jpg", "proof/gated-fight-zoom.jpg",
         "proof/gate-gated-fight.json", "proof/video-frame-jab.jpg",
         "renders/brotherman-v8-gated-fight-proof.mp4"]
files += sorted(glob.glob("builds/*/build-manifest.json") +
                glob.glob("builds/*/pieces/*.png") +
                glob.glob("builds/*/proof/*.jpg") +
                glob.glob("builds/*/gp/*.jpg"))
from concurrent.futures import ThreadPoolExecutor
def up(f):
    return {"path": f"{BASE}/{f}", "mode": "100644", "type": "blob",
            "sha": blob(open(f, "rb").read())}
with ThreadPoolExecutor(8) as ex:
    tree = list(ex.map(up, files))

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

append_doc("AGENT_COMMS.md", "GATED FIGHT BUILD Dec20 23:26",
    "\n- GATED FIGHT BUILD Dec20 23:26 CST: owner 'Let's see then keep working' after pre-render gate 1cf37618170e. Next clean build proving gate on real work: BROTHERMAN v8 guard/jab/guard2/flex fight sequence, each key pose staged build dir + manifest, assert_gate() PASS x4 BEFORE any frame rendered, negative controls no-manifest/bad-source FAIL. Video + pose/zoom sheets eye-checked (tape flush, dorsal fist, elbow forward, head seated). production/universal-rig-8dir/brotherman-v8-gated-fight-dec20/ NOT APPROVED pending verdict, approved v8 base unchanged. Defects: far guard arm largely occluded side view, FK-only interpolation no secondary motion.\n")
append_doc("WHERE-IS-EVERYTHING.md", "brotherman-v8-gated-fight-dec20",
    "\n- BROTHERMAN V8 GATED FIGHT (first build gated before render, guard/jab/flex): `production/universal-rig-8dir/brotherman-v8-gated-fight-dec20/` builder build_gated_fight.py, builds/<key>/ manifests+pieces, renders/brotherman-v8-gated-fight-proof.mp4 Dec 20 2026.\n")

verbatim = """# Verbatim log Dec 20 2026 23:26 CST (gated fight build)

Owner (2026-12-20 23:26 CST): "Let's see then keep working"

Context: said after the pre-render gate landed cape-jones main
1cf37618170e (registry + fail-closed gate + pre-commit, proven PASS
approved BROTHERMAN v8 fixture / FAIL segmentation, pupil-fill,
no-manifest fixtures).

Agent result same session: next clean build proving the gate on real
new work. BROTHERMAN approved v8 side rig, new guard -> jab -> guard2
-> jab -> guard -> flex fight sequence, far arm counter-posed. Every
key pose staged as its own build dir (baked clean-alpha pieces border
0, manifest, measured joints/measurements), assert_gate() PASS on all
four key poses before a single frame rendered; negative controls
(no manifest, bad piece source) FAIL as required. Rendered only after
gate pass: 4.08s proof video, pose sheet, zoom sheet eye-checked
(white tape flush, dorsal-back fist, elbow forward, head seated,
knees connected). Landed production/universal-rig-8dir/
brotherman-v8-gated-fight-dec20/ NOT APPROVED pending owner verdict;
approved v8 base unchanged. Honest defects: far guard arm largely
occluded in pure side view; eased FK interpolation only, no secondary
bandana/hair/cloth motion yet.
"""
tree.append({"path": "docs/verbatim-log/cape-jones-gated-fight-dec20-2326.md",
             "mode": "100644", "type": "blob", "sha": blob(verbatim)})

new_tree = gh(["-X", "POST", f"repos/{REPO}/git/trees", "--input", "-"],
              json.dumps({"base_tree": base_tree, "tree": tree}))["sha"]
commit = gh(["-X", "POST", f"repos/{REPO}/git/commits", "--input", "-"],
            json.dumps({"message": "BROTHERMAN v8 gated fight sequence: assert_gate PASS x4 key poses before render + negative controls FAIL, guard/jab/flex video proof, NOT APPROVED (owner Dec20 23:26)",
                        "tree": new_tree, "parents": [head]}))["sha"]
gh(["-X", "PATCH", f"repos/{REPO}/git/refs/heads/main", "--input", "-"],
   json.dumps({"sha": commit, "force": False}))
print("LANDED", commit, len(tree), "files, parent", head)
# read-back verify on origin/main
main_now = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
assert main_now == commit, (main_now, commit)
for p in (f"{BASE}/renders/brotherman-v8-gated-fight-proof.mp4",
          f"{BASE}/builds/jab/build-manifest.json",
          f"{BASE}/proof/gate-gated-fight.json",
          "docs/verbatim-log/cape-jones-gated-fight-dec20-2326.md"):
    rb = gh([f"repos/{REPO}/contents/{p}?ref={commit}"])
    print("READBACK", p, rb["sha"][:12], rb["size"])
comms = base64.b64decode(gh([f"repos/{REPO}/contents/AGENT_COMMS.md?ref={commit}"])["content"]).decode()
assert "GATED FIGHT BUILD Dec20 23:26" in comms
print("READBACK AGENT_COMMS ping present; origin/main ==", commit)
