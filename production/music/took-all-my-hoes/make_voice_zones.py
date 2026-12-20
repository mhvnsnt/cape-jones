#!/usr/bin/env python3
"""AfroBeatz selectable voice zones. Owner Dec 20 00:52 CST:
draft lead (G#3, 206.6 Hz) stays the song draft, sounds cool.
Make Pop Smoke zone and RZA zone options he can hear / choose as
speaking voice. Targets: Pop Smoke centre ~95 Hz F#2, RZA ~100 Hz G2.
Owner vocal only, vocal-change chain, no generated voice.
Each zone: song mix over beat + speaking sample (raw vocal, no beat,
lighter chain)."""
import numpy as np, subprocess, os, json, math, hashlib
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
BASE=os.path.expanduser('~/workspace/cape-afrobeatz-dec19'); AUD=os.path.join(BASE,'audio'); sr=44100
DRAFT_F0=206.6
def read(p):
 r,x=wavfile.read(p); assert r==sr, (p,r); x=x.astype(np.float64)/32768.0
 return np.stack([x,x],1) if x.ndim==1 else x
def write(p,x): wavfile.write(p,sr,(np.clip(x,-1,1)*32767).astype(np.int16))
auto=read(os.path.join(AUD,'took-all-my-hoes-vocals-autotune.wav'))
raw=read(os.path.join(AUD,'took-all-my-hoes-vocals-raw.wav'))
beat=read(os.path.join(AUD,'took-all-my-hoes-beat.wav'))
tmp=os.path.join(BASE,'.tmp-zones'); os.makedirs(tmp,exist_ok=True)  # /tmp tmpfs fills under parallel lanes
def shift(x,ratio,name,formant='shifted'):
 write(f'{tmp}/in.wav',x)
 subprocess.run(['ffmpeg','-v','error','-y','-i',f'{tmp}/in.wav','-af',
   f'rubberband=pitch={ratio:.6f}:formant={formant}',f'{tmp}/{name}.wav'],check=True)
 y=read(f'{tmp}/{name}.wav')
 if len(y)<len(x): y=np.pad(y,((0,len(x)-len(y)),(0,0)))
 return y[:len(x)]
def lp(x,fc):
 sos=butter(4,fc,'low',fs=sr,output='sos'); return np.stack([sosfilt(sos,x[:,0]),sosfilt(sos,x[:,1])],1)
def hp(x,fc):
 sos=butter(2,fc,'high',fs=sr,output='sos'); return np.stack([sosfilt(sos,x[:,0]),sosfilt(sos,x[:,1])],1)
def delay(x,sec):
 n=int(sec*sr); return np.pad(x,((n,0),(0,0)))[:len(x)]
def mp3(wav):
 out=wav[:-4]+'.mp3'
 subprocess.run(['ffmpeg','-v','error','-y','-i',wav,'-codec:a','libmp3lame','-b:a','192k',out],check=True)
 return out
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()

ZONES={
 'pop-smoke-zone':dict(target_hz=95.0,note='F#2',label='Pop Smoke zone',
   # drill-deep: darker, gravel saturation, heavier sub, tighter doubles
   presence=0.22,drive=1.55,sub=0.50,echo=0.14,slap=0.07,dbl=0.28,air_hz=3800),
 'rza-zone':dict(target_hz=100.0,note='G2',label='RZA zone',
   # drier, mid-forward, less sub, more slap/room character
   presence=0.34,drive=1.25,sub=0.32,echo=0.10,slap=0.16,dbl=0.22,air_hz=5200),
}
report={'owner_order':'2026-12-20 00:52 CST draft lead stays song draft; make Pop Smoke and RZA zone voice options selectable as speaking voice, hear them',
 'draft_song_voice':{'file':'took-all-my-hoes-mix-v3.mp3','status':'DRAFT song voice, kept, owner: sounds cool on clip','lead_median_f0_hz':206.6,'note':'G#3','octave':3},
 'zones':{}}
for tag,z in ZONES.items():
 ratio=z['target_hz']/DRAFT_F0; semis=12*math.log2(ratio)
 # --- song mix (autotuned vocal, zone chain) ---
 lead_raw=shift(auto,ratio,f'{tag}-lead')
 lead=hp(lead_raw,50)+z['presence']*hp(lead_raw,z['air_hz'])
 dblL=delay(shift(lead_raw,1.0045,f'{tag}-dblL'),0.018); dblL[:,1]*=0.25
 dblR=delay(shift(lead_raw,0.9955,f'{tag}-dblR'),0.027); dblR[:,0]*=0.25
 sub=lp(shift(auto,ratio/2,f'{tag}-sub'),450)
 echo=delay(lp(lead_raw,3000),60/90/2)*z['echo']+delay(lp(lead_raw,2600),60/90)*z['echo']*0.6
 slap=delay(lead_raw,0.11)*z['slap']
 voc=1.05*lead+z['dbl']*dblL+z['dbl']*dblR+z['sub']*sub+echo+slap
 voc=np.tanh(z['drive']*voc)/np.tanh(z['drive'])
 write(os.path.join(AUD,f'afrobeatz-voice-{tag}-stem.wav'),voc)
 N=len(beat); mix=beat*0.82; a=int(1.37*sr); b=min(N,a+len(voc))
 mix[a:b]+=voc[:b-a]*0.98
 mix=np.tanh(1.15*mix)/np.tanh(1.15); mix*=0.89/max(np.max(np.abs(mix)),1e-9)
 mix_wav=os.path.join(AUD,f'took-all-my-hoes-mix-{tag}.wav'); write(mix_wav,mix); mix_mp3=mp3(mix_wav)
 # --- speaking sample (raw owner vocal, no autotune, no beat, lighter chain) ---
 sp_raw=shift(raw,ratio,f'{tag}-speak')
 sp=hp(sp_raw,55)+z['presence']*0.8*hp(sp_raw,z['air_hz'])+z['sub']*0.55*lp(shift(raw,ratio/2,f'{tag}-speaksub'),420)
 sp=sp+delay(lp(sp_raw,3000),0.11)*z['slap']*0.8
 sp=np.tanh(z['drive']*0.9*sp)/np.tanh(z['drive']*0.9)
 # trim leading/trailing silence for a clean audition
 mono=np.max(np.abs(sp),axis=1); idx=np.where(mono>0.02)[0]
 s0=max(0,idx[0]-int(0.15*sr)); s1=min(len(sp),idx[-1]+int(0.4*sr)); sp=sp[s0:s1]
 sp*=0.89/max(np.max(np.abs(sp)),1e-9)
 sp_wav=os.path.join(AUD,f'afrobeatz-speaking-{tag}.wav'); write(sp_wav,sp); sp_mp3=mp3(sp_wav)
 report['zones'][tag]={'label':z['label'],'status':'SELECTABLE OPTION, NOT APPROVED pending owner ear pick; speaking voice only if owner chooses',
   'target_centre_hz':z['target_hz'],'target_note':z['note'],'octave':2,
   'lead_shift_semitones':round(semis,2),'pitch_ratio':round(ratio,4),
   'song_mix_mp3':os.path.basename(mix_mp3),'song_mix_sha256':sha(mix_mp3),
   'speaking_sample_mp3':os.path.basename(sp_mp3),'speaking_sample_sha256':sha(sp_mp3),
   'speaking_sample_seconds':round(len(sp)/sr,2),
   'chain':'owner vocal, rubberband formant-shifted to zone centre, presence, detuned doubles (mix), sub octave under, echo/slap; speaking = raw vocal no autotune no beat'}
 print(tag,'ratio',round(ratio,4),'semis',round(semis,2),'speak sec',round(len(sp)/sr,2))
json.dump(report,open(os.path.join(AUD,'afrobeatz-voice-zones-report.json'),'w'),indent=1)
print(json.dumps(report,indent=1))
