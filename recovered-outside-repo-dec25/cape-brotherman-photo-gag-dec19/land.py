import subprocess, json, base64, glob
REPO = "mhvnsnt/cape-jones"
BASE = "production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me"
def gh(args, inp=None):
    r = subprocess.run(["gh", "api"] + args, input=inp, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[:2000])
    return json.loads(r.stdout) if r.stdout.strip() else {}
head = gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
base_tree = gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
files = ["build_scene.py", "README.md", "timeline.json", "proof-contact-sheet.jpg",
         "brotherman-this-used-to-be-me.mp4", "voice/voices.json", "voice/gen_voice.py"] + \
        sorted(glob.glob("voice/line*_brotherman.wav")) + \
        sorted(glob.glob("voice/line*_am_fenrir.wav")) + \
        sorted(glob.glob("voice/line*_am_adam.wav"))
tree = []
for f in files:
    data = open(f, "rb").read()
    blob = gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
              json.dumps({"content": base64.b64encode(data).decode(), "encoding": "base64"}))
    tree.append({"path": f"{BASE}/{f}", "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print(f, len(data), flush=True)
reg = gh([f"repos/{REPO}/contents/docs/APPROVAL-REGISTRY.md"])
content = base64.b64decode(reg["content"]).decode()
content += ("\n- BROTHERMAN voice (Kokoro am_onyx promo, original 80s wrestler "
            "performance, not a real-person clone claim) + 'this used to be me' "
            "photo gag scene: NOT APPROVED pending owner ear pick and verdict, "
            "Dec 19 2026 19:07 CST order. Path "
            "production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/\n")
blob = gh(["-X", "POST", f"repos/{REPO}/git/blobs", "--input", "-"],
          json.dumps({"content": base64.b64encode(content.encode()).decode(), "encoding": "base64"}))
tree.append({"path": "docs/APPROVAL-REGISTRY.md", "mode": "100644", "type": "blob", "sha": blob["sha"]})
newtree = gh(["-X", "POST", f"repos/{REPO}/git/trees", "--input", "-"],
             json.dumps({"base_tree": base_tree, "tree": tree}))
newcommit = gh(["-X", "POST", f"repos/{REPO}/git/commits", "--input", "-"],
               json.dumps({"message": "BROTHERMAN promo voice + this used to be me photo gag scene",
                           "tree": newtree["sha"], "parents": [head]}))
gh(["-X", "PATCH", f"repos/{REPO}/git/refs/heads/main", "--input", "-"],
   json.dumps({"sha": newcommit["sha"], "force": False}))
print("LANDED", newcommit["sha"], "files", len(tree))
