"""Grade the 3D Purple Lot renders with the same colour key as the approved 2D cut.

  python3 grade_purple_lot_3d.py <render_dir> <out_dir>

Uses production/2d-parking-lot/clean-rig-cut/color_key.py (the repo's own
colour-key / lighting stack, COLOR-KEY-VFX-STACK-10.md order):
  before the click (f1-205): the sodium night, lut-08-warm-lamp mixed in
  the click (f206-213): the lamp's stutter drives how much of the key lands
  after: every pixel gradient-mapped through the measured purple key ramp
         (mixed over the 3D lighting so the shading stays), lut-04-purple,
         then the Level 5 highlight bloom (color_key.finish)
  f469-480: black (the hard out)
"""
import os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2d-parking-lot", "clean-rig-cut"))
import color_key as CK  # noqa: E402

KEY_MIX = 0.80          # how much of the frame takes the key's ramp (the rest is the 3D light, already purple)
LUT_PURPLE = 0.35
LUT_SODIUM = 0.30


def grade(img, f):
    if f >= 469:
        return Image.new("RGB", img.size, (0, 0, 0))
    a = np.asarray(img.convert("RGB"), np.float32)
    level, hum = CK.lamp_level(f)
    if level <= 0:
        out = CK.apply_lut(a, "lut-08-warm-lamp.cube", LUT_SODIUM)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    k = min(1.0, level)
    L = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]) / 255.0
    keyed = CK.ramp(np.clip(L * min(1.15, level * hum), 0, 1), CK.purple_stops())
    out = a * (1 - KEY_MIX * k) + keyed * KEY_MIX * k
    out = CK.apply_lut(out, "lut-04-purple.cube", LUT_PURPLE * k)
    return CK.finish(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), f)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    for f in range(1, 481):
        p = os.path.join(src, f"f{f:04d}.png")
        q = os.path.join(dst, f"f{f:04d}.png")
        if not os.path.exists(p) or (os.path.exists(q) and os.path.getmtime(q) > os.path.getmtime(p)):
            continue
        grade(Image.open(p), f).save(q)
    print("graded", dst)


if __name__ == "__main__":
    main()
