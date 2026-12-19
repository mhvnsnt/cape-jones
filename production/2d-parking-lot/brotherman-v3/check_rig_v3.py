"""No-regress gate for BROTHERMAN Rig Jones 3 (2D cutout rig cut from the
owner's approved concept). Fails if the rig drops below the floor it is at
today. The owner's rule (2026-12-18): when he approves a level, the floor is
raised to it and never goes back down.

Run: python3 check_rig_v3.py   (needs pillow, numpy, scipy)
"""
import os, sys, json, hashlib
import numpy as np
from scipy import ndimage as ndi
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
    "swaps": ["HandL_point", "Head_fullhair", "Head_bandana",
              "UpperArmL_flex", "UpperArmR_flex", "ForearmL_flex", "ForearmR_flex",
              "HandL_open", "HandR_open", "HandL_grab", "HandR_grab"],
    "shoulder_rise_max_px": 12,
    # mustache close-up (round 2): horseshoe plate gone, sides are hair
    # (the raw concept scores plate 1946 px, 10 nail holes, strands 2.29, square heels)
    "mustache_plate_px_max": 30,          # today 6
    "mustache_nail_holes_max": 0,         # today 0
    "mustache_strand_aniso_min": 3.5,     # today 4.25 (edges across strands / along them)
    "mustache_tip_taper_max": 0.35,       # today 0.25 (tip width / mid-side width)
    "mustache_tip_smudge_px_max": 100,    # grey smear where the heels were (blended inpaint 206, round 2b 111, round 2c 68)
    "mustache_tip_points_max": 1,         # round 2c: each side ends in one clean point (two locks read as torn ends)
    "swap_talk_offset_px_max": 0,         # a talking swap head lands exactly where the swap head does
    # 3/4 view kit (round 3, view34/): cut from his v4 concept, gated over its range of motion
    "v34_pieces": ["Body", "Head", "UpperArmNear", "ForearmNear", "HandNear", "UpperArmFar", "ForearmFar", "HandFar"],
    "v34_rest_mean_abs_diff_max": 2.0,    # today 1.71 (0-255, figure pixels)
    "v34_rest_coverage_min": 0.99,        # today 0.9952
    "v34_piece_crumbs_max": 0,            # every piece is one solid shape
    "v34_rom_fragments_px_max": 10,       # loose bits at any range-of-motion end (today 8)
    "v34_rom_extra_holes_px_max": 30,     # see-through holes opened by a bend (today 23)
    "v34_rom_dark_growth_px_max": 150,
    # flex / open / grab swaps (round 4, make_flex_swaps_v3.py)
    "flex_swap_crumbs_max": 0,            # every swap is one solid clean-alpha shape
    "flex_swap_border_alpha_max": 0,      # no alpha on the crop border: no square crop / window
    "flex_swap_pivot_gap_px_max": 2,      # swap alpha covers its own joint pivot
    "open_hand_reach_min": 210,           # wrist pivot to fingertip, concept px (today 227)
    "grab_hand_reach_min": 165,           # today 177
    "flex_pose_fragments_px_max": 10,     # assembled double-bicep flex: loose bits (today 0;
                                          # the unswapped pieces leave 238 px loose in this pose)    # no dark wedge/streak opens at a joint (today 69)           # arms-down pose: deltoid may not spike up (today 9; the old trap tip rose 100+)
}
CONCEPT_SHA = "8879ad707b12"              # brotherman-v3-exact-bald-top.webp (BROTHERMAN.md)
ORDER_RULE = [  # (lower layer, upper layer) pairs, 2D-RIG-LAYER-ORDER family
    ("ThighR", "Pelvis"), ("ThighL", "Pelvis"), ("ShinR", "Pelvis"), ("Torso", "Pelvis"),
    ("Pelvis", "UpperArmR"), ("Pelvis", "UpperArmL"), ("Torso", "UpperArmR"),
    ("UpperArmR", "ForearmR"), ("ForearmR", "HandR"), ("UpperArmL", "ForearmL"),
    ("ForearmL", "HandL"), ("Torso", "Head"), ("HandL", "Head"), ("HandR", "Head")]
fails = []
APPROVED = os.path.join(HERE, "APPROVED-FLOOR.json")


def floor_not_lowered():
    """The owner approved Rig Jones 3 on 2026-12-18 11:23 CT. APPROVED-FLOOR.json
    holds the floor at each approval; the FLOOR in this file may only be the
    same or stricter."""
    if not os.path.exists(APPROVED):
        check(False, "APPROVED-FLOOR.json present")
        return
    ap = json.load(open(APPROVED))["floor"]
    for k, v in ap.items():
        cur = FLOOR.get(k)
        if isinstance(v, list):
            ok = cur is not None and set(v) <= set(cur)
        elif k.endswith("_max"):
            ok = cur is not None and cur <= v
        elif k.endswith("_min"):
            ok = cur is not None and cur >= v
        else:
            ok = cur == v
        check(ok, "floor %s not lowered below approved (%s vs %s)" % (k, cur, v))


def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        fails.append(msg)


def main():
    floor_not_lowered()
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
    raw = np.array(Image.open(src_path).convert("RGB"))
    import mustache_v3 as MU                 # documented source fix: horseshoe plate -> hair
    fixed, mus_region, mus_hair = MU.fix(raw, return_hair=True)
    src = fixed.astype(int)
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
    blond = (F._blond(h0) | F._mustache_sides(head.size, off_h)) & (h0[..., 3] > 200)   # top + repainted sides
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
            x0, y0 = s["offset"]
            if s["piece"] == "Head":
                wx, wy = J["neck"]
                # a head swap may never open a hole where the rig's Head was
                hp = P["Head"]; hx, hy = hp["offset"]
                ha = np.array(Image.open(os.path.join(HERE, hp["file"])).getchannel("A")) > 128
                sa = np.zeros((H, W), bool); ss = np.array(im.getchannel("A")) > 128
                sa[y0:y0 + ss.shape[0], x0:x0 + ss.shape[1]] = ss[:H - y0, :W - x0]
                holes = (ha & ~sa[hy:hy + ha.shape[0], hx:hx + ha.shape[1]]).sum()
                check(holes == 0, "swap %s covers the whole rig head (%d px open)" % (sw, holes))
            else:
                joint = {"UpperArm": "shoulder_", "Forearm": "elbow_", "Hand": "wrist_"}
                wx, wy = J[next(v for k, v in joint.items() if s["piece"].startswith(k)) + s["piece"][-1]]
            check(x0 - 40 <= wx <= x0 + im.size[0] + 40 and y0 - 40 <= wy <= y0 + im.size[1] + 40,
                  "swap %s sits on the %s pivot" % (sw, s["piece"]))

    # mustache close-up (owner 2026-12-18 11:23 CT: "make it look like hair ...
    # like the top of his mustache"). Checks the rig's own rest render.
    rest = a[..., :3]
    R_, G_, B_ = (rest[..., k] for k in range(3))
    Hh, Ww = R_.shape
    yy, xx = np.mgrid[0:Hh, 0:Ww]
    arms = ((yy >= 395) & (yy <= 518) & (xx >= MU.HAIR_X[0]) & (xx <= MU.HAIR_X[1])
            & ~((xx > MU.TOP_X[0]) & (xx < MU.TOP_X[1])))
    # the plate is pale cream (blue channel high); hair blond keeps blue low
    plate_px = (arms & (B_ > 135) & (R_ > 215) & (G_ > 185)).sum()
    check(plate_px <= FLOOR["mustache_plate_px_max"], "mustache close-up: %d pale horseshoe-plate px <= %d" % (plate_px, FLOOR["mustache_plate_px_max"]))
    inner = ndi.binary_erosion(mus_hair, iterations=3)
    dark = (rest.sum(-1) < 330) & inner
    lab, n = ndi.label(dark)
    def _ring(comp):
        # a nail hole is a closed ink box at least 4 px each way (the concept's are
        # 5-20 px); a 1-3 px wide drawn strand stroke is not a ring (raw concept: 8 rings)
        ys_, xs_ = np.nonzero(comp)
        return (6 <= comp.sum() <= 120 and np.ptp(ys_) >= 3 and np.ptp(xs_) >= 3
                and ndi.binary_fill_holes(ndi.binary_dilation(comp, iterations=1)).sum() > comp.sum() + 4)
    holes = sum(1 for i in range(1, n + 1) if _ring(lab == i))
    check(holes <= FLOOR["mustache_nail_holes_max"], "mustache close-up: %d nail-hole rings in the hair <= %d" % (holes, FLOOR["mustache_nail_holes_max"]))
    lum = rest.astype(float) @ [0.299, 0.587, 0.114]
    gx = np.abs(ndi.sobel(lum, 1)); gy = np.abs(ndi.sobel(lum, 0))
    sides = inner & (yy > 445) & (yy < 488)
    aniso = gx[sides].mean() / max(1e-6, gy[sides].mean())
    check(aniso >= FLOOR["mustache_strand_aniso_min"], "mustache close-up: strands run down the sides (across/along %.2f >= %.2f)" % (aniso, FLOOR["mustache_strand_aniso_min"]))
    for side, (x0_, x1_) in (("R", (MU.HAIR_X[0], MU.TOP_X[0])), ("L", (MU.TOP_X[1], MU.HAIR_X[1]))):
        col = mus_hair[:, x0_:x1_]
        rows = np.nonzero(col.any(1))[0]
        mid = col[470].sum(); low = col[rows.max() - 3].sum()
        # one clean point: in the lowest 14 rows of the side the hair is one run per row
        runs = max(len(np.nonzero(np.diff(np.r_[0, col[y].astype(int), 0]) == 1)[0])
                   for y in range(rows.max() - 13, rows.max() + 1))
        check(runs <= FLOOR["mustache_tip_points_max"], "mustache close-up: %s side ends in %d point(s) <= %d" % (side, runs, FLOOR["mustache_tip_points_max"]))
        check(low <= FLOOR["mustache_tip_taper_max"] * mid, "mustache close-up: %s side ends in hair tips (width %d at tip vs %d mid)" % (side, low, mid))
    # where the old square heels were: skin and jaw ink only, no grey smear
    zone = mus_region & ~ndi.binary_dilation(mus_hair, iterations=2)
    lum3 = rest.astype(int).sum(-1) / 3
    smudge = int(((lum3 > 40) & (lum3 < 110) & zone).sum())
    check(smudge <= FLOOR["mustache_tip_smudge_px_max"], "mustache close-up: %d grey smear px under the tips <= %d" % (smudge, FLOOR["mustache_tip_smudge_px_max"]))
    band = (yy >= 395) & (yy <= 418) & (xx > MU.TOP_X[0] + 6) & (xx < MU.TOP_X[1] - 6)
    band_d = np.abs(fixed.astype(int) - raw.astype(int)).sum(-1)[band].mean()
    check(band_d <= 1.0, "mustache top stays as drawn (mean change %.2f)" % band_d)

    # a talking swap head (mouth/lids drawn on it) is passed as (image, offset)
    # and must land exactly where the named swap does
    for sw in [k for k in FLOOR["swaps"] if k.startswith("Head")]:
        s = spec["swaps"][sw]
        sim = Image.open(os.path.join(HERE, s["file"])).convert("RGBA")
        c1 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); r.draw(c1, {}, at=tuple(J["waist"]), swaps={"Head": sw}, only=["Head"])
        c2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); r.draw(c2, {}, at=tuple(J["waist"]), swaps={"Head": (sim, tuple(s["offset"]))}, only=["Head"])
        d = int((np.abs(np.array(c1, int) - np.array(c2, int)).max(-1) > 2).sum())
        check(d <= FLOOR["swap_talk_offset_px_max"], "talking %s lands on the swap's own offset (%d px off)" % (sw, d))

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

    flex_swaps(r)
    view34()

    print("\n%d failed" % len(fails) if fails else "\nRig Jones 3 gate: all floors hold")
    sys.exit(1 if fails else 0)


def flex_swaps(r):
    """Round 4: flex upper-arm/forearm swaps and open/grab hand swaps, both
    sides. Each is one solid clean-alpha shape on its piece's own pivot, and
    the assembled double-bicep flex pose has no loose bits."""
    spec, J = r.spec, r.spec["joints"]
    joint = {"UpperArm": "shoulder_", "Forearm": "elbow_", "Hand": "wrist_"}
    for name in [k for k in FLOOR["swaps"] if k.endswith(("_flex", "_open", "_grab"))]:
        s = spec["swaps"][name]
        im = Image.open(os.path.join(HERE, s["file"]))
        a = np.array(im)[..., 3]
        crumbs = ndi.label(a > 40)[1] - 1
        check(crumbs <= FLOOR["flex_swap_crumbs_max"], "swap %s is one solid shape (%d loose bits)" % (name, crumbs))
        border = int((a[0] > 8).sum() + (a[-1] > 8).sum() + (a[:, 0] > 8).sum() + (a[:, -1] > 8).sum())
        check(border <= FLOOR["flex_swap_border_alpha_max"],
              "swap %s clean alpha, no square crop/window (%d border px)" % (name, border))
        px, py = J[next(v for k, v in joint.items() if s["piece"].startswith(k)) + s["piece"][-1]]
        ys, xs = np.nonzero(a > 60)
        dist = np.hypot(xs + s["offset"][0] - px, ys + s["offset"][1] - py)
        check(dist.min() <= FLOOR["flex_swap_pivot_gap_px_max"],
              "swap %s alpha covers its %s pivot (gap %.1f px)" % (name, s["piece"], dist.min()))
        if name.endswith("_open"):
            check(dist.max() >= FLOOR["open_hand_reach_min"], "swap %s fingertip reach %.0f px" % (name, dist.max()))
        if name.endswith("_grab"):
            check(dist.max() >= FLOOR["grab_hand_reach_min"], "swap %s fingertip reach %.0f px" % (name, dist.max()))
    pose = aim(r, {"UpperArmL": -82, "ForearmL": 165, "UpperArmR": 82, "ForearmR": -165})
    sw = {p: p + "_flex" for p in ("UpperArmL", "ForearmL", "UpperArmR", "ForearmR")}
    c = Image.new("RGBA", (1700, 2240), (0, 0, 0, 0))
    r.draw(c, pose, at=(850, J["waist"][1]), swaps=sw)
    al = np.array(c)[..., 3] > 127
    lab, _ = ndi.label(al); sz = np.bincount(lab.ravel()); sz[0] = 0
    frag = int(sz.sum() - sz.max())
    check(frag <= FLOOR["flex_pose_fragments_px_max"],
          "assembled flex pose: %d px loose bits <= %d" % (frag, FLOOR["flex_pose_fragments_px_max"]))


def view34():
    """3/4 kit: rest pose rebuilds his v4 concept; every joint at both ends of its range
    of motion stays one solid figure with no new holes and no dark wedges."""
    spec_p = os.path.join(HERE, "view34", "rig_34.json")
    r = Rig(spec_p)
    W, H = r.spec["canvas"]
    at = r.spec["joints"]["waist"]
    check(sorted(r.spec["pieces"]) == sorted(FLOOR["v34_pieces"]), "3/4 kit: %d pieces" % len(r.spec["pieces"]))
    src_p = os.path.join(HERE, "view34", r.spec["source"])
    check(hashlib.sha256(open(src_p, "rb").read()).hexdigest() == r.spec["source_sha256"], "3/4 kit cut from his v4 concept (sha matches)")

    def comp(pose):
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        r.draw(c, pose, at=at)
        return np.array(c).astype(np.float32)
    src = np.array(Image.open(src_p).convert("RGB")).astype(np.float32)
    m = np.array(Image.open(os.path.join(HERE, "work", "v4bald_matte_isnet.png")).convert("L")) > 127
    rest = comp({})
    a = rest[..., 3] > 127
    d = np.abs(rest[..., :3] - src)[a & m].mean()
    cov = (a & m).sum() / max(m[:, :1200].sum(), 1)
    check(d <= FLOOR["v34_rest_mean_abs_diff_max"], "3/4 rest pose mean diff %.2f <= %.1f" % (d, FLOOR["v34_rest_mean_abs_diff_max"]))
    check(cov >= FLOOR["v34_rest_coverage_min"], "3/4 rest pose covers %.4f of his figure" % cov)
    for k, p in r.spec["pieces"].items():
        al = np.array(r.img[k])[..., 3] > 40
        n = ndi.label(al)[1]
        check(n - 1 <= FLOOR["v34_piece_crumbs_max"], "3/4 %s is one solid shape (%d loose bits)" % (k, n - 1))

    def stats(c):
        al = c[..., 3] > 127
        lab, _ = ndi.label(al)
        sz = np.bincount(lab.ravel()); sz[0] = 0
        lum = c[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
        return int(sz.sum() - sz.max()), int((ndi.binary_fill_holes(al) & ~al).sum()), int((al & (lum < 45)).sum())
    f0, h0, d0 = stats(rest)
    wf = wh = wd = 0
    for k, (lo, hi) in r.spec["rom_deg"].items():
        for v in (lo, hi):
            f, h, dk = stats(comp({k: v}))
            wf, wh, wd = max(wf, f - f0), max(wh, h - h0), max(wd, dk - d0)
    check(wf <= FLOOR["v34_rom_fragments_px_max"], "3/4 range of motion: %d px loose bits <= %d" % (wf, FLOOR["v34_rom_fragments_px_max"]))
    check(wh <= FLOOR["v34_rom_extra_holes_px_max"], "3/4 range of motion: %d px new holes <= %d" % (wh, FLOOR["v34_rom_extra_holes_px_max"]))
    check(wd <= FLOOR["v34_rom_dark_growth_px_max"], "3/4 range of motion: %d px new dark at joints <= %d" % (wd, FLOOR["v34_rom_dark_growth_px_max"]))


if __name__ == "__main__":
    main()
