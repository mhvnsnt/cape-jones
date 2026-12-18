#!/usr/bin/env python3
"""Gate for the Cape Jones turnaround 2D rig. Fails (exit 1) if the rig drops
below the floor set on 2026-12-18. The floor only rises: when Marq approves a
higher level, raise the numbers here, never lower them.

Floor (round 1):
  - 8 body angles render (0, +-45, +-90, +-135, 180), every one from 2D art
  - 45 and 135 are his own model-sheet drawings (3/4-front, 3/4-back),
    and the cape hangs from the shoulders as one drape in every angle
  - back views show the back of relaxed gloves, not open palms
  - same height in every angle: feet on the ground line (+-3 px), head top
    within 3% of the front angle
  - the right head drawing for the angle (front / 3/4 / profile / back) and
    it faces the way the body turns
  - eyes found in the front, 3/4 and profile heads; pupils move with the eye
    scroller and stay inside the eye whites; blink 1.0 leaves no white
  - head turn is its own control: head +85 on a front body gives a profile head
  - no 3D file (glb, fbx, blend, obj, gltf, vrm) is used by the rig
  - the controller page and its exported drawings exist

Floor raised 2026-12-18 (round 2, Marq's turn-test review: head turn good,
body turn 60-70%):
  - centre line: in every angle drawing the neck and the stance (midpoint of
    the two boots' ground contacts) sit on the turn axis to +-3 px, and over
    a full 360 sweep in 5 deg steps the stance never drifts more than 4 px
  - balance: after the auto-registration solve the neck is straight over the
    stance (lean <= BALANCE_TOL_DEG); no drawing needs more than 6 deg of
    correction (more means the drawing itself is broken, fix the art)
  - back view: arms out at his sides (suit visible outside both cape edges
    at shoulder and upper-arm height), cape layered over the back and the
    inner arm
  - front view: both boots whole (toe to toe symmetric about the axis)
  - head turn (approved): +-45 gives the 3/4 head facing the turn, +-85 the
    profile, the head sits on the same neck line at every head angle

Usage: python3 check_turnaround.py
"""
import os
import re
import sys

import numpy as np
from scipy import ndimage

import turnaround_rig as T

HERE = os.path.dirname(os.path.abspath(__file__))
FAIL = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        FAIL.append(msg)


EXPECT = {0: ("F", 0), 45: ("Q", 1), 90: ("S", 1), 135: ("BQ", 1), 180: ("B", 0),
          -45: ("Q", -1), -90: ("S", -1), -135: ("BQ", -1)}


def facing(name, flip):
    f = T.HEADS[name][1]
    return -f if flip else f


def main():
    # 1. 8 angles, same size, right head
    front_top = None
    for ang, (want, want_face) in EXPECT.items():
        info = {}
        im = T.render(body=ang, head=0, info=info)
        a = np.array(im)[..., 3]
        bb = im.getchannel("A").getbbox()
        check(bb is not None and (a > 0).sum() > 40000, "angle %d renders a figure" % ang)
        if bb is None:
            continue
        check(abs(bb[3] - T.FEET) <= 3, "angle %d feet on ground line (%d vs %d)" % (ang, bb[3], T.FEET))
        top = info["head_box"][1]
        if front_top is None:
            front_top = top
        check(abs(top - front_top) <= 0.03 * (T.FEET - front_top),
              "angle %d head top level with front (%d vs %d)" % (ang, top, front_top))
        check(info["head"] == want, "angle %d uses head %s (got %s)" % (ang, want, info["head"]))
        if want_face:
            check(facing(info["head"], info["head_flip"]) == want_face,
                  "angle %d head faces the turn" % ang)
        # cape hangs from the shoulders as one drape (not a panel off one shoulder)
        arr = np.array(im).astype(int)
        dark = (arr[..., :3].max(axis=2) < 70) & (arr[..., 3] > 200)
        lab, n = ndimage.label(dark)
        if n:
            sizes = ndimage.sum(dark, lab, range(1, n + 1))
            big = lab == (int(np.argmax(sizes)) + 1)
            ys, xs = np.nonzero(big)
            fh = bb[3] - top
            ok = ys.min() <= top + 0.40 * fh and ys.max() >= top + 0.60 * fh
            check(ok, "angle %d cape is one drape from the shoulders down" % ang)
            # attached: the drape touches the suit near the shoulders
            light = (arr[..., :3].min(axis=2) > 150) & (arr[..., 3] > 200)
            near = ndimage.binary_dilation(big, iterations=3) & light
            ny = np.nonzero(near)[0]
            check(len(ny) and ny.min() <= top + 0.45 * fh, "angle %d cape is attached at the shoulders" % ang)

    # 2. head turn is separate
    info = {}
    T.render(body=0, head=85, info=info)
    check(info["head"] == "S" and info["slot"] == 0, "head +85 on front body = profile head, body stays front")
    info = {}
    T.render(body=0, head=300, info=info)
    check(info["head"] == "S", "head control clamped to 100 deg of the body")
    # 3. eyes
    for name, n in (("F", 2), ("Q", 2), ("S", 1)):
        es = T.eye_set(name)
        check(len(es) == n, "head %s has %d eyes found (got %d)" % (name, n, len(es)))
        if not es:
            continue
        L = np.array(T.dress_head(name, look=(-1, 0))).astype(int)
        R = np.array(T.dress_head(name, look=(1, 0))).astype(int)
        W = np.array(T.dress_head(name, eyes="white")).astype(int)
        inside = np.zeros(L.shape[:2], bool)
        for e in es:
            inside |= e["mask"]
        diff = np.abs(L - R).sum(axis=2) > 0
        check(diff.sum() > 4, "head %s pupils move with the eye scroller" % name)
        check(not (diff & ~inside).any(), "head %s pupils stay inside the eye whites" % name)
        Bk = np.array(T.dress_head(name, blink=1.0, eyes="white"))
        still_white = (Bk[..., :3].min(axis=2) > 205) & inside
        check(still_white.sum() == 0, "head %s blink 1.0 closes the eyes" % name)
        check((np.abs(W - L).sum(axis=2) > 0).sum() > 0, "head %s white/pupil switch works" % name)
    # back views: relaxed hands show the back of the glove, not open palms
    src = open(os.path.join(HERE, "turnaround_rig.py")).read()
    check("Hand_2_FistBack" in src and "WRIST_CUT" in src, "back view swaps the open palms for back-of-hand gloves")
    T.view_back()
    # 45 and 135 are his own model-sheet drawings, not squashes of another angle
    for n in ("Q", "BQ"):
        check(n in T.SHEET_CUTS and os.path.exists(T.HEADS[n][0]), "angle drawing %s is cut from his model sheet" % n)
    check("resize((round(CW * 0.86)" not in src, "135 is its own drawing, not a squashed back view")

    # 3b. centre line + balance (auto-registration solve)
    for slot in T.SLOTS:
        v = T.view(slot)
        st = T._feet_centre(v["body"])
        nk = T._neck_x(v["body"], v["head"][0], T.SLOT_HEAD[slot])
        check(abs(st - T.AXIS) <= 3, "angle %d stance on the turn axis (%.1f vs %d)" % (slot, st, T.AXIS))
        check(abs(nk - T.AXIS) <= 3, "angle %d neck on the turn axis (%.1f vs %d)" % (slot, nk, T.AXIS))
        post = np.degrees(np.arctan((nk - st) / float(T.FEET - T.NECK)))
        check(abs(post) <= T.BALANCE_TOL_DEG, "angle %d balanced: neck over stance (%.2f deg)" % (slot, post))
        raw = v["solve"]["lean_deg"]
        check(abs(raw) <= 6.0, "angle %d drawing needed only %.2f deg of balance correction (<= 6)" % (slot, raw))
    worst = 0.0
    for ang in range(0, 361, 5):
        d = abs(T._feet_centre(T.render(body=ang, head=0)) - T.AXIS)
        worst = max(worst, d)
    check(worst <= 4, "full 360 turn: stance drift at most %.1f px (<= 4)" % worst)
    # 3c. back view: arms out at his sides, cape on top
    b = T.view(180)["body"]
    a = np.array(b).astype(int)
    dark = (a[..., :3].max(axis=2) < 70) & (a[..., 3] > 200)
    light = (a[..., :3].min(axis=2) > 150) & (a[..., 3] > 200)
    cape = ndimage.binary_opening(dark, iterations=4)      # drop ink lines, keep the cloth
    lab, n = ndimage.label(cape)
    sz = ndimage.sum(cape, lab, range(1, n + 1))
    cape = lab == (int(np.argmax(sz)) + 1)
    for fr in (0.25, 0.35):
        y = int(T.NECK + fr * (T.FEET - T.NECK))
        cx = np.nonzero(cape[y])[0]
        lx = np.nonzero(light[y])[0]
        lo, hi = (lx < cx.min() - 2).sum(), (lx > cx.max() + 2).sum()
        check(lo >= 30 and hi >= 30, "back view arms out at his sides at %d%% height (%d / %d px of arm outside the cape)"
              % (fr * 100, lo, hi))
    names = [fn for fn, _ in T.BACK_PLANES]
    ci = names.index("back_cape_full_SECONDARY.png")
    check(all(names.index(fn) < ci for fn in names if "arm" in fn), "back view cape is layered over the arms")
    # 3d. front view: both boots whole
    f = T.view(0)["body"]
    a = np.array(f).astype(int)
    bb = f.getchannel("A").getbbox()
    band = a[bb[3] - 20: bb[3]]
    lx = np.nonzero(((band[..., :3].min(axis=2) > 150) & (band[..., 3] > 200)).any(axis=0))[0]
    check(abs((T.AXIS - lx.min()) - (lx.max() - T.AXIS)) <= 10,
          "front view boots whole, toe to toe symmetric (%d / %d px from axis)" % (T.AXIS - lx.min(), lx.max() - T.AXIS))
    # 3e. head turn floor (approved): right head, facing the turn, same neck line
    for hang, want, wf in ((45, "Q", 1), (-45, "Q", -1), (85, "S", 1), (-85, "S", -1)):
        info = {}
        T.render(body=0, head=hang, info=info)
        check(info["head"] == want and facing(info["head"], info["head_flip"]) == wf,
              "head turn %+d on a front body = %s head facing the turn" % (hang, want))
        check(abs(info["head_box"][1] + info["head_box"][3] - T.NECK) <= 2,
              "head turn %+d keeps the head on the neck line" % hang)

    # 4. no 3D files in the rig
    for fn in ("turnaround_rig.py", "make_turn_test.py", "export_viewer.py"):
        src = open(os.path.join(HERE, fn)).read()
        hits = re.findall(r"\.(glb|gltf|fbx|blend|obj|vrm)\b", src, re.I)
        check(not hits, "%s uses no 3D files" % fn)
    for name, (path, _) in T.HEADS.items():
        check(path.lower().endswith(".png"), "head %s is a 2D drawing" % name)
    # 5. controller
    v = os.path.join(HERE, "viewer")
    for fn in ["index.html", "rig.json"] + ["body_%03d.png" % s for s in T.SLOTS] + \
              ["head_%s.png" % n for n in T.HEADS]:
        check(os.path.exists(os.path.join(v, fn)), "controller file %s" % fn)
    print()
    if FAIL:
        print("TURNAROUND GATE FAILED: %d check(s)" % len(FAIL))
        sys.exit(1)
    print("TURNAROUND GATE PASSED (floor: 8 angles, head turn, eye scroller, blink, centre line, balance, back arms)")


if __name__ == "__main__":
    main()
