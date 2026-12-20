import os
from kokoro_onnx import Kokoro
import soundfile as sf
ROOT=os.path.expanduser('~/workspace/god-molecule-wave5/voice/kokoro')
OUT=os.path.expanduser('~/workspace/cape-brotherman-photo-gag-dec19/voice')
k=Kokoro(f'{ROOT}/kokoro-v1.0.int8.onnx', f'{ROOT}/voices-v1.0.bin')
lines={
 'line1': "Jones... brother... you wanna know a secret?",
 'line2': "This used to be me.",
 'line3': "This... used to be me, brother.",
 'line4': "Still is.",
}
for voice,speed in [('am_onyx',0.92),('am_fenrir',0.95),('am_adam',0.95)]:
    for name,text in lines.items():
        s,sr=k.create(text,voice=voice,speed=speed,lang='en-us')
        sf.write(f'{OUT}/{name}_{voice}.wav',s,sr)
        print(name,voice,round(len(s)/sr,2))
