#!/usr/bin/env python3
"""AfroBeatz voice draft vs deeper official candidate.
Owner Dec 19 22:21 CST: save current mix as draft voice/vocal chain,
research Pop Smoke/RZA pitch, measure current octave, take down more
octaves deeper, send new mix, that may be official.
Measured raw median f0 206.6 Hz = G#3 (octave 3). Pop Smoke centre
about 95 Hz = F#2, RZA centre about 100 Hz = G2 (octave 2).
Candidate: LEAD itself down 12 semitones to about 103 Hz G#2, formant
shifted, autotune kept, sub layers -24/-36 under. Extra-deep variant:
lead down 24 semitones to about 52 Hz. Lead -36 would be about 26 Hz,
below phone/ear reproduction, kept only as sub layer.
"""
import numpy as np, subprocess, os, json, math
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
BASE=os.path.expanduser('~/workspace/cape-afrobeatz-dec19'); AUD=os.path.join(BASE,'audio'); sr=44100
def read(p):
 r,x=wavfile.read(p); assert r==sr; x=x.astype(np.float64)/32768.0
 return np.stack([x,x],1) if x.ndim==1 else x
def write(p,x): wavfile.write(p,sr,(np.clip(x,-1,1)*32767).astype(np.int16))
auto=read(os.path.join(AUD,'took-all-my-hoes-vocals-autotune.wav'))
beat=read(os.path.join(AUD,'took-all-my-hoes-beat.wav'))
tmp='/tmp/afrobeatz-v4'; os.makedirs(tmp,exist_ok=True)
def shift(x,ratio,name):
 write(f'{tmp}/in.wav',x)
 subprocess.run(['ffmpeg','-v','error','-y','-i',f'{tmp}/in.wav','-af',f'rubberband=pitch={ratio}:formant=shifted',f'{tmp}/{name}.wav'],check=True)
 y=read(f'{tmp}/{name}.wav')
 if len(y)<len(x): y=np.pad(y,((0,len(x)-len(y)),(0,0)))
 return y[:len(x)]
def lp(x,fc):
 sos=butter(4,fc,'low',fs=sr,output='sos'); return np.stack([sosfilt(sos,x[:,0]),sosfilt(sos,x[:,1])],1)
def hp(x,fc):
 sos=butter(2,fc,'high',fs=sr,output='sos'); return np.stack([sosfilt(sos,x[:,0]),sosfilt(sos,x[:,1])],1)
def delay(x,sec):
 n=int(sec*sr); return np.pad(x,((n,0),(0,0)))[:len(x)]
def build(lead_ratio,tag):
 lead_raw=shift(auto,lead_ratio,f'lead{tag}')
 lead=hp(lead_raw,55)+0.30*hp(lead_raw,4500)
 dblL=delay(shift(lead_raw,1.0045,f'dblL{tag}'),0.018); dblL[:,1]*=0.25
 dblR=delay(shift(lead_raw,0.9955,f'dblR{tag}'),0.027); dblR[:,0]*=0.25
 sub24=lp(shift(auto,0.25,f'sub24{tag}'),500)
 sub36=lp(shift(auto,0.125,f'sub36{tag}'),300)
 echo=delay(lp(lead_raw,3200),60/90/2)*0.20+delay(lp(lead_raw,2800),60/90)*0.12
 slap=delay(lead_raw,0.11)*0.10
 voc=1.05*lead+0.34*dblL+0.34*dblR+0.40*sub24+0.30*sub36+echo+slap
 voc=np.tanh(1.35*voc)/np.tanh(1.35)
 write(os.path.join(AUD,f'afrobeatz-voice-{tag}-stem.wav'),voc)
 N=len(beat); mix=beat*0.82; a=int(1.37*sr); b=min(N,a+len(voc))
 mix[a:b]+=voc[:b-a]*0.98
 mix=np.tanh(1.15*mix)/np.tanh(1.15); mix*=0.89/max(np.max(np.abs(mix)),1e-9)
 write(os.path.join(AUD,f'took-all-my-hoes-mix-{tag}.wav'),mix)
 subprocess.run(['ffmpeg','-v','error','-y','-i',os.path.join(AUD,f'took-all-my-hoes-mix-{tag}.wav'),'-codec:a','libmp3lame','-b:a','192k',os.path.join(AUD,f'took-all-my-hoes-mix-{tag}.mp3')],check=True)
 print(tag,'done')
build(0.5,'v4-deep-official-candidate')
build(0.25,'v4-extra-deep-2oct')
report={
 "owner_order":"2026-12-19 22:21 CST save current as draft voice/vocal chain, Pop Smoke/RZA octave research, current octave measured, take down more octaves deeper official candidate",
 "draft_voice":{"file":"took-all-my-hoes-mix-v3.mp3","status":"DRAFT voice and vocal chain saved, not official","lead_median_f0_hz":206.6,"lead_note":"G#3","octave":3,"chain":"autotune D minor 92% snap, lead at original pitch, doubles, echo, slap, deep layers -12/-24/-36 under lead"},
 "reference_voices":{"pop_smoke":{"centre_pitch_hz_about":95,"centre_note":"F#2","octave":2,"measured_range":"G#2-F#4 across 18 songs, sings mostly C#3-G3","source":"onkey.fm vocal range + voicechange.io centre pitch"},"rza":{"centre_pitch_hz_about":100,"centre_note":"G2","octave":2,"estimated_range":"C3-A4 estimate, verification pending","source":"voicechange.io centre pitch + HumMatch estimate"}},
 "official_candidate":{"file":"took-all-my-hoes-mix-v4-deep-official-candidate.mp3","status":"NOT APPROVED pending owner ear verdict, candidate for official","lead_shift_semitones":-12,"lead_median_f0_hz_about":103.3,"lead_note":"G#2","octave":2,"chain":"autotuned vocal, lead down 1 octave formant shifted, presence, detuned doubles, echo/slap, sub -24/-36"},
 "extra_deep_variant":{"file":"took-all-my-hoes-mix-v4-extra-deep-2oct.mp3","lead_shift_semitones":-24,"lead_median_f0_hz_about":51.6,"lead_note":"G#1","octave":1},
 "note_three_octaves":"Lead down 36 semitones would centre about 25.8 Hz, below phone speaker and most hearing reproduction, so -36 stays as sub layer under a clear lead instead of the lead itself."}
json.dump(report,open(os.path.join(AUD,'afrobeatz-voice-pitch-report.json'),'w'),indent=1)
print(json.dumps(report,indent=1))
