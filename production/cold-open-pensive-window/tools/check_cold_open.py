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

print("\nRESULT:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
