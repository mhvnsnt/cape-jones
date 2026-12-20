"""BROTHERMAN joints-fixed parking-lot duplicate fade (Mars 2026-12-20 15:49 CST).

Root cause of floating limbs in the v16 remake: pose mapping drove joints
past the approved v16 pose combinations (upper 78 + fore 135, thigh 28 +
shin 24 with boot only -15), so contour pieces rotated open at elbow/knee
and boots tilted ~36deg off the ground. Per-frame bbox crop + rescale also
popped scale/position and cut arms at the frame edge.

Fix, animation ON TOP of approved v16 rig, placements/pegs untouched:
- Joint limits = approved v16 pose ranges: upper <=58, fore <=110 only in
  flex combo, thigh spread <=14, shin counter-rotates thigh (shin near
  vertical), boot counter-rotates thigh+shin (boot flat, grounded).
- validate_pose() gate every frame; FK pivots shared => gap 0 by construction.
- Fixed crop window + fixed scale/anchor every frame (no bbox rescale pop,
  no square-crop window, arms inside frame).
"""
import os, sys, math, subprocess
sys.path.insert(0, os.path.expanduser("~/workspace/brotherman-fix-20261220"))
sys.path.insert(0, "/tmp/bro16")
import build_brotherman_fix as old
import rig16_top as rig
from PIL import Image

OUT = os.path.expanduser("~/workspace/brotherman-joints-fixed-20261220")
os.makedirs(OUT, exist_ok=True)

def legs(spread):
    # shin counter-rotates thigh, boot counter-rotates both: feet flat.
    return {"thigh_R": spread, "thigh_L": -spread,
            "shin_R": -spread * 0.75, "shin_L": spread * 0.75,
            "boot_R": -spread * 0.25, "boot_L": spread * 0.25}

def P(upR, foR, upL, foL, spread, lean=0, tilt=0, hand="open", vis="rest"):
    p = {"upper_R": upR, "fore_R": foR, "upper_L": -upL, "fore_L": -foL,
         "lean": lean, "head_tilt": tilt, "root": (0, 0),
         "hand_R": hand, "hand_L": hand, "viseme": vis}
    p.update(legs(spread)); return p

KEYS = [
 (0.0,  P(20, 30, 20, 30, 7)),
 (1.5,  P(45, 55, 45, 55, 11, lean=2, tilt=4)),
 (3.0,  P(55, 95, 55, 95, 13, hand="fist", vis="A")),
 (4.5,  P(55, 80, 25, 40, 10, lean=-3, tilt=-5)),
 (6.0,  P(30, 45, 30, 45, 8)),
 (7.5,  P(42, 62, 42, 62, 11, lean=2, tilt=4)),
 (9.0,  P(58, 110, 35, 60, 12, lean=-2, hand="fist", vis="A")),
 (11.0, P(58, 105, 38, 65, 12, lean=-2, hand="fist", vis="A")),
]

def pose_at(t):
    if t <= KEYS[0][0]: p = dict(KEYS[0][1])
    elif t >= KEYS[-1][0]: p = dict(KEYS[-1][1])
    else:
        for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
            if t <= t1:
                u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u)
                p = {}
                for k in a:
                    va, vb = a[k], b[k]
                    p[k] = va + (vb - va) * u if isinstance(va, (int, float)) else (vb if u > 0.5 else va)
                break
    p["blink"] = 1.0 if ((t + 1.4) % 3.0) < 0.12 else 0.0
    errs = rig.validate_pose(p)
    assert not errs, (t, errs)
    # approved-combo limits (stricter than rig JOINT_LIMITS)
    assert abs(p["upper_R"]) <= 58 and abs(p["upper_L"]) <= 58
    assert abs(p["fore_R"]) <= 110 and abs(p["fore_L"]) <= 110
    assert abs(p["thigh_R"]) <= 14 and abs(p["thigh_L"]) <= 14
    # boot total angle flat
    assert abs(p["thigh_R"] + p["shin_R"] + p["boot_R"]) < 0.01
    assert abs(p["thigh_L"] + p["shin_L"] + p["boot_L"]) < 0.01
    return p

# Fixed placement: render wide, fixed crop around character centre
# (canvas centre x = (1440-597)/2 + 298 = 719.5), fixed scale/anchor.
CROP = (289, 0, 1149, 1250)          # 860x1250, same every frame
SCALE_H = 660                        # BROTHERMAN height px, fixed
CENTER_X, BOTTOM = 235, 1240

def bro_char(t):
    im, J = rig.render(pose_at(t), W=1440, H=1250, bg=(0, 0, 0, 0))
    im = im.crop(CROP)
    w = int(im.width * SCALE_H / im.height)
    im = im.resize((w, SCALE_H), Image.LANCZOS)
    c = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
    c.alpha_composite(im, (CENTER_X - w // 2, BOTTOM - SCALE_H))
    return c

def frame(t):
    c = old.bg_lot(720, 1280).convert("RGBA")
    cfg = old.interp(old.K2, t)
    cfg["bob"] += int(abs(math.sin(t * math.pi * 2.2)) * -12)
    cape = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
    old.paste_cape(cape, old.cape_char(cfg), 470, 1240, 0.58)
    bro = bro_char(t)
    for beat in (6.5, 9.0):
        if beat <= t < beat + 0.7:
            u = (t - beat) / 0.7; off = int((1 - u) * 80)
            alpha = int(110 * (1 - u) + 30)
            old.ghost(c, bro, -off, alpha); old.ghost(c, cape, off, alpha)
    c.alpha_composite(bro, (0, 0)); c.alpha_composite(cape, (0, 0))
    return c.convert("RGB")

def one(a):
    f, p = a; frame(f / 12).save(p); return p

if __name__ == "__main__":
    from multiprocessing import Pool
    import shutil
    name = "cape-brotherman-joints-fixed-parkinglot-20261220.mp4"
    dur = 10.958; n = int(dur * 12)
    fd = "/var/tmp/bro-joints/frames"; os.makedirs(fd, exist_ok=True)
    with Pool(4) as pool:
        pool.map(one, [(f, f"{fd}/{f:04d}.png") for f in range(n)])
    for f in (0, 36, 54, 78, 108, 130):
        if f < n:
            shutil.copy(f"{fd}/{f:04d}.png",
                        os.path.join(OUT, name.replace(".mp4", f"-f{f*2}.png")))
    mp4 = os.path.join(OUT, name)
    subprocess.run(["ffmpeg", "-y", "-framerate", "12", "-i", f"{fd}/%04d.png",
                    "-i", "/var/tmp/tiktok-free/7720750617639128359-play.mp4",
                    "-map", "0:v", "-map", "1:a", "-t", str(dur), "-r", "24",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    "-c:a", "aac", "-shortest", "-movflags", "+faststart", mp4],
                   check=True, capture_output=True)
    print(mp4, os.path.getsize(mp4))
