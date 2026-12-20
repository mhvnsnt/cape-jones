#!/usr/bin/env python3
"""Nosferatu v3/v4 rage beats. Owner verdict Dec20 12:04 CST: v1 liked best,
v2 vocal-ready saved; v3/v4 faster, rage, better instruments/chains.
Refs measured: Destroy Lonely SHIP HER OFF 125 BPM, Carti JumpOutTheHouse
144 BPM. v3 = 135 BPM middle. v4 = tempo-switch 125 <-> 144 sections.
Drums/808 lawful free producer kits (no pirated/paid artist packs):
 CRATE Rage Distortion (royalty-free, crate.hiphop) - wavefolded/clipped
 808s in C minor pentatonic, hard beater kick, sharp snare/clap.
 Audizer Blown Fuse (royalty-free) - blown 808/kick/snare layers.
 Clipabay CC0 + Audizer Crate Diggers royalty-free (perc/crash layers).
Instruments synthesized in-code (detuned saw rage lead, FM bell, distorted
guitar power-chords, pad) over chopped/time-stretched Nosferatu t01 source.
Chains per stem: EQ, saturation/distortion, chorus, ping-pong delay,
convolution reverb sends, sidechain duck, bus compression, soft-clip."""
import subprocess, numpy as np, os, json
from functools import lru_cache
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100; ROOT=os.path.dirname(os.path.abspath(__file__))
RAGE=f'{ROOT}/packs2/rage-distortion/samples'
BLOW=f'{ROOT}/packs2/Blown Fuse - Audizer Free Drum Kit'
CLIP=f'{ROOT}/packs/Clipabay Free Drum Kit'
SRC='/home/hatch/workspace/god-molecule-promo-v4/nosferatu-t01.mp3'
OUT=f'{ROOT}/out'; os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(7)

def load(p,stereo=False):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',p,'-ac','2' if stereo else '1','-ar',str(SR),'-f','f32le','-'])
    x=np.frombuffer(raw,dtype=np.float32).astype(np.float64)
    return x.reshape(-1,2) if stereo else x
def filt(x,kind,fc,order=4):
    return sosfilt(butter(order,fc,btype=kind,fs=SR,output='sos'),x,axis=0)
def place(buf,x,t,gain=1.0,pan=0.0):
    i=int(t*SR)
    if i>=len(buf): return
    if x.ndim==1:
        l=np.cos((pan+1)*np.pi/4)*1.414; r=np.sin((pan+1)*np.pi/4)*1.414
        n=min(len(x),len(buf)-i); buf[i:i+n,0]+=x[:n]*gain*l; buf[i:i+n,1]+=x[:n]*gain*r
    else:
        n=min(len(x),len(buf)-i); buf[i:i+n]+=x[:n]*gain
def pitch(x,st):
    idx=np.arange(0,len(x),2**(st/12)); return np.interp(idx,np.arange(len(x)),x)
def env_ad(n,a,d,sus=0.0):
    e=np.ones(n); ai=min(n,int(a*SR)); e[:ai]=np.linspace(0,1,ai)
    t=np.arange(n)/SR; e*=sus+(1-sus)*np.exp(-t/max(d,1e-4)); return e
def norm(x,peak=0.95):
    m=np.max(np.abs(x)); return x*(peak/m) if m>0 else x

# ---------- instruments ----------
def saw_stack(freq,dur,detune_cents=14,voices=5,bright=6500):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for v in range(voices):
        c=(v-(voices-1)/2)*detune_cents/ max(voices-1,1)*2
        f=freq*2**(c/1200); ph=(t*f+rng.random())%1.0
        y+=2*ph-1
    y/=voices; y=filt(y,'low',bright,2)
    return y*env_ad(n,0.004,dur*0.9,0.55)
@lru_cache(maxsize=None)
def lead_note(midi,dur,bright=7000):
    f=440*2**((midi-69)/12)
    y=saw_stack(f,dur,16,5,bright)+0.5*saw_stack(f*2,dur,10,3,9000)
    y=np.tanh(y*1.6)  # rage drive
    return y
@lru_cache(maxsize=None)
def bell(midi,dur=0.9):
    f=440*2**((midi-69)/12); n=int(dur*SR); t=np.arange(n)/SR
    mod=np.sin(2*np.pi*f*3.01*t)*np.exp(-t*6)*2.2
    y=np.sin(2*np.pi*f*t+mod)+0.4*np.sin(2*np.pi*f*2.99*t)*np.exp(-t*9)
    return y*env_ad(n,0.002,0.55)
@lru_cache(maxsize=None)
def guitar_chord(root_midi,dur):
    y=None
    for iv,g in [(0,1.0),(7,0.8),(12,0.6)]:
        f=440*2**((root_midi+iv-69)/12)
        s=saw_stack(f,dur,6,3,3200)*g
        y=s if y is None else y[:len(s)]+s[:len(y)]
    y=np.tanh(y*3.2)  # amp distortion
    y=filt(y,'low',4200,2); y=filt(y,'high',110,2)
    n=len(y); y*=env_ad(n,0.003,dur*0.75,0.35)
    return y
@lru_cache(maxsize=None)
def pad_chord(midis,dur):
    n=int(dur*SR); y=np.zeros((n,2))
    for m in midis:
        f=440*2**((m-69)/12)
        for pan,det in [(-0.6,-7),(0.6,7)]:
            s=saw_stack(f*2**(det/1200),dur,10,3,2400)
            place(y,s,0,0.33,pan)
    y=filt(y,'low',2600,2)
    e=np.minimum(1,np.arange(n)/(0.25*SR))*np.minimum(1,(n-np.arange(n))/(0.25*SR))
    return y*e[:,None]

# ---------- fx ----------
def chorus(x,rate=0.6,depth_ms=7,mix=0.35):
    n=len(x); t=np.arange(n)/SR; y=x.copy()
    for ch,ph in [(0,0),(1,np.pi)]:
        d=(depth_ms/1000*(1+np.sin(2*np.pi*rate*t+ph)))*SR
        idx=np.clip(np.arange(n)-d,0,n-1)
        y[:,ch]+=mix*np.interp(idx,np.arange(n),x[:,ch])
    return y
def pingpong(x,delay_s,fb=0.42,mix=0.30,lp=5200):
    d=int(delay_s*SR); y=x.copy(); buf=np.zeros_like(x)
    for k in range(1,7):
        g=mix*(fb**(k-1)); seg=x*g
        if k%2==1: seg=seg[:,::-1]  # bounce L/R
        seg=filt(seg,'low',lp-k*500,2)
        if k*d<len(y): y[k*d:]+=seg[:len(y)-k*d]
    return y
_ir=None
def reverb(x,amount=0.35,decay=1.6,lp=6500):
    global _ir
    if _ir is None:
        n=int(2.2*SR); t=np.arange(n)/SR
        ir=rng.standard_normal((n,2))*np.exp(-t/decay)[:,None]
        ir=filt(ir,'low',lp,2); ir=filt(ir,'high',220,2); _ir=norm(ir,0.5)
    wet=np.stack([fftconvolve(x[:,0],_ir[:,0])[:len(x)],
                  fftconvolve(x[:,1],_ir[:,1])[:len(x)]],axis=1)
    return x+wet*amount
def compress(x,thr=0.62,ratio_pow=0.42,makeup=1.18):
    level=np.max(np.abs(x),axis=1)
    k=np.exp(-np.arange(int(0.10*SR))/(0.03*SR)); k/=k.sum()
    level=fftconvolve(level,k,'same')
    gain=np.minimum(1,(thr/np.maximum(level,1e-6))**ratio_pow)
    return x*gain[:,None]*makeup
def sidechain(music,trig,depth=0.5):
    duck=np.max(np.abs(trig),axis=1)
    k=np.exp(-np.arange(int(0.16*SR))/(0.045*SR)); k/=k.max()
    duck=fftconvolve(duck,k,'same'); duck=np.clip(duck*1.5,0,depth)
    return music*(1-duck)[:,None]

# ---------- samples ----------
S={}
S['kick']=load(f'{RAGE}/kick-hard-beater.wav'); S['kick2']=load(f'{BLOW}/Kicks/Blown Fuse - Kick (hard).wav')
S['kick3']=load(f'{RAGE}/kick-fold-click.wav')
S['snare']=load(f'{RAGE}/snare-sharp.wav'); S['snare2']=load(f'{BLOW}/Snares/Blown Fuse - Snare 2 (hard).wav')
S['clap']=load(f'{RAGE}/clap-sharp.wav'); S['clap2']=load(f'{BLOW}/Snares/Blown Fuse - Clap (hard).wav')
S['hat']=load(f'{RAGE}/hat-tight.wav'); S['hat2']=load(f'{RAGE}/hat-mid.wav')
S['ohat']=load(f'{RAGE}/open-hat.wav'); S['ohat2']=load(f'{BLOW}/Hats/Blown Fuse - Open Hat (hard).wav')
S['rim']=load(f'{RAGE}/rim-twin.wav'); S['percC']=load(f'{RAGE}/perc-c.wav')
S['percG']=load(f'{RAGE}/perc-g.wav'); S['cym']=load(f'{RAGE}/cymbal-modal.wav')
S['crash']=load(f'{CLIP}/Cymbals/Crash.wav'); S['rev']=load(f'{CLIP}/Cymbals/Reverse Cymbal.wav')
S['cow']=load(f'{CLIP}/Percussion/Cowbell.wav')
# rage 808s: C root wavefolded + clipped Eb/G/Bb, pitch-shifted to any root
_808c=load(f'{RAGE}/808-c-fold.wav'); _808g=load(f'{RAGE}/808-g-clip.wav')
_blow808=load(f'{BLOW}/Kicks/Blown Fuse - 808 (hard).wav')  # tuned G1
@lru_cache(maxsize=None)
def get808(root_midi,clip=False):
    # C2=36 base for rage fold; G1=31 for blown layer
    a=pitch(_808c,root_midi-36)
    b=pitch(_blow808,root_midi-31)
    n=max(len(a),len(b)); y=np.zeros(n); y[:len(a)]+=a; y[:len(b)]+=b*0.55
    return y
@lru_cache(maxsize=None)
def slide808(root_midi,to_midi,dur_s):
    a=get808(root_midi); n=int(dur_s*SR)
    y=a[:n].copy() if len(a)>=n else np.pad(a,(0,n-len(a)))
    # pitch glide in last 40%: resample tail progressively
    cut=int(n*0.6); tail=y[cut:]
    idx=np.arange(len(tail)); ratio=2**((to_midi-root_midi)/12)
    warp=idx*(1+(ratio-1)*(idx/max(len(tail),1))**1.5)
    y[cut:]=np.interp(np.clip(warp,0,len(tail)-1),idx,tail)
    y*=env_ad(n,0.002,dur_s*1.4,0.75)
    # click-free end
    f=int(0.02*SR); y[-f:]*=np.linspace(1,0,f)
    return y

# source texture: Nosferatu t01 time-stretched to target bpm (pitch kept)
def source_loop(bpm,start_bar):
    bar85=60/85*4; ss=start_bar*bar85; dur=4*bar85
    raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(ss),'-t',str(dur),
        '-i',SRC,'-filter:a',f'atempo={bpm/85:.4f}','-ac','2','-ar',str(SR),'-f','f32le','-'])
    x=np.frombuffer(raw,dtype=np.float32).astype(np.float64).reshape(-1,2)
    x=filt(x,'high',240,2); x=filt(x,'low',9000,2)
    return x

# chords/roots: Cm - Cm - Ab - G (measured source movement), midi roots
ROOTS=[36,36,32,31]           # C2 C2 Ab1 G1 for 808
CHORDS=[[60,63,67],[60,63,67],[56,60,63],[55,59,62]]  # Cm Cm Ab G
ARP=[72,75,79,82,79,75,72,75, 77,75,72,70,72,75,79,75]  # Cm pent rage arp
ARP2=[79,75,72,75,82,79,75,72, 70,72,75,79,84,82,79,75]
HOOK=[79,79,82,79,75,75,72,75,79,79,82,84,82,79,75,72]

def build(name,sections):
    """sections: list of (label,bars,bpm,intensity,mode) mode in hook/verse/switch/intro/outro"""
    total=sum(b*4*60/bpm for _,b,bpm,_,_ in sections)+3
    N=int(total*SR)
    music=np.zeros((N,2)); lead=np.zeros((N,2)); drums=np.zeros((N,2)); bass=np.zeros((N,2))
    t=0.0; bar_global=0; log=[]
    src_cache={}
    for label,bars,bpm,inten,mode in sections:
        BAR=4*60/bpm; STEP=BAR/16
        if bpm not in src_cache: src_cache[bpm]=source_loop(bpm,0)
        srcloop=src_cache[bpm]
        for b in range(bars):
            t0=t+b*BAR; ci=(bar_global//1)%4; root=ROOTS[ci]; chord=CHORDS[ci]
            # --- source texture (chopped 4-bar loop, sidechained later) ---
            seg=srcloop[int((b%4)*BAR*SR):int((b%4+1)*BAR*SR)]
            g=0.30*inten if mode not in('intro','outro') else 0.34
            if mode=='switch': seg=filt(seg,'low',3400,2)
            place(music,seg,t0,g)
            # --- pad chords ---
            if mode in('hook','verse','switch','intro'):
                place(music,pad_chord(tuple(chord),BAR),t0,0.20*inten)
            # --- rage lead ---
            if mode=='hook':
                pat=HOOK if b%2==0 else ARP2
                for s in range(0,16,2):
                    m=pat[s]+(12 if (b%4==3 and s>=12) else 0)
                    place(lead,lead_note(m,STEP*1.9),t0+s*STEP,0.30*inten,0.15 if s%4 else -0.15)
            elif mode=='verse':
                pat=ARP if b%2==0 else ARP2
                for s in range(16):
                    if s in(7,15) and b%2: continue
                    place(lead,lead_note(pat[s],STEP*1.15,8000),t0+s*STEP,0.20*inten,(-0.3+0.04*s))
            elif mode=='switch':
                for s,m in [(0,72),(3,75),(6,79),(10,82),(12,79)]:
                    place(lead,bell(m+12,1.2),t0+s*STEP,0.34*inten,0.25 if s%2 else -0.25)
                place(lead,lead_note(60,BAR*0.9,3000),t0,0.16*inten)
            elif mode=='intro' and b>=2:
                for s in range(0,16,4):
                    place(lead,bell(ARP[s]+12,1.0),t0+s*STEP,0.26,-0.2+0.1*(s//4))
            # bell counter-melody on hooks
            if mode=='hook' and b%2==1:
                for s in [2,6,10,14]:
                    place(lead,bell(ARP2[s]+12,0.8),t0+s*STEP,0.18*inten,0.35)
            # guitar power-chord stabs (verse/hook accents)
            if mode in('verse','hook'):
                for s in ([0,6,10] if mode=='verse' else [0,10]):
                    place(music,guitar_chord(root+24,STEP*3.2),t0+s*STEP,0.20*inten,-0.1 if s else 0.1)
            if inten<0.45 and mode=='intro' and b<2:
                bar_global+=1; continue
            # --- drums ---
            if mode=='switch':
                kicks=[0,10]; snares=[8]
            elif mode=='hook':
                kicks=[0,6,10] if b%4!=3 else [0,3,6,10,14]; snares=[8]
            else:
                kicks=[0,7,10] if b%4!=3 else [0,6,11,14]; snares=[8]
                if b%8==7: kicks=[0,7,11]
            for s in kicks:
                place(drums,S['kick'],t0+s*STEP,1.0*inten)
                place(drums,S['kick2'],t0+s*STEP,0.45*inten)
                place(drums,S['kick3'],t0+s*STEP,0.30*inten)
                # 808 locked, slide at bar end / octave pop
                dur=STEP*(6 if s==kicks[-1] else 4.5)
                if s==kicks[-1] and b%4==3:
                    place(bass,slide808(root,root-2 if ci!=3 else root+5,dur),t0+s*STEP,1.05*inten)
                elif s==kicks[-1] and b%2==1:
                    place(bass,slide808(root,root+12,dur*0.8),t0+s*STEP,0.95*inten)
                else:
                    place(bass,slide808(root,root,dur),t0+s*STEP,1.05*inten)
            for s in snares:
                place(drums,S['snare'],t0+s*STEP,0.95*inten)
                place(drums,S['snare2'],t0+s*STEP,0.5*inten,0.06)
                place(drums,S['clap'],t0+s*STEP,0.55*inten,-0.06)
                place(drums,S['clap2'],t0+s*STEP,0.30*inten,0.10)
            if b%4==3:  # snare roll build
                for j,ss in enumerate([13,13.5,14,14.5,15,15.5]):
                    place(drums,S['snare'],t0+ss*STEP,(0.22+0.11*j)*inten,0.18)
            if mode=='switch' and b%2==1:
                place(drums,S['clap'],t0+12*STEP,0.6*inten)
            # hats: dense 16ths, accents, rolls
            for s in range(16):
                if mode=='switch' and s%2: continue
                acc=0.42 if s%4==2 else (0.30 if s%2==0 else 0.20)
                place(drums,S['hat'] if s%4 else S['hat2'],t0+s*STEP,acc*inten,0.22 if s%2 else -0.12)
            if b%2==1:  # triplet roll
                for j in range(6):
                    place(drums,S['hat2'],t0+(12+j*2/3)*STEP,0.30*inten,-0.25+0.09*j)
            if b%4==3:  # 32nd roll out
                for j in range(8):
                    place(drums,S['hat'],t0+(14+j/2)*STEP,(0.18+0.035*j)*inten,0.3)
            for s in ([14] if b%2 else [6]):
                place(drums,S['ohat'],t0+s*STEP,0.34*inten,-0.3)
                place(drums,S['ohat2'],t0+s*STEP,0.18*inten,0.3)
            # tuned perc bounce
            if b%2==0: place(drums,S['percC'],t0+11*STEP,0.26*inten,0.42)
            if b%4==2: place(drums,S['percG'],t0+13*STEP,0.24*inten,-0.42)
            if b%4==1: place(drums,S['rim'],t0+5*STEP,0.22*inten,0.35)
            if mode=='verse' and b%4==0: place(drums,S['cow'],t0+15*STEP,0.12*inten,-0.35)
            if b==0 and mode in('hook','switch'):
                place(drums,S['crash'],t0,0.32); place(drums,S['cym'],t0,0.20,0.2)
                if t0>BAR/2: place(drums,S['rev'],t0-BAR/2,0.30)
            bar_global+=1
        log.append({'section':label,'bars':bars,'bpm':bpm,'mode':mode})
        t+=bars*BAR
    # ---------- chains ----------
    lead=chorus(lead,0.7,8,0.32)
    lead=pingpong(lead,60/135*0.75,0.40,0.26)      # dotted-8th at v3 grid
    lead=reverb(lead,0.30,1.5)
    lead=np.tanh(lead*1.25)*0.95
    music=chorus(music,0.45,10,0.28); music=reverb(music,0.22,1.9)
    music=sidechain(music,drums+bass,0.52)
    lead=sidechain(lead,drums,0.30)
    bass=filt(bass,'low',900,2)
    bass_sat=np.tanh(bass*2.0)*0.85
    bass=bass*0.9+filt(bass_sat,'high',90,2)*0.55   # clean sub + growl harmonics
    drums=np.tanh(drums*1.30)*0.96                  # drum bus drive
    drums=reverb(drums,0.10,0.9,8000)
    mix=music*0.95+lead*0.95+drums+bass
    mix=compress(mix,0.60,0.42,1.22)
    mix=np.tanh(mix*1.10)                            # soft-clip ceiling
    mix=norm(mix,0.97)
    # stems for repo/proof
    for nm,st in [('music',music),('lead',lead),('drums',drums),('bass808',bass)]:
        write_wav(f'{OUT}/{name}-stem-{nm}.wav',norm(st,0.95))
    write_wav(f'{OUT}/{name}-premaster.wav',mix)
    print(name,'dur',round(len(mix)/SR,1),'peak',round(float(np.max(np.abs(mix))),3),log)
    return log

def write_wav(path,x):
    pcm=(np.clip(x,-1,1)*32767).astype('<i2')
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','-',
                    '-c:a','pcm_s16le',path],input=pcm.tobytes(),check=True)

if __name__=='__main__':
    # v3: 135 BPM middle of 125 / 144
    build('nosferatu-v3-rage-135bpm',[
        ('intro',4,135,0.4,'intro'),('hook',8,135,1.0,'hook'),
        ('verse',16,135,0.92,'verse'),('switch',8,135,0.78,'switch'),
        ('hook2',8,135,1.0,'hook'),('verse2',8,135,0.95,'verse'),
        ('outro',4,135,0.42,'outro')])
    # v4: tempo switch 125 (SHIP HER OFF) <-> 144 (JumpOutTheHouse)
    build('nosferatu-v4-rage-temposwitch',[
        ('intro125',4,125,0.4,'intro'),('hook144',8,144,1.0,'hook'),
        ('verse125',16,125,0.92,'verse'),('switch144',8,144,0.85,'switch'),
        ('hook144b',8,144,1.0,'hook'),('verse125b',8,125,0.95,'verse'),
        ('outro144',4,144,0.45,'outro')])
