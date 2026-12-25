#!/usr/bin/env python3
"""Cape Jones CLEAN orbit — ZERO blend/interpolation/afterimage.
Every rendered frame is an exact drawn image (original 360 cell or drawn
in-between) or a HOLD of one. No crossfade, no warp, no composite of two
cells anywhere in this script (grep-verifiable: zero blend calls).
Usage: render_orbit_clean.py [exact|inbetween] [16|24|48]
— Muse Cape (clean in-betweens lane)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math, json, subprocess, statistics, sys, shutil
from multiprocessing import Pool
B = os.path.expanduser("~/workspace/cape-jones-rig")
MODE = sys.argv[1] if len(sys.argv) > 1 else "exact"
FPS = int(sys.argv[2]) if len(sys.argv) > 2 else 24
man = json.load(open(f"{B}/proof/clean-360-manifest.json"))
by_label = {c["label"]: c["file"] for c in man}
assert len(by_label) == 360
import hashlib as _hl
_BLOCK=set(json.load(open(f"{B}/assets/UNUSED-BLOCKLIST.json"))["hashes"])
def _assert_not_blocklisted(rel):
    h=_hl.sha256(open(os.path.join(B,rel),'rb').read()).hexdigest()
    assert h not in _BLOCK, f"UNUSED blocklisted cell in render: {rel}"

def lab(y, p):
    return f"y{'%g' % y} p{('+%g' % p) if p >= 0 else ('%g' % p)}"

keys = [(0.0, 90.0, "pole-top_p+90")]
cum = 0.0
for p in [75, 60, 45, 30, 15, 0, -15, -30, -45, -60, -75]:
    row = [(cum + yi * 11.25, float(p), lab(yi * 11.25, p)) for yi in range(32)]
    if abs(p) == 75:
        for ny in (0.0, 120.0, 240.0):
            row.append((cum + ny, 82.5 if p > 0 else -82.5,
                        lab(ny, 82.5 if p > 0 else -82.5)))
        row.sort(key=lambda k: (k[0], -abs(k[1])))
    keys.extend(row); cum += 360.0
keys.append((cum - 11.25, -90.0, "pole-bottom_p-90"))
assert len(keys) == 360 and {k[2] for k in keys} == set(by_label)

# drawn in-betweens: assets/inbetween-path/ib-<i>.png between keys[i],keys[i+1]
IB_DIR = f"{B}/assets/inbetween-path"
seq = []  # (kind, file, yaw, pitch, label) kind: original|inbetween
SKIPPED = []
for i, (cy, p, label) in enumerate(keys):
    _assert_not_blocklisted(by_label[label]); seq.append(("original", by_label[label], cy, p, label))
    if MODE == "inbetween" and i + 1 < len(keys):
        f = f"assets/inbetween-path/ib-{i:03d}.png"
        if not os.path.exists(os.path.join(B, f)) or i in (53, 54, 59, 122, 134, 135, 137, 138, 170, 276, 324):
            SKIPPED.append(i); continue  # missing/FAIL in-between: hold exact key, never blend
        ny, np_, _ = keys[i + 1]
        _assert_not_blocklisted(f); seq.append(("inbetween", f, (cy + ny) / 2, (p + np_) / 2,
                    f"ib-{i:03d} {label}..{keys[i+1][2]}"))

# timing: same angular speed as first video 60deg/s yaw-equivalent path speed.
# Hold each drawn frame so total duration ~= path_deg/60 s.
total_yaw = keys[-1][0] - keys[0][0] + 360.0  # + return spiral leg handled by holds below
# descent only (no blended return leg: return = exact keys in reverse pitch
# order would reverse yaw; instead end at bottom pole, clean cut).
descent_yaw = keys[-1][0] - keys[0][0]
duration = descent_yaw / 60.0
n_frames = round(duration * FPS)
# distribute frames over seq evenly (holds), each seq item >=1 frame if possible
specs = []
for fi in range(n_frames):
    idx = min(len(seq) - 1, int(fi * len(seq) / n_frames))
    kind, f, yaw, pitch, label = seq[idx]
    hold = fi > 0 and specs[-1][4] == label
    specs.append((kind, f, yaw, pitch, label, hold))
shown = {s[4] for s in specs if s[0] == "original"}
assert len(shown) == 360, len(shown)
stats = {"mode": MODE, "fps": FPS, "frames": len(specs),
         "duration_s": round(len(specs) / FPS, 2),
         "originals_shown_exact": len(shown),
         "inbetween_frames": sum(1 for s in specs if s[0] == "inbetween"),
         "hold_frames": sum(1 for s in specs if s[5]),
         "blended_frames": 0, "yaw_reversals": 0, "skipped_inbetweens": SKIPPED,
         "unique_drawn_images": len(seq)}
print(json.dumps(stats, indent=1), flush=True)

_cache = {}
def load(f):
    if f not in _cache:
        _cache[f] = Image.open(os.path.join(B, f)).convert("RGBA").resize((640, 960), Image.LANCZOS)
    return _cache[f]
try: _font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
except Exception: _font = ImageFont.load_default()
_bg = Image.new("RGBA", (810, 1170), (14, 14, 22, 255)); _bd = ImageDraw.Draw(_bg)
for _gx in range(0, 810, 45):
    for _gy in range(0, 1170, 45):
        _bd.ellipse([_gx, _gy, _gx + 3, _gy + 3], fill=(52, 46, 78, 255))

def render(arg):
    i, (kind, f, yaw, pitch, label, hold) = arg
    ox, oy = int(-(yaw * 1.1) % 45), int(pitch * 0.8) % 45
    fr = _bg.crop((45 - ox, 45 - oy, 765 - ox, 1125 - oy)).copy()
    d = ImageDraw.Draw(fr, "RGBA")
    gy = int(880 - pitch * 3)
    sw, sa = int(300 - abs(pitch) * 1.1), int(120 - abs(pitch) * 0.55)
    d.ellipse([360 - sw, gy - 34, 360 + sw, gy + 34], fill=(0, 0, 0, max(35, sa)))
    d.ellipse([110, gy - 40, 610, gy + 40], outline=(90, 70, 140, 255), width=3)
    fr.alpha_composite(load(f), (40, 60))  # single exact image, no blend
    d = ImageDraw.Draw(fr)
    seg = "TOP-DOWN" if pitch > 80 else "BOTTOM-UP" if pitch < -80 else \
        "SPIRAL DOWN" if pitch > 0 else "LEVEL" if pitch == 0 else "SPIRAL UNDER"
    d.rectangle([0, 0, 720, 52], fill=(0, 0, 0, 200))
    d.text((16, 11), f"{seg}  yaw {yaw % 360:.0f} pitch {pitch:+.0f}  {FPS}fps clean",
           fill=(255, 220, 80), font=_font)
    d.text((16, 1038), "CAPE JONES 360 clean orbit - Muse Cape", fill=(200, 200, 220), font=_font)
    fr.convert("RGB").save(f"{OUT}/{i:04d}.png")

tag = "exact" if MODE == "exact" else "clean"
OUT = f"{B}/proof/orbit-{tag}-frames-{FPS}"
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
with Pool(6) as pool:
    pool.map(render, list(enumerate(specs)), chunksize=16)
manifest = {"stats": stats,
            "method": "exact drawn frames + holds only; zero blend/warp/crossfade",
            "frames": [{"kind": s[0], "label": s[4], "yaw": round(s[2], 3),
                        "pitch": round(s[3], 3), "hold": s[5]} for s in specs]}
json.dump(manifest, open(f"{B}/proof/drone-orbit-360-{tag}-{FPS}fps-frame-order.json", "w"), indent=1)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS),
                "-i", f"{OUT}/%04d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-crf", "16", "-preset", "medium",
                f"{B}/proof/drone-orbit-360-{tag}-{FPS}fps.mp4"], check=True)
print("done", tag, FPS, len(specs))
