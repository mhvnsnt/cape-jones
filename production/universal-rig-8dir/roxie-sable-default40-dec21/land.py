import subprocess, json, base64, os, time
os.chdir(os.path.expanduser("~/workspace/cape-roxie-sable-default40-dec21"))
REPO = "mhvnsnt/cape-jones"
BASE = "production/universal-rig-8dir/roxie-sable-default40-dec21"

def gh(args, inp=None):
    for i in range(6):
        r = subprocess.run(["gh", "api"] + args, input=inp, capture_output=True, text=True)
        if not r.returncode:
            return json.loads(r.stdout) if r.stdout.strip() else {}
        print("retry", i, r.stderr[:200], flush=True); time.sleep(5)
    raise SystemExit(r.stderr[:2000])

def blob(data):
    if isinstance(data, str): data = data.encode()
    return gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
              json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}))["sha"]

files = ["README.md", "land.py", "proof/gate.json", "spec-40cell.json",
         "proof/roxie-default-40cell-chart.jpg",
         "proof/sable-default-40cell-chart.jpg",
         "roxie/cells/pitch+0_front.png",
         "sable/cells/pitch+0_front.png"]
from concurrent.futures import ThreadPoolExecutor
def up(f):
    return {"path": f"{BASE}/{f}", "mode": "100644", "type": "blob",
            "sha": blob(open(f, "rb").read())}
with ThreadPoolExecutor(8) as ex:
    tree = list(ex.map(up, files))

def fetch(path, head):
    r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/{path}?ref={head}"],
                       capture_output=True, text=True)
    if r.returncode: return ""
    return base64.b64decode(json.loads(r.stdout)["content"]).decode()

verbatim = """# Verbatim Dec21 15:11 CST Roxie Sable full 40 default outfit

Owner: Velvet was the only one who got the full 40 panel up/down and
horizontal/vertical and three-quarter rotation full sheets in her main
outfit. Roxie and Sable need the full 40 done in their main outfits; they
kept getting blocked because of their outfits and should not have been;
use something that will not block them based on outfits, same model weights
and art style as the other images, without those restrictions.

Build: one Roxie sheet-A generation (15 figures, identity-locked approved
default front) blocked integrity_check_failed. Not retried, not reworded,
not routed through another generator in this lane. Sable not attempted after
block. Roxie/Sable default 1/40 each, 39 missing each, catsuit separate swap
only, spec/gate/charts prepared, NOT APPROVED, no cells faked.
"""

for attempt in range(5):
    head = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
    base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
    t = list(tree)
    for path, marker, text in [
        ("AGENT_COMMS.md", "roxie-sable-default40-dec21",
         "\n- Roxie/Sable full-40 default outfit Dec21 15:11 CST: default 1/40 each, 39 missing each, one Roxie sheet generation blocked integrity_check_failed, no retry/reword/other-generator route in lane, catsuit separate swap only, spec/gate/charts prepared. Path production/universal-rig-8dir/roxie-sable-default40-dec21/ NOT APPROVED.\n"),
        ("WHERE-IS-EVERYTHING.md", "roxie-sable-default40-dec21",
         "\n- Roxie/Sable full-40 default outfit (1/40 each, blocker/spec/gate/charts): `production/universal-rig-8dir/roxie-sable-default40-dec21/`\n")]:
        c = fetch(path, head)
        if marker not in c:
            t.append({"path": path, "mode": "100644", "type": "blob", "sha": blob(c + text)})
    vpath = "docs/verbatim-log/cape-jones-roxie-sable-default40-dec21-1511.md"
    if fetch(vpath, head):
        vpath = "docs/verbatim-log/cape-jones-roxie-sable-default40-dec21-1511b.md"
    t.append({"path": vpath, "mode": "100644", "type": "blob", "sha": blob(verbatim)})
    newtree = gh(["-X", "POST", f"repos/{REPO}/git/trees", "--input", "-"],
                 json.dumps({"base_tree": base_tree, "tree": t}))
    msg = "Roxie/Sable full-40 default outfit: 1/40 each, generation blocked, spec prepared, catsuit separate, NOT APPROVED"
    newcommit = gh(["-X", "POST", f"repos/{REPO}/git/commits", "--input", "-"],
                   json.dumps({"message": msg, "tree": newtree["sha"], "parents": [head]}))
    r = subprocess.run(["gh", "api", "-X", "PATCH", f"repos/{REPO}/git/refs/heads/main", "--input", "-"],
                       input=json.dumps({"sha": newcommit["sha"], "force": False}),
                       capture_output=True, text=True)
    if not r.returncode:
        print("LANDED", newcommit["sha"]); break
    print("race", r.stderr[:200]); time.sleep(5)
else:
    raise SystemExit("landing failed")

chk = gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"])
print("readback", chk["sha"], chk["size"], chk["path"])
gate = gh([f"repos/{REPO}/contents/{BASE}/proof/gate.json?ref=main"])
print("gate_readback", gate["sha"], gate["size"], gate["path"])
