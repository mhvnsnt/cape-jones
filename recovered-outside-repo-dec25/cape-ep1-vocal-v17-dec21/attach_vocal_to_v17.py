#!/usr/bin/env python3
"""Attach owner EP01 vocal to EP01 PARTIAL scenes V17 full MP4.

Owner direction Dec 21 01:43 CST: vocal goes on V17
(production/ep01-immortal-qombat scenes V17), NOT the 69s
approved-mix assembly. Title card fade at 27.0s = vocal start.
Vocal t=0 (owner says "Cape Jones" title intro) lands at 27.0s.
No trim, no re-time: owner performed lines while watching.
Episode audio ducked to 0.35 under vocal, vocal front.
Default Cape Jones voice chain master (Space Ghost/Batman style,
not internal monologue), sha256 verified before attach.
"""
import hashlib, subprocess, sys, pathlib

VOCAL = pathlib.Path(__file__).parent / \
    "EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.mp3"
VOCAL_SHA = "f5a0166941313e960b24ce39336c1fbca0ec53ea00dc4ea3b0426f4f99503cbb"
TITLE_CARD_S = 27.0  # title card fade, vocal start (owner Dec 21 01:43 CST)

def main():
    if len(sys.argv) != 3:
        sys.exit("usage: attach_vocal_to_v17.py <EP01-partial-scenes-V17-full.mp4> <out.mp4>")
    src, out = sys.argv[1], sys.argv[2]
    h = hashlib.sha256(VOCAL.read_bytes()).hexdigest()
    assert h == VOCAL_SHA, f"vocal sha mismatch {h}"
    delay_ms = int(TITLE_CARD_S * 1000)
    fc = (f"[0:a]volume=0.35[duck];"
          f"[1:a]adelay={delay_ms}|{delay_ms}[voc];"
          f"[duck][voc]amix=inputs=2:duration=first:normalize=0[a]")
    cmd = ["ffmpeg", "-y", "-i", src, "-i", str(VOCAL),
           "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out]
    print(" ".join(cmd)); subprocess.run(cmd, check=True)
    print(f"attached: vocal t=0 at {TITLE_CARD_S}s title card fade -> {out}")

if __name__ == "__main__":
    main()
