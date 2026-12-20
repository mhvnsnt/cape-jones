#!/usr/bin/env python3
"""Took All My Hoes V3: free autotune (pitch-detect + snap to D minor,
rubberband pitch-shift per chunk), layered vocal chain, deep octave
stack (-12/-24/-36 st), doubles, echo throws, mix over V2 beat.

Owner Dec 19 20:07 CST: autotune like his Terrace autotune (free
version route), more mixing/layers/vocal chains, octave drop about
three octaves deeper layer, hear the deeper mix.
"""
import numpy as np, wave, subprocess, os, json, math
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

BASE = os.path.expanduser('~/workspace/cape-afrobeatz-dec19')
AUD = os.path.join(BASE, 'audio')
sr = 44100

def read(p):
    r, x = wavfile.read(p)
    assert r == sr, (p, r)
    x = x.astype(np.float64) / 32768.0
    if x.ndim == 1: x = np.stack([x, x], 1)
    return x

def write(p, x):
    x = np.clip(x, -1, 1)
    wavfile.write(p, sr, (x * 32767).astype(np.int16))

voc = read(os.path.join(AUD, 'took-all-my-hoes-vocals-raw.wav'))
beat = read(os.path.join(AUD, 'took-all-my-hoes-beat.wav'))
mono = voc.mean(1)

# ---- pitch detection: autocorrelation per 46ms frame, 23ms hop ----
def f0_track(x):
    win, hop = 2048, 1024
    out = []
    for i in range(0, len(x) - win, hop):
        f = x[i:i+win] * np.hanning(win)
        rms = np.sqrt(np.mean(f**2))
        if rms < 0.012:
            out.append((i/sr, 0, rms)); continue
        F=np.fft.rfft(f,4096); ac=np.fft.irfft(F*np.conj(F))[:win]
        ac /= (ac[0] + 1e-9)
        lo, hi = int(sr/400), int(sr/70)   # 70-400 Hz
        lag = lo + int(np.argmax(ac[lo:hi]))
        conf = ac[lag]
        # parabolic interpolation
        if 0 < lag < len(ac)-1:
            d = 0.5*(ac[lag-1]-ac[lag+1])/(ac[lag-1]-2*ac[lag]+ac[lag+1]+1e-9)
            lag = lag + d
        out.append((i/sr, sr/lag if conf > 0.45 else 0, rms))
    return out

track = f0_track(mono)
voiced = [f for _, f, _ in track if f > 0]
print(f'voiced frames {len(voiced)}/{len(track)} median f0 {np.median(voiced):.1f} Hz')

# ---- autotune: 0.25s chunks, snap median f0 to D natural minor ----
SCALE = {2, 4, 5, 7, 9, 10, 0}  # D E F G A Bb C pitch classes
def snap(midi):
    return min((m for m in range(int(midi)-6, int(midi)+7) if m % 12 in SCALE),
               key=lambda m: abs(m - midi))

CH = 60/90/2  # 8th note at 90 BPM
nch = int(math.ceil(len(mono)/sr/CH))
ratios, notes = [], []
last = 1.0
for c in range(nch):
    fs = [f for t, f, _ in track if c*CH <= t < (c+1)*CH and f > 0]
    if len(fs) >= 3:
        med = float(np.median(fs))
        midi = 69 + 12*math.log2(med/440.0)
        target = snap(midi)
        corr = float(np.clip((target - midi) * 0.92, -4, 4))  # hard retune
        last = 2**(corr/12)
        notes.append((round(c*CH,2), round(med,1), int(target), round(corr,2)))
    ratios.append(last)
print('autotune chunks corrected:', sum(1 for r in ratios if abs(r-1) > 0.01), '/', nch)
print('sample corrections (t, f0, target midi, semitones):', notes[:12])

tmp = '/tmp/afrobeatz-v3'; os.makedirs(tmp, exist_ok=True)
write(f'{tmp}/voc.wav', voc)
# render each chunk with rubberband, 40ms overlap crossfade
OV = int(0.04*sr); chn = int(CH*sr)
auto = np.zeros_like(voc); wsum = np.zeros(len(voc))
from concurrent.futures import ThreadPoolExecutor
def render(c_ratio):
    c, ratio = c_ratio
    a = max(0, c*chn - OV); b = min(len(voc), (c+1)*chn + OV)
    seg = voc[a:b]
    if abs(ratio - 1) > 0.003:
        write(f'{tmp}/seg{c}.wav', seg)
        subprocess.run(['ffmpeg','-v','error','-y','-i',f'{tmp}/seg{c}.wav',
                        '-af',f'rubberband=pitch={ratio:.5f}:formant=preserved',
                        f'{tmp}/seg{c}o.wav'], check=True)
        seg = read(f'{tmp}/seg{c}o.wav')
        if len(seg) < b-a: seg = np.pad(seg, ((0, b-a-len(seg)), (0,0)))
        seg = seg[:b-a]
    return a, b, seg
with ThreadPoolExecutor(6) as ex:
    for a, b, seg in ex.map(render, enumerate(ratios)):
        w = np.ones(b-a)
        if a > 0: w[:OV] = np.linspace(0, 1, OV)
        if b < len(voc): w[-OV:] = np.linspace(1, 0, OV)
        auto[a:b] += seg * w[:, None]; wsum[a:b] += w
auto /= np.maximum(wsum, 1e-6)[:, None]
write(os.path.join(AUD, 'took-all-my-hoes-vocals-autotune.wav'), auto)

def shift(x, ratio, name):
    write(f'{tmp}/in.wav', x)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{tmp}/in.wav',
                    '-af',f'rubberband=pitch={ratio}:formant=shifted',
                    f'{tmp}/{name}.wav'], check=True)
    y = read(f'{tmp}/{name}.wav')
    if len(y) < len(x): y = np.pad(y, ((0, len(x)-len(y)), (0,0)))
    return y[:len(x)]

def lp(x, fc):
    sos = butter(4, fc, 'low', fs=sr, output='sos')
    return np.stack([sosfilt(sos, x[:,0]), sosfilt(sos, x[:,1])], 1)
def hp(x, fc):
    sos = butter(2, fc, 'high', fs=sr, output='sos')
    return np.stack([sosfilt(sos, x[:,0]), sosfilt(sos, x[:,1])], 1)
def delay(x, sec):
    n = int(sec*sr); return np.pad(x, ((n,0),(0,0)))[:len(x)]

# ---- vocal chain layers ----
lead = hp(auto, 80)
# presence/air shelf-ish: add highpassed copy
lead = lead + 0.35*hp(auto, 5000)
# doubles: detuned, delayed, panned
dblL = delay(shift(auto, 1.0045, 'dblL'), 0.018); dblL[:,1] *= 0.25
dblR = delay(shift(auto, 0.9955, 'dblR'), 0.027); dblR[:,0] *= 0.25
# deep octave stack: -12 body, -24, -36 (about three octaves, owner ask)
deep12 = lp(shift(auto, 0.5, 'deep12'), 900)
deep24 = lp(shift(auto, 0.25, 'deep24'), 500)
deep36 = lp(shift(auto, 0.125, 'deep36'), 300)
write(os.path.join(AUD, 'took-all-my-hoes-deep-octave-layer.wav'),
      0.9*deep12 + 0.8*deep24 + 0.7*deep36)
# echo throws + slap
echo = delay(lp(auto, 3500), 60/90/2) * 0.22 + delay(lp(auto, 3000), 60/90) * 0.13
slap = delay(auto, 0.11) * 0.12

voc_mix = (1.0*lead + 0.38*dblL + 0.38*dblR + 0.55*deep12 + 0.42*deep24
           + 0.34*deep36 + echo + slap)
# soft compression
voc_mix = np.tanh(1.35*voc_mix) / np.tanh(1.35)

# ---- align vocal over beat (find offset used in V2 by envelope xcorr) ----
v2 = read(os.path.join(AUD, 'took-all-my-hoes-mix.wav'))
def env(x):
    e = np.abs(x.mean(1)); n = len(e)//441
    return e[:n*441].reshape(n, 441).mean(1)
ev, em = env(voc), env(v2)
best, boff = -1, 0
for off in range(0, 600):
    seg = em[off:off+len(ev)]
    if len(seg) < len(ev): break
    c = np.corrcoef(ev, seg)[0,1]
    if c > best: best, boff = c, off
offset = boff * 0.01
print(f'vocal offset {offset:.2f}s (env corr {best:.3f})')

N = len(beat)
mix = beat * 0.82
a = int(offset*sr); b = min(N, a+len(voc_mix))
mix[a:b] += voc_mix[:b-a] * 0.95
# master: gentle tanh + normalize -1 dBFS peak
mix = np.tanh(1.15*mix)/np.tanh(1.15)
mix *= 0.89/max(np.max(np.abs(mix)), 1e-9)
write(os.path.join(AUD, 'took-all-my-hoes-mix-v3.wav'), mix)
subprocess.run(['ffmpeg','-v','error','-y','-i',
                os.path.join(AUD,'took-all-my-hoes-mix-v3.wav'),
                '-codec:a','libmp3lame','-b:a','192k',
                os.path.join(AUD,'took-all-my-hoes-mix-v3.mp3')], check=True)
json.dump({'median_f0_hz': float(np.median(voiced)), 'chunks': nch,
           'corrected_chunks': int(sum(1 for r in ratios if abs(r-1)>0.01)),
           'scale': 'D natural minor', 'retune_strength': 0.92,
           'deep_layers_semitones': [-12,-24,-36],
           'vocal_offset_s': offset, 'notes_sample': notes[:24]},
          open(os.path.join(AUD,'v3-autotune-report.json'),'w'), indent=1)
print('V3 mix done')
