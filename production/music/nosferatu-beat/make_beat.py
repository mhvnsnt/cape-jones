#!/usr/bin/env python3
"""Nosferatu synth -> Carti/Lonely-lane rap beat. Drums from lawful free packs:
Clipabay CC0 kit + Audizer Crate Diggers royalty-free kit (licenses in packs/).
Source: approved Nosferatu t01 (god-molecule-promo-v4), measured ~85 BPM felt /
170 double-time grid, C minor area. Arrangement: intro/hook/verse/switch/hook/
verse2/outro, beat switch = pitched-down source + sparse triplet drums."""
import subprocess, numpy as np, os, json, hashlib
from scipy.signal import butter, sosfilt
SR=44100; BPM=85.0; BAR=60/BPM*4; STEP=BAR/16
ROOT=os.path.dirname(os.path.abspath(__file__))
CLIP=os.path.join(ROOT,'packs/clipabay/Clipabay Free Drum Kit')
CRATE=os.path.join(ROOT,'packs/crate-diggers/Crate Diggers - Audizer Free Drum Kit')
SRC='/home/hatch/workspace/god-molecule-promo-v4/nosferatu-t01.mp3'

def load(path):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ac','1','-ar',str(SR),'-f','f32le','-'])
    return np.frombuffer(raw,dtype=np.float32).astype(np.float64)
def filt(x,kind,fc,order=4):
    return sosfilt(butter(order,fc,btype=kind,fs=SR,output='sos'),x)
def place(buf,x,t,gain=1.0,pan=0.0):
    i=int(t*SR); n=min(len(x),len(buf)-i)
    if n<=0: return
    l=np.sqrt((1-pan)/2)*1.414; r=np.sqrt((1+pan)/2)*1.414
    buf[i:i+n,0]+=x[:n]*gain*l; buf[i:i+n,1]+=x[:n]*gain*r
def env(x,attack=0.002,decay=None):
    y=x.copy(); a=int(attack*SR); y[:a]*=np.linspace(0,1,a)
    if decay: y*=np.exp(-np.arange(len(y))/(decay*SR))
    return y
def pitch(x,semitones):
    # resample playback-rate shift (808 glide/slide tool)
    idx=np.arange(0,len(x),2**(semitones/12))
    return np.interp(idx,np.arange(len(x)),x)

src=load(SRC)
# 4-bar source loops from different sections (switch-up material)
loops={'A':src[0:int(4*BAR*SR)],'B':src[int(8*BAR*SR):int(12*BAR*SR)],
       'C':src[int(32*BAR*SR):int(36*BAR*SR)],'D':src[int(48*BAR*SR):int(52*BAR*SR)]}
for k in loops:  # crossfade loop seam
    n=int(0.05*SR); loops[k][:n]*=np.linspace(0.7,1,n); loops[k][-n:]*=np.linspace(1,0.7,n)

kick=load(f'{CLIP}/Kicks/Kick 08 - Trap.wav'); kick2=load(f'{CRATE}/Kicks/Crate Diggers - Kick 2 (hard).wav')
snare=load(f'{CLIP}/Snares/Snare 05 - Trap.wav'); snare2=load(f'{CRATE}/Snares/Crate Diggers - Snare 2 (hard).wav')
clap=load(f'{CLIP}/Claps/Clap 01 - Classic.wav')
hat=load(f'{CLIP}/Hats/Hat 08 - Closed Trap.wav'); hat2=load(f'{CLIP}/Hats/Hat 06 - Closed Bright.wav')
ohat=load(f'{CLIP}/Hats/Open Hat 03 - Open Short.wav')
crash=load(f'{CLIP}/Cymbals/Crash.wav'); rev=load(f'{CLIP}/Cymbals/Reverse Cymbal.wav')
rim=load(f'{CLIP}/Percussion/Rim.wav'); cow=load(f'{CLIP}/Percussion/Cowbell.wav')
perc=load(f'{CRATE}/Percussion/Crate Diggers - Perc 1 (hard).wav')
# tuned 808s from CC0 pack, roots following measured source bass movement
bass808={n:load(f'{CLIP}/808s/808 - {n}.wav') for n in ['C2','G#1','G1','B1','F1','D#2']}
roots=['C2','C2','G#1','G1']  # Cm - Ab - G movement measured in source

# arrangement: (section, bars, loop, intensity, switch?)
arr=[('intro',4,'A',0.35,False),('hook',8,'A',1.0,False),('verse',16,'B',0.9,False),
     ('switch',8,'C',0.75,True),('hook2',8,'A',1.0,False),('verse2',8,'D',0.92,False),
     ('outro',4,'A',0.4,False)]
total_bars=sum(a[1] for a in arr); DUR=total_bars*BAR+2
music=np.zeros((int(DUR*SR),2)); drums=np.zeros_like(music); bass=np.zeros_like(music)
bar_i=0; log=[]
for name,bars,loop,inten,switch in arr:
    for b in range(bars):
        t0=bar_i*BAR; root=roots[(bar_i//2)%4] if not switch else roots[(bar_i//2+2)%4]
        # source loop, highpassed so 808 owns low end; switch = pitched down 2 st + lowpass
        seg=loops[loop][(b%4)*int(BAR*SR):(b%4+1)*int(BAR*SR)]
        if switch: seg=pitch(seg,-2); seg=np.pad(seg,(0,max(0,int(BAR*SR)-len(seg))))[:int(BAR*SR)]; seg=filt(seg,'low',3800)
        seg=filt(seg,'high',170)
        g=0.34*inten if name not in('intro','outro') else 0.30
        if name=='intro': seg=filt(seg,'low',900+700*b)
        place(music,seg,t0,g,-0.12); place(music,np.roll(seg,int(0.011*SR)),t0,g*0.92,0.12)  # stereo widen
        # echo throw on bar 4 of each 4
        if b%4==3: place(music,seg,t0+STEP*3,g*0.22,0.35)
        if inten<0.5 and name=='intro' and b<2:
            bar_i+=1; continue
        # drums: half-time snare beat 3, syncopated kick (TM88/Metro bounce grammar)
        kicks=[0,7,10] if b%4!=3 else [0,6,10,14]
        if switch: kicks=[0,10]
        if name=='verse' and b%8==7: kicks=[0,7,11]
        for s in kicks:
            place(drums,kick,t0+s*STEP,0.95*inten); place(drums,kick2,t0+s*STEP,0.35*inten)
            # 808 locked to kick, sustained, slide up at bar end
            note=bass808[root]; note=env(note[:int(STEP*7*SR)],decay=1.15)
            if s==kicks[-1] and b%4==3:
                note=np.concatenate([note[:int(STEP*3*SR)],pitch(note,-5)[:int(STEP*4*SR)]])
            place(bass,note,t0+s*STEP,1.05*inten)
        # snare/clap stack beat 3 (+ ghost / roll)
        place(drums,snare,t0+8*STEP,0.85*inten); place(drums,snare2,t0+8*STEP,0.4*inten,0.08)
        place(drums,clap,t0+8*STEP,0.28*inten,-0.08)
        if b%4==3:
            for j,s in enumerate([14,14.5,15,15.5]): place(drums,snare,t0+s*STEP,(0.25+0.14*j)*inten,0.15)
        if switch and b%2==1: place(drums,snare,t0+12*STEP,0.5*inten)
        # hats: 8ths, 16th bursts, triplet roll into next bar (170 grid feel)
        for s in range(0,16,2):
            place(drums,hat if s%4==0 else hat2,t0+s*STEP,(0.34 if s%4 else 0.44)*inten,0.18 if s%4 else -0.05)
        if not switch:
            for s in [12,13,14,15]: place(drums,hat2,t0+s*STEP,0.30*inten,0.22)
        else:
            for j in range(6): place(drums,hat,t0+(12+j*2/3)*STEP,0.32*inten,-0.2+0.07*j)
        if b%2==1: place(drums,ohat,t0+14*STEP,0.30*inten,-0.25)
        # sparse perc bounce
        if b%2==0: place(drums,rim,t0+11*STEP,0.22*inten,0.4)
        if b%4==2: place(drums,cow,t0+13*STEP,0.13*inten,-0.4)
        if switch and b%2==0: place(drums,perc,t0+6*STEP,0.25*inten,0.3)
        if b==0 and name in('hook','hook2','switch'):
            place(drums,crash,t0,0.35); place(drums,rev,t0-BAR/2,0.30)
        bar_i+=1
    log.append({'section':name,'bars':bars,'loop':loop,'switch':switch})

# sidechain: duck music under kick/808 envelope
duck=np.maximum(np.abs(drums[:,0]),np.abs(bass[:,0]))
k=np.exp(-np.arange(int(0.18*SR))/(0.05*SR)); duck=np.convolve(duck,k,'same')
duck=np.clip(duck*1.6,0,0.55); music*= (1-duck)[:,None]
# bass saturation for rumble/harmonics, keep sub clean-ish
bass=np.tanh(bass*1.35)*0.92
drums=np.tanh(drums*1.15)*0.95
mix=music+drums+bass
# glue compression (feedforward, stereo-linked)
x=mix; level=np.maximum(np.abs(x[:,0]),np.abs(x[:,1]))
k=np.exp(-np.arange(int(0.12*SR))/(0.04*SR)); level=np.convolve(level,k,'same')
gain=np.minimum(1,(0.72/np.maximum(level,1e-6))**0.45); mix=x*gain[:,None]*1.25
mix=np.tanh(mix*1.08)  # soft clip ceiling
peak=np.abs(mix).max(); mix*=0.89/peak
def write(path,audio):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',path],stdin=subprocess.PIPE)
    p.communicate(audio.astype(np.float32).tobytes())
os.makedirs(os.path.join(ROOT,'out'),exist_ok=True)
write(os.path.join(ROOT,'out/nosferatu-beat-premaster.wav'),mix)
write(os.path.join(ROOT,'out/nosferatu-beat-stem-music.wav'),music*0.9)
write(os.path.join(ROOT,'out/nosferatu-beat-stem-drums.wav'),drums*0.9)
write(os.path.join(ROOT,'out/nosferatu-beat-stem-808.wav'),bass*0.9)
print(json.dumps({'bars':total_bars,'duration_s':round(DUR,1),'bpm_felt':BPM,'grid':170,'arrangement':log},indent=1))
