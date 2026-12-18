"""Floor gate: Purple Lot v4 standalone, approved by Marq 2026-12-18 11:36 CT.

  "that standalone cut. The quality of that, make that the gate, bro. Don't
   never let us regress or drop beneath that."

  python3 check_v4_floor.py [cut.mp4] [--lead N]
      (default: the newest cut, purple-lot-2d-rig-cut-v5.mp4; --lead is how many frames come
       before the cut's frame 1, e.g. 60 for the TRIPPEDD version: 12 black +
       48 segment card)

Measures a finished Purple Lot cut (the mp4 itself, not the script) against
APPROVED-FLOOR-v4.json:
  picture  1280x720 or larger, 24 fps, 480 frames or more
  grade    purple share of the frame after the remote click, sodium before it
  suit     lamp-side suit lilac after the click (b-g, r-g)
  sound    has audio, integrated loudness and true peak in the delivery band
It fails if any number drops below the floor. The floor only rises: a later
approved cut may raise these numbers, never lower them.
Run with run_gates.sh, together with the layer-order, color-key and Blender
gates, and production/standards/influence_gate.py.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_color_key import purple_share  # noqa: E402

FLOOR = os.path.join(HERE, "APPROVED-FLOOR-v4.json")


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,nb_frames",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    st = json.loads(out)["streams"]
    v = next(s for s in st if s["codec_type"] == "video")
    n, d = v["r_frame_rate"].split("/")
    return {"w": v["width"], "h": v["height"], "fps": float(n) / float(d), "frames": int(v.get("nb_frames", 0)),
            "audio": any(s["codec_type"] == "audio" for s in st)}


def frame(path, f, fps):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.4f" % ((f - 1 + 0.5) / fps), "-i", path, "-frames:v", "1",
                          "-vf", "scale=1280:720", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(720, 1280, 3))


def loudness(path):
    err = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", err)[-1])
    return i, tp


def measure(path, fl, lead=0):
    p = probe(path)
    after = [purple_share(frame(path, f + lead, p["fps"])) for f in fl["grade"]["after_frames"]]
    before = [purple_share(frame(path, f + lead, p["fps"])) for f in fl["grade"]["before_frames"]]
    a = np.asarray(frame(path, fl["suit"]["frame"] + lead, p["fps"])).astype(int)
    x0, y0, x1, y1 = fl["suit"]["box"]
    px = a[y0:y1, x0:x1].reshape(-1, 3)
    px = px[px.sum(1) > 330]                 # the suit's lit white, not the ink lines
    r, g, b = px.mean(0) if len(px) else (0, 0, 0)
    m = {**p, "after_min": min(after), "before_max": max(before), "suit_bg": b - g, "suit_rg": r - g}
    if p["audio"]:
        m["lufs"], m["true_peak"] = loudness(path)
    return m


def main():
    args = [a for a in sys.argv[1:]]
    lead = 0
    if "--lead" in args:
        i = args.index("--lead")
        lead = int(args[i + 1])
        del args[i:i + 2]
    cut = args[0] if args else os.path.join(HERE, "purple-lot-2d-rig-cut-v5.mp4")
    fl = json.load(open(FLOOR))
    m = measure(cut, fl, lead)
    lim, bad = fl["limits"], []
    def need(ok, msg):
        print(("PASS " if ok else "FAIL ") + msg)
        if not ok:
            bad.append(msg)
    need(m["w"] >= lim["min_width"] and m["h"] >= lim["min_height"], "picture %dx%d (floor %dx%d)" % (m["w"], m["h"], lim["min_width"], lim["min_height"]))
    need(abs(m["fps"] - lim["fps"]) < 0.01, "fps %.2f (must be %d)" % (m["fps"], lim["fps"]))
    need(m["frames"] - lead >= lim["min_frames"], "frames %d (floor %d)" % (m["frames"], lim["min_frames"]))
    need(m["after_min"] >= lim["purple_share_after_min"], "purple takes the lot after the click: %.1f%% (floor %.1f%%)" % (100 * m["after_min"], 100 * lim["purple_share_after_min"]))
    need(m["before_max"] <= lim["purple_share_before_max"], "lot stays sodium before the click: %.1f%% purple (ceiling %.1f%%)" % (100 * m["before_max"], 100 * lim["purple_share_before_max"]))
    need(m["suit_bg"] >= lim["suit_b_minus_g_min"] and m["suit_rg"] >= lim["suit_r_minus_g_min"],
         "suit lilac on the lamp side: b-g %.0f, r-g %.0f (floor %d, %d)" % (m["suit_bg"], m["suit_rg"], lim["suit_b_minus_g_min"], lim["suit_r_minus_g_min"]))
    need(m["audio"], "has a sound track")
    if m["audio"]:
        need(lim["lufs_min"] <= m["lufs"] <= lim["lufs_max"], "loudness %.1f LUFS (band %.1f to %.1f)" % (m["lufs"], lim["lufs_min"], lim["lufs_max"]))
        need(m["true_peak"] <= lim["true_peak_max"], "true peak %.1f dBTP (max %.1f)" % (m["true_peak"], lim["true_peak_max"]))
    print("V4 FLOOR %s: %s" % ("FAIL" if bad else "PASS", os.path.basename(cut)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
