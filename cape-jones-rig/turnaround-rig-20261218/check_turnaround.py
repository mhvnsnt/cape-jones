#!/usr/bin/env python3
"""Gate for the Cape Jones turnaround 2D rig. Fails (exit 1) if the rig drops
below the floor set on 2026-12-18. The floor only rises: when Marq approves a
higher level, raise the numbers here, never lower them.

Floor (round 1):
  - 8 body angles render (0, +-45, +-90, +-135, 180), every one from 2D art
  - same height in every angle: feet on the ground line (+-3 px), head top
    within 3% of the front angle
  - the right head drawing for the angle (front / 3/4 / profile / back) and
    it faces the way the body turns
  - eyes found in the front, 3/4 and profile heads; pupils move with the eye
    scroller and stay inside the eye whites; blink 1.0 leaves no white
  - head turn is its own control: head +85 on a front body gives a profile head
  - no 3D file (glb, fbx, blend, obj, gltf, vrm) is used by the rig
  - the controller page and its exported drawings exist

Usage: python3 check_turnaround.py
"""
import os
import re
import sys

import numpy as np

import turnaround_rig as T

HERE = os.path.dirname(os.path.abspath(__file__))
FAIL = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg)
    if not ok:
        FAIL.append(msg)


EXPECT = {0: ("F", 0), 45: ("Q", 1), 90: ("S", 1), 135: ("B", 0), 180: ("B", 0),
          -45: ("Q", -1), -90: ("S", -1), -135: ("B", 0)}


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
    print("TURNAROUND GATE PASSED (floor: 8 angles, head turn, eye scroller, blink)")


if __name__ == "__main__":
    main()
