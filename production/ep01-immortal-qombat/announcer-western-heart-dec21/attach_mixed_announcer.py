#!/usr/bin/env python3
"""Attach Western Heart MIXED announcer bank to Ep1 assembly at wired cues.
Usage: attach_mixed_announcer.py <mixed-bank-dir> <episode.mp4> <out.mp4>
Mixed files keep owner filenames; cue times from announcer-manifest.json."""
import json, os, subprocess, sys
bank_dir, episode, out = sys.argv[1], sys.argv[2], sys.argv[3]
man = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "announcer-manifest.json")))
cues = man["cue_map"]
inputs, filt = [], []
for i, c in enumerate(cues):
    p = os.path.join(bank_dir, c["file"])
    if not os.path.exists(p):
        sys.exit(f"MISSING mixed file: {p}")
    inputs += ["-i", p]
    ms = int(c["t"] * 1000)
    filt.append(f"[{i+1}:a]adelay={ms}|{ms},volume=1.4[a{i}]")
mix = ("[0:a]volume=0.55[base];" + ";".join(filt) + ";[base]" +
       "".join(f"[a{i}]" for i in range(len(cues))) +
       f"amix=inputs={len(cues)+1}:normalize=0,alimiter=limit=0.95[out]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", episode] + inputs +
               ["-filter_complex", mix, "-map", "0:v", "-map", "[out]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
print("attached", len(cues), "announcer cues ->", out)
