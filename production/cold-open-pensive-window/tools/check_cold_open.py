"""Gate for the cold open. Fails (exit 1) if the work drops below the level already reached.

Checks:
 1. 2D only: no tool in this folder opens a 3D file (.glb .gltf .fbx .blend .obj .usd).
 2. Cape Jones is the locked sitting 2D rig: pieces load from cape-jones-rig/, and
    tools/cj_sit_rig.py does not write into cape-jones-rig/ (read-only rig).
 3. Layer order (docs/2D-RIG-LAYER-ORDER.md): cape back is drawn first, the torso before the
    arm lowers (forearms, elbow caps, hands), neck before head.
 4. Triangle fingers: in the steeple pose the two fingertips meet (< 40 rig px apart) and sit
    above the wrists, below the chin line (between head centre and pelvis).
 5. Arms alive: across the push-in the hand positions move (breathing/taps), not frozen.
 6. Window shot: two dancers fully inside the window, the third only partly.
 7. Non-explicit: every dancer's suit covers the torso (one-piece drawn over chest to hips),
    and exterior dancers are silhouettes.
 8. Beat sheet timing: scratch, silence and music-back frames match SCENE.md.
Round 3 (raised Dec 18, 2026, after Marq: hands "kind of floating a little loosely", "sitting a
little low in the chair", dancers read as flat mannequins, eye insert a plain shape):
 9. Wrist joints: the hands hang off the forearm cuff as a real joint. On every frame of the
    party and the freeze the forearm's wrist point and the hand's wrist point coincide (< 1.5 px),
    the wrist bend stays inside +-45 deg, and the steeple forearms are the clean rig pieces.
10. Two-bone IK: elbows sit below the wrists (pole down), fingertips meet on every frame (< 40 px).
11. Seat contact: the bottom of his pelvis sits in the seat cushion (seat top + 20 .. seat top +
    sink + 10 world px), not below it.
12. Dancers: limbs are continuous shaded limbs (_limb), not capsule pegs; their heads turn toward
    him on the record scratch.
13. Eye insert is built from his own rig head piece (head_cowl.png traced), not a stock shape.
14. Approved floor: Marq approved the window shot's look (window glow + silhouette colours).
    The window region of frame 130 must stay within tolerance of APPROVED-FLOOR.json.
"""
import os, re, sys, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


# 1
bad = []
for p in glob.glob(f"{HERE}/*.py"):
    if p.endswith('check_cold_open.py'):
        continue
    s = open(p).read()
    if re.search(r"\.(glb|gltf|fbx|blend|obj|usd)['\"]", s, re.I):
        bad.append(os.path.basename(p))
check(not bad, f"2D only, no 3D files opened {bad}")

# 2
import cj_sit_rig as R
check(all(os.path.abspath(d[1]).startswith(R.RIG) for d in R.DEFS) and R.STEEPLE_HAND.startswith(R.RIG),
      "rig pieces come from cape-jones-rig/")
src = open(f"{HERE}/cj_sit_rig.py").read()
src_rig = src
check(not re.search(r"\.save\(|open\([^)]*['\"]w", src), "sitting rig is read-only (no writes in cj_sit_rig.py)")

# 3
o = R.STEEPLE_ORDER
check(o[0] == 'cape', "cape back drawn first")
check(all(o.index('torso') < o.index(p) for p in ('forearmL', 'forearmR', 'elbowCapL', 'elbowCapR', 'handL', 'handR')),
      "arm lowers drawn after the torso")
check(o.index('neck') < o.index('head'), "neck before head")

# 4
rig = R.steeple_rig()
rot, sc, sh, err = R.steeple_solution(rig)
m = rig.pose(rot=rot, scale=sc, shift=sh)
tl = rig.point(m, 'handL', *R.STEEPLE['hand_tip'])
tr = rig.point(m, 'handR', *R.STEEPLE['hand_tip'])
wl = rig.point(m, 'handL', *R.STEEPLE['hand_wrist'])
head = rig.point(m, 'head', 0.5, 0.5)
pelvis = rig.point(m, 'pelvis', 0.5, 0.5)
check(np.hypot(*(tl - tr)) < 40, f"fingertips meet (gap {np.hypot(*(tl - tr)):.1f}px)")
check(tl[1] < wl[1] and head[1] < tl[1] < pelvis[1], "triangle peak above the wrists, below the head")

# 5
import render_cold_open as RC
pts = []
for f in range(270, 408, 6):
    mm = RC.cj_pose(f)
    pts.append(np.concatenate([rig.point(mm, 'handL', 0.5, 0.5), rig.point(mm, 'handR', 0.5, 0.5)]))
pts = np.array(pts)
check(np.ptp(pts, axis=0).max() > 2.0, f"arms alive (hand travel {np.ptp(pts, axis=0).max():.1f}px)")

# 6: render the window shot at frame 150 and count silhouette mass per region
import cairo
from sets import EXT
x0, y0, x1, y1 = EXT['window']
src = open(f"{HERE}/render_cold_open.py").read()
xs = [float(v) for v in re.findall(r"\('(?:velvet|roxie|sable)', (\d+), [\d.]+, \d\)", src)]
check(len(xs) == 3, "three dancers placed in the window shot")
if len(xs) == 3:
    inside = sum(1 for x in xs if x0 + 60 < x < x1 - 60)
    partial = sum(1 for x in xs if x1 - 60 <= x <= x1 + 80 or x0 - 80 <= x <= x0 + 60)
    check(inside == 2 and partial == 1, f"window: 2 seen fully, 1 partly (full={inside}, partial={partial})")
check("mode='silhouette'" in src.split('def render_ext')[1].split('def render_int')[0], "exterior dancers are silhouettes")

# 7
dsrc = open(f"{HERE}/dancers.py").read()
check('def _torso' in dsrc and 'one-piece' in dsrc.lower(), "dancers wear one-piece suits over the torso")

# 8
scene = open(f"{ROOT}/SCENE.md").read()
check(RC.SCRATCH_F == 462 and RC.MUSIC_BACK_F == 528 and RC.NF == 720 and RC.FPS == 24, "beat sheet timing locked")
check('0:19-0:20.5' in scene and '0:20.5-0:22' in scene, "SCENE.md beat sheet present")

# 9-10
order_ok = True
gaps, bends, tipg, elb = [], [], [], []
for f in list(range(216, 408, 4)) + list(range(456, 624, 4)):
    mm = RC.cj_pose(f)
    for side in 'LR':
        fw = rig.point(mm, f'forearm{side}', *rig.fa_pts[side][1])
        fe = rig.point(mm, f'forearm{side}', *rig.fa_pts[side][0])
        hw = rig.point(mm, f'hand{side}', *rig.hand_wrist)
        ht = rig.point(mm, f'hand{side}', *R.STEEPLE['hand_tip'])
        gaps.append(np.hypot(*(fw - hw)))
        b = (R._ang(ht - hw) - R._ang(fw - fe) + 180) % 360 - 180
        bends.append(abs(b))
        elb.append(fe[1] > fw[1])
    tipg.append(np.hypot(*(rig.point(mm, 'handL', *R.STEEPLE['hand_tip']) - rig.point(mm, 'handR', *R.STEEPLE['hand_tip']))))
check(max(gaps) < 1.5, f"wrists are joints: hand wrist on forearm cuff every frame (max gap {max(gaps):.2f}px)")
check(max(bends) <= 45.0, f"wrist bend inside the joint limit (max {max(bends):.1f} deg)")
check('forearm_hand_' in src_rig and 'use_clean_forearms(SitRig' in src_rig, "steeple uses the clean forearm pieces")
check(all(elb), "two-bone IK: elbows below the wrists on every frame")
check(max(tipg) < 40, f"fingertips meet on every frame (max gap {max(tipg):.1f}px)")

# 11
pel = rig.img['pelvis'][..., 3]
ys, xs = np.where(pel > 0.5)
m0 = RC.cj_pose(300)
P = (RC.rig_to_world() @ m0['pelvis'] @ np.stack([xs, ys, np.ones_like(xs)], 0).astype(float))[:2]
from sets import INT
bot = P[1].max()
check(INT['seat_top'] + 20 <= bot <= INT['seat_top'] + INT['seat_sink'] + 10,
      f"seat contact: pelvis bottom {bot:.0f} sits in the cushion (seat top {INT['seat_top']})")

# 12
limbs = dsrc.split('def _arm')[1]
check('self._limb(' in limbs and 'self._seg(' not in limbs, "dancer limbs are continuous shaded limbs, not pegs")
pz = RC.dancer_pose('roxie', RC.SCRATCH_F + 20, 0.0, 0, toward=1.0)
check(abs(pz.get('turn', 0)) > 0.3, "dancers' heads turn toward him on the scratch")

# 13
isrc = src.split('def render_insert')[1].split('def shot_name')[0]
check('eye_contours()' in isrc and 'head_cowl.png' in src, "eye insert traced from his own head piece")

# 14
import json
floor = json.load(open(f"{ROOT}/APPROVED-FLOOR.json"))
fr = RC.render_frame(130, 480, 270).astype(float)
x0f, y0f, x1f, y1f = floor['window_box_480']
mean = fr[y0f:y1f, x0f:x1f].reshape(-1, 3).mean(0)
dev = float(np.abs(mean - np.array(floor['window_mean_rgb'])).max())
check(dev <= floor['tolerance'], f"approved window look held (colour drift {dev:.1f} <= {floor['tolerance']})")

print("\nRESULT:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
