#!/usr/bin/env python3
import base64, json, subprocess, sys

REPO = "mhvnsnt/cape-jones"
def api(method, path, payload=None):
    cmd = ["gh", "api", "-X", method, path]
    inp = None
    if payload is not None:
        cmd += ["--input", "-"]; inp = json.dumps(payload)
    r = subprocess.run(cmd, input=inp, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{method} {path}: {r.stderr.strip()[:400]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}
def get(path):
    d = api("GET", f"repos/{REPO}/contents/{path}")
    return base64.b64decode(d["content"]).decode()

REGISTRY = """# Rig approval status Dec 20 2026 (updated 12:56 CST)

Owner rule Dec 20 10:06 CST: if owner says good / this is the good one /
this is the one we go with, that is the most recent approved highest-level
version. No waiting for approvals on old versions; old versions are
SUPERSEDED automatically.

Owner Dec 20 12:56 CST, on intro v5: "that's good it looks good. And all
the rigs look good... you got rid of the invisible square crop window...
they look like the approved rigs... hand and scaling is doing good. Make
sure you save that corrected rigging for his hand scale and the pointing
hand and all that improved stuff all the fixed defects... save that as
the new approved rigs for them. So we're only using the approved rigs
for them and not regressing to any of the broken ones."

## Approved highest version (use ONLY these, no re-approval, no regress)
- BROTHERMAN rig v16 APPROVED (Dec 20 12:56 CST, bae5cf2aa5c8):
  `production/2d-parking-lot/brotherman-fla/full-gp-v16/` - point hand
  scale parity 1.306 (baby hand fixed), wrist flush under tape, gate all
  hand types/poses, no crop window, border alpha 0. v1-v15 SUPERSEDED.
- AfroBeatz rig v7 APPROVED (Dec 20 12:56 CST, 1a48af312270):
  `production/characters/afrobeatz/rig-v7/` - wrist-flush sensed
  attachment, hand scale canonical, face v5 approved form exact,
  chain+blade present, no crop window. v1-v6 SUPERSEDED as rigs
  (v5 face form lives inside v7 exact).
- Intro scene v5 APPROVED (Dec 20 12:56 CST, f5cae500a6d2):
  `production/scenes/afrobeatz-intro-v5/` BROTHERMAN v16 + AfroBeatz v7.
  Intro v1-v4 SUPERSEDED (v4 was approved test clip, replaced by v5).
- Sable golden rig APPROVED, only rig for her (Dec 20 12:44 CST "perfect
  now we save this as the only rig we use for her", c4cde47d416b):
  `production/cold-open-pensive-window/rigs-golden/sable/rig.py` - eye
  auto-placement (no four eyes) + sensed elbows, forearm behind bicep.
  Chowder outfit texture attached to dancer models by default (lane).
- Velvet golden rig APPROVED PERFECT (Dec 19 05:00 CST)
- Roxie golden rig APPROVED PERFECT (Dec 19 05:01 CST)
- Cape Jones 2D approved rig (cold open, fight v2, photo gag scenes)
- BROTHERMAN "this used to be me" scene + funny voice APPROVED LOCKED
  (Dec 19 22:16 CST, c985eb60); scene movement = baseline. Rebuilds of
  that scene use v16 rig, scene/voice themselves unchanged.
- AfroBeatz concept APPROVED (Dec 19 20:04 CST); draft song voice kept
  (V3 mix lead); Pop Smoke/RZA zones REJECTED Dec 20 01:15 CST.
- Cape Jones masculine walk APPROVED PERFECT new default 3D
  (Dec 19 17:22 CST, d219e0c0)
- Cold-open Pensive Window v6 APPROVED base (Dec 19 19:33 CST)

## Pending owner verdict (only these wait)
- Jerome rig v3 no-crop (9a22561a62ee) + concept sheet v3
- Cold-open title-card fade cut on approved v6 (860dda38a29c)
- Sunset Punch improved rigs/cards 90s (d78ab1d2754e)
- Round8 fight/swap/cape, fight v2, dnc bank, dojo stage, Spawn grade
  play-test (older lanes, unchanged by this update)

## Superseded, do not use, do not re-present as current
BROTHERMAN rig v1-v15; AfroBeatz rig v1-v6; intro scene v1-v4;
Jerome rig v1/v2 render; dancers rig v3/v4; cold-open upgraded cut
8988de3b; Jerome concept v1/v2.

## Next work (keep working, approved rigs only)
1. New scenes on BROTHERMAN v16 + AfroBeatz v7 + Sable/Velvet/Roxie
   approved rigs; voice-context law (understand actual lines first).
2. Jerome verdict, then Jerome scene on approved rigs.
3. Cold-open re-render on fixed Sable once v6 builder recovered/rebuilt.
4. Sunset Punch verdict, then dialogue/audio or Ep3/4 decision.
5. Lock holes: BROTHERMAN junction samples to zero in strict gate,
   Jerome numeric gate fields, CI workflow scope.
"""

def build_files():
    files = {}
    files["docs/RIG-APPROVAL-STATUS-DEC20.md"] = REGISTRY

    p = "production/scenes/afrobeatz-intro-v5/README.md"; t = get(p)
    t = t.replace("Supersedes intro v4 point hand only; v4 approval stands for the test clip.\nNOT APPROVED pending owner verdict on v5 point fix.",
      "APPROVED Dec 20 12:56 CST: owner said intro v5 and all rigs look good,\nno invisible square crop window, hand scaling good; save corrected hand\nscale/pointing hand as the new approved rigs, only approved rigs used,\nnever regress to broken ones. Intro v1-v4 SUPERSEDED by v5.")
    files[p] = t

    p = "production/characters/afrobeatz/rig-v7/README.md"; t = get(p)
    t = t.replace("# AfroBeatz rig v7 CANDIDATE (owner Dec 20 2026 10:03 CST)",
                  "# AfroBeatz rig v7 APPROVED (owner Dec 20 2026 12:56 CST)")
    t = t.replace("NOT APPROVED pending owner verdict; v6 supersedes only on approval.",
      "APPROVED highest version Dec 20 12:56 CST (intro v5 verdict: rigs look\ngood, no crop window, hand scaling good). v1-v6 SUPERSEDED; use v7 only.")
    files[p] = t

    p = "production/2d-parking-lot/brotherman-fla/full-gp-v16/README-v16.md"; t = get(p)
    t = t.replace("NOT APPROVED pending owner verdict; v15 superseded only on approval.",
      "APPROVED highest version Dec 20 12:56 CST (intro v5 verdict: point hand\nand hand scaling good, no crop window). v1-v15 SUPERSEDED; use v16 only.")
    files[p] = t

    p = "WHERE-IS-EVERYTHING.md"; t = get(p)
    t = t.replace("| BROTHERMAN introduces AfroBeatz v4 (mp4, approved test clip) | `production/scenes/afrobeatz-intro-v4/` | APPROVED test clip | `f52fbf6d5980` |",
      "| BROTHERMAN introduces AfroBeatz v5 (mp4) | `production/scenes/afrobeatz-intro-v5/` | APPROVED Dec 20 12:56 CST | `f5cae500a6d2` |\n| BROTHERMAN introduces AfroBeatz v4 (mp4, test clip) | `production/scenes/afrobeatz-intro-v4/` | SUPERSEDED by v5 | `f52fbf6d5980` |")
    t = t.replace("| BROTHERMAN v16 (newest) | `production/2d-parking-lot/brotherman-fla/full-gp-v16/` | pending verdict | `bae5cf2aa5c8` |",
                  "| BROTHERMAN v16 | `production/2d-parking-lot/brotherman-fla/full-gp-v16/` | APPROVED Dec 20 12:56 CST, use only | `bae5cf2aa5c8` |")
    t = t.replace("| BROTHERMAN v15 | `production/2d-parking-lot/brotherman-fla/full-gp-v15/` | superseded by v16 lane | `d4977f54a1e4` |",
                  "| BROTHERMAN v15 | `production/2d-parking-lot/brotherman-fla/full-gp-v15/` | SUPERSEDED by v16 | `d4977f54a1e4` |")
    t = t.replace("| AfroBeatz v7 (wrist-flush; face v5 form exact) | `production/characters/afrobeatz/rig-v7/` | pending verdict | `1a48af312270` |",
                  "| AfroBeatz v7 (wrist-flush; face v5 form exact) | `production/characters/afrobeatz/rig-v7/` | APPROVED Dec 20 12:56 CST, use only | `1a48af312270` |")
    t = t.replace("| Sable (eye fix + elbow/forearm-behind-bicep at rig source) | `production/cold-open-pensive-window/rigs-golden/sable/rig.py` | pending verdict | `c4cde47d416b` |",
                  "| Sable (eye fix + elbow/forearm-behind-bicep at rig source) | `production/cold-open-pensive-window/rigs-golden/sable/rig.py` | APPROVED only rig Dec 20 12:44 CST | `c4cde47d416b` |")
    t = t.replace("""- Intro scene v5 (BROTHERMAN point-hand fix): rendering in a local lane at
  verification time, not yet on main. v4 approved test clip is on main.
""", "")
    files[p] = t

    p = "AGENT_COMMS.md"; t = get(p)
    if "12:56 CST" not in t:
        t = t.rstrip() + """

## 2026-12-20 12:56 CST - APPROVED RIGS LOCKED: BROTHERMAN v16, AfroBeatz v7, intro v5
Owner verdict on intro v5: good, all rigs look good, invisible square
crop window gone, hand scaling good. Save corrected hand scale/pointing
hand as the new approved rigs; only approved rigs used, never regress
to broken ones. BROTHERMAN v16 (bae5cf2aa5c8) and AfroBeatz v7
(1a48af312270) are APPROVED highest; v1-v15 / v1-v6 SUPERSEDED.
Intro v5 (f5cae500a6d2) APPROVED; intro v1-v4 SUPERSEDED.
Sable approved only rig Dec 20 12:44 CST. Registry:
docs/RIG-APPROVAL-STATUS-DEC20.md. Keep working: new scenes on approved
rigs only, voice-context law, Jerome/Sunset/title-card verdicts next.
"""
    files[p] = t
    return files

for attempt in range(5):
    head = api("GET", f"repos/{REPO}/branches/main")["commit"]["sha"]
    base_tree = api("GET", f"repos/{REPO}/git/commits/{head}")["tree"]["sha"]
    files = build_files()
    tree = []
    for path, content in files.items():
        blob = api("POST", f"repos/{REPO}/git/blobs",
                   {"content": base64.b64encode(content.encode()).decode(), "encoding": "base64"})
        tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    new_tree = api("POST", f"repos/{REPO}/git/trees", {"base_tree": base_tree, "tree": tree})["sha"]
    msg = ("APPROVED Dec20 12:56 CST: BROTHERMAN v16 + AfroBeatz v7 + intro v5 "
           "approved highest rigs/scene, broken versions superseded, approved only\n\n"
           "Owner: intro v5 good, all rigs look good, invisible square crop window "
           "gone, hand scaling good; save corrected hand scale/pointing hand as new "
           "approved rigs, only approved rigs, never regress to broken ones. "
           "Registry, rig READMEs, intro README, WHERE-IS-EVERYTHING, AGENT_COMMS updated. "
           "Sable approved only rig Dec20 12:44 recorded. Next work listed in registry.")
    commit = api("POST", f"repos/{REPO}/git/commits",
                 {"message": msg, "tree": new_tree, "parents": [head]})["sha"]
    try:
        api("PATCH", f"repos/{REPO}/git/refs/heads/main", {"sha": commit, "force": False})
        print("LANDED", commit, "parent", head); break
    except RuntimeError as e:
        print("retry", attempt, e); continue
else:
    sys.exit("FAILED to land after retries")
