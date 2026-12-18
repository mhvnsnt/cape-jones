"""Pantera show rig gate (no Blender needed). Fails on any regression below
the floor set 2026-12-18 (round 1). Run: python3 tools/show/pantera/check_pantera_rig.py

Floor:
 1. The manifest lists six attires and the default is the Classic look
    (purple tights, black mask), per Marq.
 2. Every attire's built report shows skin weight on every core deform bone:
    hips, spine, chest, neck, head, both clavicles, arms, forearms, hands,
    thighs, shins, feet. Toe bones may be empty only where the manifest says
    the source toe bone is reversed (it sits at the heel).
 3. Natural full-body motion, measured on the baked show clips: in the intro,
    win and stance clips the hips, spine, chest, both clavicles and both upper
    arms each turn at least the floor angle. No elbow-only motion.
 4. Every attire carries at least 25 baked King clips (most moves).
 5. Nothing drawn on screen by these tools may name Alisa, Western Heart or
    Tekken, and the test shot draws no text at all.
 6. The test shot proof exists: 192 frames' contact sheet and the mp4.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SR = os.path.join(REPO, "characters", "pantera", "show-rig")
fails = []


def need(ok, msg):
    if not ok:
        fails.append(msg)


man = json.load(open(os.path.join(SR, "pantera_attires.json")))
ids = [a["id"] for a in man["attires"]]
need(len(ids) == 6, "manifest must list 6 attires, has %d" % len(ids))
need(man.get("default") == "classic", "default attire must be classic (Marq's default look)")

CORE = ["Hips", "Spine", "Chest", "Neck", "Head"] + [s + p for s in ("Left", "Right") for p in (
    "Shoulder", "Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot", "ToeBase")]
FLOOR_DEG = {"Hips": 10, "Spine": 10, "Chest": 10, "LeftShoulder": 8, "RightShoulder": 8,
             "LeftArm": 25, "RightArm": 25}
MOTION_CLIPS = ["intro_a", "win_a", "neutral"]

for at in man["attires"]:
    rp = os.path.join(SR, "reports", at["id"] + ".json")
    if not os.path.exists(rp):
        fails.append("%s: no build report (%s)" % (at["id"], os.path.relpath(rp, REPO)))
        continue
    r = json.load(open(rp))
    mp = r["map"]
    w = r["weights_after"]
    for j in CORE:
        b = mp.get(j)
        if b is None:
            fails.append("%s: no bone for %s" % (at["id"], j))
            continue
        if w.get(b, 0) == 0:
            if j.endswith("ToeBase") and at.get("toe_bone_reversed"):
                continue
            fails.append("%s: %s (%s) has no skin weight - it would not move the mesh" % (at["id"], j, b))
    need(len(r["clips"]) >= 25, "%s: only %d clips baked (floor 25)" % (at["id"], len(r["clips"])))
    for c in MOTION_CLIPS:
        if c not in r["clips"]:
            fails.append("%s: clip %s missing" % (at["id"], c))
            continue
        turn = r["clips"][c]["max_world_turn_deg"]
        for j, fl in FLOOR_DEG.items():
            if turn.get(j, 0) < fl:
                fails.append("%s/%s: %s turns %.1f deg < floor %d (stiff)" % (at["id"], c, j, turn.get(j, 0), fl))

BAN = re.compile(r"alisa|western\s*heart|tekken", re.I)
for a in man["attires"]:
    need(not BAN.search(a["name"]), "attire display name %r names a banned word" % a["name"])
comp = open(os.path.join(HERE, "comp_pantera_test_shot.py")).read()
need(".text(" not in comp and "ImageFont" not in comp, "test shot must draw no on-screen text")

proof = os.path.join(REPO, "production", "pantera-show", "test-shot-01")
for f in ("pantera-test-shot-01.mp4", "contact-sheet.png"):
    need(os.path.exists(os.path.join(proof, f)), "proof missing: production/pantera-show/test-shot-01/" + f)

if fails:
    print("PANTERA RIG GATE: FAIL")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("PANTERA RIG GATE: PASS (%d attires, default %s)" % (len(ids), man["default"]))
