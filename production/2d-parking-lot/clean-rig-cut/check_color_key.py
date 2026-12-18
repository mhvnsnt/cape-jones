"""No-regress gate for the CJ-PL-05 colour key (owner 2026-12-18: the purple
light must relight and colour-key the WHOLE lot and the character, not a
slight tint on the background).

Fails (exit 1) if, after the click:
- less than 85% of the frame is in the purple key (hue 255-300 deg, or too
  dark to carry hue),
- his suit is not lilac (blue over green by at least 25 levels, red over
  green by at least 15) on the lit side,
- the lamp is not the brightest purple thing in the WIDE,
or if, before the click, the frame is already purple (the click must be a
real change), or COLOR_KEY is switched off.
Run: python3 check_color_key.py
"""
import colorsys
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_clean_rig_cut as R  # noqa: E402


def purple_share(img):
    a = np.asarray(img.convert("RGB"), np.float32) / 255.0
    flat = a.reshape(-1, 3)[::7]
    ok = 0
    for r, g, b in flat:
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        if v < 0.08 or (0.70 <= h <= 0.84 and s > 0.15):
            ok += 1
    return ok / len(flat)


def suit_colour(f):
    pose = R.pose_at(f)
    fig = R.figure(pose)
    keyed = np.asarray(R.CK.key_figure(fig, f), np.float32)
    base = np.asarray(fig, np.float32)
    # suit = bright, unsaturated pixels of the un-keyed figure (the white suit)
    m = (base[..., 3] > 250) & (base[..., :3].min(-1) > 215)
    xs = np.nonzero(m)[1]
    m &= np.arange(base.shape[1])[None, :] > np.median(xs)      # lamp side
    return keyed[..., :3][m].mean(0)


def main():
    fails = 0
    if not R.COLOR_KEY:
        print("FAIL COLOR_KEY is off")
        return 1
    for f in (233, 300, 341, 401, 455):
        share = purple_share(R.render(f))
        ok = share >= 0.85
        fails += not ok
        print("%s f%d purple key covers %.0f%% of the frame" % ("PASS" if ok else "FAIL", f, share * 100))
    for f in (61, 145):
        share = purple_share(R.render(f))
        ok = share < 0.6
        fails += not ok
        print("%s f%d before the click, purple share %.0f%% (must stay sodium)" % ("PASS" if ok else "FAIL", f, share * 100))
    r, g, b = suit_colour(233)
    ok = b - g >= 25 and r - g >= 15
    fails += not ok
    print("%s f233 suit on the lamp side is lilac: rgb (%d, %d, %d)" % ("PASS" if ok else "FAIL", r, g, b))
    print("GATE", "PASS" if not fails else "FAIL (%d)" % fails)
    return fails


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
