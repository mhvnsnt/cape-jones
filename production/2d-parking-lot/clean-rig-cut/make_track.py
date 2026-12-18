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


def voice_chain(vpath):
    """Clean, level and color his recorded read. The line's start and end are
    found on the raw recording (10 ms energy: onset = first window within
    18 dB of the loudest, so a breath before it doesn't count; end = last
    window of the last strong word's run, so handling noise after it doesn't
    count). Then:
    mono, 80 Hz high-pass, noise reduction, gentle compression, low-mid cut,
    presence lift, de-ess, peak safety, and a linear level so the words sit
    about 12 dB over the ducked room. Returns (samples, pre-roll samples)."""
    def pcm(af):
        cmd = ["ffmpeg", "-v", "error", "-i", vpath] + (["-af", af] if af else []) + \
              ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
        return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.float32).copy()
    raw = pcm(None)
    hop = SR // 100
    e = np.array([np.sqrt(np.mean(raw[i:i + hop] ** 2)) for i in range(0, len(raw) - hop, hop)])
    db = 20 * np.log10(e + 1e-9)
    a = np.flatnonzero(db > db.max() - 18)[0] * hop
    # end: from the last strong word (within 12 dB of the loudest), run on
    # while the level stays within 30 dB; a later handling bump doesn't count
    k = np.flatnonzero(db > db.max() - 12)[-1]
    while k + 1 < len(db) and db[k + 1] > db.max() - 30:
        k += 1
    b = (k + 1) * hop
    chain = ("highpass=f=80,afftdn=nf=-28,"
             "acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=2,"
             "equalizer=f=200:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2.5,"
             "deesser=i=0.35,alimiter=limit=0.89:level=false")
    v = pcm(chain)
    pre = min(a, int(0.05 * SR))
    v = v[a - pre: min(len(v), b + int(0.15 * SR))]
    words = np.concatenate([v[i:i + hop] for i in range(0, len(v) - hop, hop)
                            if np.sqrt(np.mean(v[i:i + hop] ** 2)) > 10 ** ((db.max() - 30) / 20)])
    v *= 0.25 / max(1e-6, np.sqrt(np.mean(words ** 2)))     # words at about -12 dBFS RMS
    fade = int(0.01 * SR)
    v[:fade] *= np.linspace(0, 1, fade)
    tail = int(0.12 * SR)                                     # let the last word ring out
    v[-tail:] *= np.linspace(1, 0, tail) ** 2
    return v, pre


def quiet_beat(L, R, a, b):
    """Drop the bed to a near-silent beat between samples a and b (the quiet
    beat before the hard out, influence standard IS-05)."""
    if b <= a:
        return
    r = min(int(0.08 * SR), (b - a) // 2)
    g = np.full(b - a, 0.12)
    g[:r] = np.linspace(1, 0.12, r)
    L[a:b] *= g
    R[a:b] *= g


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
        z = lowpass(z, 7000)                               # keep the zap off the AAC pre-echo
        z[:int(0.010 * SR)] *= np.linspace(0, 1, int(0.010 * SR))
        L[z0:z0 + zn] += z * 0.6
        R[z0:z0 + zn] += z
    # hard cut to black at f469: the sound cuts with it
    cut = fr(469)

    def hard_out(L, R):
        L[cut:] = 0
        R[cut:] = 0
        fade = int(0.004 * SR)
        L[cut - fade:cut] *= np.linspace(1, 0, fade)
        R[cut - fade:cut] *= np.linspace(1, 0, fade)

    hard_out(L, R)
    # the bed is mastered exactly as the approved v4 track (Dec 18 floor):
    # soft clip the click/zap transients, then one linear gain to -14 LUFS
    st = np.stack([L, R], 1)
    st /= max(1e-9, np.sqrt((st[:cut] ** 2).mean())) / 0.12
    st = np.tanh(st * 2.0) / 2.0
    st /= max(1e-9, np.abs(st).max()) / 0.8
    st *= 10 ** (bed_gain_db(st) / 20)
    L, R = st[:, 0].copy(), st[:, 1].copy()
    # The bed Marq approved on Dec 18 (v4 floor) is kept as a file and used
    # as is, so the room, lamp and hum he signed off on can't drift. Pass
    # --synth-bed to use the freshly synthesized bed above instead.
    if "--synth-bed" not in sys.argv and os.path.exists(APPROVED_BED):
        with wave.open(APPROVED_BED) as w:
            ab = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2) / 32768.0
        L, R = np.zeros(n), np.zeros(n)
        m = min(n, len(ab))
        L[:m], R[:m] = ab[:m, 0], ab[:m, 1]
    # owner's own voice read, only if given (never a synthesized voice)
    if "--voice" in sys.argv:
        vpath = sys.argv[sys.argv.index("--voice") + 1]
        # --voice-at-s: where his first syllable lands, in seconds (Marq: 15.8)
        at_s = float(sys.argv[sys.argv.index("--voice-at-s") + 1]) if "--voice-at-s" in sys.argv else 15.8
        v, pre = voice_chain(vpath)
        v0 = int(round(at_s * SR)) - pre
        v = v[:max(0, cut - v0)]
        # duck the bed under the line (board CJ-PL-07: nothing under his line),
        # 9 dB down with a 60 ms attack and a 250 ms release
        env = np.ones(n)
        lo = 10 ** (-9 / 20)
        a, b = v0 - int(0.06 * SR), v0 + len(v) + int(0.12 * SR)
        env[max(0, a):b] = lo
        ramp = int(0.06 * SR)
        seg = env[max(0, a - ramp):max(0, a)]
        seg[:] = np.linspace(1, lo, ramp)[-len(seg):]
        rel = max(0, min(int(0.25 * SR), cut - b))
        env[b:b + rel] = np.linspace(lo, 1, rel)
        L *= env
        R *= env
        L[v0:v0 + len(v)] += v
        R[v0:v0 + len(v)] += v
        qa = max(b, cut - int(0.6 * SR))
    else:
        qa = cut - int(0.6 * SR)
    # quiet beat before the hard out (influence standard IS-05)
    quiet_beat(L, R, qa, cut)
    hard_out(L, R)
    # true-peak limiter (numpy, 4x oversampled), then encode. The ceiling
    # leaves room for the AAC encode's overshoot so the delivered file stays
    # under -1 dBTP (Dec 18 v4 floor).
    mix = np.stack([L, R], 1)
    ceiling = TP_CEILING_DB
    for _ in range(6):                    # until the AAC-encoded file holds -1 dBTP
        mk = 0.0
        for _ in range(4):                # make-up gain until it reads -14 LUFS
            st = true_peak_limit(mix * 10 ** (mk / 20), ceiling_db=ceiling)
            d = bed_gain_db(st)
            if abs(d) < 0.1:
                break
            mk += d
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2",
                        "-i", "-", "-c:a", "pcm_s16le", out], input=st.astype(np.float32).tobytes(), check=True)
        tp = aac_true_peak(out)
        print("ceiling %.1f dB -> %.1f dBTP after AAC" % (ceiling, tp))
        if tp <= AAC_TP_TARGET_DB:
            break
        ceiling -= tp - AAC_TP_TARGET_DB + 0.2
    print("wrote", out)


TP_CEILING_DB = -2.0
APPROVED_BED = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "audio", "purple-lot-bed-v4-approved.wav")


def true_peak_limit(st, ceiling_db=-3.0, look_ms=2.0, rel_ms=60.0):
    """Look-ahead limiter on the 4x oversampled peak, so intersample peaks
    count. Gain only ever goes down where a peak needs it, with a short
    look-ahead ramp and a smooth release."""
    n = len(st)
    up = 4
    spec = np.fft.rfft(st, axis=0)
    # roll off above 14.5 kHz (gone by 16 kHz): the AAC encode cuts there
    # anyway, and doing it before the limiter keeps the encode from adding
    # overshoot back on top
    fq = np.fft.rfftfreq(n, 1 / SR)
    tap = np.clip((16000 - fq) / 1500, 0, 1)
    spec *= (0.5 - 0.5 * np.cos(np.pi * tap))[:, None]
    st = np.fft.irfft(spec, n, axis=0)
    big = np.zeros((n * up // 2 + 1, 2), complex)
    big[:spec.shape[0]] = spec
    hi = np.fft.irfft(big, n * up, axis=0) * up
    pk = np.abs(hi).reshape(n, up, 2).max(axis=(1, 2))
    ceil = 10 ** (ceiling_db / 20)
    need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    w = max(1, int(look_ms / 1000 * SR))
    pad = np.pad(need, (w, w), constant_values=1.0)
    g = np.lib.stride_tricks.sliding_window_view(pad, 2 * w + 1).min(axis=1)
    # release: let the gain rise back slowly (one-pole on the way up only)
    a = np.exp(-1.0 / (rel_ms / 1000 * SR))
    out = np.empty_like(g)
    cur = 1.0
    for i, x in enumerate(g):
        cur = x if x < cur else a * cur + (1 - a) * x
        out[i] = cur
    # smooth the attack edge with a short box so the gain has no steps
    c = np.cumsum(np.pad(out, (w, w), mode="edge"))
    sm = (c[2 * w:] - c[:-2 * w]) / (2 * w)
    sm = np.minimum(sm[:n], out)
    return st * sm[:, None]


AAC_TP_TARGET_DB = -1.3   # the delivered mp4s (AAC 256k) must read <= -1 dBTP


def aac_true_peak(path):
    """True peak of the track after the same AAC encode the deliverables use."""
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".m4a", delete=False) as fh:
        tmp = fh.name
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-c:a", "aac", "-b:a", "256k", tmp], check=True)
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    os.remove(tmp)
    return float(e.split("True peak:")[-1].split("Peak:")[1].split("dBFS")[0])


def bed_gain_db(st):
    """Linear gain that puts a mix at -14 LUFS integrated (LIGHTING-LEVELS-0-5.md
    Level 5). One gain, no dynamic loudnorm, so the quiet beat stays quiet."""
    import json
    m = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-af", "loudnorm=I=-14:TP=-1:LRA=20:print_format=json", "-f", "null", "-"],
                       input=st.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    return -14.0 - float(js["input_i"])


if __name__ == "__main__":
    main()
