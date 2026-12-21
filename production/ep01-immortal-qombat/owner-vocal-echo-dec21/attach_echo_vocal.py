#!/usr/bin/env python3
"""Attach EP01 echo vocal to EP01 PARTIAL scenes V19/V20.

Owner Dec 21 09:50 CST: echo vocal mixing/mastering landed.
Vocal t=0 = title card fade at episode 27.0s. Echo starts
episode 2:02 = vocal t=95.0s, runs to the end (+3s tail).
No trim, no re-time. Episode audio ducked 0.35, vocal front,
video copied untouched. Attach to pre-VO picture/audio only;
never stack on a cut with vocal already baked in.
"""
import argparse, hashlib, pathlib, subprocess

HERE = pathlib.Path(__file__).parent
VOCAL = HERE / "EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card.mp3"
VOCAL_SHA = "415f27fff30f54d2547d3c2aed0e42194594e0ab1d3d3616814866be00e6b830"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--title-card", type=float, default=27.0,
                    help="title card fade seconds = vocal start (default 27.0)")
    a = ap.parse_args()
    h = hashlib.sha256(VOCAL.read_bytes()).hexdigest()
    assert h == VOCAL_SHA, f"echo vocal sha mismatch {h}"
    delay = int(round(a.title_card * 1000))
    fc = (f"[0:a]volume=0.35[duck];"
          f"[1:a]adelay={delay}|{delay}[voc];"
          f"[duck][voc]amix=inputs=2:duration=first:normalize=0[a]")
    cmd = ["ffmpeg", "-y", "-i", a.src, "-i", str(VOCAL),
           "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", a.out]
    print(" ".join(cmd)); subprocess.run(cmd, check=True)
    print(f"attached echo vocal: t=0 at {a.title_card}s, echo from episode 2:02 -> {a.out}")

if __name__ == "__main__":
    main()
