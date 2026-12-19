"""Floor gate for the 3D Purple Lot (APPROVED-FLOOR-3D-r1.json).

  /tmp/bpyenv/bin/python gate_purple_lot_3d.py <purple_lot_3d.blend> <cut.mp4>

Motion is read from the rig itself, not from the picture:
  - collarbone, upper arm, chest and hips each turn past a minimum while the
    remote is up (shoulders, spine and hips, never elbow-only), and the
    forearm's turn is not more than N times the upper arm's
  - the cape hem swings through at least the floor's range
  - the jaw opens only inside his line, and on enough frames
Picture: share of the lit picture in the purple hue band after and before the
click (black left out, see purple_lit_share). Sound: the same loudness and
true-peak measures as the 2D v4 floor gate (check_v4_floor.py).
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2d-parking-lot", "clean-rig-cut"))
FL = json.load(open(os.path.join(HERE, "APPROVED-FLOOR-3D-r1.json")))


def purple_lit_share(img):
    """Share of the LIT pixels (value >= 0.08) that sit in the purple hue band.
    The 2D check counts near-black as passing, which is right for the lit 2D
    plate but would let a dark 3D night pass before the click, so the 3D floor
    leaves black out and asks the lit picture itself to turn purple."""
    import numpy as np
    a = np.asarray(img.convert("RGB"), np.float32)[::4, ::4].reshape(-1, 3) / 255.0
    mx, mn = a.max(1), a.min(1)
    lit = mx >= 0.08
    s = (mx - mn) / (mx + 1e-9)
    r, g, b = a[:, 0], a[:, 1], a[:, 2]
    d = mx - mn + 1e-9
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6.0
    ok = lit & (h >= 0.70) & (h <= 0.84) & (s > 0.15)
    return float(ok.sum()) / max(1, int(lit.sum()))


def motion(blend):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
    sc = bpy.context.scene
    arm = bpy.data.objects["Character"]
    pb = arm.pose.bones
    names = list(FL["motion"]["min_deg"]) + ["RightForeArm"]

    def q_at(f):
        sc.frame_set(f)
        return {n: pb[n].matrix.to_quaternion() for n in names}
    rest = q_at(FL["motion"]["rest_frame"])
    peak = {n: 0.0 for n in names}
    for f in FL["motion"]["raise_frames"]:
        q = q_at(f)
        for n in names:
            d = math.degrees(rest[n].rotation_difference(q[n]).angle)
            peak[n] = max(peak[n], min(d, 360.0 - d))      # q and -q are the same turn
    jaw = []
    sc.frame_set(1)
    for f in range(1, 481):
        sc.frame_set(f)
        jaw.append(math.degrees(2 * math.acos(min(1, abs(pb["Jaw"].rotation_quaternion.w)))))
    return peak, jaw


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    blend, cut = args[0], args[1]
    fails = []
    peak, jaw = motion(blend)
    for n, lim in FL["motion"]["min_deg"].items():
        ok = peak[n] >= lim
        print(f"{'PASS' if ok else 'FAIL'} {n} turns {peak[n]:.1f} deg while raised (floor {lim})")
        if not ok:
            fails.append(n)
    ratio = (peak["RightForeArm"] + 1e-6) / (peak["RightArm"] + 1e-6)
    ok = ratio <= FL["motion"]["elbow_only_ratio_max"]
    print(f"{'PASS' if ok else 'FAIL'} not elbow-only: forearm/upper-arm turn ratio {ratio:.2f} (max {FL['motion']['elbow_only_ratio_max']})")
    if not ok:
        fails.append("elbow-only")
    rep = json.load(open(os.path.join(HERE, "build_report.json")))
    lo, hi = rep["cape_hem_deg"]
    ok = hi - lo >= FL["cloth"]["hem_swing_deg_min"]
    print(f"{'PASS' if ok else 'FAIL'} cape hem swings {hi - lo:.1f} deg (floor {FL['cloth']['hem_swing_deg_min']})")
    if not ok:
        fails.append("cloth")
    a, b = FL["jaw"]["line_frames"]
    od = FL["jaw"]["open_deg"]
    inside = sum(1 for f in range(a, b + 1) if jaw[f - 1] > od)
    outside = [f for f in range(1, 481) if not (a <= f <= b) and jaw[f - 1] > od]
    ok = inside >= FL["jaw"]["min_open_frames"] and not outside
    print(f"{'PASS' if ok else 'FAIL'} jaw open on {inside} frames inside his line, {len(outside)} outside")
    if not ok:
        fails.append("jaw")
    from check_v4_floor import probe, frame, loudness
    p = probe(cut)
    g = FL["grade"]
    after = min(purple_lit_share(frame(cut, f, p["fps"])) for f in g["after_frames"])
    before = max(purple_lit_share(frame(cut, f, p["fps"])) for f in g["before_frames"])
    pic = FL["picture"]
    checks = [
        (p["w"] >= pic["min_w"] and p["h"] >= pic["min_h"], f"size {p['w']}x{p['h']}"),
        (abs(p["fps"] - pic["fps"]) < 0.01, f"fps {p['fps']:.2f}"),
        (p["frames"] >= pic["min_frames"], f"frames {p['frames']}"),
        (after >= g["after_min"], f"purple after the click {after:.1%} (floor {g['after_min']:.0%})"),
        (before <= g["before_max"], f"purple before the click {before:.1%} (max {g['before_max']:.0%})"),
    ]
    if p["audio"]:
        i, tp = loudness(cut)
        s = FL["sound"]
        checks += [(s["lufs_min"] <= i <= s["lufs_max"], f"loudness {i:.1f} LUFS"),
                   (tp <= s["true_peak_max"], f"true peak {tp:.1f} dBTP")]
    else:
        checks.append((False, "no audio track"))
    for ok, msg in checks:
        print(("PASS " if ok else "FAIL ") + msg)
        if not ok:
            fails.append(msg)
    print("3D FLOOR:", "PASS" if not fails else "FAIL " + "; ".join(fails))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
