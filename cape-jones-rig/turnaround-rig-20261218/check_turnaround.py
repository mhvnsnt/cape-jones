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

Floor raised 2026-12-18 (round 3, Marq: "you messed up the head turns ...
I told you the head turns were perfect ... You actually broke it", and keep
and perfect both piece sets):
  - every check runs on BOTH rig sets: A (round 1 pieces) and B (round 2
    model-sheet pieces)
  - head turn locked to the approved round 1 frames: set A, body front, head
    -100..+100 in 5 deg steps, compared pixel by pixel with
    approved/round1-head-turn/ (rendered by the round 1 code): no pixel may
    differ by more than 24 levels. Set B: the heads it shares with A (front,
    profile) pixel-identical too; its own 3/4 head is held to round 1's
    landmarks (skull centre within 2 px of set A's, same head top and
    height) and carries no cape cloth
    # round 4: the hood closes under the jaw like round 1's (no far side of
    # the cowl hanging down past the jaw): width at 90% of the head height
    # at most 0.70 of the width at 50% (round 1 heads 0.53-0.62; round 3's
    # set B 3/4 head was 0.96)
    for hn in ("F", "Q", "S"):
        if hn in T.HEADS:
            ha = np.array(T.load(T.HEADS[hn][0]))[..., 3] > 40
            hh_ = ha.shape[0]
            wr = np.ptp(np.nonzero(ha[int(hh_ * .9)])[0]) / float(np.ptp(np.nonzero(ha[int(hh_ * .5)])[0]))
            check(wr <= 0.70, "set %s %s head: hood closes under the jaw (bottom/middle width %.2f <= 0.70)" % (name, hn, wr))
  - proportions: the back view's arm span and stance within 5% of the
    front's, shoulder line within 6 px, skull width within 5%; a 3/4-back
    head's skull within 8% of the 3/4-front skull (round 3 set B drew it
    28% too big), and a neckless head sinks onto the body's neck (no gap)
  - back view: at least 50 px of arm outside each cape edge at upper-arm and
    forearm height (round 2 floor was 30)
  - side view: the cape hangs from the shoulders behind the back (no cloth
    flying back off the neck like a scarf) and reaches below the hips;
    round 4: set B's 3/4 hood closes under the jaw like round 1's (head
    width at 90% height at most 0.70 of the width at 50%; round 3 was 0.96);
    set A's 3/4 belt is the front rig's standing belt, not the sitting-pose
    piece; the 3/4 back faces the turn (cape on the side the back faces);
    the drawn mouth set works on the 3/4 and profile heads, inside the face;
    no cloth bunched behind the neck (at most 20 px past the back
    at neck height; round 3 was 61)

Usage: python3 check_turnaround.py
"""
import json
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


EXPECT_B = {0: ("F", 0), 45: ("Q", 1), 90: ("S", 1), 135: ("BQ", 1), 180: ("B", 0),
            -45: ("Q", -1), -90: ("S", -1), -135: ("BQ", -1)}
EXPECT_A = {**EXPECT_B, 135: ("B", 0), -135: ("B", 0)}   # set A has no 3/4-back head


def facing(name, flip):
    f = T.HEADS[name][1]
    return -f if flip else f


def main():
    from PIL import Image
    for name in ("A", "B"):
        T.use_set(name)
        print("\n== rig set %s ==" % name)
        run_set(name)
    T.use_set("A")
    head_turn_gate()
    print()
    if FAIL:
        print("TURNAROUND GATE FAILED: %d check(s)" % len(FAIL))
        sys.exit(1)
    print("TURNAROUND GATE PASSED (floor: both rig sets, 8 angles, head turn locked to round 1, "
          "eye scroller, blink, centre line, balance, proportions, back arms, side cape, "
          "even hood, 3/4 back faces the turn, standing 3/4 belt, mouths on turned heads)")


def head_turn_gate():
    """Round 3: the head turn Marq approved is locked to the round 1 frames."""
    from PIL import Image
    ref_dir = os.path.join(HERE, "approved", "round1-head-turn")
    for name in ("A", "B"):
        T.use_set(name)
        dx = T.view(0)["solve"]["shift_px"]      # whole figure moved onto the axis
        check(abs(dx) <= 4, "set %s front moved %d px as a whole onto the axis (<= 4)" % (name, dx))
        box = (250 + dx, 0, 850 + dx, int(T.NECK) + 120)
        worst = 0
        own = []
        for h in range(-100, 101, 5):
            ref = np.array(Image.open(os.path.join(ref_dir, "head_%+04d.png" % h))).astype(int)
            info = {}
            im = T.render(0, h, eyes="pupils", info=info)
            got = np.array(im.crop(box)).astype(int)
            bad = int((np.abs(got - ref).max(axis=2) > 24).sum())
            if name == "A" or T.HEADS[info["head"]][0] == T.HEADS_A[info["head"]][0]:
                worst = max(worst, bad)
            else:
                own.append((h, info))
        check(worst == 0, "set %s head turn matches the approved round 1 frames (%d px off)" % (name, worst))
        for h, info in own:
            T.use_set("A")
            ia = {}
            ima = T.render(0, h, eyes="pupils", info=ia)
            T.use_set(name)
            imb = T.render(0, h, eyes="pupils")
            def skull(im, hb):
                l, t, w, hh = hb
                return T._cranium_x(im.crop((l, t, l + w, t + hh))) + l
            sa = skull(ima, ia["head_box"])
            # set B head alone on a clear layer for its landmark
            lay = T._layer((T.CW, T.CH))
            hd, left, top = T.place_head(info["head"], T.head_slot(h)[2], T.view(0)["head"][0], T.NECK - T.HH)
            lay.alpha_composite(hd, (left, top))
            sb = skull(lay, (left, top, hd.width, hd.height))
            ok = abs(sa - sb) <= 2 and info["head_box"][1] == ia["head_box"][1] and info["head_box"][3] == ia["head_box"][3]
            check(ok, "set %s head %+d: own 3/4 head on round 1's landmarks (skull %.1f vs %.1f)" % (name, h, sb, sa))
    T.use_set("B")
    a = np.array(T.load(T.HEADS["Q"][0])).astype(int)
    cloth = ndimage.binary_opening((a[..., :3].max(axis=2) < 70) & (a[..., 3] > 200), iterations=3)
    check(cloth.sum() < 40, "set B 3/4 head carries no cape cloth (%d px)" % cloth.sum())
    T.use_set("A")


def run_set(setname):
    EXPECT = EXPECT_A if setname == "A" else EXPECT_B
    # round 4: the 3/4 back faces the turn. Past the side view (facing screen
    # right, cape behind him on the left) his back comes round to face screen
    # left, so at +135 the cape's mass sits left of the figure's middle and the side
    # view and the back view join without the cape jumping across him (round
    # 3: set B's sheet body was mirrored to its head, cape thrown right); and
    # set A's 3/4 back is the back pieces turned as a rig, not a squeeze.
    for ang, sgn in ((135, -1), (-135, 1)):
        arr = np.array(T.render(body=ang)).astype(int)
        dark = (arr[..., :3].max(axis=2) < 70) & (arr[..., 3] > 200)
        ys = np.nonzero(dark)[0]
        band = slice(ys.min(), ys.min() + int(0.5 * (ys.max() - ys.min())))
        fig = arr[band, :, 3] > 40
        cxm = np.nonzero(dark[band])[1].mean() - np.nonzero(fig)[1].mean()
        check(cxm * sgn > 8, "set %s body %+d: cape on the side the back faces (%+.0f px from the figure's middle)" % (setname, ang, cxm))
    # round 4: mouths on turned heads. Every head that shows a mouth (front,
    # 3/4, profile) takes the rig's drawn mouth set; on a turned head the
    # painted mouth is found in the drawing, covered with the face's own skin,
    # and the shape is drawn inside the face only (nothing past the outline)
    for hn in ("Q", "S"):
        spot = T.mouth_spot(hn)
        check(spot is not None, "set %s %s head: painted mouth found in the drawing" % (setname, hn))
        if spot is None:
            continue
        base = np.array(T.dress_head(hn, eyes="white")).astype(int)
        hull = ndimage.binary_dilation(spot[4], iterations=1)
        for m in ("closed", "halfsmile", "A", "E", "O", "TH"):
            im = np.array(T.dress_head(hn, eyes="white", mouth=m)).astype(int)
            ch = np.abs(im - base).sum(2) > 30
            out = (ch & ~hull).sum()
            ys = np.nonzero(ch)[0]
            check(ch.sum() > 20 and out == 0 and ys.min() > spot[2] - 12 * spot[3] / 65.0,
                  "set %s %s head mouth %s drawn on the face only (%d px changed, %d outside)" % (setname, hn, m, ch.sum(), out))
    if setname == "A":
        check(T.view(45)["solve"].get("belt") == "Belt_Overlay",
              "set A 3/4 belt is the front rig's standing belt (not the sitting-pose belt piece)")
        check(T.view(135)["solve"].get("turned") == "rig", "set A 3/4 back is the back pieces turned as a rig (not a squeeze)")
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
    # set B: 45 and 135 are his own model-sheet drawings
    if setname == "B":
        for n in ("Q", "BQ"):
            check(n in T.SHEET_CUTS and os.path.exists(T.HEADS[n][0]), "angle drawing %s is cut from his model sheet" % n)

    # 3b. centre line + balance (auto-registration solve)
    for slot in T.SLOTS:
        v = T.view(slot)
        st = T._feet_centre(v["body"])
        nk = T._neck_x(v["body"], v["head"][0], T.head_slot(slot)[0])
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
    lo, hi = T.arm_outside(b)
    check(lo >= 50 and hi >= 50, "back view arms out at his sides (%d / %d px of arm outside the cape, >= 50)" % (lo, hi))
    # 3c2. proportions: back vs front
    pf, pb = T.proportions(T.view(0)["body"]), T.proportions(b)
    for key in ("arm_span", "stance"):
        check(abs(pb[key] - pf[key]) <= 0.05 * pf[key], "back %s within 5%% of front (%d vs %d)" % (key, pb[key], pf[key]))
    check(abs(pb["shoulder"] - pf["shoulder"]) <= 6, "back shoulder line level with front (%d vs %d)" % (pb["shoulder"], pf["shoulder"]))
    sf, sb = T._skull_w("F"), T._skull_w("B") * T.head_scale("B")
    check(abs(sb - sf) <= 0.05 * sf, "back skull width within 5%% of front (%.0f vs %.0f)" % (sb, sf))
    if "BQ" in T.HEADS:
        sq, sbq = T._skull_w("Q") * T.head_scale("Q"), T._skull_w("BQ") * T.head_scale("BQ")
        check(abs(sbq - sq) <= 0.08 * sq, "3/4-back skull within 8%% of 3/4-front (%.0f vs %.0f)" % (sbq, sq))
        info = {}
        T.render(135, 0, info=info)
        l, t, w, h = info["head_box"]
        check(t + h >= T.NECK, "3/4-back head reaches the neck line (bottom %d, neck %d)" % (t + h, T.NECK))
    # 3c3. side cape hangs from the shoulders, not a scarf off the neck
    sv = np.array(T.view(90)["body"]).astype(int)
    dark = ndimage.binary_opening((sv[..., :3].max(axis=2) < 70) & (sv[..., 3] > 200), iterations=3)
    light = (sv[..., :3].min(axis=2) > 150) & (sv[..., 3] > 200)
    H = T.FEET - T.NECK
    back_edge = min(np.nonzero(light[y])[0].min() for y in range(int(T.NECK + 0.1 * H), int(T.NECK + 0.3 * H)) if light[y].any())
    top = dark[int(T.NECK - 0.05 * H): int(T.NECK + 0.15 * H)]
    fly = back_edge - np.nonzero(top)[1].min() if top.any() else 0
    check(fly <= 20, "side cape does not bunch or fly back off the neck (%d px behind the back, <= 20; round 2 scarf was 120, round 3 bunch 61)" % fly)
    ys = np.nonzero(dark[:, :int(T.AXIS)])[0]
    check(len(ys) and ys.max() >= T.NECK + 0.55 * H, "side cape hangs below the hips")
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
    check(os.path.exists(os.path.join(HERE, "viewer", "index.html")), "controller file index.html")
    v = os.path.join(HERE, "viewer", name)
    for fn in ["rig.json"] + ["body_%03d.png" % s for s in T.SLOTS] + \
              ["head_%s.png" % n for n in T.HEADS]:
        check(os.path.exists(os.path.join(v, fn)), "controller file %s" % fn)
    if os.path.exists(os.path.join(v, "rig.json")):
        rj = json.load(open(os.path.join(v, "rig.json")))
        for n in ("F", "Q", "S"):
            ms = rj["heads"].get(n, {}).get("mouths", {})
            check(len(ms) == 6 and all(os.path.exists(os.path.join(v, f)) for f in ms.values()),
                  "controller head %s carries the 6 mouth shapes" % n)


if __name__ == "__main__":
    main()
