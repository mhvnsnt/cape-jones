# Sunset Punch balanced stems 2026-12-20: music kept, SFX softened/quarter gain, separate stems
import subprocess, math, wave, os
import numpy as np
from scipy import ndimage
from scipy.signal import fftconvolve, butter, sosfilt
SR=48000; DUR=90.0; n=int(SR*DUR)
SRC=os.path.expanduser("~/workspace/cape-jones-rig/sunset-punch-improved-20261220/sunset-punch-improved-rigs-20261220.mp4")
OUT=os.environ.get("STEM_OUT","/tmp/sunset-fix2")
rng=np.random.default_rng(20261220)
raw=subprocess.check_output(["ffmpeg","-v","error","-i",SRC,"-vn","-ac","1","-ar",str(SR),"-f","f32le","-"])
orig=np.frombuffer(raw,dtype=np.float32).astype(np.float64)
orig=orig[:n] if len(orig)>=n else np.pad(orig,(0,n-len(orig)))
M=[np.zeros(n),np.zeros(n)]; S=[np.zeros(n),np.zeros(n)]
bed=orig*0.55; M[0]+=bed; M[1]+=np.roll(bed,240)
def add(dst,sig,start,pan=0.0,gain=1.0):
    a=int(start*SR); b=min(n,a+len(sig))
    if a>=n or b<=0: return
    s=sig[:b-a]*gain
    dst[0][a:b]+=s*math.cos((pan+1)*math.pi/4); dst[1][a:b]+=s*math.sin((pan+1)*math.pi/4)
def env(m,attack=0.005,decay=None):
    e=np.ones(m); ai=int(attack*SR)
    if ai>0: e[:ai]=np.linspace(0,1,ai)**2
    if decay: e*=np.exp(-np.arange(m)/(decay*SR))
    return e
def lp(x,fc): return sosfilt(butter(2,fc,btype='low',fs=SR,output='sos'),x)
def noise(dur,lo=None):
    x=rng.normal(0,1,int(dur*SR))
    if lo:
        k=max(3,int(lo*4))
        for _ in range(3): x=ndimage.uniform_filter1d(x,k)
    return x/(np.max(np.abs(x))+1e-9)
def whoosh(dur=0.9,up=True):
    x=noise(dur); y=np.zeros_like(x)
    for i in range(0,len(x),512):
        frac=i/len(x); fc=(500+2600*frac) if up else (3100-2600*frac)
        y[i:i+512]=lp(x[i:i+512],max(300,fc))
    return lp(y,3800)*np.sin(np.pi*np.arange(len(x))/len(x))**2
def boom(dur=1.2,f0=110):
    t=np.arange(int(dur*SR))/SR; f=f0*np.exp(-t*3)+38; ph=np.cumsum(2*np.pi*f/SR)
    return (np.sin(ph)*0.9+lp(noise(dur,2),900)*0.12*np.exp(-t*9))*env(len(t),0.012,0.42)
def kick():
    t=np.arange(int(0.28*SR))/SR; f=150*np.exp(-t*18)+45
    return np.sin(np.cumsum(2*np.pi*f/SR))*env(len(t),0.004,0.11)
def hat():
    x=lp(noise(0.06),9000); x=x-ndimage.uniform_filter1d(x,12); return x*env(len(x),0.003,0.018)
def clap():
    x=lp(noise(0.25),6000); x=x-ndimage.uniform_filter1d(x,8); e=np.zeros(len(x))
    for d in [0,0.012,0.024,0.04]: e[int(d*SR):]+=np.exp(-np.arange(len(x)-int(d*SR))/(0.05*SR))
    return x*e
def bass(note,dur=0.24):
    t=np.arange(int(dur*SR))/SR
    return (np.sin(2*np.pi*note*t)+0.35*np.sin(4*np.pi*note*t))*env(len(t),0.006,0.16)
def chime(f=1568,dur=0.8):
    t=np.arange(int(dur*SR))/SR
    return lp(np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*f*2.76*t),7000)*env(len(t),0.008,0.3)
bpm=124; beat=60/bpm; bassline=[55,55,65.4,49,55,55,73.4,82.4]
for shot in [3,5,9,10,11,16,18]:
    start=(shot-1)*3
    for i in range(6):
        t0=start+i*beat
        if t0>=start+3: break
        add(M,kick(),t0,0,0.7); add(M,hat(),t0+beat/2,0.25,0.16)
        if i%2==1: add(M,clap(),t0,-0.15,0.26)
        add(M,bass(bassline[i%8]),t0,0,0.42)
        add(M,chime(1175+220*(i%3),0.35),t0+beat*0.75,0.4 if i%2 else -0.4,0.06)
for shot,pan in [(1,-0.3),(2,0.3),(5,-0.2),(19,0.2),(20,-0.2)]:
    add(S,whoosh(0.9),(shot-1)*3+0.4,pan,0.13)
add(S,boom(1.4,130),6.0,0,0.30); add(S,boom(0.9,100),45.0,0,0.20)
add(S,boom(0.9,100),51.0,0,0.20); add(S,boom(1.1,90),63.0,0,0.24)
def amb(start,dur,gain,pan,lo):
    x=noise(dur,lo); x*=0.7+0.3*np.sin(2*np.pi*0.13*np.arange(len(x))/SR)
    add(S,lp(x,2400)*env(len(x),0.6,None),start,pan,gain)
amb(0,21,0.016,-0.3,30); amb(0,21,0.016,0.3,36); amb(33,12,0.05,-0.4,8); amb(33,12,0.05,0.4,11)
for s in [12,13,14,15]: add(S,whoosh(1.6,up=(s%2==0)),(s-1)*3+0.7,0.3 if s%2 else -0.3,0.08)
amb(60,6,0.02,0,20); amb(66,15,0.007,0,60); amb(81,9,0.032,-0.3,14); amb(81,9,0.032,0.3,17)
for t0 in [34,37,40,43,82,85,87.5,88.5]:
    add(S,chime(rng.choice([1318,1568,1760,2093])),t0,rng.uniform(-0.5,0.5),0.05)
for t0 in [5.2,23.2,86.2]:
    x=lp(noise(0.8),4500); x=x-ndimage.uniform_filter1d(x,8)
    add(S,x*np.linspace(0,1,len(x))**2,t0,0,0.06)
for shot in [6,7,8]:
    for i in range(6): add(S,boom(0.18,80),(shot-1)*3+i*0.5,-0.25 if i%2 else 0.25,0.07)
def finish(dst,path,wet_amt):
    ir_len=int(1.6*SR); ir_t=np.arange(ir_len)/SR; out=[]
    for ch in range(2):
        ir=lp(rng.normal(0,1,ir_len),5200)*np.exp(-ir_t*3.8); ir[:int(0.03*SR)]=0
        wet=fftconvolve(dst[ch],ir)[:n]; wet/=(np.max(np.abs(wet))+1e-9)
        out.append(dst[ch]+wet*wet_amt*np.max(np.abs(dst[ch])))
    L,R=[np.tanh(x*1.05) for x in out]
    peak=max(np.max(np.abs(L)),np.max(np.abs(R))); L*=0.89/peak; R*=0.89/peak
    inter=np.empty(n*2,dtype=np.int16); inter[0::2]=(L*32767).astype(np.int16); inter[1::2]=(R*32767).astype(np.int16)
    with wave.open(path,"wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(inter.tobytes())
    print(path,"peak",peak)
finish(M,f"{OUT}/music.wav",0.10); finish(S,f"{OUT}/sfx.wav",0.22)
