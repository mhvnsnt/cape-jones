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

Raised 2026-12-18 (round 3):
 7. Toon + ink: the render tool keeps its cel-band and Freestyle ink pass,
    and Tripo's all-metallic materials are flattened so his own colours read
    (the Classic black head and boots stay black).
 8. One grade: the test shot goes through the approved Purple Lot v4 colour
    key (keyed plate, key_figure on BOTH Cape Jones and Pantera, purple rim,
    Level 5 finish), purple by default.
 9. Leo Man stands tall: his build carries a back-tilt posture layer and no
    leg/foot rest alignment (which tipped his paws onto their toes).
10. Test shot v2 (1280x720, 24 fps, 192 frames) is in the purple key: in
    every sampled frame at least PURPLE_FLOOR of the picture reads purple
    or near-black (same measure as the v4 floor).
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

# 7. toon + ink
rend = open(os.path.join(HERE, "render_pantera.py")).read()
for tok in ("use_freestyle", "CompositorNodeValToRGB", 'mi.default_value = 0.0', '"neutral"'):
    need(tok in rend, "render_pantera.py lost its toon/ink pass (%s)" % tok)
# 8. one grade, purple by default
for tok in ("import color_key as CK", 'else "purple"', "CK.key_figure(im", "CK.key_figure(fig", "CK.finish(", "CK.plate_for("):
    need(tok in comp, "test shot lost the v4 colour key (%s)" % tok)
# 9. Leo Man posture
leo = next((a for a in man["attires"] if a["id"] == "leo_man"), {})
need(leo.get("rest_align") is False and leo.get("posture_back_deg", {}).get("Chest", 0) >= 6,
     "leo_man: posture layer / no rest alignment missing from the manifest")
lr = os.path.join(SR, "reports", "leo_man.json")
if os.path.exists(lr):
    r = json.load(open(lr))
    need(r.get("aligned") == [] and r.get("posture_back_deg", {}).get("Chest", 0) >= 6,
         "leo_man: built rig lacks the posture layer or still rest-aligns legs/feet")
# 10. test shot v2 in the purple key
PURPLE_FLOOR = 0.95
V2 = os.path.join(proof, "pantera-test-shot-01-v2.mp4")
if not os.path.exists(V2):
    fails.append("proof missing: production/pantera-show/test-shot-01/pantera-test-shot-01-v2.mp4")
else:
    import subprocess
    import colorsys
    import numpy as np
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                                    "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames", "-of", "json", V2],
                                   capture_output=True, text=True, check=True).stdout)["streams"][0]
    need((pr["width"], pr["height"]) == (1280, 720), "v2 must be 1280x720")
    need(pr["r_frame_rate"] == "24/1", "v2 must be 24 fps")
    need(int(pr["nb_read_frames"]) == 192, "v2 must be 192 frames, has %s" % pr["nb_read_frames"])
    for f in (13, 61, 109, 145, 175):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.4f" % ((f - 0.5) / 24), "-i", V2, "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(720, 1280, 3).reshape(-1, 3)[::7] / 255.0
        ok = sum(1 for r_, g_, b_ in a for h, s_, v in [colorsys.rgb_to_hsv(r_, g_, b_)]
                 if v < 0.08 or (0.70 <= h <= 0.84 and s_ > 0.15))
        share = ok / len(a)
        need(share >= PURPLE_FLOOR, "v2 frame %d: %.1f%% purple (floor %.0f%%)" % (f, 100 * share, 100 * PURPLE_FLOOR))

if fails:
    print("PANTERA RIG GATE: FAIL")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("PANTERA RIG GATE: PASS (%d attires, default %s)" % (len(ids), man["default"]))
