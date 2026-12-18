"""Purple Lot sound track (CJ-PL-01..07): ambience and SFX only, cut to the
picture's frame numbers. No synthesized voice, ever (owner rule): the line
"ah, that's better" (CJ-PL-07, f380-416) is left as a clean slot over room
tone, no music bed under it (BOARD-LIST.md), until the owner's own read is
dropped in with --voice.

Elements, all generated here (no third-party audio):
- night lot room tone + distant traffic, the whole cut
- sodium lamp buzz (120 Hz family), panned to the lamp (frame right), f1-205
- cape rustle on the cape-first rise, f121-150
- remote button click on the thumb press, f196
- the broken streetlight relight: a zap and the same stutter as the
  picture's flicker (color_key.lamp_level), then the purple hum (lower,
  beating), f206-468
- hard cut to black at f469: the sound cuts with the picture.

Usage: python3 make_track.py out.wav [--voice his_read.wav --voice-at 380]
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import color_key as CK  # noqa: E402

SR, FPS, NF = 48000, 24, 480
rng = np.random.default_rng(206)


def fr(f):
    return int((f - 1) / FPS * SR)


def lowpass(x, cutoff):
    a = math.exp(-2 * math.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):          # one-pole, fine for a 20 s track
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def env(n, attack, release):
    e = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] = np.minimum(e[-r:], np.linspace(1, 0, r))
    return e


def main():
    out = sys.argv[1]
    n = fr(NF + 1)
    t = np.arange(n) / SR
    L, R = np.zeros(n), np.zeros(n)
    # room tone: brown-ish noise + a traffic swell
    noise = np.cumsum(rng.standard_normal(n))
    noise -= lowpass(noise, 2.0)
    noise /= np.abs(noise).max()
    traffic = 0.6 + 0.4 * np.sin(2 * math.pi * t / 9.0)
    room = noise * 0.05 * traffic
    L += room
    R += room * 0.95
    # sodium lamp buzz, f1-205, from the lamp side
    b0, b1 = fr(1), fr(206)
    tb = t[b0:b1]
    buzz = sum(np.sin(2 * math.pi * 120 * k * tb) / k ** 1.3 for k in range(1, 7))
    buzz *= 0.010 * (1 + 0.15 * np.sin(2 * math.pi * 0.7 * tb))
    L[b0:b1] += buzz * 0.4
    R[b0:b1] += buzz
    # cape rustle, f121-150
    c0, c1 = fr(121), fr(151)
    rust = rng.standard_normal(c1 - c0)
    rust = rust - lowpass(rust, 900)
    rust *= np.sin(np.linspace(0, math.pi, c1 - c0)) ** 2 * 0.05
    L[c0:c1] += rust
    R[c0:c1] += rust * 0.9
    # remote click on the thumb press, f196
    k0 = fr(196)
    kn = int(0.035 * SR)
    click = rng.standard_normal(kn) * np.exp(-np.arange(kn) / (0.004 * SR)) * 0.35
    click += np.sin(2 * math.pi * 3200 * np.arange(kn) / SR) * np.exp(-np.arange(kn) / (0.006 * SR)) * 0.2
    L[k0:k0 + kn] += click
    R[k0:k0 + kn] += click
    # relight: zap + stutter that follows the picture, then the purple hum
    for f in range(206, 469):
        level, hum = CK.lamp_level(f)
        a0, a1 = fr(f), fr(f + 1)
        tt = t[a0:a1]
        h = sum(np.sin(2 * math.pi * 100 * k * tt + k) / k ** 1.1 for k in range(1, 8))
        h *= 0.022 * level * (1 + 0.25 * np.sin(2 * math.pi * 3.1 * tt))   # beating hum
        L[a0:a1] += h * 0.45
        R[a0:a1] += h
    for f in (206, 210):                                   # the zap on each "on"
        z0 = fr(f)
        zn = int(0.18 * SR)
        z = rng.standard_normal(zn) * np.exp(-np.arange(zn) / (0.05 * SR)) * 0.25
        z += np.sin(2 * math.pi * 60 * np.arange(zn) / SR) * np.exp(-np.arange(zn) / (0.09 * SR)) * 0.3
        L[z0:z0 + zn] += z * 0.6
        R[z0:z0 + zn] += z
    # owner's own voice read, only if given
    if "--voice" in sys.argv:
        vpath = sys.argv[sys.argv.index("--voice") + 1]
        at = int(sys.argv[sys.argv.index("--voice-at") + 1]) if "--voice-at" in sys.argv else 380
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vpath, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                             check=True, capture_output=True).stdout
        v = np.frombuffer(raw, np.float32)
        v0 = fr(at)
        v = v[:max(0, n - v0)]
        L[v0:v0 + len(v)] += v
        R[v0:v0 + len(v)] += v
    # hard cut to black at f469: the sound cuts with it
    cut = fr(469)
    L[cut:] = 0
    R[cut:] = 0
    fade = int(0.004 * SR)
    L[cut - fade:cut] *= np.linspace(1, 0, fade)
    R[cut - fade:cut] *= np.linspace(1, 0, fade)
    st = np.stack([L, R], 1)
    # tame the click/zap transients (soft clip) so the -14 LUFS target fits
    # under the -1 dBTP ceiling without pumping the room tone
    on = st[:cut]
    st /= max(1e-9, np.sqrt((on ** 2).mean())) / 0.12
    st = np.tanh(st * 2.0) / 2.0
    st /= max(1e-9, np.abs(st).max()) / 0.8
    raw = out + ".raw.wav"
    with wave.open(raw, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    # delivery loudness (LIGHTING-LEVELS-0-5.md Level 5: -14 LUFS, true peak -1)
    # two-pass loudnorm to -14 LUFS integrated, true peak -1 dBTP
    import json
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af",
                        "loudnorm=I=-14:TP=-1:LRA=20:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = ("loudnorm=I=-14:TP=-1:LRA=20:measured_I={input_i}:measured_TP={input_tp}:"
          "measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true").format(**js)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), out], check=True)
    os.remove(raw)
    print("wrote", out)


if __name__ == "__main__":
    main()
