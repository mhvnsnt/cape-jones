#!/usr/bin/env python3
"""Pre-commit enforcement of PRE-RENDER GATE LAW (owner Dec 20 2026 23:15 CST).
Staged builders that render must call assert_gate first; staged build dirs
with build-manifest.json must PASS pre_render_gate; banned builder methods
fail anywhere staged. Enable once: git config core.hooksPath .githooks"""
import subprocess, sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from pre_render_gate import check_build, BANNED_CODE, GATE_FILES

staged = subprocess.run(["git", "diff", "--cached", "--name-only"],
                        capture_output=True, text=True).stdout.splitlines()
fails = []
dirs = set()
for f in staged:
    if os.path.basename(f) == "build-manifest.json":
        dirs.add(os.path.dirname(f) or ".")
    if f.endswith(".py") and os.path.basename(f) not in GATE_FILES and os.path.isfile(f):
        text = open(f, errors="ignore").read()
        for rx, label in BANNED_CODE:
            if rx.search(text):
                fails.append(f"{f}: banned builder method: {label}")
        renders = re.search(r"ffmpeg|VideoWriter|\.mp4|save\(.*\.png|render", text, re.I)
        if renders and "assert_gate" not in text and "pre_render_gate" not in text:
            fails.append(f"{f}: builder renders without assert_gate() first (pre-render gate law)")
for d in sorted(dirs):
    r = check_build(d)
    for x in r["fails"]:
        fails.append(f"{d} [{x['rule']}] {x['fail']}")
for f in fails:
    print("PRE-COMMIT GATE FAIL", f)
print("PRE-COMMIT GATE", "FAIL" if fails else "PASS", f"({len(staged)} staged files, {len(dirs)} build dirs)")
sys.exit(1 if fails else 0)
