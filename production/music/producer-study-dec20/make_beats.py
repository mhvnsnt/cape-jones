#!/usr/bin/env python3
"""Dec20 producer-study beats. Study first (PRODUCER_STUDY.md), then build.
808s: SubZero tuned-C samples resampled to exact notes w/ portamento slides,
layered synth sub (mono <100Hz) + parallel saturation harmonics 150-800Hz.
Drums: Ghost Trap (Metro lane), THP Southside/808Mafia, TM88 bonus, Peep kit.
Mix: kick owns transient, 808 sidechain duck 4dB/70ms, music duck, glue comp,
soft clip, loudnorm master -8.7 LUFS TP-1, vocal-ready -13.5."""
import subprocess, numpy as np, os, glob, json, hashlib
from scipy.signal import butter, sosfilt
SR=44100; ROOT=os.path.dirname(os.path.abspath(__file__)); OUT=f'{ROOT}/out'; os.makedirs(OUT,exist_ok=True)
PK=os.path.expanduser('~/workspace/music-packs')
rng=np.random.default_rng(20)
def load(p,stereo=False):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',p,'-ac','2' if stereo else '1','-ar',str(SR),'-f','f32le','-'])
    x=np.frombuffer(raw,dtype=np.float32).astype(np.float64)
    return x.reshape(-1,2) if stereo else x
def find(pat):
    g=sorted(glob.glob(PK+'/'+pat,recursive=True)); assert g,pat; return g[0]
def filt(x,kind,fc,order=4): return sosfilt(butter(order,fc,btype=kind,fs=SR,output='sos'),x,axis=0)
def place(buf,x,t,gain=1.0,pan=0.0):
    i=int(t*SR)
    if i>=len(buf) or i<0: return
    if x.ndim==1:
        l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4)
        n=min(len(x),len(buf)-i); buf[i:i+n,0]+=x[:n]*gain*l*1.2; buf[i:i+n,1]+=x[:n]*gain*r*1.2
    else:
        n=min(len(x),len(buf)-i); buf[i:i+n]+=x[:n]*gain
def resample(x,ratio):  # ratio>1 = pitch up, shorter
    idx=np.arange(0,len(x),ratio); return np.interp(idx,np.arange(len(x)),x)
def norm(x,p=0.95):
    m=np.max(np.abs(x)); return x*(p/m) if m>0 else x
def sat(x,drive=2.0,mix=0.35): return (1-mix)*x+mix*np.tanh(x*drive)/np.tanh(drive*0.7)
def note_freq(midi): return 440*2**((midi-69)/12)

# ---- sample picks (measured packs, named) ----
S808={n:load(find(f'clark-subzero-808s/**/*808 {n} C.wav')) for n in ['Deep','Monster','Long','Trunk Hitta','Dark','Riot']}
for k in S808: S808[k]=norm(S808[k],0.98)
GH='clark-ghost-trap-metro/**/Clark Audio - '
KICK=norm(load(find(GH+'Kick*.wav'))); SNARE=norm(load(find(GH+'Snare - Metal.wav')))
CLAP=norm(load(find(GH+'Clap - Atlanta.wav'))); HAT=norm(load(find(GH+'HiHat - Hard.wav')))
HAT2=norm(load(find(GH+'HiHat - Deep.wav'))); OHAT=norm(load(find(GH+'Open Hat - Dark.wav')))
CRASH=norm(load(find(GH+'Crash - Ghost.wav'))); PERC=norm(load(find(GH+'Perc - Wood.wav')))
LEXSNR=norm(load(find('thp-808-mafia-southside/**/LexLugerSnare.wav')))
TMKICK=norm(load(find('thp-808-mafia-southside/**/TM-88 Kicks *.wav')))
TMHAT=norm(load(find('thp-808-mafia-southside/**/TM-88 Hats *.wav')))
print('samples loaded', {k:round(len(v)/SR,2) for k,v in S808.items()})

# ---- instruments ----
def saw_arp(freq,dur,det=18):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for c in (-det,-det/2,0,det/2,det):
        f=freq*2**(c/1200); y+=2*(t*f-np.floor(t*f+0.5))
    y/=5; y=filt(y,'low',5200); e=np.minimum(1,t/0.004)*np.exp(-t/(dur*0.75))
    return sat(y*e,2.4,0.45)
def bell(freq,dur):
    n=int(dur*SR); t=np.arange(n)/SR
    y=np.sin(2*np.pi*freq*t+2.2*np.exp(-t*9)*np.sin(2*np.pi*freq*3.01*t))
    y+=0.35*np.sin(2*np.pi*freq*2*t)*np.exp(-t*7)
    return y*np.minimum(1,t/0.003)*np.exp(-t/(dur*0.55))
def flute(freq,dur):
    n=int(dur*SR); t=np.arange(n)/SR; vib=1+0.006*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/0.18)
    ph=np.cumsum(freq*vib)/SR; y=np.sin(2*np.pi*ph)+0.18*np.sin(4*np.pi*ph)
    e=np.minimum(1,t/0.05)*np.minimum(1,(dur-t)/0.08); return filt(y*e,'low',3400)
def guitar(freq,dur):
    from scipy.signal import lfilter
    n=int(dur*SR); p=max(2,int(SR/freq))
    x=np.zeros(n); x[:p]=rng.standard_normal(p)
    a=np.zeros(p+1); a[0]=1; a[p-1]=-0.496; a[p]=-0.496
    y=lfilter([1.0],a,x)
    return filt(y*np.minimum(1,np.arange(n)/(0.003*SR)),'low',4200)
def pad(freqs,dur):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for f in freqs:
        for c in (-9,9): y+=np.sin(2*np.pi*f*2**(c/1200)*t)
    y/=max(1,len(freqs)); e=np.minimum(1,t/0.25)*np.minimum(1,(dur-t)/0.3)
    return filt(y*e,'low',1800)
def piano(freq,dur):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for h,a in [(1,1),(2,.5),(3,.28),(4,.14),(5,.07)]:
        y+=a*np.sin(2*np.pi*freq*h*t)*np.exp(-t*(2.2+h*1.1))
    return y*np.minimum(1,t/0.004)
def delay_send(buf,x,t,gain,pan,dt=0.375,reps=3,fb=0.42):
    for i in range(reps): place(buf,x,t+dt*(i+1),gain*fb**i,pan*(1 if i%2==0 else -1))
def reverb(buf,x,t,gain,pan,decay=1.6):
    # Schroeder-ish: noise IR convolution via FFT on the note
    n=int(decay*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/(decay*SR*0.32))
    ir=filt(ir,'low',3800); from scipy.signal import fftconvolve
    wet=fftconvolve(x,ir)[:len(x)+n//2]; wet=norm(wet,0.9)
    place(buf,wet,t,gain,pan)

# ---- 808 voice: pack sample (root C2=36... sample tuned C) + synth sub ----
def bass808(buf,duck_t,midi,dur,sample='Deep',slide_to=None,slide_at=0.55,gain=1.0):
    """midi target; sample root assumed C2 (midi36) pitch class C, resample by semitones from nearest C."""
    semis=midi-36
    x=S808[sample]
    if slide_to is None:
        y=resample(x,2**(semis/12))
    else:
        # glide: time-varying resample ratio semis -> slide_to-36 over slide window
        total=int(min(dur+0.4,len(x)/SR*1.6)*SR); tt=np.arange(total)/SR
        f=np.where(tt<dur*slide_at,semis,semis+(slide_to-36-semis)*np.minimum(1,np.maximum(0,(tt-dur*slide_at)/max(0.05,dur*0.35))))
        idx=np.cumsum(2**(f/12)); idx=idx[idx<len(x)-1]
        y=np.interp(idx,np.arange(len(x)),x)
    y=y[:int((dur+0.35)*SR)]
    # synth sub layer exact pitch (mono, deep) with pitch drop attack + slide
    n=len(y); t=np.arange(n)/SR
    f0=note_freq(midi); f1=note_freq(slide_to) if slide_to else f0
    fr=np.where(t<dur*slide_at,f0,f0+(f1-f0)*np.minimum(1,np.maximum(0,(t-dur*slide_at)/max(0.05,dur*0.35))))
    fr=fr*(1+1.6*np.exp(-t*90))  # pitch-envelope thump
    sub=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/(dur*0.9+0.25))
    env=np.minimum(1,t/0.004)
    y=(y*0.85+sub*0.75)*env
    # parallel saturation harmonics for phone audibility, keep sub clean
    harm=filt(sat(y,3.2,0.6),'high',140); harm=filt(harm,'low',900)
    y=y*0.92+harm*0.30
    y=filt(y,'high',24,2)
    place(buf,y,duck_t,gain,0.0)
    return y

def duck(buf,times,depth=0.45,rel=0.07):
    g=np.ones(len(buf))
    for tt in times:
        i=int(tt*SR); n=int(rel*SR)
        if i>=len(buf): continue
        m=min(n,len(buf)-i); g[i:i+m]*=1-depth*np.exp(-np.arange(m)/(rel*SR*0.4))
    buf*=g[:,None]

def comp(buf,thresh=0.55,ratio=3.0):
    # simple feedforward glue, linked stereo
    env=np.maximum(np.abs(buf[:,0]),np.abs(buf[:,1]))
    # smooth envelope 10ms attack-ish via cumulative filter approx
    env=filt(env,'low',60,2)
    gr=np.where(env>thresh,(thresh+(env-thresh)/ratio)/np.maximum(env,1e-6),1.0)
    return buf*gr[:,None]

def master(music,drums,bass,kick_times,slug):
    duck(music,kick_times,0.38,0.09); duck(bass,kick_times,0.42,0.07)
    mix=(music*0.82+drums*0.95+bass*1.05)*0.70
    mix=filt(mix,'high',22,2)
    # mono below 110Hz
    low=filt(mix,'low',110); high=mix-low; mono=np.repeat(low.mean(axis=1,keepdims=True),2,axis=1)
    mix=high+mono
    mix=sat(mix,1.5,0.15); mix=comp(mix,0.6,2.5)
    mix=np.tanh(mix*1.25)/np.tanh(1.25)  # soft clip
    prem=f'{OUT}/{slug}-premaster.wav'; write_wav(prem,mix)
    # measure premaster once, then linear gain to target + true-peak limiter (fast, exact)
    r=subprocess.run(['ffmpeg','-i',prem,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True)
    j=json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}')+1]); base=float(j['input_i']); tp=float(j['input_tp'])
    print(slug,'premaster LUFS',base,'TP',tp)
    outs={}
    for name,lufs in [('master',-8.7),('vocal-ready',-13.5)]:
        gain=lufs-base; mp3=f'{OUT}/{slug}-{name}.mp3'
        subprocess.check_call(['ffmpeg','-v','error','-y','-i',prem,'-af',f'volume={gain:.2f}dB,alimiter=limit=0.891:level=false','-ar','44100','-codec:a','libmp3lame','-b:a','320k',mp3])
        outs[name]=mp3
    wav=f'{OUT}/{slug}-master.wav'; gain=-8.7-base
    subprocess.check_call(['ffmpeg','-v','error','-y','-i',prem,'-af',f'volume={gain:.2f}dB,alimiter=limit=0.891:level=false','-ar','44100','-codec:a','pcm_s24le',wav])
    outs['wav']=wav; os.remove(prem)
    for k,p in outs.items():
        r=subprocess.run(['ffmpeg','-i',p,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True)
        try:
            j=json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}')+1])
            print(slug,k,'LUFS',j['input_i'],'TP',j['input_tp'],'LRA',j['input_lra'])
        except Exception: print(slug,k,'measure fail')
    return outs

def write_wav(p,x):
    raw=(np.clip(x,-1,1)*32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-codec:a','pcm_s16le',p],input=raw,check=True)

# generic sequencer
import sys
ONLY=sys.argv[1] if len(sys.argv)>1 else ''
def build(slug,bpm,sections,melody_fn,bassline,drum_style,hat_density=1.0):
    """sections: list (name,bars,energy 0..1,hat_mode) ; bassline: per-bar list of (step16,midi,dur_steps,slide_to|None)
       melody_fn(music,bar_t,bar_idx,energy,spb)"""
    if ONLY and not slug.startswith(ONLY): return
    spb=60/bpm; bar=spb*4; total_bars=sum(s[1] for s in sections)
    dur=total_bars*bar+2.0; N=int(dur*SR)
    music=np.zeros((N,2)); drums=np.zeros((N,2)); bass=np.zeros((N,2)); kicks=[]
    bar_idx=0
    for name,bars,energy,hat_mode in sections:
        for b in range(bars):
            bt=bar_idx*bar
            melody_fn(music,bt,bar_idx,energy,spb,name)
            if energy>0:
                # snare/clap beat 3 (half-time) + ghost in switch
                place(drums,SNARE,bt+2*spb,0.85*energy+0.15); place(drums,CLAP,bt+2*spb,0.5*energy)
                if name=='switch' and b%2==1: place(drums,LEXSNR,bt+3.5*spb,0.4)
                # kick pattern syncopated, locks 808
                kpat=[0,0.75,2.5] if bar_idx%2==0 else [0,1.5,2.75]
                if name=='switch': kpat=[0,1.0,2.5,3.25]
                for k in kpat:
                    place(drums,KICK if k==0 else TMKICK,bt+k*spb,0.95)
                    kicks.append(bt+k*spb)
                # hats
                if hat_mode=='sparse':
                    for s in range(0,16,2): place(drums,HAT,bt+s*spb/4,0.16+0.1*(s%4==0),0.15)
                elif hat_mode=='busy':
                    for s in range(16):
                        v=0.13+0.13*(s%4==0)+ (0.08 if s%2 else 0)
                        place(drums,HAT if s%2==0 else HAT2,bt+s*spb/4,v*hat_density,0.12 if s%2 else -0.12)
                    # triplet roll end of every 2nd bar, 32nd roll switch
                    if b%2==1:
                        for i in range(6): place(drums,TMHAT,bt+3*spb+i*spb/6,0.16+0.03*i,0.2)
                    if name=='switch':
                        for i in range(8): place(drums,HAT,bt+2*spb+i*spb/8,0.12+0.02*i,-0.2)
                elif hat_mode=='bounce':
                    for s in range(16):
                        if s%2==0 or rng.random()<0.35:
                            place(drums,HAT,bt+s*spb/4+(0.012 if s%2 else 0),0.15+0.1*(s%4==0),0.15)
                    for i in range(3): place(drums,TMHAT,bt+3.5*spb+i*spb/12,0.15,0.2)
                if b%4==3: place(drums,OHAT,bt+3.5*spb,0.3,0.25)
                if b==0 and name in('hook','switch'): place(drums,CRASH,bt,0.35,-0.2)
                place(drums,PERC,bt+1.5*spb,0.14,0.35); place(drums,PERC,bt+3.25*spb,0.11,-0.35)
                # 808 line (bar pattern cycles)
                pat=bassline[bar_idx%len(bassline)]
                for step,midi,dsteps,slide in pat:
                    bass808(bass,bt+step*spb/4,midi,dsteps*spb/4,
                            sample=['Deep','Monster','Long','Trunk Hitta'][bar_idx%4],
                            slide_to=slide,gain=0.95)
            bar_idx+=1
    print(slug,'bars',total_bars,'dur',round(dur,1))
    return master(music,drums,bass,kicks,slug)

# ---------- 1 GRAVE DANCER 160 F#m rage ----------
# F#m: F#2=42 root; chords F#m D A E ; 808 roots 42,38,33+12=45? keep deep: F#1=30? use 42-12=30 too deep 46Hz ok F#1=46.2
def mel1(music,bt,bi,en,spb,sec):
    roots=[54,50,57,52]  # F#3 D3 A3 E3
    r=roots[bi%4]; arp=[0,3,7,12,15,12,7,3]
    if sec=='intro' and bi>=2 or sec!='intro':
        for i,a in enumerate(arp):
            x=saw_arp(note_freq(r+12+a),spb*0.9)
            place(music,x,bt+i*spb/2,0.20+0.14*en,0.25 if i%2 else -0.25)
            if i%4==0: delay_send(music,x,bt+i*spb/2,0.07,0.3,spb*0.75)
    place(music,pad([note_freq(r),note_freq(r+3),note_freq(r+7)],spb*4),bt,0.16,0)
    if sec in('hook','switch'):
        for i,a in enumerate([12,15,19,15]):
            x=bell(note_freq(r+24+a-12),spb*1.4); place(music,x,bt+i*spb,0.10,0.3 if i%2 else -0.3)
bass1=[[(0,30,7,None),(7,30,3,37),(10,42,6,None)],[(0,26,7,None),(7,26,3,33),(10,38,6,None)],
       [(0,33,7,None),(7,33,3,40),(10,45,6,None)],[(0,28,7,None),(7,28,3,35),(10,40,6,28)]]
build('grave-dancer-160bpm-fsharp-minor-rage',160,
      [('intro',4,0.0,'sparse'),('hook',8,1,'busy'),('verse',16,0.8,'sparse'),
       ('switch',8,1,'busy'),('hook',8,1,'busy'),('outro',4,0.4,'sparse')],mel1,bass1,'rage')

# ---------- 2 MASKED SAINT 145 Bb minor Metro/Southside (Boomin loop lane) ----------
def mel2(music,bt,bi,en,spb,sec):
    roots=[46,41,44,39]  # Bb2 F2 Ab2 Eb2 -> melody +24
    r=roots[bi%4]
    # flute motif (Mask Off lesson: one haunting line, space)
    motif=[12,15,14,12,10,12]
    if sec!='intro' or bi>=2:
        for i,a in enumerate(motif):
            x=flute(note_freq(r+24+a),spb*1.1); place(music,x,bt+i*spb*0.66,0.20,0.1)
            delay_send(music,x,bt+i*spb*0.66,0.06,-0.3,spb*0.75)
    for a in (0,3,7):
        place(music,piano(note_freq(r+12+a),spb*3.4),bt,0.13,-0.15)
    place(music,pad([note_freq(r+12),note_freq(r+19)],spb*4),bt,0.10,0.15)
    if sec=='switch':  # half-time stutter chop
        for i in range(8):
            x=piano(note_freq(r+24+ [0,3,7,10][i%4]),spb*0.4)
            place(music,x,bt+i*spb/2,0.14,0.3 if i%2 else -0.3)
bass2=[[(0,34,9,None),(9,34,3,41),(12,46,4,None)],[(0,29,9,None),(9,29,3,36),(12,41,4,None)],
       [(0,32,9,None),(9,32,3,39),(12,44,4,None)],[(0,27,9,None),(9,27,3,34),(12,39,4,27)]]
build('masked-saint-145bpm-bflat-minor-metro-southside',145,
      [('intro',4,0.0,'sparse'),('hook',8,1,'bounce'),('verse',16,0.85,'bounce'),
       ('switch',8,1,'busy'),('hook',8,1,'bounce'),('outro',4,0.4,'sparse')],mel2,bass2,'metro')

# ---------- 3 STARLIT FUNERAL 155 B minor TM88 XO emo ----------
def mel3(music,bt,bi,en,spb,sec):
    # Gmaj7 Em Bm A (XO progression), chime arp
    chords=[[55,59,62,66],[52,55,59,62],[47,50,54,57],[45,49,52,56]]
    ch=chords[bi%4]
    if sec!='intro' or bi>=1:
        seq=[0,1,2,3,2,1,2,3]
        for i,s in enumerate(seq):
            x=bell(note_freq(ch[s]+12),spb*1.2); place(music,x,bt+i*spb/2,0.16+0.08*en,0.28 if i%2 else -0.28)
            if i%2==0: delay_send(music,x,bt+i*spb/2,0.05,-0.3,spb*0.75)
    place(music,pad([note_freq(c) for c in ch],spb*4),bt,0.13,0)
    if sec=='switch':  # Gross Beat style: half-time gated repeats
        for i in range(4):
            x=bell(note_freq(ch[i]+24),spb*0.45); place(music,x,bt+i*spb,0.15,0.2)
            place(music,x,bt+i*spb+spb/2,0.08,-0.2)
bass3=[[(0,31,7,None),(7,31,3,38),(10,43,6,None)],[(0,28,7,None),(7,28,3,35),(10,40,6,None)],
       [(0,35,7,None),(7,35,3,42),(10,47,6,None)],[(0,33,7,None),(7,33,3,40),(10,45,6,33)]]
build('starlit-funeral-155bpm-b-minor-tm88-emo',155,
      [('intro',4,0.0,'sparse'),('hook',8,1,'busy'),('verse',16,0.8,'bounce'),
       ('switch',8,1,'busy'),('hook',8,1,'busy'),('outro',4,0.4,'sparse')],mel3,bass3,'tm88')

# ---------- 4 BENZ GHOST 92 F#m Peep/GBC guitar, double-time switch ----------
def mel4(music,bt,bi,en,spb,sec):
    roots=[42,38,45,40]  # F#2 D2 A2 E2, guitar +12
    r=roots[bi%4]
    # fingerpicked emo guitar pattern
    pat=[0,7,12,15,12,7,3,7]
    for i,a in enumerate(pat):
        x=guitar(note_freq(r+12+a),spb*1.6)
        place(music,x,bt+i*spb/2,0.30,0.18 if i%2 else -0.18)
        if i==0: reverb(music,x,bt,0.10,0.2)
    place(music,pad([note_freq(r+12),note_freq(r+15),note_freq(r+19)],spb*4),bt,0.09,0)
    if sec in('hook','switch'):
        for i,a in enumerate([19,15,12,15]):
            x=bell(note_freq(r+24+a-7),spb*1.8); place(music,x,bt+i*spb,0.08,0.3 if i%2 else -0.3)
bass4=[[(0,30,11,None),(11,30,3,37),(14,42,2,None)],[(0,26,11,None),(11,26,3,33),(14,38,2,None)],
       [(0,33,11,None),(11,33,3,40),(14,45,2,None)],[(0,28,11,None),(11,28,3,35),(14,40,2,28)]]
build('benz-ghost-92bpm-fsharp-minor-peep-gbc',92,
      [('intro',4,0.0,'sparse'),('hook',8,1,'bounce'),('verse',8,0.8,'sparse'),
       ('switch',8,1,'busy'),('hook',8,1,'busy'),('outro',4,0.4,'sparse')],mel4,bass4,'peep',hat_density=0.8)
print('DONE')
