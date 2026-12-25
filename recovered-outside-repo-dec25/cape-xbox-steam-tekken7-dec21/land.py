#!/usr/bin/env python3
import base64, json, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).parent
REPO = "mhvnsnt/cape-jones"

def gh(args, inp=None, raw=False):
    cmd = ["gh", "api"] + args
    if raw:
        cmd += ["-H", "Accept: application/vnd.github.raw"]
    p = subprocess.run(cmd, input=inp, capture_output=True)
    if p.returncode != 0:
        sys.exit(f"gh api {args} failed: {p.stderr.decode()[:500]}")
    return p.stdout

def gh_json(args, payload=None):
    inp = json.dumps(payload).encode() if payload is not None else None
    extra = ["--input", "-"] if payload is not None else []
    return json.loads(gh(args + extra, inp=inp))

def blob(data: bytes):
    return gh_json([f"repos/{REPO}/git/blobs", "-X", "POST"],
                   {"content": base64.b64encode(data).decode(), "encoding": "base64"})["sha"]

files = {
    "docs/XBOX-STEAM-TEKKEN7-INVENTORY-DEC21.md": (ROOT / "XBOX-STEAM-TEKKEN7-INVENTORY-DEC21.md").read_bytes(),
    "production/tekken7-xbox-steam-dec21/manifest.json": (ROOT / "manifest.json").read_bytes(),
    "production/tekken7-xbox-steam-dec21/proof/tekken7-held-bank-stills-sheet.png": (ROOT / "proof/tekken7-held-bank-stills-sheet.png").read_bytes(),
    "production/tekken7-xbox-steam-dec21/proof/dnc-bank-on-pantera-proof.mp4": (ROOT / "proof/dnc-bank-on-pantera-proof.mp4").read_bytes(),
}
for name, note in [
    ("AGENT_COMMS.md", "\n- Dec 21 02:58 CST Xbox/Steam inventory + Cape Tekken 7 shared/held extracted-decrypted material landed: docs/XBOX-STEAM-TEKKEN7-INVENTORY-DEC21.md + production/tekken7-xbox-steam-dec21/ (manifest + proof). Saved Steam + live.com sign-ins verified metadata-only; live signed-in enumeration is parent/main browser route, agent-clicked. Tekken 7 owned on Steam vil3m app 389730; held banks kin/common/dnc verified on main; GRE 58 rotsm banks + decrypted pakchunk0/1 verified; DepotDownloader selective pak pull pending Steam Mobile approval. Nothing held hostage.\n"),
    ("WHERE-IS-EVERYTHING.md", "\n- Xbox/Steam inventory + Tekken 7 held material Dec 21: `docs/XBOX-STEAM-TEKKEN7-INVENTORY-DEC21.md`, pack `production/tekken7-xbox-steam-dec21/` (manifest.json, proof stills + dnc-on-Pantera video). Banks: `production/animation/banks/` kinrotsm.arc/common.arc/dncrotsm.arc.\n"),
]:
    cur = gh([f"repos/{REPO}/contents/{name}?ref=main"], raw=True)
    if note.strip().encode()[:60] not in cur:
        files[name] = cur + note.encode()

for attempt in range(3):
    head = gh_json([f"repos/{REPO}/commits/main"])
    base_sha, base_tree = head["sha"], head["commit"]["tree"]["sha"]
    tree = [{"path": p, "mode": "100644", "type": "blob", "sha": blob(d)} for p, d in files.items()]
    new_tree = gh_json([f"repos/{REPO}/git/trees", "-X", "POST"],
                       {"base_tree": base_tree, "tree": tree})["sha"]
    commit = gh_json([f"repos/{REPO}/git/commits", "-X", "POST"],
                     {"message": "Xbox/Steam inventory + Cape Tekken 7 held material Dec21: saved signins, shared banks verified, proof pack",
                      "tree": new_tree, "parents": [base_sha]})["sha"]
    try:
        gh_json([f"repos/{REPO}/git/refs/heads/main", "-X", "PATCH"],
                {"sha": commit, "force": False})
        print("LANDED", commit, "base", base_sha)
        break
    except SystemExit:
        if attempt == 2:
            raise
        print("ref moved, retry", attempt)
# read-back verify
for p in files:
    info = gh_json([f"repos/{REPO}/contents/{p}?ref=main"])
    print("VERIFY", p, info["size"], info["sha"][:12])
