#!/usr/bin/env python3
"""Smooth drone orbit over ALL 360 fixed cells — owner redo 2026-12-24.
First video smooth: continuous yaw, blended in-betweens, 3.75deg/frame @16fps.
Serpentine 360 jumpy: 12 yaw reversals, 120deg jumps. This: continuous spiral
descent, yaw monotonic (0 reversals), all 360 cells exact keyframes, labelled
registration-warped transitions, swept return to front. True ones per fps:
same path/duration, deg/frame scales (16:3.75, 24:2.5, 48:1.25).
Usage: render_drone_360_smooth.py [16|24|48]  — Muse Cape (smooth video lane)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math, json, subprocess, statistics, sys
from multiprocessing import Pool
B = os.path.expanduser("~/workspace/cape-jones-rig")
FPS = int(sys.argv[1]) if len(sys.argv) > 1 else 16
SCALE = FPS / 16.0
man = json.load(open(f"{B}/proof/clean-360-manifest.json"))
by_label = {c["label"]: c["file"] for c in man}
assert len(by_label) == 360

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

# frame specs: (kind, label_a, label_b, t, yaw, pitch, seg)
specs = []
_carry = 0.0
for i, (cy, p, label) in enumerate(keys):
    seg = "TOP-DOWN" if i == 0 else "BOTTOM-UP" if i == len(keys) - 1 else \
        "SPIRAL DOWN" if p > 0 else "LEVEL" if p == 0 else "SPIRAL UNDER"
    specs.append(("cell", label, label, 0.0, cy, p, seg))
    if i + 1 < len(keys):
        ny, np_, nlabel = keys[i + 1]
        base = max(3, math.ceil(abs(ny - cy) / 3.75), math.ceil(abs(np_ - p) / 3.0))
        _exact = base * SCALE + _carry
        steps = max(2, round(_exact)); _carry = _exact - steps
        for s in range(1, steps):
            t = s / steps
            specs.append(("transition", label, nlabel, t,
                          cy + (ny - cy) * t, p + (np_ - p) * t, seg))
start_yaw = keys[-1][0]
end_yaw = math.ceil((start_yaw + 360) / 360) * 360
ret = int((end_yaw - start_yaw) / 3.75 * SCALE)
for s in range(1, ret + 1):
    t = s / ret; te = t * t * (3 - 2 * t)
    specs.append(("return", "", "", t, start_yaw + (end_yaw - start_yaw) * t,
                  -90 + 90 * te, "SPIRAL BACK UP"))

dy = [b[4] - a[4] for a, b in zip(specs, specs[1:])]
dp = [b[5] - a[5] for a, b in zip(specs, specs[1:])]
cells = [s for s in specs if s[0] == "cell"]
stats = {"frames": len(specs), "fps": FPS, "duration_s": round(len(specs) / FPS, 2),
         "cell_keyframes": len(cells),
         "distinct_cells_shown_exact": len({s[1] for s in cells}),
         "transition_frames": len(specs) - len(cells),
         "max_abs_dyaw_per_frame": round(max(abs(x) for x in dy), 3),
         "max_abs_dpitch_per_frame": round(max(abs(x) for x in dp), 3),
         "mean_abs_dyaw_per_frame": round(statistics.mean(abs(x) for x in dy), 3),
         "yaw_direction_reversals": sum(1 for a, b in zip(dy, dy[1:]) if a > 0 > b),
         "method": "same path/duration all fps; true ones, deg/frame scales with fps",
         "old_serpentine": {"frames": 360, "fps": 24, "max_abs_dyaw": 120.0,
                            "max_abs_dpitch": 15.0, "yaw_reversals": 12},
         "first_video_354": {"frames": 272, "fps": 16, "dyaw_per_frame": 3.75}}
print(json.dumps(stats, indent=1), flush=True)
assert stats["distinct_cells_shown_exact"] == 360
assert stats["yaw_direction_reversals"] == 0

# ---- per-worker rendering at display size, cells downscaled once ----
_cache, _bbox = {}, {}
def load(label):
    if label not in _cache:
        im = Image.open(os.path.join(B, by_label[label])).convert("RGBA")
        _bbox[label] = tuple(v * 0.8 for v in
                             im.split()[3].point(lambda v: 255 if v > 10 else 0).getbbox())
        _cache[label] = im.resize((640, 960), Image.LANCZOS)
    return _cache[label]

def warp(img, src, dst):
    sx = (dst[2] - dst[0]) / max(1, src[2] - src[0])
    sy = (dst[3] - dst[1]) / max(1, src[3] - src[1])
    tx, ty = dst[0] - src[0] * sx, dst[1] - src[1] * sy
    return img.transform(img.size, Image.AFFINE,
                         (1 / sx, 0, -tx / sx, 0, 1 / sy, -ty / sy),
                         resample=Image.BILINEAR)

def registered_blend(la, lb, t):
    a, b = load(la), load(lb)
    ba, bb = _bbox[la], _bbox[lb]
    dst = tuple(ba[i] + (bb[i] - ba[i]) * t for i in range(4))
    return Image.blend(warp(a, ba, dst), warp(b, bb, dst), t)

def sample(yaw, pitch):
    if pitch >= 82.5 or pitch <= -82.5:
        pole = load("pole-top_p+90" if pitch > 0 else "pole-bottom_p-90")
        y = round((yaw % 360) / 11.25) * 11.25 % 360
        row = load(lab(y, 75 if pitch > 0 else -75))
        return Image.blend(row, pole, max(0.0, min(1.0, (abs(pitch) - 75) / 15)))
    y0 = math.floor((yaw % 360) / 11.25) * 11.25; ty = ((yaw % 360) - y0) / 11.25
    p0 = max(-75, min(60, math.floor(pitch / 15) * 15)); tp = (pitch - p0) / 15
    a = Image.blend(load(lab(y0 % 360, p0)), load(lab((y0 + 11.25) % 360, p0)), ty)
    b = Image.blend(load(lab(y0 % 360, p0 + 15)), load(lab((y0 + 11.25) % 360, p0 + 15)), ty)
    return Image.blend(a, b, max(0.0, min(1.0, tp)))

try: _font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
except Exception: _font = ImageFont.load_default()
_vig = Image.new("L", (720, 1080), 0); _vd = ImageDraw.Draw(_vig)
for i in range(60):
    _vd.ellipse([-220 + i * 7, -260 + i * 7, 940 - i * 7, 1340 - i * 7],
                outline=min(64, i * 2))
_vig = _vig.filter(ImageFilter.GaussianBlur(40))
_black = Image.new("RGBA", (720, 1080), (0, 0, 0, 255))
_bg = Image.new("RGBA", (810, 1170), (14, 14, 22, 255)); _bd = ImageDraw.Draw(_bg)
for _gx in range(0, 810, 45):
    for _gy in range(0, 1170, 45):
        _bd.ellipse([_gx, _gy, _gx + 3, _gy + 3], fill=(52, 46, 78, 255))

def render(spec):
    kind, la, lb, t, yaw, pitch, seg = spec
    img = load(la) if kind == "cell" else \
        registered_blend(la, lb, t) if kind == "transition" else sample(yaw, pitch)
    ox, oy = int(-(yaw * 1.1) % 45), int(pitch * 0.8) % 45
    f = _bg.crop((45 - ox, 45 - oy, 765 - ox, 1125 - oy)).copy()
    d = ImageDraw.Draw(f, "RGBA")
    gy = int(880 - pitch * 3)
    sw, sa = int(300 - abs(pitch) * 1.1), int(120 - abs(pitch) * 0.55)
    d.ellipse([360 - sw, gy - 34, 360 + sw, gy + 34], fill=(0, 0, 0, max(35, sa)))
    d.ellipse([110, gy - 40, 610, gy + 40], outline=(90, 70, 140, 255), width=3)
    f.alpha_composite(img, (40, 60))
    f = Image.composite(_black, f, _vig)
    d = ImageDraw.Draw(f)
    d.rectangle([0, 0, 720, 52], fill=(0, 0, 0))
    d.text((16, 11), f"{seg}  yaw {yaw % 360:.0f} pitch {pitch:+.0f}",
           fill=(255, 220, 80), font=_font)
    d.text((16, 1038), "CAPE JONES 360 smooth drone - Muse Cape",
           fill=(200, 200, 220), font=_font)
    return f.convert("RGB").tobytes()

if __name__ == "__main__":
    out_mp4 = f"{B}/proof/drone-orbit-360-smooth-{FPS}fps.mp4"
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1080",
         "-r", str(FPS), "-i", "-", 
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
         "-preset", "veryfast", out_mp4],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with Pool(4) as pool:
        for raw in pool.imap(render, specs, chunksize=8):
            ff.stdin.write(raw)
    ff.stdin.close(); ff.wait()
    assert ff.returncode == 0
    manifest = {"stats": stats,
                "supersedes": "proof/drone-orbit-360.mp4 (serpentine, owner: too jumpy)",
                "path": "continuous spiral descent top pole -> 11 pitch rows -> bottom "
                        "pole, yaw monotonic, near-pole interleaved, registration-warped "
                        "labelled transitions (not cells), swept return to front level",
                "frames": [{"yaw": round(s[4], 3), "pitch": round(s[5], 3),
                            "kind": s[0],
                            "label": s[1] if s[0] == "cell" else
                            f"{s[1]} -> {s[2]} t={s[3]:.2f}" if s[0] == "transition"
                            else f"return-spiral t={s[3]:.3f}",
                            "seg": s[6]} for s in specs]}
    json.dump(manifest, open(
        f"{B}/proof/drone-orbit-360-smooth-{FPS}fps-frame-order.json", "w"), indent=1)
    if FPS == 16:
        subprocess.run(["ffmpeg", "-y", "-i", out_mp4, "-vf",
                        "fps=8,scale=360:-1:flags=lanczos", "-loop", "0",
                        f"{B}/proof/drone-orbit-360-smooth.gif"],
                       check=True, capture_output=True)
    print("done", out_mp4, len(specs), "frames")
