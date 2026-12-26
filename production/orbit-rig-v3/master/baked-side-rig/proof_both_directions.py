#!/usr/bin/env python3
"""Baked side rig both directions proof.
Native baked rig faces RIGHT. Left-facing = rig-level mirror flip:
every skeleton joint x' = 800-x, every piece flipped with pivot/end
fractions x' = 1-x, every pose angle negated, layer order UNCHANGED
(far fist farthest ... near arm front, near fist behind forearm).
Audited against exact canvas flip of the right-facing render:
mirror diff must be ~0 (rounding only). Exact frames, no crossfade.
— Muse Cape (side both directions lane)"""
import os, json, math, subprocess, hashlib
from PIL import Image, ImageDraw, ImageFont, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
M = json.load(open(os.path.join(HERE, "baked-side-rig.json"))); B = M["baked"]
W, H = M["canvas"]; SKEL = {k: tuple(v) for k, v in B["skeleton_joints"].items()}
_cache = {}
def piece(n, mirror=False):
    key = (n, mirror)
    if key not in _cache:
        s = B["pieces"][n]
        im = Image.open(os.path.join(HERE, s["file"])).convert("RGBA")
        th = s["target_height"]; tw = round(im.width * th / im.height)
        im = im.resize((tw, th), Image.LANCZOS)
        pf, ef = list(s["pivot_fraction"]), (list(s["end_fraction"]) if s["end_fraction"] else None)
        if mirror:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
            pf[0] = 1 - pf[0]
            if ef: ef[0] = 1 - ef[0]
        _cache[key] = (im, (pf[0]*tw, pf[1]*th), ((ef[0]*tw, ef[1]*th) if ef else None))
    return _cache[key]
def rot(v, deg):
    r = math.radians(deg)
    return (v[0]*math.cos(r) + v[1]*math.sin(r), -v[0]*math.sin(r) + v[1]*math.cos(r))
def place(c, n, pivot, angle, mirror, order):
    order.append(n)
    im, pv, ev = piece(n, mirror)
    if angle:
        r = im.rotate(angle, resample=Image.BICUBIC, expand=True)
        d = rot((pv[0]-im.width/2, pv[1]-im.height/2), angle)
        rpv = (r.width/2 + d[0], r.height/2 + d[1])
        c.alpha_composite(r, (round(pivot[0]-rpv[0]), round(pivot[1]-rpv[1])))
    else:
        c.alpha_composite(im, (round(pivot[0]-pv[0]), round(pivot[1]-pv[1])))
    if ev:
        d = rot((ev[0]-pv[0], ev[1]-pv[1]), angle)
        return (pivot[0]+d[0], pivot[1]+d[1])
    return pivot
def end_joint(n, pivot, angle, mirror):
    _, pv, ev = piece(n, mirror)
    d = rot((ev[0]-pv[0], ev[1]-pv[1]), angle)
    return (pivot[0]+d[0], pivot[1]+d[1])
def render(pose=None, mirror=False, audit=None):
    """mirror=False: native right-facing. mirror=True: rig-level flip to left-facing."""
    p = dict(arm_near=0, elbow_near=0, arm_far=6, elbow_far=4, leg_near=0, knee_near=0,
             leg_far=-5, knee_far=3, head=0, torso=0, bob=0, cape=0)
    if pose: p.update(pose)
    sgn = -1 if mirror else 1
    c = Image.new("RGBA", (W, H), (38, 34, 52, 255)); J = {}; order = []
    def SK(k):
        x, y = SKEL[k]
        return ((W - x) if mirror else x, y + p["bob"])
    def A(deg): return sgn * deg
    def arm(side):
        sh = SK(f"shoulder_{side}"); a = A(p[f"arm_{side}"]); e = A(p[f"arm_{side}"] + p[f"elbow_{side}"])
        el = end_joint(f"upper_arm_{side}", sh, a, mirror)
        wr = end_joint(f"forearm_{side}", el, e, mirror)
        if side == "far":   # baked: far fist farthest layer, rendered first
            place(c, "hand_far", wr, e + 180, mirror, order)
            place(c, "upper_arm_far", sh, a, mirror, order)
            place(c, "forearm_far", el, e, mirror, order)
        else:               # baked: near fist behind forearm
            place(c, "upper_arm_near", sh, a, mirror, order)
            place(c, "hand_near", wr, e, mirror, order)
            place(c, "forearm_near", el, e, mirror, order)
        J[f"shoulder_{side}"] = sh; J[f"elbow_{side}"] = el; J[f"wrist_{side}"] = wr
    def leg(side):
        hip = SK(f"hip_{side}"); a = A(p[f"leg_{side}"])
        place(c, f"hip_{side}", hip, 0, mirror, order)
        kn = place(c, f"thigh_{side}", hip, a, mirror, order)
        place(c, f"shin_boot_{side}", kn, A(p[f"leg_{side}"] - p[f"knee_{side}"]), mirror, order)
        J[f"hip_{side}"] = hip; J[f"knee_{side}"] = kn
    arm("far"); leg("far")
    ta = A(-p["torso"]); tp = SK("torso_top")
    w = SKEL["waist"]; tw = SKEL["torso_top"]
    d = rot((sgn*(w[0]-tw[0]), w[1]-tw[1]), ta)
    waist_locked = (tp[0]+d[0], tp[1]+d[1])
    place(c, "pelvis", waist_locked, ta, mirror, order)  # belt lock, behind torso
    J["pelvis_waist_locked"] = waist_locked; J["torso_top"] = tp
    leg("near")
    place(c, "head", SK("neck"), A(p["head"]), mirror, order)          # head behind cape
    place(c, "cape", SK("cape_top"), A(-2 + p["torso"]*0.4 + p["cape"]), mirror, order)  # cape behind torso
    place(c, "torso", SK("torso_top"), A(-p["torso"]), mirror, order)
    arm("near")
    J["neck"] = SK("neck"); J["cape_top"] = SK("cape_top")
    if audit is not None:
        audit["joints"] = {k: [round(v[0], 3), round(v[1], 3)] for k, v in J.items()}
        audit["render_order"] = order
    return c
def walk_pose(i):
    t = i/72*2*math.pi; s = math.sin(t)
    return dict(leg_near=17*s, knee_near=max(0, 16*math.sin(t-0.9)),
                leg_far=-17*s, knee_far=max(0, 16*math.sin(t+math.pi-0.9)),
                arm_near=-13*s, elbow_near=-10-4*s, arm_far=13*s, elbow_far=-10+4*s,
                head=1.2*s, torso=2*s, bob=-5*abs(math.cos(t))+2, cape=2.5*math.sin(t-0.8))
def diff_stats(a, b):
    import numpy as np
    d = np.abs(np.asarray(a.convert("RGB"), dtype=np.int16) -
               np.asarray(b.convert("RGB"), dtype=np.int16))
    return dict(mean_abs=round(float(d.mean()), 4), max_abs=int(d.max()),
                pct_px_over_8=round(float((d.max(axis=2) > 8).mean() * 100), 4))
if __name__ == "__main__":
    out = os.path.join(ROOT, "proof", "baked-side-rig-directions"); os.makedirs(out, exist_ok=True)
    neutral_pose = dict(arm_far=0, elbow_far=0, leg_far=0, knee_far=0)
    audits = {}
    right_n = render(neutral_pose, mirror=False, audit=audits.setdefault("right_neutral", {}))
    left_n = render(neutral_pose, mirror=True, audit=audits.setdefault("left_neutral", {}))
    right_n.convert("RGB").save(os.path.join(out, "right-facing-neutral.jpg"), quality=92)
    left_n.convert("RGB").save(os.path.join(out, "left-facing-neutral.jpg"), quality=92)
    # mirror diff: rig-level left vs exact canvas flip of right
    ndiff = diff_stats(left_n, right_n.transpose(Image.FLIP_LEFT_RIGHT))
    # joint mirror audit x' = 800 - x
    jerr = {}
    for k, (x, y) in audits["right_neutral"]["joints"].items():
        lx, ly = audits["left_neutral"]["joints"][k]
        jerr[k] = round(abs(lx - (W - x)) + abs(ly - y), 4)
    layer_same = audits["right_neutral"]["render_order"] == audits["left_neutral"]["render_order"]
    frames_r, frames_l, walk_diffs = [], [], []
    for i in range(72):
        pose = walk_pose(i)
        fr = render(pose, mirror=False); fl = render(pose, mirror=True)
        frames_r.append(fr.convert("RGB")); frames_l.append(fl.convert("RGB"))
        walk_diffs.append(diff_stats(fl, fr.transpose(Image.FLIP_LEFT_RIGHT)))
    for name, frames in (("right-facing-walk", frames_r), ("left-facing-walk", frames_l)):
        tmp = os.path.join(out, "frames"); os.makedirs(tmp, exist_ok=True)
        for i, f in enumerate(frames): f.save(os.path.join(tmp, f"f{i:03d}.png"))
        subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i", os.path.join(tmp, "f%03d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                        os.path.join(out, f"{name}.mp4")], check=True, capture_output=True)
        for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
        os.rmdir(tmp)
    # labelled contact sheet (proof sheet only; videos clean, no burned labels)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
    sheet = Image.new("RGB", (W*2, H*2 + 80), (38, 34, 52)); dr = ImageDraw.Draw(sheet)
    cells = [(right_n.convert("RGB"), "RIGHT neutral (native)"),
             (left_n.convert("RGB"), "LEFT neutral (rig flip)"),
             (frames_r[18], "RIGHT-FACING walk f18"),
             (frames_l[18], "LEFT-FACING walk f18")]
    for idx, (img, label) in enumerate(cells):
        x, y = (idx % 2)*W, (idx//2)*(H+40)
        sheet.paste(img, (x, y+40)); dr.text((x+24, y+2), label, font=font, fill=(255, 255, 255))
    sheet.save(os.path.join(out, "both-directions-sheet.jpg"), quality=90)
    audit = dict(
        native_facing="right", flipped_facing="left",
        method="rig-level mirror: joints x'=800-x, pieces flipped pivot/end fraction x'=1-x, pose angles negated, layer order unchanged",
        layer_order_back_to_front=B["layer_order_back_to_front"],
        render_order_right=audits["right_neutral"]["render_order"],
        render_order_left=audits["left_neutral"]["render_order"],
        layer_order_identical_flipped=layer_same,
        joint_mirror_error_px=jerr,
        joint_mirror_max_error_px=max(jerr.values()),
        neutral_mirror_diff_vs_exact_canvas_flip=ndiff,
        walk_mirror_diff_vs_exact_canvas_flip=dict(
            frames=72,
            mean_abs_max=max(d["mean_abs"] for d in walk_diffs),
            max_abs=max(d["max_abs"] for d in walk_diffs),
            pct_px_over_8_max=max(d["pct_px_over_8"] for d in walk_diffs)),
        pieces_sha256={n: s["sha256"] for n, s in B["pieces"].items()},
        note="diff vs exact flip is resampling/rounding only (rotated pieces re-rasterized mirrored); joints/layers exact",
        signature="— Muse Cape (side both directions lane)")
    json.dump(audit, open(os.path.join(out, "both-directions-audit.json"), "w"), indent=1)
    print(json.dumps({k: audit[k] for k in ("layer_order_identical_flipped",
          "joint_mirror_max_error_px", "neutral_mirror_diff_vs_exact_canvas_flip",
          "walk_mirror_diff_vs_exact_canvas_flip")}, indent=1))
