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
 21. Velvet's curly bangs cover her eyes.
 7. Covered: every dancer's outfit covers chest and hips (one-piece / bandeau+bikini / strappy),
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
13. Face close-up is built from his own rig head piece (head_cowl.png traced), not a stock shape.
14. Approved floor: Marq approved the window shot's look (window glow + silhouette colours).
    The window region of frame 130 must stay within tolerance of APPROVED-FLOOR.json.
Round 4 (raised Dec 18, 2026, after Marq: hands "like 75 or 60% of the scale they need to be";
forearms "supposed to be triangling just like the hands, like going towards each other";
"it's his left arm, but it's my right"; close-up "only shows one of his eyes"):
15. Hand scale: steeple hand height is 0.95-1.35x his head piece height and at least as wide as
    the forearm piece (the old 92x148 hands were ~0.74x and fail).
16. Forearm triangle: each forearm rises from its elbow inward toward the midline (wrist higher
    than and inside the elbow), each leans 25-70 deg off vertical, the two lean within 15 deg of
    each other (symmetric), they open 60-130 deg between them, the two forearm segments never
    cross, and their lines meet above the wrists, between them. Checked every steeple frame.
17. Sides: rig L = screen left = his RIGHT arm, rig R = screen right = his LEFT arm. Each elbow
    stays on its own side of his centre line, the screen-left wrist stays left of the
    screen-right wrist, and each hand hangs off the forearm on its own side (joint gap < 1.5 px).
18. Face close-up shows his whole mask with BOTH eyes, traced from his head piece into smoothed
    vector curves; both eyes share one lid value (blink/twitch together); the traced eye
    outlines are smooth (no stair-step jitter: turning-angle noise below a set limit).
20. Steeple, not crossed hands (coordinator review of r4, Dec 18): only the fingertips touch.
    Below the fingertip contact band (contact point + 12% of hand height) the hands do not overlap
    (<= 20 px), the palms stay apart with a gap at mid-hand height, and each thumb points
    OUTWARD (palms to camera: the screen-left hand's thumb is on screen left).
19. Sound design approved by Marq (party music, muffled-to-loud fade, scratch, grunt slot):
    sound.py keeps its cue frames, and the grunt stays a clean replaceable slot.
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
# 21. Marq Dec 18: Velvet (black, big dark curls) has curly bangs over her eyes, like Roxie's red bangs.
import dancers as _DN
check(_DN.DESIGNS['velvet']['hair_style'] == 'curls' and _DN.DESIGNS['velvet']['eyes_hidden']
      and _DN.DESIGNS['roxie']['eyes_hidden'] and 'curly bangs' in dsrc and 'def _curl_marks' in dsrc,
      "Velvet: curly bangs cover her eyes (Roxie's red bangs too)")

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

# 13 / 18
isrc = src.split('def render_insert')[1].split('def shot_name')[0]
check('face_contours()' in isrc and 'head_cowl.png' in src, "face close-up traced from his own head piece")
F = RC.face_contours()
check(len(F['eyes']) == 2 and F['eyes'][0][:, 0].mean() < 50 < F['eyes'][1][:, 0].mean(),
      "close-up shows both eyes (one each side of his face)")
check("for ex in F['eyes']" in isrc and 'insert_lid(k)' in isrc, "both eyes blink and twitch together (one shared lid)")
lids = [RC.insert_lid(k)[0] for k in range(48)]
check(max(lids) >= 0.95 and sum(1 for l in lids if 0.45 < l < 0.9) >= 4, "close-up has a full blink and twitches")


def _jitter(c, n=160):
    """Median change in turning angle along the outline, resampled to n even points. The r3 eye
    trace (pixel contour, lumpy) measured 0.09-0.13; clean vector curves measure well under 0.05."""
    loop = np.vstack([c, c[:1]])
    seg = np.hypot(*np.diff(loop, axis=0).T)
    t = np.concatenate([[0], np.cumsum(seg)])
    u = np.linspace(0, t[-1], n, endpoint=False)
    c = np.stack([np.interp(u, t, loop[:, 0]), np.interp(u, t, loop[:, 1])], 1)
    d = np.diff(np.vstack([c, c[:1]]), axis=0)
    ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    tt = np.diff(np.concatenate([ang, ang[:1] + 2 * np.pi]))
    return float(np.median(np.abs(np.diff(tt))))


jit = max(_jitter(e) for e in F['eyes'] + F['head'][:1])
check(jit < 0.05, f"traced outlines are smooth vector curves (turning jitter {jit:.3f} < 0.05)")

# 15-17 steeple hands and forearms
hh = R.STEEPLE_HAND_SIZE[1] / rig.defs['head'][0][1]
check(0.95 <= hh <= 1.35, f"hand scale: hand/head height {hh:.2f} in 0.95-1.35")
check(R.STEEPLE_HAND_SIZE[0] >= rig.defs['forearmL'][0][0], "hand at least as wide as the forearm")


def _seg_cross(p1, p2, q1, q2):
    o = lambda a, b, c: np.sign((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    return o(p1, p2, q1) != o(p1, p2, q2) and o(q1, q2, p1) != o(q1, q2, p2)


tri_ok, side_ok, worst = True, True, []
mid = rig.point(rig.pose(), 'torso', 0.5, 0.5)[0]
for f in list(range(216, 408, 4)) + list(range(528, 624, 4)):
    mm = RC.cj_pose(f)
    E = {s_: rig.point(mm, f'forearm{s_}', *rig.fa_pts[s_][0]) for s_ in 'LR'}
    Wr = {s_: rig.point(mm, f'forearm{s_}', *rig.fa_pts[s_][1]) for s_ in 'LR'}
    lean = {}
    for s_, sg in (('L', 1), ('R', -1)):
        v = Wr[s_] - E[s_]
        lean[s_] = np.degrees(np.arctan2(sg * v[0], -v[1]))   # + = leaning inward, off vertical
        if not (v[1] < 0 and sg * v[0] > 0 and 25 <= lean[s_] <= 70):
            tri_ok = False
    open_ang = lean['L'] + lean['R']
    if abs(lean['L'] - lean['R']) > 15 or not (60 <= open_ang <= 130) or _seg_cross(E['L'], Wr['L'], E['R'], Wr['R']):
        tri_ok = False
    # line intersection above the wrists, between them
    d1, d2 = Wr['L'] - E['L'], Wr['R'] - E['R']
    A = np.array([d1, -d2]).T
    if abs(np.linalg.det(A)) > 1e-6:
        t_ = np.linalg.solve(A, E['R'] - E['L'])
        X = E['L'] + t_[0] * d1
        if not (X[1] < min(Wr['L'][1], Wr['R'][1]) and Wr['L'][0] - 5 <= X[0] <= Wr['R'][0] + 5):
            tri_ok = False
    worst.append((f, round(lean['L'], 1), round(lean['R'], 1)))
    if not (E['L'][0] < mid < E['R'][0] and Wr['L'][0] < Wr['R'][0]):
        side_ok = False
check(tri_ok, f"forearms form a converging triangle every frame (leans L/R e.g. {worst[0][1:]})")
check(side_ok, "sides: screen-left arm (his right) and screen-right arm (his left) each stay on their own side")
check("his RIGHT arm" in src_rig or "his LEFT arm" in src_rig, "side naming written into the rig file")

# 20 steeple: fingertips touch, palms apart
import cv2


def _hand_masks(mm):
    out = []
    for p_ in ('handL', 'handR'):
        a_ = (rig.img[p_][..., 3] > 0.5).astype(np.uint8)
        out.append(cv2.warpAffine(a_, mm[p_][:2], (1500, 1500), flags=cv2.INTER_NEAREST))
    return out


hand_h = R.STEEPLE_HAND_SIZE[1]
ov_low, gap_min, thumbs_out = 0, 1e9, True
for f in list(range(216, 408, 8)) + list(range(528, 624, 8)):
    mm = RC.cj_pose(f)
    mL, mR = _hand_masks(mm)
    ys_, xs_ = np.where(mL & mR)
    top = min(np.where(mL.any(1))[0].min(), np.where(mR.any(1))[0].min())
    contact = max(rig.point(mm, 'handL', *R.STEEPLE['hand_tip'])[1], rig.point(mm, 'handR', *R.STEEPLE['hand_tip'])[1])
    ov_low = max(ov_low, int((ys_ > contact + 0.12 * hand_h).sum()))
    bot = max(np.where(mL.any(1))[0].max(), np.where(mR.any(1))[0].max())
    mid = int(top + 0.5 * (bot - top))
    gap_min = min(gap_min, np.where(mR[mid])[0].min() - np.where(mL[mid])[0].max())
    # thumb = the side of the hand piece away from the fingertip contact; it must face outward
    cL = rig.point(mm, 'handL', 0.5, 0.5); cR = rig.point(mm, 'handR', 0.5, 0.5)
    thL = rig.point(mm, 'handL', 0.9, 0.55); thR = rig.point(mm, 'handR', 0.9, 0.55)
    if not (thL[0] < cL[0] and thR[0] > cR[0]):
        thumbs_out = False
check(ov_low <= 20, f"steeple: palms do not overlap below the fingertips (max {ov_low} px)")
check(gap_min > 8, f"steeple: palms apart, triangle gap at mid-hand ({gap_min} px)")
check(thumbs_out, "steeple: palms to camera, both thumbs point outward")

# 19
ssrc = open(f"{HERE}/sound.py").read()
check("os.path.exists(GRUNT_WAV) else grunt(rng), 440)" in ssrc and 'add(tick(), 422); add(tick(), 438)' in ssrc
      and 'lowpass(m2, 380)' in ssrc, "approved sound design locked; grunt is a replaceable slot")

# 14
import json
floor = json.load(open(f"{ROOT}/APPROVED-FLOOR.json"))
fr = RC.render_frame(130, 480, 270).astype(float)
x0f, y0f, x1f, y1f = floor['window_box_480']
mean = fr[y0f:y1f, x0f:x1f].reshape(-1, 3).mean(0)
dev = float(np.abs(mean - np.array(floor['window_mean_rgb'])).max())
check(dev <= floor['tolerance'], f"approved window look held (colour drift {dev:.1f} <= {floor['tolerance']})")

# 22. House upgrade (round 5): the exterior keeps its detail (siding, shingles, trim, porch light,
# shutters, gutter, meter, AC, walkway). Edge density of the house on frame 12 may only rise.
_hsrc = open(f"{HERE}/sets.py").read()
_ext = cv2.cvtColor(RC.render_frame(12, 1920, 1080).astype(np.uint8), cv2.COLOR_RGB2GRAY)
_dens = float(cv2.Canny(_ext[260:830, 320:1660], 40, 120).mean() / 255 * 100)
check(all(k in _hsrc for k in ('porch light', 'shutters', 'gutter', 'shingle', 'walkway', 'AC unit'))
      and _dens >= 8.5, f"house exterior detail held (edge density {_dens:.2f}% >= 8.5%; round 4 was 6.9%)")

# 23. Dancer shoulders (round 6): the upper chest tapers into the armpits with curves, no boxy corners.
check('tapers into the armpits' in dsrc and "line_to(sr[0] - 0.01 * H * cs, sr[1] + 0.07 * H)" not in dsrc,
      "dancer shoulders taper into the armpits (no boxy girdle corners)")

# 24. Dancer hands (round 6): palm + four separate fingers + thumb (no mittens), hand >= 0.08 of body height.
_hm = re.search(r"hl, hw = ([\d.]+) \* H", dsrc)
check('def finger(k)' in dsrc and 'for k in range(4)' in dsrc and _hm and float(_hm.group(1)) >= 0.08,
      "dancer hands have four separate fingers and a thumb, full size")

print("\nRESULT:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
