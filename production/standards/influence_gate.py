#!/usr/bin/env python3
"""Cape Jones influence gate — measures a cut against the five-influence standards.

Influences (owner, 2026-12-18): Metalocalypse, Aqua Teen Hunger Force,
The Amazing World of Gumball, JoJo's Bizarre Adventure, $UPEREGO.
Standards and sources: docs/influences/INFLUENCE-STANDARDS.md

What this gate MEASURES from the video file (no human opinion):
  IS-01 rig/motion alive   longest run of dead (near-identical) frames, % of frames moving
  IS-02 hard out           the cut ends on black reached by a cut (<=2 frames), not a fade,
                           OR a declared JoJo-style freeze card (manifest "ending": "tbc_freeze")
  IS-03 light = feeling    at least one deliberate color-key change (chroma shift) in the cut
  IS-04 format             runtime inside a declared format band; 24 fps
  IS-05 sound              audio track present and not silent; a beat of quiet before the out
                           (delivery stage only — picture-stage cuts get WARN, not FAIL)
  IS-06 pacing             shot count + average/longest shot length (reported; floored)
What it CHECKS FROM THE MANIFEST (declared by the lane, verified by eye before delivery):
  IS-07..IS-12, see INFLUENCE-STANDARDS.md.

No-regress floor: production/standards/influence-floor.json holds the measured
numbers of cuts the owner approved. A new cut of the same "track" may not fall
below them. `--approve "<owner words + time>"` raises the floor (never lowers it).

Usage:
  python3 influence_gate.py CUT.mp4 [--manifest cut.json] [--stage picture|delivery]
                            [--track purple-lot-2d] [--approve "owner quote, time"] [--json out.json]
  python3 influence_gate.py --self-test
Exit code 0 = PASS (warnings allowed), 1 = FAIL.
"""
import argparse, json, os, subprocess, sys, tempfile, datetime
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FLOOR_PATH = os.path.join(HERE, "influence-floor.json")

# Measurement constants (calibrated 2026-12-18 on Purple Lot 2D v3; see INFLUENCE-STANDARDS.md §Calibration)
ANALYSIS_W, ANALYSIS_H = 160, 90
DEAD_DIFF = 0.025         # mean abs diff (0-255) at 160x90; codec noise on a true freeze measured <= 0.022
MOTION_WINDOW = 3         # a frame is alive if anything changed within the last 3 frames (animating on 1s, 2s or 3s)
MAX_DEAD_RUN_S = 1.5      # IS-01: no dead stretch longer than 1.5 s (36 frames at 24 fps)
MIN_MOVING_PCT = 70.0     # IS-01: at least 70% of frames move
BLACK_LUMA = 10.0         # IS-02: frame counts as black below this mean luma
MIN_BLACK_TAIL_S = 0.25   # IS-02: at least 6 frames of black at the end
MAX_FADE_FRAMES = 2       # IS-02: luma must fall to black within 2 frames (a cut, not a fade)
KEY_SHIFT = 18.0          # IS-03: chroma (a,b) centroid shift that counts as a color-key change
FLOOR_TOL_MOVING_PCT = 2.0   # floor tolerance: a couple of extra held frames is not a regression
FLOOR_TOL_DEAD_S = 0.25      # floor tolerance: a held beat up to 1/4 s longer than the approved cut
CUT_DIFF = 28.0           # IS-06: mean abs diff that counts as a picture cut
FORMATS = {               # IS-04 runtime bands, seconds
    "test-cut": (8, 45),
    "short": (45, 180),        # $UPEREGO-style short, 1:06-2:28 observed
    "segment-11": (630, 690),  # ATHF / Metalocalypse / Gumball 11-minute segment
    "cold-open": (20, 120),
}
MANIFEST_CHECKS = [
    ("IS-07", "dialogue_first", "Voice/radio play cut before the animation was posed (ATHF, $UPEREGO)"),
    ("IS-08", "rig_route", "Shot made on the show's own rig for its medium (2D rig for 2D, full skeleton for 3D)"),
    ("IS-09", "hero_shots", "Spectacle rationed: hero shots <= 1 per short, <= 3 per segment (Metalocalypse, $UPEREGO)"),
    ("IS-10", "sincere_and_undercut", "One sincere beat + one undercut named (the $UPEREGO pairing; ATHF anticlimax)"),
    ("IS-11", "universe_language", "Each JoJo-derived device names the feeling it carries (canon: JoJo = universe languages only)"),
    ("IS-12", "grounded_in_real_place", "Characters sit in a real, specific place with contact/shadow grounding (Gumball, $UPEREGO)"),
]


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate",
               "-show_entries", "format=duration", "-of", "json", path])
    info = json.loads(out.stdout or "{}")
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    fps, has_audio = 0.0, False
    for s in info.get("streams", []):
        if s.get("codec_type") == "video" and not fps:
            n, d = s.get("r_frame_rate", "0/1").split("/")
            fps = float(n) / float(d or 1)
        if s.get("codec_type") == "audio":
            has_audio = True
    return dur, fps, has_audio


def frames(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf",
                          f"scale={ANALYSIS_W}:{ANALYSIS_H}:flags=area", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    n = len(raw) // (ANALYSIS_W * ANALYSIS_H * 3)
    return np.frombuffer(raw[: n * ANALYSIS_W * ANALYSIS_H * 3], np.uint8).reshape(n, ANALYSIS_H, ANALYSIS_W, 3).astype(np.float32)


def audio_rms(path, rate=8000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(rate),
                          "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    return a, rate


def chroma(f):
    # cheap opponent-color chroma: a = R-G, b = (R+G)/2 - B, on 0-255 scale
    r, g, b = f[..., 0].mean(), f[..., 1].mean(), f[..., 2].mean()
    return np.array([r - g, (r + g) / 2 - b])


def measure(path):
    dur, fps, has_audio = probe(path)
    F = frames(path)
    n = len(F)
    fps = fps or 24.0
    luma = (F[..., 0] * 0.299 + F[..., 1] * 0.587 + F[..., 2] * 0.114).mean(axis=(1, 2))
    diffs = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2, 3)) if n > 1 else np.zeros(0)
    nonblack = luma >= BLACK_LUMA
    # exclude the black tail from motion stats
    last_pic = int(np.max(np.nonzero(nonblack))) if nonblack.any() else -1
    d_pic = diffs[: max(last_pic, 0)]
    win = np.array([d_pic[max(0, i - MOTION_WINDOW + 1): i + 1].max() for i in range(len(d_pic))]) if len(d_pic) else d_pic
    moving = win >= DEAD_DIFF
    run_len = best = 0
    for m in moving:
        run_len = 0 if m else run_len + 1
        best = max(best, run_len)
    # ending
    tail_black = n - 1 - last_pic if last_pic >= 0 else n
    fade_frames = 0
    if last_pic >= 0 and tail_black > 0:
        ref = np.median(luma[max(0, last_pic - 24): max(1, last_pic - 6)]) if last_pic > 8 else luma[last_pic]
        i = last_pic
        while i > 0 and luma[i] < 0.85 * ref and luma[i] >= BLACK_LUMA:
            fade_frames += 1
            i -= 1
    # cuts / shots
    cut_idx = [i + 1 for i, d in enumerate(d_pic) if d >= CUT_DIFF]
    bounds = [0] + cut_idx + [last_pic + 1]
    shots = [b - a for a, b in zip(bounds[:-1], bounds[1:]) if b > a]
    # color keys: chroma centroid per shot (or per second window if few shots)
    windows = [(a, b) for a, b in zip(bounds[:-1], bounds[1:]) if b - a >= 3]
    if len(windows) < 3 and last_pic > fps:
        step = int(fps)
        windows = [(a, min(a + step, last_pic + 1)) for a in range(0, last_pic + 1, step)]
    cents = [np.mean([chroma(F[k]) for k in range(a, b)], axis=0) for a, b in windows]
    key_shift = 0.0
    for i in range(len(cents)):
        for j in range(i + 1, len(cents)):
            key_shift = max(key_shift, float(np.linalg.norm(cents[i] - cents[j])))
    m = {
        "duration_s": round(dur or n / fps, 3), "fps": round(fps, 3), "frames": n,
        "picture_frames": last_pic + 1,
        "max_dead_run_s": round(best / fps, 3), "moving_pct": round(100.0 * moving.mean(), 1) if len(moving) else 0.0,
        "black_tail_s": round(tail_black / fps, 3), "fade_frames": fade_frames,
        "max_key_shift": round(key_shift, 2),
        "shots": len(shots), "avg_shot_s": round(float(np.mean(shots)) / fps, 2) if shots else 0.0,
        "longest_shot_s": round(max(shots) / fps, 2) if shots else 0.0,
        "has_audio": has_audio,
    }
    if has_audio:
        a, rate = audio_rms(path)
        if len(a):
            m["audio_rms"] = round(float(np.sqrt(np.mean(a ** 2))), 5)
            # quiet beat before the out: any 1/3 s window in the last 3 s of picture under 25% of overall RMS
            end = int((last_pic + 1) / fps * rate)
            seg = a[max(0, end - 3 * rate): end]
            win = rate // 3
            q = [np.sqrt(np.mean(seg[i:i + win] ** 2)) for i in range(0, max(1, len(seg) - win), win // 2)] if len(seg) > win else []
            m["quiet_beat_before_out"] = bool(q) and bool(min(q) < 0.25 * max(m["audio_rms"], 1e-6))
        else:
            m["audio_rms"] = 0.0
            m["quiet_beat_before_out"] = False
    return m


def gate(m, manifest, stage, floor):
    R = []
    def add(code, status, msg):
        R.append({"standard": code, "status": status, "detail": msg})
    # IS-01
    ok = m["max_dead_run_s"] <= MAX_DEAD_RUN_S and m["moving_pct"] >= MIN_MOVING_PCT
    add("IS-01", "PASS" if ok else "FAIL",
        f"longest dead stretch {m['max_dead_run_s']}s (max {MAX_DEAD_RUN_S}), moving {m['moving_pct']}% (min {MIN_MOVING_PCT})")
    # IS-02
    ending = manifest.get("ending", "hard_cut")
    if ending == "tbc_freeze":
        add("IS-02", "PASS", "declared JoJo-style freeze card ending (check by eye: freeze + color filter + arrow card + music in)")
    else:
        ok = m["black_tail_s"] >= MIN_BLACK_TAIL_S and m["fade_frames"] <= MAX_FADE_FRAMES
        add("IS-02", "PASS" if ok else "FAIL",
            f"black tail {m['black_tail_s']}s (min {MIN_BLACK_TAIL_S}), fade frames {m['fade_frames']} (max {MAX_FADE_FRAMES})")
    # IS-03
    ok = m["max_key_shift"] >= KEY_SHIFT
    add("IS-03", "PASS" if ok else "FAIL", f"largest color-key shift {m['max_key_shift']} (min {KEY_SHIFT})")
    # IS-04
    fmt = manifest.get("format", "test-cut")
    lo, hi = FORMATS.get(fmt, FORMATS["test-cut"])
    ok_len = lo <= m["duration_s"] <= hi
    ok_fps = abs(m["fps"] - 24) < 0.01
    add("IS-04", "PASS" if ok_len and ok_fps else "FAIL",
        f"format {fmt}: {m['duration_s']}s in [{lo},{hi}]; fps {m['fps']} (24 required)")
    # IS-05
    if stage == "delivery":
        ok = m["has_audio"] and m.get("audio_rms", 0) > 0.005 and m.get("quiet_beat_before_out", False)
        add("IS-05", "PASS" if ok else "FAIL",
            f"audio {m['has_audio']}, rms {m.get('audio_rms')}, quiet beat before out {m.get('quiet_beat_before_out')}")
    else:
        add("IS-05", "WARN" if not m["has_audio"] else "PASS",
            "picture-stage cut: no sound yet (required at delivery)" if not m["has_audio"] else f"audio rms {m.get('audio_rms')}")
    # IS-06 (report)
    add("IS-06", "INFO", f"{m['shots']} shots, avg {m['avg_shot_s']}s, longest {m['longest_shot_s']}s")
    # IS-07..12 manifest
    decl = manifest.get("declared", {})
    for code, key, desc in MANIFEST_CHECKS:
        v = decl.get(key)
        if key == "hero_shots" and isinstance(v, int):
            cap = 1 if fmt in ("short", "test-cut", "cold-open") else 3
            add(code, "PASS" if v <= cap else "FAIL", f"{v} hero shot(s), cap {cap} for {fmt}")
        elif v:
            add(code, "PASS", f"declared: {v}")
        else:
            add(code, "FAIL" if stage == "delivery" else "WARN", f"not declared — {desc}")
    # floor
    t = manifest.get("track")
    if t and t in floor.get("tracks", {}):
        fl = floor["tracks"][t]["metrics"]
        worse = []
        if m["moving_pct"] < fl["moving_pct"] - FLOOR_TOL_MOVING_PCT:
            worse.append(f"moving {m['moving_pct']}% < floor {fl['moving_pct']}% (-{FLOOR_TOL_MOVING_PCT} tolerance)")
        if m["max_dead_run_s"] > fl["max_dead_run_s"] + FLOOR_TOL_DEAD_S:
            worse.append(f"dead stretch {m['max_dead_run_s']}s > floor {fl['max_dead_run_s']}s (+{FLOOR_TOL_DEAD_S}s tolerance)")
        if m["max_key_shift"] < fl["max_key_shift"] * 0.9: worse.append(f"key shift {m['max_key_shift']} < 90% of floor {fl['max_key_shift']}")
        add("FLOOR", "FAIL" if worse else "PASS",
            ("; ".join(worse)) if worse else f"at or above the approved floor for '{t}' ({floor['tracks'][t]['approved']})")
    return R


def load_floor():
    if os.path.exists(FLOOR_PATH):
        with open(FLOOR_PATH) as fh:
            return json.load(fh)
    return {"rule": "floor only rises", "tracks": {}}


def approve(floor, track, m, note, path):
    cur = floor["tracks"].get(track)
    new = {"moving_pct": m["moving_pct"], "max_dead_run_s": m["max_dead_run_s"], "max_key_shift": m["max_key_shift"]}
    if cur:  # floor only rises: keep the better of old and new per metric
        old = cur["metrics"]
        new = {"moving_pct": max(old["moving_pct"], new["moving_pct"]),
               "max_dead_run_s": min(old["max_dead_run_s"], new["max_dead_run_s"]),
               "max_key_shift": max(old["max_key_shift"], new["max_key_shift"])}
    floor["tracks"][track] = {"approved": note, "cut": path, "metrics": new,
                              "recorded": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                              "history": (cur or {}).get("history", []) + [{"note": note, "cut": path, "measured": m}]}
    with open(FLOOR_PATH, "w") as fh:
        json.dump(floor, fh, indent=2)


def self_test():
    d = tempfile.mkdtemp(prefix="influence-gate-")
    good = os.path.join(d, "good.mp4"); dead = os.path.join(d, "dead.mp4"); fade = os.path.join(d, "fade.mp4")
    # good: moving purple->orange relight, hard cut to black
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x5a2a8a:s=320x180:r=24:d=2.5",
         "-f", "lavfi", "-i", "color=c=0xc87a28:s=320x180:r=24:d=2.5", "-f", "lavfi", "-i", "testsrc2=s=64x36:r=24:d=5",
         "-f", "lavfi", "-i", "color=c=black:s=320x180:r=24:d=0.5", "-filter_complex",
         "[0][1]concat=n=2:v=1[bg];[bg][2]overlay=x='40*t':y=60:shortest=1[p];[p][3]concat=n=2:v=1", good])
    # dead: 4 s freeze
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=purple:s=320x180:r=24:d=4",
         "-f", "lavfi", "-i", "color=c=black:s=320x180:r=24:d=0.5", "-filter_complex", "[0][1]concat=n=2:v=1", dead])
    # fade: moving, but fades out over 1 s
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=24:d=5,fade=t=out:st=4:d=1",
         "-f", "lavfi", "-i", "color=c=black:s=320x180:r=24:d=0.5", "-filter_complex", "[0][1]concat=n=2:v=1", fade])
    man = {"format": "test-cut"}
    def status(p, code):
        return [r for r in gate(measure(p), man, "picture", {"tracks": {}}) if r["standard"] == code][0]["status"]
    checks = [("good IS-01", status(good, "IS-01"), "PASS"), ("good IS-02", status(good, "IS-02"), "PASS"),
              ("good IS-03", status(good, "IS-03"), "PASS"), ("dead IS-01", status(dead, "IS-01"), "FAIL"),
              ("dead IS-03", status(dead, "IS-03"), "FAIL"), ("fade IS-02", status(fade, "IS-02"), "FAIL")]
    bad = [c for c in checks if c[1] != c[2]]
    for c in checks:
        print(f"{'ok ' if c[1] == c[2] else 'BAD'} {c[0]}: got {c[1]}, want {c[2]}")
    print("SELF-TEST", "FAIL" if bad else "PASS")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cut", nargs="?")
    ap.add_argument("--manifest")
    ap.add_argument("--stage", choices=["picture", "delivery"], default="picture")
    ap.add_argument("--track")
    ap.add_argument("--approve", help="owner's words + time; records this cut as the new floor for --track")
    ap.add_argument("--json")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(self_test())
    if not a.cut:
        ap.error("cut path required")
    manifest = json.load(open(a.manifest)) if a.manifest else {}
    if a.track:
        manifest["track"] = a.track
    floor = load_floor()
    m = measure(a.cut)
    R = gate(m, manifest, a.stage, floor)
    print(f"INFLUENCE GATE — {os.path.basename(a.cut)} — stage {a.stage}")
    for r in R:
        print(f"  {r['status']:<4} {r['standard']:<6} {r['detail']}")
    failed = any(r["status"] == "FAIL" for r in R)
    print("RESULT:", "FAIL" if failed else "PASS")
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w") as fh:
            json.dump({"cut": a.cut, "stage": a.stage, "metrics": m, "results": R, "pass": not failed}, fh, indent=2)
    if a.approve:
        if not manifest.get("track"):
            sys.exit("--approve needs --track")
        if failed:
            sys.exit("refusing to record a floor from a cut that fails the gate")
        approve(floor, manifest["track"], m, a.approve, os.path.relpath(a.cut, os.path.dirname(os.path.dirname(HERE))))
        print("floor recorded for", manifest["track"])
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
