"""Synthesized soundtrack for the cold open (no outside audio).
Party beat 120 BPM, muffled through the wall outside; record scratch; silence; grunt; eye-twitch ticks."""
import math, os, wave
import numpy as np

SR = 48000
DUR = 30.0
FPS = 24
BPM = 120.0
SCRATCH_F, MUSIC_BACK_F = 462, 528


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def kick(n=int(0.35 * SR)):
    t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.12)


def clap(rng, n=int(0.2 * SR)):
    x = rng.standard_normal(n) * env(n, 0.001, 0.05)
    return np.convolve(x, np.ones(8) / 8, 'same') * 0.6


def hat(rng, n=int(0.06 * SR)):
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))
    return x * env(n, 0.0005, 0.015) * 0.25


def saw(freq, n):
    t = np.arange(n) / SR
    return 2 * ((t * freq) % 1) - 1


def lowpass(x, cutoff):
    a = math.exp(-2 * math.pi * cutoff / SR)
    y = np.empty_like(x); acc = 0.0
    # vectorized one-pole via lfilter-like loop in chunks
    from itertools import accumulate
    out = np.zeros_like(x)
    acc = 0.0
    for i in range(0, len(x), 4096):
        seg = x[i:i + 4096]
        o = np.empty_like(seg)
        for j, v in enumerate(seg):
            acc = (1 - a) * v + a * acc
            o[j] = acc
        out[i:i + 4096] = o
    return out


def music(n, rng):
    out = np.zeros(n)
    spb = SR * 60 / BPM
    bass_notes = [55.0, 55.0, 65.41, 73.42, 55.0, 55.0, 82.41, 73.42]
    nb = int(n / spb) + 1
    for b in range(nb):
        s = int(b * spb)
        k = kick(); out[s:s + len(k)] += k[:max(0, n - s)] * 0.9
        if b % 2 == 1:
            c = clap(rng); out[s:s + len(c)] += c[:max(0, n - s)]
        for h in (0, 0.5):
            hs = int(s + h * spb); hh = hat(rng); out[hs:hs + len(hh)] += hh[:max(0, n - hs)]
        # bass on the off-beat
        bs = int(s + 0.5 * spb); bl = int(0.45 * spb)
        f = bass_notes[b % 8]
        x = (saw(f, bl) * 0.5 + np.sin(2 * np.pi * f * np.arange(bl) / SR)) * env(bl, 0.005, 0.18) * 0.35
        out[bs:bs + bl] += x[:max(0, n - bs)]
        # little synth stab every 2 bars
        if b % 8 in (0, 3):
            sl = int(0.25 * spb)
            st = sum(np.sign(np.sin(2 * np.pi * f * 4 * m * np.arange(sl) / SR)) for m in (1, 1.26, 1.5)) * 0.06
            out[s:s + sl] += (st * env(sl, 0.003, 0.08))[:max(0, n - s)]
    return out


def scratch(rng):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    # record pulled back: pitch swoops down then up
    rate = np.interp(t, [0, 0.12, 0.22, 0.45], [1.0, -1.6, 1.4, -0.3])
    ph = np.cumsum(rate) / SR
    x = np.sin(2 * np.pi * 180 * ph * 6) * 0.4 + rng.standard_normal(n) * 0.25 * np.abs(rate)
    return x * np.minimum(1, (0.45 - t) * 20) * 0.8


GRUNT_WAV = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'audio', 'grunt_marq.wav')


def _load_wav(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(1)
        if w.getframerate() != SR:
            x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * SR / w.getframerate())), np.arange(len(x)), x)
    return x


def grunt(rng):
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    f0 = 98 - 18 * t
    pulses = saw(1, n)  # placeholder shape
    ph = np.cumsum(f0) / SR
    src = (ph % 1) ** 3 - 0.25
    x = np.zeros(n)
    for fc, bw, g in ((520, 90, 1.0), (1050, 140, 0.5), (2400, 300, 0.15)):
        r = math.exp(-math.pi * bw / SR); th = 2 * math.pi * fc / SR
        a1, a2 = -2 * r * math.cos(th), r * r
        y = np.zeros(n); y1 = y2 = 0.0
        for i in range(n):
            v = src[i] - a1 * y1 - a2 * y2
            y[i] = v; y2, y1 = y1, v
        x += g * y / np.max(np.abs(y))
    e = np.minimum(1, t / 0.03) * np.exp(-((t - 0.12) / 0.16) ** 2)
    x = x * e + rng.standard_normal(n) * 0.02 * e
    return x / np.max(np.abs(x)) * 0.55


def tick():
    n = int(0.05 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 120) * 0.18


def frame_sample(f):
    return int(f / FPS * SR)


def build():
    rng = np.random.default_rng(7)
    n = int(DUR * SR)
    m = music(n, rng)
    m = m / np.max(np.abs(m)) * 0.7
    # music stops at the scratch, comes back on the drop at MUSIC_BACK_F (re-start from bar top)
    s0, s1 = frame_sample(SCRATCH_F), frame_sample(MUSIC_BACK_F)
    resumed = np.concatenate([m[frame_sample(0):], np.zeros(0)])[: n - s1]
    m2 = m.copy(); m2[s0:] = 0
    m2[s1:] = resumed[: n - s1]
    # muffled outside: crossfade full <-> lowpassed by shot
    muff = lowpass(m2, 380) * 1.6
    t = np.arange(n) / SR * FPS  # in frames
    w_open = np.clip((t - 192) / 24, 0, 1) * (1 - np.clip((t - 624) / 24, 0, 1))
    mix = muff * (1 - w_open) + m2 * w_open
    # silence: faint room tone only
    room = rng.standard_normal(n) * 0.004
    room = lowpass(room, 600) * 6
    mix += room
    def add(x, f, g=1.0):
        s = frame_sample(f); mix[s:s + len(x)] += g * x[: max(0, n - s)]
    add(tick(), 422); add(tick(), 438)
    # GRUNT slot (frame 440): Marq records this line himself. Drop it in as audio/grunt_marq.wav
    # and it replaces the placeholder grunt; nothing else in the approved mix changes.
    add(_load_wav(GRUNT_WAV) if os.path.exists(GRUNT_WAV) else grunt(rng), 440)
    add(scratch(rng), SCRATCH_F - 4)
    # fade out with the picture
    fo = np.clip((t - 696) / 24, 0, 1)
    mix *= (1 - fo)
    return np.clip(mix, -1, 1)


def write_mix(path):
    x = build()
    pcm = (x * 32767).astype(np.int16)
    st = np.stack([pcm, pcm], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    return path


if __name__ == '__main__':
    import sys
    write_mix(sys.argv[1] if len(sys.argv) > 1 else '/tmp/cold_open_audio.wav')
