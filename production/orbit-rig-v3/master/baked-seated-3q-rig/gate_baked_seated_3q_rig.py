#!/usr/bin/env python3
"""Gate baked seated 3Q rig-34 V6. FAIL blocks shipping; PASS != owner approval.
— Muse Cape (bake seated 3Q lane)"""
import os, json, hashlib, zipfile, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))
man = json.load(open(os.path.join(HERE, "baked-seated-3q-rig.json")))
fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name, detail)
    if not ok: fails.append(name)

pieces = man["baked"]["pieces"]
check("piece-count-19", len(pieces) == 19, str(len(pieces)))
for pid, p in pieces.items():
    data = open(os.path.join(HERE, p["file"]), "rb").read()
    src = subprocess.check_output(["git", "-C", REPO, "show", f"HEAD:{p['source_path']}"])
    if hashlib.sha256(data).hexdigest() != p["sha256"] or data != src:
        check(f"hash-{pid}", False)
check("hashes-byte-identical-source", not any(f.startswith("hash-") for f in fails))

bl = json.load(open(os.path.join(ROOT, "assets", "UNUSED-BLOCKLIST.json")))
hashes = set(bl.get("hashes", bl if isinstance(bl, list) else []))
if isinstance(bl, dict) and not hashes:
    for v in bl.values():
        if isinstance(v, list): hashes.update(x for x in v if isinstance(x, str))
check("blocklist-clean", not any(p["sha256"] in hashes for p in pieces.values()),
      f"blocklist {len(hashes)}")

# placements/pivots vs V6 builder constants (authority)
sys.path.insert(0, HERE)
import bake_seated_3q_rig as B
for pid, src, size, pivot, xy, rot, flip in B.DEFS:
    p = pieces[pid]
    ok = (p["render_size"] == list(size) and p["pivot_fraction"] == list(pivot)
          and p["seated_xy"] == list(xy) and p["seated_rot_deg"] == rot
          and p["flip_x"] == flip and p["source_path"] == src)
    if not ok: check(f"placement-{pid}", False)
check("placements-exact-v6", not any(f.startswith("placement-") for f in fails))
check("layer-order", man["baked"]["layer_order_back_to_front"] == [d[0] for d in B.DEFS])
check("cape-warp", man["baked"]["cape_warp"]["collar_dx"] == -10
      and man["baked"]["cape_warp"]["collar_dy"] == 20)
bp = man["baked"]["breathing_idle_preset"]
check("breathing-preset-toggleable", bp["toggleable"] is True and bp["frames"] == 48
      and bp["fps"] == 24 and bp["bob_amplitude_px"] == 3)

# seated render diff vs approved V6 pose (transparent)
approved = os.path.join(REPO, "cape-jones-rig/rig-34-locked-neck-v6-cape-collar-20261101"
                              "/poses/default-sitting-pose-locked-neck-v6-cape-collar-20261101.png")
if os.path.exists(approved):
    a = np.array(Image.open(approved).convert("RGBA")).astype(int)
    b = np.array(Image.open(os.path.join(ROOT, "proof/baked-seated-3q-rig/seated-baked.png"))
                 .convert("RGBA")).astype(int)
    diff = np.abs(a - b)
    # Owner 2026-12-25 thighR layer ON TOP of pelvis supersedes V6 layer there:
    # diff allowed only in that overlap bbox, frac tiny; everywhere else exact.
    m = diff.max(axis=2) > 8; ys, xs = np.where(m)
    confined = len(xs) == 0 or (xs.min() >= 700 and xs.max() <= 800 and ys.min() >= 730 and ys.max() <= 830)
    check("seated-render-vs-approved-v6", confined and (diff > 8).mean() < 0.001,
          f"max {diff.max()} frac>8 {(diff > 8).mean():.6f} diff_px {int(m.sum())} confined_owner_thighR_layer {confined}")
else:
    check("seated-render-vs-approved-v6", False, "approved pose not in sparse tree")

# preset on/off: off == baked seated exact; on frame12 differs (bob +3)
off = np.array(Image.open(os.path.join(ROOT, "proof/baked-seated-3q-rig/breathing-off-frame12.jpg")).convert("RGB")).astype(int)
on = np.array(Image.open(os.path.join(ROOT, "proof/baked-seated-3q-rig/breathing-on-frame12.jpg")).convert("RGB")).astype(int)
check("breathing-on-differs-off", np.abs(on - off).max() > 8,
      f"maxdiff {np.abs(on-off).max()}")
pose_off, bob_off = B.breathing_pose(12, on=False)
check("breathing-off-zero-offset", pose_off == {} and bob_off == 0)

fla = os.path.join(HERE, "cape-jones-baked-seated-3q.fla")
names = zipfile.ZipFile(fla).namelist()
check("fla-entries", len(names) == 19*2 + 2, str(len(names)))
for v in ["breathing-idle-toggle-on.mp4", "sit-to-stand-straight.mp4"]:
    p = os.path.join(ROOT, "proof/baked-seated-3q-rig", v)
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-count_frames", "-show_entries", "stream=nb_read_frames,r_frame_rate,width,height",
        "-of", "csv=p=0", p]).decode().strip()
    check(f"video-{v}", os.path.getsize(p) > 0, out)

lock = man["baked"].get("bake_all_lock", {})
check("bake-all-lock-present", lock.get("locked_base_main") == "94def025" and lock.get("canvas") == [1400, 1600])
check("lock-layer-order", lock.get("layer_order_back_to_front") == [d[0] for d in B.DEFS])
check("lock-anchors-seated", lock.get("joint_anchors_seated_world_px") == {k: list(v) for k, v in B.JOINT_ANCHORS.items()})
check("lock-anchors-standing-hip-knee", lock.get("joint_anchors_standing_world_px", {}).get("hipL") == [542.0, 567.0]
      and lock["joint_anchors_standing_world_px"].get("hipR") == [681.0, 591.0]
      and lock["joint_anchors_standing_world_px"].get("kneeR") == [707.1, 854.2],
      str(lock.get("joint_anchors_standing_world_px", {})))
check("lock-leg-shifts", lock.get("standing_leg_shifts_px") == {"thighL": [0.0, 25.0], "thighR": [-25.0, 25.0]})
check("lock-idle-preset", lock.get("breathing_idle_preset", {}).get("toggleable") is True
      and lock["breathing_idle_preset"].get("frames") == 48)
check("lock-mask-contact-zero", all(v == 0.0 for v in lock.get("mask_contact_audit_seated_px", {}).values())
      and all(v == 0.0 for v in lock.get("mask_contact_audit_stand_px", {}).values())
      and len(lock.get("mask_contact_audit_stand_px", {})) == 18)
dom = zipfile.ZipFile(fla).read("DOMDocument.xml").decode()
check("fla-timeline-19-layers-top-first", dom.count("<DOMLayer ") == 19
      and dom.index('name="handR"') < dom.index('name="cape"'))
print("GATE", "FAIL " + ",".join(fails) if fails else "PASS")
sys.exit(1 if fails else 0)
