"""No-regress gate for BROTHERMAN Rig Jones 3 (2D cutout rig cut from the
owner's approved concept). Fails if the rig drops below the floor it is at
today. The owner's rule (2026-12-18): when he approves a level, the floor is
raised to it and never goes back down.

Run: python3 check_rig_v3.py   (needs pillow, numpy, scipy)
"""
import os, sys, json, hashlib
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rig_v3 import Rig, aim
import face_v3 as F

FLOOR = {
    # rest pose vs the approved concept (concept px, figure pixels only)
    "rest_mean_abs_diff_max": 1.5,        # today 1.05
    "rest_px_off_frac_max": 0.006,        # today 0.0048 (pixels off by > 60 RGB sum)
    "rest_coverage_min": 0.985,           # today 0.9898 (the rest is matte ghost background removed in the arm gaps)
    "pieces": 15,
    "mouths": ["rest", "closed", "smile", "A", "E", "O", "TH"],
    "eyelids": ["open", "half", "closed"],
    "swaps": ["HandL_point"],
    "shoulder_rise_max_px": 12,           # arms-down pose: deltoid may not spike up (today 9; the old trap tip rose 100+)
}
CONCEPT_SHA = "8879ad707b12"              # brotherman-v3-exact-bald-top.webp (BROTHERMAN.md)
ORDER_RULE = [  # (lower layer, upper layer) pairs, 2D-RIG-LAYER-ORDER family
    ("ThighR", "Pelvis"), ("ThighL", "Pelvis"), ("ShinR", "Pelvis"), ("Torso", "Pelvis"),
    ("Pelvis", "UpperArmR"), ("Pelvis", "UpperArmL"), ("Torso", "UpperArmR"),
    ("UpperArmR", "ForearmR"), ("ForearmR", "HandR"), ("UpperArmL", "ForearmL"),
    ("ForearmL", "HandL"), ("Torso", "Head"), ("HandL", "Head"), ("HandR", "Head")]
fails = []


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def main():
    r = Rig()
    spec = r.spec
    src_path = os.path.join(HERE, spec["source"])
    sha = hashlib.sha256(open(src_path, "rb").read()).hexdigest()
    check(sha == spec["source_sha256"] and sha.startswith(CONCEPT_SHA), "cut from the approved concept (sha %s)" % sha[:12])
    P = spec["pieces"]
    check(len(P) == FLOOR["pieces"], "%d pieces" % len(P))
    check(not any(w in k.lower() for k in P for w in ("cap", "disc", "joint")), "no joint caps or discs")
    hands = [k for k in P if k.startswith("Hand")]
    check(sorted(hands) == ["HandL", "HandR"], "one hand plane per side")
    for k, p in P.items():
        par = p["parent"]
        check(par is None or par in P, "%s parent %s exists" % (k, par))
    z = {k: i for i, k in enumerate(r.order)}
    for lo, hi in ORDER_RULE:
        check(z[lo] < z[hi], "layer order %s under %s" % (lo, hi))
    check(r.order[-1] == "Head", "head draws last")
    J = spec["joints"]
    piv = {"UpperArmR": "shoulder_R", "ForearmR": "elbow_R", "HandR": "wrist_R", "ThighR": "hip_R",
           "ShinR": "knee_R", "FootR": "ankle_R", "Head": "neck", "Torso": "waist"}
    for k, j in piv.items():
        check(list(P[k]["pivot"]) == list(J[j]), "%s pivots on measured %s" % (k, j))
        kl, jl = k.replace("R", "L") if k.endswith("R") else k, j.replace("_R", "_L")
        if kl != k:
            check(list(P[kl]["pivot"]) == list(J[jl]), "%s pivots on measured %s" % (kl, jl))

    # rest pose == concept
    W, H = spec["canvas"]
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    r.draw(c, {}, at=tuple(J["waist"]))
    a = np.array(c).astype(int)
    src = np.array(Image.open(src_path).convert("RGB")).astype(int)
    fig = a[..., 3] > 128
    d = np.abs(a[..., :3] - src).sum(-1)
    m, off = d[fig].mean(), (d[fig] > 60).mean()
    check(m <= FLOOR["rest_mean_abs_diff_max"], "rest pose mean diff %.3f <= %.2f" % (m, FLOOR["rest_mean_abs_diff_max"]))
    check(off <= FLOOR["rest_px_off_frac_max"], "rest pose pixels off %.4f <= %.4f" % (off, FLOOR["rest_px_off_frac_max"]))
    mp = os.path.join(HERE, "work", "concept_matte_isnet.png")
    if os.path.exists(mp):
        mat = np.array(Image.open(mp).getchannel("A")) > 128
        cov = (fig & mat).sum() / max(1, mat.sum())
        check(cov >= FLOOR["rest_coverage_min"], "rig covers %.4f of the concept figure" % cov)

    # face set: every shape draws, mustache pixels untouched
    off_h = tuple(P["Head"]["offset"]); head = r.img["Head"]
    h0 = np.array(head)
    blond = F._blond(h0) & (h0[..., 3] > 200)
    for mo in FLOOR["mouths"]:
        for ey in FLOOR["eyelids"]:
            h = np.array(F.apply(head, off_h, mo, ey))
            same = np.abs(h[blond].astype(int) - h0[blond].astype(int)).sum(-1).max() if blond.any() else 0
            check(same <= 6, "face %s/%s draws, mustache stays on top" % (mo, ey))
    for sw in FLOOR["swaps"]:
        s = spec.get("swaps", {}).get(sw)
        check(s is not None and os.path.exists(os.path.join(HERE, s["file"])), "swap %s present" % sw)
        if s:
            im = Image.open(os.path.join(HERE, s["file"]))
            x0, y0 = s["offset"]; wx, wy = J["wrist_" + s["piece"][-1]]
            check(x0 - 40 <= wx <= x0 + im.size[0] + 40 and y0 - 40 <= wy <= y0 + im.size[1] + 40,
                  "swap %s sits on the %s wrist pivot" % (sw, s["piece"]))

    # pose stress: arms down must not lift a deltoid tip above its rest height
    def top_of(pose, piece):
        cc = Image.new("RGBA", (W + 600, H), (0, 0, 0, 0))
        r.draw(cc, pose, at=(J["waist"][0] + 300, J["waist"][1]), only=[piece])
        ys = np.nonzero(np.array(cc)[..., 3] > 128)[0]
        return ys.min()
    down = aim(r, {"UpperArmR": 8, "ForearmR": 2, "UpperArmL": -8, "ForearmL": -2})
    for s in "RL":
        rise = top_of({}, "UpperArm" + s) - top_of(down, "UpperArm" + s)
        check(rise <= FLOOR["shoulder_rise_max_px"], "arms-down UpperArm%s rises %d px <= %d" % (s, rise, FLOOR["shoulder_rise_max_px"]))

    print("\n%d failed" % len(fails) if fails else "\nRig Jones 3 gate: all floors hold")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
