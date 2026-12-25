import soundfile as sf, numpy as np, os
from kokoro_onnx import Kokoro
K="/home/hatch/workspace/god-molecule-wave5/voice/kokoro"
k=Kokoro(f"{K}/kokoro-v1.0.int8.onnx", f"{K}/voices-v1.0.bin")
print([v for v in k.get_voices() if v.startswith("am_")])
lines=[
 "Yeah... it's Jerome. I don't chase the wave, the wave chase me.",
 "Straight up. Diamonds dancing, city lights, we outside tonight.",
 "They counted me out... now look at the scoreboard. Yeah.",
]
os.makedirs("audio/raw",exist_ok=True)
for voice in ["am_liam","am_echo","am_eric","am_puck","am_michael"]:
    parts=[]
    for i,t in enumerate(lines):
        s,sr=k.create(t,voice=voice,speed=0.92,lang="en-us")
        sf.write(f"audio/raw/{voice}_{i}.wav",s,sr)
        parts += [s, np.zeros(int(sr*0.35),dtype=s.dtype)]
    sf.write(f"audio/raw/{voice}_all.wav",np.concatenate(parts),sr)
    print(voice,"done")
