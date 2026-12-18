"""BROTHERMAN Rig Jones 3 movement + line test (silent, 5 s, 24 fps).

Concept hold -> blink -> arms down -> points at Cape (screen right, v4
pointing-hand swap) and says "keep up with the Joneses" (mouth on twos,
silent; the owner's recorded read replaces this timing when it exists) ->
fists back to the belt with a nod and a smile -> blink -> concept pose. Every frame is drawn from the
Rig Jones 3 pieces only (2D rig, no 3D)."""
import os, sys, subprocess, math, shutil
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rig_v3 import Rig, aim, seg_angle, CHAINS
import face_v3 as F

FPS, N = 24, 120
CW, CH, SC = 1080, 1240, 0.52
BG = (38, 28, 58, 255)
OUT = os.path.join(HERE, "renders")

rig = Rig()
J = rig.spec["joints"]
REST = {p: seg_angle(J[a], J[b]) for ch in CHAINS.values() for p, a, b in ch}
DOWN = {"UpperArmR": 8, "ForearmR": 2, "UpperArmL": -8, "ForearmL": -2}
POINT = {"UpperArmR": 8, "ForearmR": 2, "UpperArmL": -75, "ForearmL": -112}
# frame: (limb targets, base pose)
KEYS = [
    (0, {}, {}),
    (14, {}, {}),
    (26, DOWN, {"Torso": 1}),
    (38, POINT, {"Torso": -3, "Head": -5}),
    (64, POINT, {"Torso": -2, "Head": -3}),
    (80, {}, {"Torso": 2, "Head": 5}),
    (88, {}, {"Torso": 1, "Head": -2}),
    (96, {}, {"Head": 3}),
    (108, {}, {}),
    (N, {}, {}),
]
MOUTH = [(0, "rest"), (40, "E"), (44, "closed"), (46, "A"), (50, "closed"), (52, "TH"),
         (56, "O"), (60, "E"), (64, "closed"), (68, "smile"), (100, "rest")]
BLINK = {9: "half", 10: "closed", 11: "closed", 12: "half",
         90: "half", 91: "closed", 92: "half"}


def ease(t):
    return t * t * (3 - 2 * t)


def full(targets):
    return {p: targets.get(p, REST[p]) for p in REST}


def pose_at(f):
    for (f0, t0, b0), (f1, t1, b1) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            u = ease((f - f0) / max(1, f1 - f0))
            A, B = full(t0), full(t1)
            tg = {p: A[p] + (B[p] - A[p]) * u for p in A}
            base = {k: b0.get(k, 0) + (b1.get(k, 0) - b0.get(k, 0)) * u for k in set(b0) | set(b1)}
            return aim(rig, tg, base)
    return {}


def mouth_at(f):
    m = "rest"
    for s, shape in MOUTH:
        if f >= s:
            m = shape
    return m


def main():
    tmp = os.path.join("/tmp", "bm_rj3_frames"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    os.makedirs(OUT, exist_ok=True)
    head = rig.img["Head"]; off = tuple(rig.spec["pieces"]["Head"]["offset"])
    cache = {}
    for f in range(N):
        key = (mouth_at(f), BLINK.get(f, "open"))
        if key not in cache:
            cache[key] = F.apply(head, off, *key)
        pose = pose_at(f)
        breath = 4 * math.sin(f / FPS * 2 * math.pi * 0.5)
        c = Image.new("RGBA", (CW, CH), BG)
        rig.draw(c, pose, at=(CW / 2, J["waist"][1] * SC + 40 + breath), scale=SC,
                 swaps={"Head": cache[key], **({"HandL": "HandL_point"} if 31 <= f <= 70 else {})})
        c.convert("RGB").save(os.path.join(tmp, "f%04d.png" % f))
    mp4 = os.path.join(OUT, "brotherman-rj3-test-cut.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                    os.path.join(tmp, "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", mp4], check=True)
    sheet = Image.new("RGB", (6 * 360, 2 * 413), BG[:3])
    for i, f in enumerate(range(0, N, 10)):
        im = Image.open(os.path.join(tmp, "f%04d.png" % f)).resize((360, 413))
        ImageDraw.Draw(im).text((6, 4), "f%d" % f, fill=(255, 255, 0))
        sheet.paste(im, ((i % 6) * 360, (i // 6) * 413))
    sheet.save(os.path.join(OUT, "brotherman-rj3-test-cut-sheet.jpg"), quality=90)
    print(mp4)


if __name__ == "__main__":
    main()
