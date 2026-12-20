import os, subprocess
from kokoro_onnx import Kokoro
import soundfile as sf
ROOT=os.path.expanduser('~/workspace/god-molecule-wave5/voice/kokoro')
OUT=os.path.expanduser('~/workspace/cape-scene-afrobeatz-intro-dec19/voice')
k=Kokoro(f'{ROOT}/kokoro-v1.0.int8.onnx', f'{ROOT}/voices-v1.0.bin')
lines={
 'line1': "Brother... I brought somebody with me tonight.",
 'line2': "Straight outta the beats... AfroBeatz!",
 'line3': "Ha ha ha... brother... he really took 'em all!",
}
for name,text in lines.items():
    s,sr=k.create(text,voice='am_onyx',speed=0.92,lang='en-us')
    sf.write(f'{OUT}/{name}_am_onyx.wav',s,sr)
    # locked processing: rubberband pitch 0.92, compressor, low shelf +3dB 180Hz, presence +2dB 3.2kHz, limiter 0.95
    af="rubberband=pitch=0.92,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,lowshelf=f=180:g=3,equalizer=f=3200:width_type=o:width=1:g=2,alimiter=limit=0.95"
    r=subprocess.run(['ffmpeg','-y','-v','error','-i',f'{OUT}/{name}_am_onyx.wav','-af',af,'-ar','48000',f'{OUT}/{name}_brotherman.wav'],capture_output=True,text=True)
    print(name,round(len(s)/sr,2),r.returncode,r.stderr[:200])
