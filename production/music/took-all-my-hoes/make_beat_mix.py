import numpy as np, wave, subprocess, os
sr=44100; bpm=90; beat=60/bpm; dur=52.0; N=int(sr*dur); rng=np.random.default_rng(7)
L=np.zeros(N); R=np.zeros(N)
def add(sig,t,pan=0,g=1):
 i=int(t*sr); n=min(len(sig),N-i)
 if n<=0:return
 L[i:i+n]+=sig[:n]*g*np.sqrt((1-pan)/2)*1.414; R[i:i+n]+=sig[:n]*g*np.sqrt((1+pan)/2)*1.414
def env(n,a,d): 
 e=np.exp(-np.arange(n)/(sr*d)); e[:int(sr*a)]*=np.linspace(0,1,int(sr*a)); return e
def kick():
 t=np.arange(int(sr*.35))/sr; f=120*np.exp(-t*25)+42; ph=np.cumsum(f)/sr*2*np.pi; return np.sin(ph)*env(len(t),.002,.12)
def snare():
 t=np.arange(int(sr*.25))/sr; return (rng.standard_normal(len(t))*.7+np.sin(2*np.pi*190*t)*.5)*env(len(t),.001,.07)
def hat(open_=False):
 n=int(sr*(.3 if open_ else .05)); x=rng.standard_normal(n); x=np.diff(np.concatenate([[0],x])); return x*env(n,.001,.08 if open_ else .018)
def bass808(freq,d=.55):
 t=np.arange(int(sr*d))/sr; f=freq*(1+.5*np.exp(-t*40)); ph=np.cumsum(f)/sr*2*np.pi
 return np.tanh(1.6*np.sin(ph)+.25*np.sin(2*ph))*env(len(t),.003,.28)
def pluck(freq,d=1.2,guitar=True):
 # Karplus-Strong-ish + harmonics, emo guitar / shamisen pluck
 n=int(sr*d); x=np.zeros(n); period=int(sr/freq); buf=rng.standard_normal(period)
 for i in range(n):
  x[i]=buf[i%period]; buf[i%period]=.996*.5*(buf[i%period]+buf[(i+1)%period])
 return x*env(n,.002,.5)
def piano(freq,d=1.4):
 t=np.arange(int(sr*d))/sr; return sum(np.sin(2*np.pi*freq*k*t)*np.exp(-t*(1.2*k)) /k for k in range(1,6))*env(len(t),.003,.7)
# D minor progression Dm Bb F A (Peep emo guitar + Metro dark piano)
roots=[73.42,58.27,87.31,55.0] # D2 Bb1 F2 A1 for 808 (octave feel)
chords=[[293.66,349.23,440],[233.08,293.66,349.23],[174.61,220,261.63],[220,277.18,329.63]]
mel=[587.33,523.25,466.16,440, 587.33,698.46,587.33,523.25]
intro=1.333 # 2 beats count-in feel, vocal starts ~0? beat under from start quieter intro bar
for bar in range(20):
 bt=bar*4*beat; ci=bar%4
 # guitar arpeggio 8ths
 for s in range(8):
  f=chords[ci][s%3]*(2 if s in (3,6) else 1)
  add(pluck(f,1.0),bt+s*beat/2,pan=-.25 if s%2 else .25,g=.16)
 # sparse dark piano motif bars 0,2
 if bar%2==0:
  for j,f in enumerate(mel[ci*2:ci*2+2]): add(piano(f),bt+j*2*beat,pan=.15,g=.12)
 if bar<1: continue
 # drums half-time trap at 90: kick syncopated, clap/snare 2&4 (beat3 feel double-time), hats 16 + rolls
 for s in [0,1.5,2.75]: add(kick(),bt+s*beat,g=.9)
 for s in [1,3]: add(snare(),bt+s*beat,g=.55)
 for s in range(16):
  add(hat(s==14),bt+s*beat/4,pan=.1,g=.16 if s%2 else .24)
 # hat roll end of every 2nd bar
 if bar%2==1:
  for j in range(6): add(hat(),bt+3.5*beat+j*beat/12,g=.18)
 # 808 root pattern with slide feel (two pitches)
 for s,mult in [(0,1),(1.5,1),(2.75,1.189),(3.5,0.891)]:
  add(bass808(roots[ci]*mult,.6),bt+s*beat,g=.75)
beat_st=np.stack([L,R],1); beat_st/=max(1,np.max(np.abs(beat_st))/.89)
def write(path,x):
 x=np.clip(x,-1,1); w=wave.open(path,'wb'); w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
os.makedirs('/home/hatch/workspace/cape-afrobeatz-dec19/audio',exist_ok=True)
write('/home/hatch/workspace/cape-afrobeatz-dec19/audio/took-all-my-hoes-beat.wav',beat_st)
print('beat done bpm',bpm)
