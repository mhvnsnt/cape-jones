#!/usr/bin/env python3
"""Attach owner EP01 vocal to EP01 PARTIAL scenes V17/V18/V19/V20.

Owner Dec 21 01:43-01:49 CST: vocal on V17 full MP4 / V18
(Immortal Qombat with a Q), title card fade 27.0s = vocal start.
Vocal t=0 = "Cape Jones" title intro, end of cold open. Owner
performed lines while watching: no trim, no re-time.
Episode audio ducked 0.35, vocal front, video copied untouched.
Default Cape Jones voice chain master, sha256 verified.
"""
import argparse, hashlib, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).parent
VOCAL = HERE / "EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.mp3"
VOCAL_SHA = "f5a0166941313e960b24ce39336c1fbca0ec53ea00dc4ea3b0426f4f99503cbb"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--title-card", type=float, default=27.0,
                    help="title card fade seconds = vocal start (default 27.0)")
    a = ap.parse_args()
    h = hashlib.sha256(VOCAL.read_bytes()).hexdigest()
    assert h == VOCAL_SHA, f"vocal sha mismatch {h}"
    delay = int(round(a.title_card * 1000))
    fc = (f"[0:a]volume=0.35[duck];"
          f"[1:a]adelay={delay}|{delay}[voc];"
          f"[duck][voc]amix=inputs=2:duration=first:normalize=0[a]")
    cmd = ["ffmpeg", "-y", "-i", a.src, "-i", str(VOCAL),
           "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", a.out]
    print(" ".join(cmd)); subprocess.run(cmd, check=True)
    print(f"attached: vocal t=0 at {a.title_card}s title card fade -> {a.out}")

if __name__ == "__main__":
    main()
