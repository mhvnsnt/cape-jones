"""Rig Jones 3 hand swaps cut from the owner's approved v4 concept
(brotherman-v4-cape-jones-correct.webp, Brotherman pointing at Cape Jones).

The v4 pointing hand is cut along its own ink (rembg isnet-anime single
figure matte, then the hand region above the wristband line), scaled to the
v3 body, and re-centred on the v3 wrist pivot so it is the same plane, pivot,
parent (Forearm) and z as the fist it replaces. One hand plane per side.

Rotation: the hand keeps v4's angle to its own forearm. In the rest frame that
is a fixed turn of (rest forearm angle - v4 forearm angle), so the swap is
right for any forearm pose."""
import os, json, math, hashlib
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
V4 = os.path.join(HERE, "..", "brotherman", "brotherman-v4-cape-jones-correct.webp")
MATTE = os.path.join(HERE, "work", "v4_matte_isnet.png")
import sys; sys.path.insert(0, HERE)
from rig_v3 import seg_angle

# measured on v4 at 2.5x (grid crop, process doc)
HAND_POLY = [(1016, 432), (1026, 380), (1052, 352), (1105, 343), (1150, 345), (1190, 352),
             (1198, 372), (1188, 392), (1152, 402), (1152, 446), (1142, 492), (1112, 516),
             (1084, 508)]
W4 = (1052, 470)            # v4 wrist (centre of the wristband's top edge)
E4 = (905, 528)             # v4 elbow side of the forearm (direction only)
SCALE = 1.42                # v3 fist width / v4 fist width (160 / 113)


def matte():
    if not os.path.exists(MATTE):
        from rembg import remove, new_session
        os.makedirs(os.path.dirname(MATTE), exist_ok=True)
        remove(Image.open(V4).convert("RGB"), session=new_session("isnet-anime")).save(MATTE)
    return Image.open(MATTE).getchannel("A")


def main():
    spec = json.load(open(os.path.join(HERE, "rig_v3.json")))
    J = spec["joints"]
    src = Image.open(V4).convert("RGBA")
    m = Image.new("L", src.size, 0); ImageDraw.Draw(m).polygon(HAND_POLY, fill=255)
    a = np.minimum(np.array(m), np.array(matte()))
    a = np.where(a > 128, 255, 0).astype(np.uint8)
    src.putalpha(Image.fromarray(a))
    rest_fa = seg_angle(J["elbow_L"], J["wrist_L"])
    v4_fa = seg_angle(E4, W4)
    turn = rest_fa - v4_fa                      # clockwise degrees
    # affine: concept px -> v4 px (inverse map for PIL)
    wx, wy = J["wrist_L"]
    th = math.radians(turn)
    c, s = math.cos(th), math.sin(th)
    W, H = spec["canvas"]
    # forward: p4 -> R(turn)*(p4-W4)*SCALE + wrist ; inverse below
    inv = (c / SCALE, s / SCALE, W4[0] - (c * wx + s * wy) / SCALE,
           -s / SCALE, c / SCALE, W4[1] - (-s * wx + c * wy) / SCALE)
    out = src.transform((W, H), Image.AFFINE, inv, resample=Image.BICUBIC)
    bb = out.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    crop = out.crop(bb)
    crop.save(os.path.join(HERE, "swaps", "HandL_point.png"))
    spec.setdefault("swaps", {})["HandL_point"] = {
        "piece": "HandL", "file": "swaps/HandL_point.png", "offset": [bb[0], bb[1]],
        "source": os.path.relpath(V4, HERE),
        "source_sha256": hashlib.sha256(open(V4, "rb").read()).hexdigest(),
        "turn_deg": round(turn, 2), "scale": SCALE}
    json.dump(spec, open(os.path.join(HERE, "rig_v3.json"), "w"), indent=1)
    print("HandL_point", bb, "turn", round(turn, 2))


if __name__ == "__main__":
    main()
